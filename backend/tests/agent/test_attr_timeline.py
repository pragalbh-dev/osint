"""Tests for the attribute-timeline surface (artifacts/spine/13-ask-identity-and-time-awareness.md).

Under test:

* ``chanakya.agent.timeline.classify_attr_timeline`` — a pure adapter that reuses RESOLVE's succession
  classifier (:func:`chanakya.resolve.succession.classify_succession`) one layer later, on the view's
  ``AttrValueClaim`` series, and reshapes the verdict onto the wire.
* ``chanakya.agent.tools.get_node`` — gains a ``"timeline"`` key (one entry per non-``single`` attr in
  the node's ``attr_history``; omitted when empty).
* ``chanakya.agent.tools._node_brief`` (and therefore ``query_graph``'s matches, which reuse it) — gains
  a ``"contested_attrs"`` key: the sorted attr names whose status is ``contradiction`` or ``unorderable``;
  omitted when empty.

These assertions are written from the spec handed down for this change, not from reading the
implementation — fixtures below are hand-authored minimal synthetic data, not copies of any existing
fixture.
"""

from __future__ import annotations

from chanakya.agent.context import ToolContext
from chanakya.agent.timeline import classify_attr_timeline
from chanakya.agent.tools import _node_brief, get_node, query_graph
from chanakya.resolve.entities import AttrClaim
from chanakya.resolve.succession import classify_succession
from chanakya.schemas import (
    AttrValueClaim,
    ConfigBundle,
    ExactDate,
    GraphView,
    NodeView,
)


# ── fixture helpers (minimal, hand-authored — not the hero fixture) ────────────────────────────

def _exact(iso: str) -> ExactDate:
    return ExactDate(iso_date=iso)


def _node(attr_history: dict[str, list[AttrValueClaim]], node_id: str = "n1") -> NodeView:
    """A minimal node carrying only what these tests need: id/type/name/status + the attr history
    under test. No edges, no materiality, no confidence — those are exercised elsewhere."""
    claim_ids = sorted({c.claim_id for series in attr_history.values() for c in series})
    return NodeView(
        id=node_id,
        type="unit",
        name="Test Unit",
        status="confirmed",
        claim_ids=claim_ids,
        attr_history=attr_history,
    )


def _ctx(*nodes: NodeView) -> ToolContext:
    return ToolContext.build(GraphView(nodes=list(nodes)), {}, ConfigBundle())


# ── 1. ordered ───────────────────────────────────────────────────────────────────────────────

def test_ordered_series_surfaces_current_and_full_history() -> None:
    """Two different values over disjoint event-time intervals (older strictly before newer) →
    'ordered', current = newest, series oldest→newest with all six carried fields per entry."""
    series = [
        AttrValueClaim(
            value="alpha", claim_id="c1", event_time=_exact("2019-01-01"),
            valid_from="2019-01-01", valid_until="2022-12-31",
        ),
        AttrValueClaim(
            value="bravo", claim_id="c2", event_time=_exact("2023-01-01"),
            valid_from="2023-01-01", valid_until=None,
        ),
    ]
    node = _node({"posture": series})
    ctx = _ctx(node)
    out = get_node(ctx, "n1")

    tl = out["timeline"]["posture"]
    assert tl["status"] == "ordered"
    assert tl["current"] == {"value": "bravo", "claim_id": "c2"}
    assert [e["value"] for e in tl["series"]] == ["alpha", "bravo"]
    assert [e["claim_id"] for e in tl["series"]] == ["c1", "c2"]
    for entry in tl["series"]:
        assert set(entry.keys()) == {
            "value", "claim_id", "event_time", "report_time", "valid_from", "valid_until",
        }
    # valid_from/valid_until pass through untouched, keyed by claim_id
    assert tl["series"][0]["valid_from"] == "2019-01-01"
    assert tl["series"][0]["valid_until"] == "2022-12-31"
    assert tl["series"][1]["valid_until"] is None

    # a clean succession is NOT a contested attribute
    assert "posture" not in out.get("contested_attrs", [])


# ── 2. contradiction ─────────────────────────────────────────────────────────────────────────

def test_contradiction_same_date_has_no_current_and_is_contested() -> None:
    """Two different values over the SAME event date → 'contradiction', current None, and the attr
    is flagged in contested_attrs (both via get_node and via query_graph's match brief)."""
    series = [
        AttrValueClaim(value="alpha", claim_id="c1", event_time=_exact("2023-01-01")),
        AttrValueClaim(value="bravo", claim_id="c2", event_time=_exact("2023-01-01")),
    ]
    node = _node({"posture": series})
    ctx = _ctx(node)
    out = get_node(ctx, "n1")

    tl = out["timeline"]["posture"]
    assert tl["status"] == "contradiction"
    assert tl["current"] is None
    assert len(tl["series"]) == 2

    assert "posture" in out.get("contested_attrs", [])

    # _node_brief is what query_graph's matches carry too
    qg = query_graph(ctx, pattern="unit")
    match = next(m for m in qg["matches"] if m["node_id"] == "n1")
    assert "posture" in match.get("contested_attrs", [])


# ── 3. unorderable ───────────────────────────────────────────────────────────────────────────

def test_unorderable_undated_value_has_no_current_and_is_contested() -> None:
    """Two different values where one has NO usable event_time → 'unorderable', current None, and
    the attr is flagged in contested_attrs."""
    series = [
        AttrValueClaim(value="alpha", claim_id="c1", event_time=None),
        AttrValueClaim(value="bravo", claim_id="c2", event_time=_exact("2023-01-01")),
    ]
    node = _node({"posture": series})
    ctx = _ctx(node)
    out = get_node(ctx, "n1")

    tl = out["timeline"]["posture"]
    assert tl["status"] == "unorderable"
    assert tl["current"] is None

    assert "posture" in out.get("contested_attrs", [])


# ── 4. single (omitted) ──────────────────────────────────────────────────────────────────────

def test_single_value_omits_timeline_and_is_not_contested() -> None:
    """One claim, or many claims asserting the SAME value, is 'single' — get_node omits the whole
    'timeline' key (or at least the attr) and the attr is never contested."""
    one_claim = [AttrValueClaim(value="steady", claim_id="c1", event_time=_exact("2021-01-01"))]
    node = _node({"posture": one_claim})
    ctx = _ctx(node)
    out = get_node(ctx, "n1")
    assert "timeline" not in out or "posture" not in out["timeline"]
    assert "posture" not in out.get("contested_attrs", [])

    # many claims, same value, different dates — still 'single'
    same_value_many = [
        AttrValueClaim(value="steady", claim_id="c1", event_time=_exact("2019-01-01")),
        AttrValueClaim(value="steady", claim_id="c2", event_time=_exact("2023-01-01")),
    ]
    node2 = _node({"posture": same_value_many}, node_id="n2")
    ctx2 = _ctx(node2)
    out2 = get_node(ctx2, "n2")
    assert "timeline" not in out2 or "posture" not in out2["timeline"]
    assert "posture" not in out2.get("contested_attrs", [])

    # the classifier itself agrees on both series
    assert classify_attr_timeline(one_claim)["status"] == "single"
    assert classify_attr_timeline(same_value_many)["status"] == "single"


# ── 5. empty history ─────────────────────────────────────────────────────────────────────────

def test_empty_attr_history_omits_timeline_and_contested_keys() -> None:
    """A node with empty attr_history carries neither 'timeline' nor 'contested_attrs', and every
    pre-existing get_node field is still present and correct."""
    node = _node({})
    ctx = _ctx(node)
    out = get_node(ctx, "n1")

    assert "timeline" not in out
    assert "contested_attrs" not in out
    assert out["node_id"] == "n1"
    assert out["type"] == "unit"
    assert out["name"] == "Test Unit"
    assert out["status"] == "confirmed"
    assert out["claim_ids"] == []

    # the helper's own empty-input contract
    empty = classify_attr_timeline([])
    assert empty == {"status": "single", "current": None, "series": []}


# ── 6. semantic-equivalence (drift guard) ────────────────────────────────────────────────────

def test_classify_attr_timeline_matches_resolve_succession_classifier() -> None:
    """classify_attr_timeline's status must never drift from RESOLVE's classify_succession for an
    equivalent series — that equivalence is the entire point of reusing the classifier."""
    # ordered
    view_ordered = [
        AttrValueClaim(value="alpha", claim_id="c1", event_time=_exact("2019-01-01")),
        AttrValueClaim(value="bravo", claim_id="c2", event_time=_exact("2023-01-01")),
    ]
    resolve_ordered = [
        AttrClaim(value="alpha", claim_id="c1", event_time=_exact("2019-01-01")),
        AttrClaim(value="bravo", claim_id="c2", event_time=_exact("2023-01-01")),
    ]
    assert classify_attr_timeline(view_ordered)["status"] == "ordered"
    assert classify_succession(resolve_ordered).status == "ordered"
    assert classify_attr_timeline(view_ordered)["status"] == classify_succession(resolve_ordered).status

    # contradiction
    view_contra = [
        AttrValueClaim(value="alpha", claim_id="c1", event_time=_exact("2023-01-01")),
        AttrValueClaim(value="bravo", claim_id="c2", event_time=_exact("2023-01-01")),
    ]
    resolve_contra = [
        AttrClaim(value="alpha", claim_id="c1", event_time=_exact("2023-01-01")),
        AttrClaim(value="bravo", claim_id="c2", event_time=_exact("2023-01-01")),
    ]
    assert classify_attr_timeline(view_contra)["status"] == "contradiction"
    assert classify_succession(resolve_contra).status == "contradiction"
    assert classify_attr_timeline(view_contra)["status"] == classify_succession(resolve_contra).status


# ── 7. determinism ───────────────────────────────────────────────────────────────────────────

def test_classify_attr_timeline_is_deterministic_and_order_independent() -> None:
    """Repeated calls on the same series return an identical dict; the same claims in a different
    input order yield the same series order and status."""
    a = AttrValueClaim(value="alpha", claim_id="c1", event_time=_exact("2019-01-01"))
    b = AttrValueClaim(value="bravo", claim_id="c2", event_time=_exact("2023-01-01"))

    r1 = classify_attr_timeline([a, b])
    r2 = classify_attr_timeline([a, b])
    assert r1 == r2

    r3 = classify_attr_timeline([b, a])  # reversed input order
    assert r3 == r1
    assert [e["claim_id"] for e in r3["series"]] == ["c1", "c2"]
    assert r3["status"] == "ordered"


# ── bonus: contested_attrs is SORTED (spec bullet 3) ─────────────────────────────────────────

def test_contested_attrs_list_is_sorted() -> None:
    """contested_attrs is a SORTED list — verify actual alphabetical order, not just membership, by
    inserting the contested attrs in a non-alphabetical dict order."""
    contradiction_series = [
        AttrValueClaim(value="x", claim_id="c1", event_time=_exact("2023-01-01")),
        AttrValueClaim(value="y", claim_id="c2", event_time=_exact("2023-01-01")),
    ]
    unorderable_series = [
        AttrValueClaim(value="p", claim_id="c3", event_time=None),
        AttrValueClaim(value="q", claim_id="c4", event_time=_exact("2022-01-01")),
    ]
    # inserted zulu-first so a non-sorted implementation would show it first too
    node = _node({"zulu_attr": contradiction_series, "alpha_attr": unorderable_series})
    brief = _node_brief(node)
    assert brief["contested_attrs"] == ["alpha_attr", "zulu_attr"]
