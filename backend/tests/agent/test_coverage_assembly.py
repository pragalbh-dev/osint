"""Tests for the answer-assembler's rendering of a ``graph_coverage`` tool call.

Under test: ``chanakya.agent.assemble.assemble_answer`` — specifically the new ``_from_coverage`` builder
that renders the identity-resolution coverage summary into a "Coverage:" prefixed answer — and
``chanakya.agent.validate.validate_answer``'s full exemption of those sentences from the citation/count/
entailment checks.

Written from the spec handed down for this change, not from reading the implementation: fixtures below are
hand-authored minimal synthetic data (not the hero fixture), and assertions target STRUCTURE — which
numbers/types appear, sort order, presence/absence of a citation bracket, whether validation stays clean —
rather than exact prose.

Per the spec, ``_from_coverage`` is the LAST-priority builder: it must never win over a substantive domain
answer (analyze/paths/query_graph/neighbors/get_node/get_evidence), and must contribute nothing when there
is no ``coverage`` call or the tool call errored.
"""

from __future__ import annotations

from chanakya.agent.assemble import assemble_answer
from chanakya.agent.context import ToolContext
from chanakya.agent.loop import AgentTrace, RecordedCall
from chanakya.agent.validate import validate_answer
from chanakya.schemas import ClaimRecord, ConfigBundle, DocRef, EntityDescriptor, GraphView, NodeView
from chanakya.view.coverage import CoveragePolicy, IdentityCoverage, TypeCounts

NODE_ID = "n1"
NODE_NAME = "Test Unit"


# ── fixture helpers (minimal, hand-authored — not the hero fixture) ────────────────────────────


def _claim(claim_id: str) -> ClaimRecord:
    """A minimal, valid observation claim — just enough shape to exist in ``ctx.claims``."""
    return ClaimRecord(
        claim_id=claim_id,
        source_id=f"src-{claim_id}",
        doc_ref=DocRef(file=f"{claim_id}.txt", line=1),
        kind="observation",
        asserts="entity",
        payload=EntityDescriptor(entity_type="unit", name=NODE_NAME),
    )


def _node() -> NodeView:
    return NodeView(id=NODE_ID, type="unit", name=NODE_NAME, status="confirmed", claim_ids=["c0"])


def _ctx(claims: dict[str, ClaimRecord] | None = None, nodes: list[NodeView] | None = None) -> ToolContext:
    return ToolContext.build(GraphView(nodes=nodes or []), claims or {}, ConfigBundle())


def _trace(*calls: RecordedCall, question: str = "what identity links are unresolved?") -> AgentTrace:
    trace = AgentTrace(question=question)
    trace.calls.extend(calls)
    return trace


def _coverage_result(
    confirmed: int = 3,
    probable: int = 2,
    possible: int = 1,
    collection_gaps: tuple[str, ...] = ("unit", "site"),
) -> dict:
    """A coverage tool RESULT dict built the same way the real tool does: a model_dump() of
    ``IdentityCoverage`` (see ``chanakya.view.coverage``), per the spec's allowed shapes."""
    return IdentityCoverage(
        confirmed=confirmed,
        probable=probable,
        possible=possible,
        by_type={"unit": TypeCounts(confirmed=confirmed, probable=probable, possible=possible)},
        collection_gaps=list(collection_gaps),
        coverage_gap_ratio=2.0,
        policy=CoveragePolicy(),
    ).model_dump()


def _coverage_call(**kwargs) -> RecordedCall:
    return RecordedCall(name="coverage", input={}, result=_coverage_result(**kwargs))


# ── 1. renders a coverage answer ────────────────────────────────────────────────────────────────


def test_renders_coverage_answer() -> None:
    ctx = _ctx()
    trace = _trace(_coverage_call(confirmed=3, probable=2, possible=1, collection_gaps=("unit", "site")))

    answer = assemble_answer(trace, ctx)

    assert answer.answer is not None and answer.refusal is None
    lines = [ln for ln in answer.answer.split("\n") if ln.strip()]
    coverage_lines = [ln for ln in lines if ln.startswith("Coverage:")]
    assert len(coverage_lines) == 2, f"expected a counts line and a gaps line, got: {coverage_lines!r}"

    counts_line, gaps_line = coverage_lines
    # the counts sentence names 3 confirmed, 2 probable, 1 possible
    assert "3" in counts_line and "2" in counts_line and "1" in counts_line
    assert "confirmed" in counts_line and "probable" in counts_line and "possible" in counts_line

    # the gaps sentence names both types, SORTED ("site" before "unit")
    assert "site" in gaps_line and "unit" in gaps_line
    assert gaps_line.index("site") < gaps_line.index("unit")

    # neither coverage sentence carries a [...] citation bracket
    for ln in coverage_lines:
        assert "[" not in ln and "]" not in ln, f"coverage sentence unexpectedly carries a citation: {ln!r}"


# ── 2. passes validation uncited ────────────────────────────────────────────────────────────────


def test_coverage_answer_passes_validation_uncited() -> None:
    ctx = _ctx()
    trace = _trace(_coverage_call(confirmed=3, probable=2, possible=1, collection_gaps=("unit", "site")))
    answer = assemble_answer(trace, ctx)

    result = validate_answer(answer, trace, ctx, judge=None)

    assert result.ok is True
    assert result.findings == []
    assert not any(f.problem == "uncited" for f in result.findings)


# ── 3. coverage counts don't trip the count-validator ───────────────────────────────────────────


def test_coverage_counts_do_not_trigger_count_mismatch() -> None:
    ctx = _ctx()
    trace = _trace(_coverage_call(confirmed=3, probable=2, possible=1, collection_gaps=("unit", "site")))
    answer = assemble_answer(trace, ctx)

    result = validate_answer(answer, trace, ctx, judge=None)

    assert result.ok is True
    assert not any(f.problem == "count_mismatch" for f in result.findings)


# ── 4. no hijack: a substantive domain answer always wins over coverage ─────────────────────────


def test_domain_answer_wins_over_coverage_no_hijack() -> None:
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims, nodes=[_node()])
    get_node_call = RecordedCall(
        name="get_node",
        input={"node_id": NODE_ID},
        result={"node_id": NODE_ID, "type": "unit", "status": "confirmed", "claim_ids": ["c0"]},
    )
    trace = _trace(get_node_call, _coverage_call())

    answer = assemble_answer(trace, ctx)

    assert answer.answer is not None and answer.refusal is None
    assert NODE_NAME in answer.answer  # the get_node identity sentence
    assert "Coverage:" not in answer.answer  # coverage never fires — get_node is a higher-priority builder


# ── 5. no coverage / error → contributes nothing, falls through to refusal ─────────────────────


def test_no_coverage_call_and_nothing_else_falls_to_refusal() -> None:
    ctx = _ctx()
    trace = _trace()  # empty trace: no calls at all

    answer = assemble_answer(trace, ctx)

    assert answer.answer is None
    assert answer.refusal is not None
    assert "Coverage:" not in (answer.refusal.reason or "")


def test_coverage_call_with_error_result_produces_no_coverage_answer() -> None:
    ctx = _ctx()
    error_call = RecordedCall(
        name="coverage",
        input={},
        result={"error": "no coverage summary available", "suggestion": "pass --coverage"},
    )
    trace = _trace(error_call)

    answer = assemble_answer(trace, ctx)

    # falls through every other builder (none apply) to the generic honest refusal — never a fabricated
    # "Coverage:" answer built from an error payload.
    assert answer.answer is None
    assert answer.refusal is not None


# ── 6. determinism: gaps always render sorted regardless of input order ────────────────────────


def test_gaps_render_sorted_regardless_of_input_order() -> None:
    ctx = _ctx()

    trace_a = _trace(_coverage_call(collection_gaps=("unit", "site")))
    trace_b = _trace(_coverage_call(collection_gaps=("site", "unit")))

    answer_a = assemble_answer(trace_a, ctx)
    answer_b = assemble_answer(trace_b, ctx)

    assert answer_a.answer == answer_b.answer
    gaps_line = next(ln for ln in answer_a.answer.split("\n") if "gaps" in ln.lower())
    assert gaps_line.index("site") < gaps_line.index("unit")
