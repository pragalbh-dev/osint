"""Tests for the identity-surfacing helpers in ``chanakya.agent.identity`` and the additive ``identity``
field they add to ``get_node``, ``neighbors`` (via ``_edge_brief``), and ``get_evidence``.

Identity (the *resolution* question — "is this the same entity?") is surfaced to the model as a LABEL
(``confirmed`` / ``probable`` / ``distinct``) plus corroboration-signal NAMES only. No numeric identity
confidence — ``merge_confidence``, an ``identity_ledger`` float ``value``, or a ``breakdown`` — may ever
reach the model (G5 / D-2). Identity lives under its own ``"identity"`` key on every surface, never
overloading the truth ``status`` axis (a separate confirmed/probable/possible-*about-a-fact* axis).

Written from the spec handed down for this change, not from reading the implementation: fixtures below
are hand-authored minimal synthetic nodes/edges (not the hero fixture, which carries no merge/candidate
structure at all), and assertions target the documented contract rather than whatever the code happens
to do.
"""

from __future__ import annotations

from typing import Any

from chanakya.agent.context import ToolContext
from chanakya.agent.identity import edge_identity, node_identity
from chanakya.agent.tools import run_tool
from chanakya.schemas import ClaimRecord, ConfigBundle, EdgeView, GraphView, NodeView

CLAIMS: dict[str, ClaimRecord] = {}
CONFIG = ConfigBundle()


# ── hand-authored minimal fixtures (not the hero fixture) ──────────────────────────────────────


def _resolved_from_entry(ledger: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """One CONFIRMED-merge absorbed-ref entry — the raw shape ``node.attrs["resolved_from"]`` carries,
    complete with the ``merge_confidence``/``breakdown`` FLOATS the tools must never leak to the model."""
    return {
        "merged_ref": "x",
        "merge_confidence": 0.9,
        "breakdown": {"total": 0.9, "attribute": 0.5},
        "identity_ledger": ledger
        if ledger is not None
        else [{"signal": "attribute", "value": 0.5}, {"signal": "relational", "value": 0.4}],
    }


def _confirmed_node(node_id: str = "n_confirmed", ledger: list[dict[str, Any]] | None = None) -> NodeView:
    return NodeView(
        id=node_id,
        type="manufacturer",
        name="Confirmed Corp",
        attrs={"resolved_from": [_resolved_from_entry(ledger)]},
        claim_ids=[],
        status="confirmed",
    )


def _plain_node(node_id: str) -> NodeView:
    """A node with NO merge structure at all — the identity-free baseline."""
    return NodeView(id=node_id, type="manufacturer", name=f"Plain {node_id}", claim_ids=[], status="probable")


def _candidate_same_as_edge(edge_id: str, src: str, dst: str) -> EdgeView:
    return EdgeView(
        id=edge_id,
        type="same-as",
        source=src,
        target=dst,
        attrs={
            "merge_band": "candidate",
            "identity_ledger": [
                {"signal": "relational", "value": 0.4},
                {"signal": "source_asserted", "value": 0.2},
            ],
        },
        merge_confidence=0.35,  # the identity-confidence float that must never reach the model
        claim_ids=[],
    )


def _distinct_from_edge(edge_id: str, src: str, dst: str) -> EdgeView:
    return EdgeView(
        id=edge_id,
        type="distinct-from",
        source=src,
        target=dst,
        attrs={"reason": "explicit do-not-merge (hard veto)"},
        claim_ids=[],
    )


def _domain_edge(edge_id: str, src: str, dst: str) -> EdgeView:
    """An ordinary fact-graph edge — no identity view at all (``edge_identity`` → ``None``)."""
    return EdgeView(id=edge_id, type="based-at", source=src, target=dst, claim_ids=[])


def _ctx(nodes: list[NodeView], edges: list[EdgeView]) -> ToolContext:
    return ToolContext.build(GraphView(nodes=nodes, edges=edges), CLAIMS, CONFIG)


# ── D-2 float guard: the recursive scanner (case 7, load-bearing) ─────────────────────────────


def _collect_floats(obj: Any) -> list[float]:
    """Every real ``float`` anywhere in a nested dict/list — the shape a leaked ``merge_confidence`` or
    ``breakdown`` score would take. Bools are an ``int`` subtype in Python, never mistaken for a float;
    plain ints (e.g. a ``confirmed_merge_of`` count) are legitimate and intentionally NOT flagged — only
    a true ``float`` is a confidence-number leak here."""
    found: list[float] = []
    if isinstance(obj, float):
        found.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            found.extend(_collect_floats(v))
    elif isinstance(obj, list):
        for v in obj:
            found.extend(_collect_floats(v))
    return found


def _collect_keys(obj: Any) -> set[str]:
    """Every dict key anywhere in a nested dict/list — used to assert ``"merge_confidence"`` never
    appears as a key in a curated identity payload."""
    keys: set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(k)
            keys.update(_collect_keys(v))
    elif isinstance(obj, list):
        for v in obj:
            keys.update(_collect_keys(v))
    return keys


# ── 1. confirmed merge ──────────────────────────────────────────────────────────────────────────


def test_node_identity_confirmed_merge() -> None:
    node = _confirmed_node()
    ctx = _ctx([node], [])

    ident = node_identity(ctx, node)

    assert ident == {"confirmed_merge_of": 1, "merge_evidence": ["attribute", "relational"]}
    assert "probable_links" not in ident


# ── 2. probable links (+ both tiers together) ───────────────────────────────────────────────────


def test_node_identity_probable_link() -> None:
    a = _plain_node("n_a")
    b = _plain_node("n_b")
    edge = _candidate_same_as_edge("e_same_as_ab", "n_a", "n_b")
    ctx = _ctx([a, b], [edge])

    ident = node_identity(ctx, a)
    assert ident is not None
    assert "confirmed_merge_of" not in ident
    assert ident["probable_links"] == [
        {"node_id": "n_b", "edge_id": "e_same_as_ab", "merge_evidence": ["relational", "source_asserted"]}
    ]

    # symmetric: the same candidate link is found incident from the sibling's side too
    ident_b = node_identity(ctx, b)
    assert ident_b is not None
    assert ident_b["probable_links"][0]["node_id"] == "n_a"
    assert ident_b["probable_links"][0]["edge_id"] == "e_same_as_ab"


def test_node_identity_both_tiers_present_together() -> None:
    """A node can carry BOTH a confirmed absorbed-merge history AND a still-open candidate link to a
    third node — the two keys are independent and both must surface."""
    confirmed = _confirmed_node("n_confirmed2")
    sibling = _plain_node("n_sib")
    edge = _candidate_same_as_edge("e_same_as_c2s", "n_confirmed2", "n_sib")
    ctx = _ctx([confirmed, sibling], [edge])

    ident = node_identity(ctx, confirmed)

    assert ident["confirmed_merge_of"] == 1
    assert ident["merge_evidence"] == ["attribute", "relational"]
    assert ident["probable_links"] == [
        {"node_id": "n_sib", "edge_id": "e_same_as_c2s", "merge_evidence": ["relational", "source_asserted"]}
    ]


# ── 3. plain node ───────────────────────────────────────────────────────────────────────────────


def test_node_identity_none_for_a_plain_node() -> None:
    node = _plain_node("n_plain")
    ctx = _ctx([node], [])

    assert node_identity(ctx, node) is None

    r = run_tool(ctx, "graph_get_node", {"node_id": "n_plain"})
    assert "identity" not in r


# ── 4. get_node leak closed + identity present ──────────────────────────────────────────────────


def test_get_node_scrubs_resolved_from_and_surfaces_identity() -> None:
    node = _confirmed_node()
    ctx = _ctx([node], [])

    r = run_tool(ctx, "graph_get_node", {"node_id": "n_confirmed"})

    assert "resolved_from" not in r["attrs"]
    assert r["identity"] == {"confirmed_merge_of": 1, "merge_evidence": ["attribute", "relational"]}


# ── 5. edge_identity + neighbors ─────────────────────────────────────────────────────────────────


def test_edge_identity_same_as_distinct_and_domain() -> None:
    same_as = _candidate_same_as_edge("e_sa", "n_a", "n_b")
    distinct = _distinct_from_edge("e_df", "n_a", "n_c")
    domain = _domain_edge("e_dom", "n_a", "n_d")

    assert edge_identity(same_as) == {"status": "probable", "merge_evidence": ["relational", "source_asserted"]}
    assert edge_identity(distinct) == {"status": "distinct", "reason": "explicit do-not-merge (hard veto)"}
    assert edge_identity(domain) is None


def test_neighbors_carries_identity_on_resolution_edges_only() -> None:
    a = _plain_node("n_a")
    b = _plain_node("n_b")
    c = _plain_node("n_c")
    d = _plain_node("n_d")
    same_as = _candidate_same_as_edge("e_sa", "n_a", "n_b")
    distinct = _distinct_from_edge("e_df", "n_a", "n_c")
    domain = _domain_edge("e_dom", "n_a", "n_d")
    ctx = _ctx([a, b, c, d], [same_as, distinct, domain])

    r = run_tool(ctx, "graph_neighbors", {"node_id": "n_a", "direction": "both", "limit": 10})
    by_edge = {nb["edge_id"]: nb for nb in r["neighbours"]}

    assert by_edge["e_sa"]["identity"] == {"status": "probable", "merge_evidence": ["relational", "source_asserted"]}
    assert by_edge["e_df"]["identity"] == {"status": "distinct", "reason": "explicit do-not-merge (hard veto)"}
    assert "identity" not in by_edge["e_dom"]

    # no neighbour dict — resolution-lane or domain — ever carries the raw merge_confidence float
    for nb in r["neighbours"]:
        assert "merge_confidence" not in nb


# ── 6. get_evidence ──────────────────────────────────────────────────────────────────────────────


def test_get_evidence_identity_on_same_as_edge_not_on_node() -> None:
    confirmed = _confirmed_node()
    sibling = _plain_node("n_sib_ev")
    same_as = _candidate_same_as_edge("e_sa_ev", "n_confirmed", "n_sib_ev")
    ctx = _ctx([confirmed, sibling], [same_as])

    r_edge = run_tool(ctx, "graph_get_evidence", {"ref_id": "e_sa_ev"})
    assert r_edge["identity"] == {"status": "probable", "merge_evidence": ["relational", "source_asserted"]}

    # the NODE id — even though it carries a confirmed merge on get_node — has no identity key here:
    # get_evidence's identity surface is same-as-edge-only by spec.
    r_node = run_tool(ctx, "graph_get_evidence", {"ref_id": "n_confirmed"})
    assert "identity" not in r_node


# ── 7. D-2 float guard (LOAD-BEARING) ───────────────────────────────────────────────────────────


def test_d2_no_floats_and_no_merge_confidence_key_anywhere_in_identity_outputs() -> None:
    confirmed = _confirmed_node()
    sibling = _plain_node("n_sib_guard")
    edge = _candidate_same_as_edge("e_guard", "n_confirmed", "n_sib_guard")
    ctx = _ctx([confirmed, sibling], [edge])

    node_out = run_tool(ctx, "graph_get_node", {"node_id": "n_confirmed"})
    node_ident = node_out["identity"]
    assert _collect_floats(node_ident) == []
    assert "merge_confidence" not in _collect_keys(node_ident)

    nb = run_tool(ctx, "graph_neighbors", {"node_id": "n_confirmed", "direction": "both", "limit": 10})
    same_as_nb = next(n for n in nb["neighbours"] if n["edge_id"] == "e_guard")
    nb_ident = same_as_nb["identity"]
    assert _collect_floats(nb_ident) == []
    assert "merge_confidence" not in _collect_keys(nb_ident)

    ev = run_tool(ctx, "graph_get_evidence", {"ref_id": "e_guard"})
    ev_ident = ev["identity"]
    assert _collect_floats(ev_ident) == []
    assert "merge_confidence" not in _collect_keys(ev_ident)


# ── 8. determinism ───────────────────────────────────────────────────────────────────────────────


def test_probable_links_sorted_by_node_id() -> None:
    pivot = _plain_node("n_pivot")
    z_sibling = _plain_node("n_z_sibling")
    a_sibling = _plain_node("n_a_sibling")
    edge_z = _candidate_same_as_edge("e_pivot_z", "n_pivot", "n_z_sibling")
    edge_a = _candidate_same_as_edge("e_pivot_a", "n_pivot", "n_a_sibling")
    # built/inserted Z-before-A, so an unsorted result would fail this
    ctx = _ctx([pivot, z_sibling, a_sibling], [edge_z, edge_a])

    ident = node_identity(ctx, pivot)

    node_ids = [link["node_id"] for link in ident["probable_links"]]
    assert node_ids == ["n_a_sibling", "n_z_sibling"]
    assert node_ids == sorted(node_ids)


def test_merge_evidence_is_sorted() -> None:
    node = _confirmed_node(
        "n_sorted",
        ledger=[{"signal": "source_asserted", "value": 0.2}, {"signal": "attribute", "value": 0.5}],
    )
    ctx = _ctx([node], [])

    ident = node_identity(ctx, node)

    assert ident["merge_evidence"] == ["attribute", "source_asserted"]
    assert ident["merge_evidence"] == sorted(ident["merge_evidence"])
