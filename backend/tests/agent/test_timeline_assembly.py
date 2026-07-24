"""Tests for the answer-assembler's rendering of ``get_node``'s attribute value-timeline.

Under test: ``chanakya.agent.assemble.assemble_answer`` — specifically the timeline-sentence rendering
folded onto the ``get_node`` builder (``_from_get_node`` / ``_timeline_sentence``). This is the LAST leg
of the identity-aware ASK chain: ``chanakya.agent.timeline.classify_attr_timeline`` classifies a series
of ``AttrValueClaim``s and ``get_node`` surfaces it as a ``"timeline"`` dict (covered by
``test_attr_timeline.py``); this module covers what the deterministic assembler does with that dict when
it renders the final cited answer text.

Written from the spec handed down for this change, not from reading the implementation: fixtures below
are hand-authored minimal synthetic data (not the hero fixture), and assertions target STRUCTURE (which
values/claim_ids appear, whether the framing is an update vs. a genuine conflict, whether a citation is
present) rather than exact prose.

The one implementation-shaped gotcha this file is written around (documented, not exploited): the
assembler drops a claim id from a sentence's citations if it is not present in ``ctx.claims`` (G4 —
"never emit an uncited assertion"), so every claim id a test cites must have a matching record in the
``claims`` dict handed to ``ToolContext.build``, or the sentence under test silently disappears and the
assertion becomes vacuous.
"""

from __future__ import annotations

from chanakya.agent.assemble import assemble_answer
from chanakya.agent.context import ToolContext
from chanakya.agent.loop import AgentTrace, RecordedCall
from chanakya.schemas import (
    ClaimRecord,
    ConfigBundle,
    DocRef,
    EntityDescriptor,
    ExactDate,
    GraphView,
    NodeView,
)

NODE_ID = "n1"
NODE_NAME = "Test Unit"


# ── fixture helpers (minimal, hand-authored — not the hero fixture) ────────────────────────────


def _claim(claim_id: str, event_time: str | None = None) -> ClaimRecord:
    """A minimal, valid observation claim — just enough shape to exist in ``ctx.claims`` for the
    citation filter (``_cite_ok``) to keep it. The payload content is irrelevant to this suite."""
    return ClaimRecord(
        claim_id=claim_id,
        source_id=f"src-{claim_id}",
        doc_ref=DocRef(file=f"{claim_id}.txt", line=1),
        kind="observation",
        asserts="entity",
        payload=EntityDescriptor(entity_type="unit", name=NODE_NAME),
        event_time=ExactDate(iso_date=event_time) if event_time else None,
    )


def _node() -> NodeView:
    """The queried node — carries only what ``_name``/display-name resolution needs. The ``timeline``
    dict under test lives on the ``get_node`` TOOL RESULT (a hand-built ``RecordedCall``), not on this
    view object — the assembler never re-derives it from ``attr_history``."""
    return NodeView(id=NODE_ID, type="unit", name=NODE_NAME, status="confirmed", claim_ids=["c0"])


def _ctx(claims: dict[str, ClaimRecord]) -> ToolContext:
    return ToolContext.build(GraphView(nodes=[_node()]), claims, ConfigBundle())


def _trace(get_node_result: dict) -> AgentTrace:
    """A trace with ONLY a ``get_node`` call. ``assemble_answer`` runs its builders in a fixed order
    (analyze, find_paths, query_graph, neighbors, get_node, get_evidence) and returns the FIRST that
    yields sentences — so a trace carrying any of the earlier tool calls would starve the get_node
    builder and make this whole suite test the wrong code path."""
    trace = AgentTrace(question="what is the status of Test Unit?")
    trace.calls.append(RecordedCall(name="get_node", input={"node_id": NODE_ID}, result=get_node_result))
    return trace


def _series_entry(value: str, claim_id: str, event_time: str | None = None) -> dict:
    return {
        "value": value,
        "claim_id": claim_id,
        "event_time": event_time,
        "report_time": None,
        "valid_from": None,
        "valid_until": None,
    }


def _base_result(timeline: dict | None = None) -> dict:
    result = {"node_id": NODE_ID, "type": "unit", "status": "confirmed", "claim_ids": ["c0"]}
    if timeline is not None:
        result["timeline"] = timeline
    return result


# ── 1. ordered → update framing, both values named, both claims cited ─────────────────────────


def test_ordered_timeline_names_current_and_prior_as_an_update() -> None:
    claims = {"c0": _claim("c0"), "c1": _claim("c1", "2019-01-01"), "c2": _claim("c2", "2023-01-01")}
    ctx = _ctx(claims)
    timeline = {
        "posture": {
            "status": "ordered",
            "current": {"value": "bravo", "claim_id": "c2"},
            "series": [
                _series_entry("alpha", "c1", "2019-01-01"),
                _series_entry("bravo", "c2", "2023-01-01"),
            ],
        }
    }
    trace = _trace(_base_result(timeline))

    answer = assemble_answer(trace, ctx)

    assert answer.answer is not None and answer.refusal is None
    lines = answer.answer.split("\n")
    timeline_lines = [ln for ln in lines if "bravo" in ln or "alpha" in ln]
    assert timeline_lines, "no sentence rendered the ordered timeline at all"
    line = timeline_lines[0]

    # both the current AND the prior value are named in the same sentence
    assert "bravo" in line
    assert "alpha" in line

    # framed as an update/change, not a genuine conflict: it reads as a revision (some update-ish verb),
    # and it must NOT use the contradiction-case's "no current value is asserted" disclaimer — an ordered
    # attribute DOES assert a current value. That's the structural difference from the contradiction case,
    # not a literal ban on the word "contradiction" (a correct update sentence may reasonably say "this is
    # a change, not a contradiction" while still committing to a current value).
    assert any(w in line.lower() for w in ("updat", "revis", "chang"))
    assert "no current value is asserted" not in line

    # both claim ids are cited on the sentence itself, and both surface in the answer's overall citations
    assert "c1" in line and "c2" in line
    assert "c1" in answer.citations and "c2" in answer.citations


# ── 2. contradiction → all values named, no single value asserted, all claims cited ───────────


def test_contradiction_timeline_names_every_value_and_picks_none() -> None:
    claims = {"c0": _claim("c0"), "c1": _claim("c1", "2023-01-01"), "c3": _claim("c3", "2023-01-01")}
    ctx = _ctx(claims)
    timeline = {
        "posture": {
            "status": "contradiction",
            "current": None,
            "series": [
                _series_entry("alpha", "c1", "2023-01-01"),
                _series_entry("charlie", "c3", "2023-01-01"),
            ],
        }
    }
    trace = _trace(_base_result(timeline))

    answer = assemble_answer(trace, ctx)

    assert answer.answer is not None and answer.refusal is None
    lines = answer.answer.split("\n")
    timeline_lines = [ln for ln in lines if "alpha" in ln or "charlie" in ln]
    assert timeline_lines, "no sentence rendered the contradiction timeline at all"
    line = timeline_lines[0]

    # BOTH distinct values named in the one sentence
    assert "alpha" in line
    assert "charlie" in line

    # no sentence anywhere in the answer picks a single current value as fact ("updated to X" framing) —
    # a contradiction must never silently resolve to one side.
    assert "updated to" not in answer.answer.lower()

    # flagged as contested / a Known Gap, per spec
    assert "known gap" in line.lower() or "contest" in line.lower()

    # every distinct value's claim is cited
    assert "c1" in line and "c3" in line
    assert "c1" in answer.citations and "c3" in answer.citations


def test_unorderable_timeline_also_names_every_value_and_picks_none() -> None:
    """``unorderable`` is the sibling contested status (an undated value blocks ordering) — same
    contract as ``contradiction``: name every value, assert none as current, cite every claim."""
    claims = {"c0": _claim("c0"), "c1": _claim("c1"), "c3": _claim("c3", "2023-01-01")}
    ctx = _ctx(claims)
    timeline = {
        "posture": {
            "status": "unorderable",
            "current": None,
            "series": [
                _series_entry("alpha", "c1", None),
                _series_entry("charlie", "c3", "2023-01-01"),
            ],
        }
    }
    trace = _trace(_base_result(timeline))

    answer = assemble_answer(trace, ctx)
    lines = answer.answer.split("\n")
    timeline_lines = [ln for ln in lines if "alpha" in ln or "charlie" in ln]
    assert timeline_lines
    line = timeline_lines[0]

    assert "alpha" in line and "charlie" in line
    assert "updated to" not in answer.answer.lower()
    assert "known gap" in line.lower() or "contest" in line.lower()
    assert "c1" in answer.citations and "c3" in answer.citations


# ── 3. no timeline → unchanged pre-existing behaviour ──────────────────────────────────────────


def test_no_timeline_key_leaves_answer_unchanged() -> None:
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims)
    trace = _trace(_base_result(timeline=None))

    answer = assemble_answer(trace, ctx)

    assert answer.answer is not None and answer.refusal is None
    lines = [ln for ln in answer.answer.split("\n") if ln.strip()]
    # exactly the one identity sentence — no extra timeline sentence appended
    assert len(lines) == 1
    assert NODE_NAME in lines[0]
    assert answer.citations == ["c0"]
    assert answer.hops == []


def test_empty_timeline_dict_also_leaves_answer_unchanged() -> None:
    """An empty ``timeline: {}`` (no contested/changed attrs at all) is the same as an absent key —
    the get_node builder iterates ``sorted(r.get("timeline") or {})``, which is empty either way."""
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims)
    trace = _trace(_base_result(timeline={}))

    answer = assemble_answer(trace, ctx)

    lines = [ln for ln in answer.answer.split("\n") if ln.strip()]
    assert len(lines) == 1
    assert NODE_NAME in lines[0]


# ── 4. citation integrity: every timeline sentence is cited; an uncitable one is DROPPED ──────


def test_every_timeline_sentence_carries_a_citation() -> None:
    claims = {"c0": _claim("c0"), "c1": _claim("c1", "2019-01-01"), "c2": _claim("c2", "2023-01-01")}
    ctx = _ctx(claims)
    timeline = {
        "posture": {
            "status": "ordered",
            "current": {"value": "bravo", "claim_id": "c2"},
            "series": [
                _series_entry("alpha", "c1", "2019-01-01"),
                _series_entry("bravo", "c2", "2023-01-01"),
            ],
        }
    }
    trace = _trace(_base_result(timeline))
    answer = assemble_answer(trace, ctx)

    for ln in answer.answer.split("\n"):
        if not ln.strip():
            continue
        assert "[" in ln and "]" in ln, f"sentence emitted with no citation bracket at all: {ln!r}"


def test_timeline_sentence_with_no_resolvable_claim_is_dropped_not_emitted_uncited() -> None:
    """The gotcha this whole file is built around, made explicit: an attribute whose EVERY series claim
    id is absent from ``ctx.claims`` must not produce an uncited sentence — the sentence must vanish
    entirely (G4: never emit an assertion with nothing real behind it)."""
    # "posture" is fully resolvable; "readiness" cites claim ids that do not exist in ctx.claims at all.
    claims = {"c0": _claim("c0"), "c1": _claim("c1", "2019-01-01"), "c2": _claim("c2", "2023-01-01")}
    ctx = _ctx(claims)
    timeline = {
        "posture": {
            "status": "ordered",
            "current": {"value": "bravo", "claim_id": "c2"},
            "series": [
                _series_entry("alpha", "c1", "2019-01-01"),
                _series_entry("bravo", "c2", "2023-01-01"),
            ],
        },
        "readiness": {
            "status": "ordered",
            "current": {"value": "delta", "claim_id": "cX"},
            "series": [
                _series_entry("gamma", "cY", "2019-01-01"),
                _series_entry("delta", "cX", "2023-01-01"),
            ],
        },
    }
    trace = _trace(_base_result(timeline))

    answer = assemble_answer(trace, ctx)

    # the resolvable attribute still renders, cited
    assert "bravo" in answer.answer and "alpha" in answer.answer
    assert "c1" in answer.citations and "c2" in answer.citations

    # the unresolvable attribute is nowhere in the answer — dropped, not emitted with an empty citation
    assert "delta" not in answer.answer and "gamma" not in answer.answer
    assert "cX" not in answer.citations and "cY" not in answer.citations
    for ln in answer.answer.split("\n"):
        if not ln.strip():
            continue
        assert "[" in ln and "]" in ln  # no sentence — including any for "readiness" — is ever uncited
