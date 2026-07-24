"""Tests for ``_reachable``'s lane filter (``chanakya.agent.tools``) — the anchored node-pool builder
``query_graph`` (and, through it, every ``graph_analyze`` analysis) sits on.

**The bug this closes:** before the fix, an anchored analysis could walk THROUGH a resolution/evidence
edge — a ``distinct-from`` wall (an asserted **non**-identity) or an unconfirmed ``same-as`` (a still-open
merge candidate) — and pool a *different* entity's subgraph into the anchor's results. That would let, say,
``query_graph(pattern="component", anchor="A")`` return a component that actually belongs to A's walled
sibling B, or ``graph_analyze(analysis="chokepoint")`` nominate that sibling's component as *A's* critical
chokepoint — asserting an unearned identity (the non-negotiable: never assert what evidence doesn't
support). The fix restricts ``_reachable`` to ``ctx.traversable`` (the ontology's DOMAIN lanes only),
mirroring ``find_paths``' existing default whitelist (AS-4). When ``ctx.traversable`` is empty/absent (no
ontology lane info at all), the filter is a no-op and behaviour is unchanged — nothing to constrain by.

Written from the spec handed down for this fix, not from reading the implementation: fixtures below are
hand-authored minimal synthetic nodes/edges (not the shared hero fixture, which carries only a single
``distinct-from`` edge and no ``same-as`` at all), and assertions target the documented contract.

**Fixture sanity is load-bearing here**: if ``ctx.traversable`` came out empty for the "real ontology"
fixture, every case below would be a no-op (``allow=None`` ⇒ ``_reachable`` traverses everything) and would
pass whether or not the fix exists. ``test_fixture_traversable_is_nonempty_and_excludes_resolution_lanes``
guards exactly that, and every other test's ctx is built the same way.
"""

from __future__ import annotations

import pytest

from chanakya.agent.context import ToolContext
from chanakya.agent.tools import _reachable, run_tool
from chanakya.schemas import ConfigBundle, EdgeView, GraphView, NodeView, OntologyConfig, TypeDef


# ── fixture builders ─────────────────────────────────────────────────────────────────────────────


def _node(node_id: str, node_type: str = "unit") -> NodeView:
    return NodeView(id=node_id, type=node_type, name=node_id, claim_ids=[])


def _edge(edge_id: str, edge_type: str, src: str, dst: str, **attrs: object) -> EdgeView:
    return EdgeView(id=edge_id, type=edge_type, source=src, target=dst, attrs=attrs, claim_ids=[])


def _lane_ontology() -> OntologyConfig:
    """One DOMAIN edge (``has-component``, ``symmetric=False`` → traversable) + both resolution lanes
    (``same-as`` / ``distinct-from``, ``symmetric=True`` → excluded from ``traversable_edges()``) —
    mirroring how ``config/ontology.yaml`` marks the real resolution lane symmetric so it drops out of
    ``EdgeLaneIndex.traversable_edges()`` (see ``chanakya/ontology.py``)."""
    return OntologyConfig(
        edge_types=[
            TypeDef(name="has-component", **{"from": "unit", "to": "component"}, extractor=True, freshness_class="durable"),
            TypeDef(name="same-as", symmetric=True, freshness_class="n/a"),
            TypeDef(name="distinct-from", symmetric=True, freshness_class="n/a"),
        ]
    )


def _lane_config() -> ConfigBundle:
    return ConfigBundle(ontology=_lane_ontology())


def _lane_graph() -> GraphView:
    """One graph exercising every required case at once (distinct node ids, no cross-talk):

    * ``A —distinct-from→ B —has-component→ C``            — case 1: the distinct-from wall
    * ``A —has-component→ D_pos`` (component)               — positive control: domain-reachable component
    * ``A —same-as(candidate)→ B2 —has-component→ D_sameas`` — case 2: the candidate same-as wall
    * ``A —has-component→ X —has-component→ Y``             — case 3: a plain two-hop domain chain
    """
    nodes = [
        _node("A"),
        _node("B"),
        _node("C", "component"),
        _node("D_pos", "component"),
        _node("B2"),
        _node("D_sameas", "component"),
        _node("X"),
        _node("Y"),
    ]
    edges = [
        _edge("e_df_ab", "distinct-from", "A", "B"),
        _edge("e_hc_bc", "has-component", "B", "C"),
        _edge("e_hc_a_dpos", "has-component", "A", "D_pos"),
        _edge("e_sa_ab2", "same-as", "A", "B2", merge_band="candidate"),
        _edge("e_hc_b2d", "has-component", "B2", "D_sameas"),
        _edge("e_hc_ax", "has-component", "A", "X"),
        _edge("e_hc_xy", "has-component", "X", "Y"),
    ]
    return GraphView(nodes=nodes, edges=edges)


def _ctx() -> ToolContext:
    return ToolContext.build(_lane_graph(), {}, _lane_config())


# ── fixture sanity (load-bearing — read the module docstring) ───────────────────────────────────


def test_fixture_traversable_is_nonempty_and_excludes_resolution_lanes() -> None:
    ctx = _ctx()
    assert ctx.traversable, "ctx.traversable is empty — the lane filter below would be a no-op"
    assert "has-component" in ctx.traversable
    assert "same-as" not in ctx.traversable
    assert "distinct-from" not in ctx.traversable


# ── 1. distinct-from wall not crossed ────────────────────────────────────────────────────────────


def test_reachable_does_not_cross_distinct_from_wall() -> None:
    ctx = _ctx()
    reached = {n.id for n in _reachable(ctx, "A", 4)}
    assert "A" in reached
    assert "B" not in reached, "B sits across an asserted distinct-from (non-identity) edge from A"
    assert "C" not in reached, "C is B's component — only reachable BY crossing the wall"


# ── 2. candidate same-as not crossed ────────────────────────────────────────────────────────────


def test_reachable_does_not_cross_candidate_same_as() -> None:
    ctx = _ctx()
    reached = {n.id for n in _reachable(ctx, "A", 4)}
    assert "B2" not in reached, "B2 is joined to A only by a still-open (candidate) same-as merge"
    assert "D_sameas" not in reached


# ── 3. domain reachability preserved ────────────────────────────────────────────────────────────


def test_reachable_preserves_domain_chain() -> None:
    ctx = _ctx()
    reached = {n.id for n in _reachable(ctx, "A", 4)}
    assert {"A", "X", "Y"} <= reached


# ── 4. query_graph anchored excludes the walled sibling's node (root cause, end-to-end) ─────────


def test_query_graph_anchored_excludes_walled_sibling_component() -> None:
    ctx = _ctx()
    r = run_tool(ctx, "graph_query_graph", {"pattern": "component", "anchor": "A"})
    match_ids = {m["node_id"] for m in r["matches"]}
    assert "C" not in match_ids, "C belongs to B, across the distinct-from wall from A"
    assert "D_sameas" not in match_ids, "D_sameas belongs to B2, reachable only via a candidate same-as"
    # positive control: a component genuinely domain-reachable from A must still match — the fix must
    # not have turned into an over-broad filter that drops everything.
    assert "D_pos" in match_ids


# ── 5. traversable empty → no filtering (unchanged) ──────────────────────────────────────────────


def test_reachable_traverses_all_when_traversable_is_empty() -> None:
    """A bare ``ConfigBundle()`` carries an empty ``OntologyConfig`` (no ``edge_types`` at all) →
    ``ctx.traversable`` is empty → ``_reachable``'s ``allow`` stays ``None`` (see ``chanakya/agent/
    tools.py``: ``allow = set(ctx.traversable) if ctx.traversable else None``), so the wall from case 1
    is NOT applied — behaviour is unchanged from before the fix when there is no lane info to constrain
    by. (This IS constructible in this harness, so the SPEC's "skip if impractical" carve-out doesn't
    apply — asserted directly.)
    """
    bare_config = ConfigBundle()
    ctx = ToolContext.build(_lane_graph(), {}, bare_config)
    assert not ctx.traversable, "expected an empty traversable set from a bare ConfigBundle()"
    reached = {n.id for n in _reachable(ctx, "A", 4)}
    assert {"B", "C"} <= reached  # the wall IS crossed now — no lane info to constrain by


# ── 6. determinism ───────────────────────────────────────────────────────────────────────────────


def test_reachable_is_deterministic() -> None:
    ctx = _ctx()
    first = {n.id for n in _reachable(ctx, "A", 4)}
    second = {n.id for n in _reachable(ctx, "A", 4)}
    assert first == second


# ── optional: chokepoint end-to-end (SKIPPED — see reason) ──────────────────────────────────────


@pytest.mark.skip(
    reason=(
        "graph_analyze(analysis='chokepoint') needs full materiality + confidence fixtures "
        "(_chokepoint_rank in chanakya.agent.loop reads node.confidence.assertion_confidence and the "
        "cited-span length to even RANK candidates, on top of MaterialityAttrs on every component) "
        "before it does anything interesting. Case 4 above already exercises the exact root-cause "
        "mechanism 1:1 — _chokepoint_pool calls query_graph(pattern='component', anchor=..., "
        "constraints=[...]) under the hood, i.e. the same anchored pool this file is testing — so the "
        "extra fixture weight would not buy additional coverage of THIS fix."
    )
)
def test_chokepoint_analysis_does_not_nominate_walled_sibling_component() -> None:
    pass
