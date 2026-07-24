"""Tests for the answer-assembler's rendering of ``get_node``'s curated ``identity`` field.

Under test:
* ``chanakya.agent.assemble._from_get_node`` — rendering the ``identity`` field (confirmed_merge_of /
  merge_evidence / probable_links) into deterministic ``"Identity:"``-prefixed sentence(s), placed AFTER
  the existing identity/status + timeline sentences, built ONLY from the curated field (never model
  prose), and carrying NO citations.
* ``chanakya.agent.validate.validate_answer`` — full exemption of ``Identity:``-prefixed sentences from
  the uncited / count_mismatch / entailment checks (the same full-skip already given to
  ``COVERAGE_PREFIX`` / ``SUBQUESTION_HEADER_PREFIX``).
* ``chanakya.agent.loop.SYSTEM_PROMPT`` — a light presence check for the identity-discipline guidance.

Written from the spec handed down for this change, not from reading the implementation: fixtures below
are hand-authored minimal synthetic data (not the hero fixture), and assertions target STRUCTURE (which
sentences appear, whether they carry a citation bracket, sort/determinism) rather than exact prose.

The one implementation-shaped gotcha carried over from the sibling timeline-assembly suite: the assembler
drops a claim id from a sentence's citations if it is not present in ``ctx.claims`` (G4). The Identity
sentences under test here are documented to carry NO citation at all, so that gotcha does not apply to
them directly — but the base identity/status sentence (``claim_ids=["c0"]``) still needs a matching
``ClaimRecord`` in ``ctx.claims`` for test 6 (the validation-exemption case) to have something cited to
exempt-around.
"""

from __future__ import annotations

from chanakya.agent.assemble import IDENTITY_PREFIX, assemble_answer
from chanakya.agent.context import ToolContext
from chanakya.agent.loop import AgentTrace, RecordedCall
from chanakya.agent.validate import validate_answer
from chanakya.schemas import ClaimRecord, ConfigBundle, DocRef, EntityDescriptor, GraphView, NodeView

NODE_ID = "n1"
NODE_NAME = "Test Unit"
SIBLING_ID = "n_sib"
SIBLING_NAME = "Sibling Unit"
SIBLING_ID_2 = "n_sib2"
SIBLING_NAME_2 = "Another Sibling"


# ── fixture helpers (minimal, hand-authored — not the hero fixture) ────────────────────────────


def _claim(claim_id: str) -> ClaimRecord:
    """A minimal, valid observation claim — just enough shape to exist in ``ctx.claims`` for the
    citation filter (``_cite_ok``) to keep it. The payload content is irrelevant to this suite."""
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


def _sibling(node_id: str = SIBLING_ID, name: str = SIBLING_NAME) -> NodeView:
    return NodeView(id=node_id, type="unit", name=name, status="probable", claim_ids=[])


def _ctx(claims: dict[str, ClaimRecord] | None = None, nodes: list[NodeView] | None = None) -> ToolContext:
    return ToolContext.build(GraphView(nodes=nodes if nodes is not None else [_node()]), claims or {}, ConfigBundle())


def _trace(get_node_result: dict) -> AgentTrace:
    """A trace with ONLY a ``get_node`` call. ``assemble_answer`` runs its builders in a fixed order and
    returns the FIRST that yields sentences — so a trace carrying any of the earlier tool calls would
    starve the get_node builder and make this whole suite test the wrong code path."""
    trace = AgentTrace(question="who is Test Unit, identity-wise?")
    trace.calls.append(RecordedCall(name="get_node", input={"node_id": NODE_ID}, result=get_node_result))
    return trace


def _base_result(identity: dict | None = None, claim_ids: list[str] | None = None) -> dict:
    result = {"node_id": NODE_ID, "type": "unit", "status": "confirmed", "claim_ids": claim_ids or ["c0"]}
    if identity is not None:
        result["identity"] = identity
    return result


def _identity_lines(answer_text: str) -> list[str]:
    return [ln for ln in answer_text.split("\n") if ln.startswith(IDENTITY_PREFIX)]


# ── 1. confirmed rendering ─────────────────────────────────────────────────────────────────────


def test_confirmed_merge_renders_identity_sentence_with_evidence_no_citation() -> None:
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims)
    identity = {"confirmed_merge_of": 2, "merge_evidence": ["attribute", "relational"]}
    trace = _trace(_base_result(identity))

    answer = assemble_answer(trace, ctx)

    assert answer.answer is not None and answer.refusal is None
    lines = _identity_lines(answer.answer)
    assert lines, "no Identity: sentence rendered for a confirmed merge"
    line = lines[0]

    assert "confirmed merge of 2 mentions" in line
    assert "corroborated by attribute, relational" in line
    assert "[" not in line and "]" not in line, f"Identity sentence unexpectedly carries a citation: {line!r}"


# ── 2. confirmed without evidence ──────────────────────────────────────────────────────────────


def test_confirmed_merge_without_evidence_omits_corroborated_by_clause() -> None:
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims)
    identity = {"confirmed_merge_of": 1}
    trace = _trace(_base_result(identity))

    answer = assemble_answer(trace, ctx)

    lines = _identity_lines(answer.answer)
    assert lines, "no Identity: sentence rendered for a confirmed merge with no evidence"
    line = lines[0]

    assert "confirmed merge of 1 mention" in line  # count still present (singular/plural wording not asserted)
    assert "corroborated by" not in line
    assert "[" not in line and "]" not in line


# ── 3. probable rendering ──────────────────────────────────────────────────────────────────────


def test_probable_link_names_sibling_display_name_and_hedges() -> None:
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims, nodes=[_node(), _sibling()])
    identity = {
        "probable_links": [
            {"node_id": SIBLING_ID, "edge_id": "same-as:n1-nsib", "merge_evidence": ["relational"]}
        ]
    }
    trace = _trace(_base_result(identity))

    answer = assemble_answer(trace, ctx)

    lines = _identity_lines(answer.answer)
    assert lines, "no Identity: sentence rendered for a probable link"
    line = lines[0]

    assert SIBLING_NAME in line
    assert "unconfirmed" in line.lower() or "probable" in line.lower()
    assert "must not rest on their being one" in line
    assert "[" not in line and "]" not in line


# ── 4. both tiers ───────────────────────────────────────────────────────────────────────────────


def test_both_confirmed_and_probable_render_both_sentences() -> None:
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims, nodes=[_node(), _sibling()])
    identity = {
        "confirmed_merge_of": 2,
        "merge_evidence": ["attribute"],
        "probable_links": [
            {"node_id": SIBLING_ID, "edge_id": "same-as:n1-nsib", "merge_evidence": ["relational"]}
        ],
    }
    trace = _trace(_base_result(identity))

    answer = assemble_answer(trace, ctx)

    lines = _identity_lines(answer.answer)
    assert len(lines) == 2, f"expected a confirmed sentence AND a probable sentence, got: {lines!r}"
    confirmed_line = next(ln for ln in lines if "confirmed merge" in ln)
    probable_line = next(ln for ln in lines if "confirmed merge" not in ln)
    assert "2 mentions" in confirmed_line
    assert SIBLING_NAME in probable_line


# ── 5. no identity → unchanged ─────────────────────────────────────────────────────────────────


def test_no_identity_field_leaves_answer_unchanged() -> None:
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims)
    trace = _trace(_base_result(identity=None))

    answer = assemble_answer(trace, ctx)

    assert answer.answer is not None and answer.refusal is None
    assert _identity_lines(answer.answer) == []
    lines = [ln for ln in answer.answer.split("\n") if ln.strip()]
    assert len(lines) == 1  # just the base identity/status sentence
    assert NODE_NAME in lines[0]


# ── 6. validation exemption (LOAD-BEARING) ─────────────────────────────────────────────────────


def test_identity_sentences_are_fully_exempt_from_validation() -> None:
    """The base node HAS claim_ids (so the status sentence is cited normally) AND an identity field with
    both tiers present. The whole answer must validate clean, and no finding may be attributed to any
    Identity: sentence — proving the full-skip exemption (uncited / count_mismatch / entailment alike)."""
    claims = {"c0": _claim("c0")}
    ctx = _ctx(claims, nodes=[_node(), _sibling()])
    identity = {
        "confirmed_merge_of": 2,
        "merge_evidence": ["attribute", "relational"],
        "probable_links": [
            {"node_id": SIBLING_ID, "edge_id": "same-as:n1-nsib", "merge_evidence": ["relational"]}
        ],
    }
    trace = _trace(_base_result(identity, claim_ids=["c0"]))

    answer = assemble_answer(trace, ctx)
    assert _identity_lines(answer.answer), "fixture must actually produce Identity: sentences to be meaningful"

    result = validate_answer(answer, trace, ctx, judge=None)

    assert result.ok is True
    assert result.findings == []
    for finding in result.findings:
        assert not finding.sentence.startswith(IDENTITY_PREFIX)


# ── 7. determinism ──────────────────────────────────────────────────────────────────────────────


def test_probable_links_sibling_list_is_sorted_and_stable() -> None:
    claims = {"c0": _claim("c0")}
    nodes = [_node(), _sibling(SIBLING_ID, SIBLING_NAME), _sibling(SIBLING_ID_2, SIBLING_NAME_2)]
    ctx = _ctx(claims, nodes=nodes)

    # scrambled order across two otherwise-identical identity payloads
    identity_a = {
        "probable_links": [
            {"node_id": SIBLING_ID, "edge_id": "e1", "merge_evidence": ["relational"]},
            {"node_id": SIBLING_ID_2, "edge_id": "e2", "merge_evidence": ["attribute"]},
        ]
    }
    identity_b = {
        "probable_links": [
            {"node_id": SIBLING_ID_2, "edge_id": "e2", "merge_evidence": ["attribute"]},
            {"node_id": SIBLING_ID, "edge_id": "e1", "merge_evidence": ["relational"]},
        ]
    }

    answer_a = assemble_answer(_trace(_base_result(identity_a)), ctx)
    answer_b = assemble_answer(_trace(_base_result(identity_b)), ctx)

    lines_a = _identity_lines(answer_a.answer)
    lines_b = _identity_lines(answer_b.answer)
    assert len(lines_a) == 1 and len(lines_b) == 1
    assert lines_a[0] == lines_b[0], "sibling rendering order must be stable regardless of input order"
    # sorted (alphabetical) — "Another Sibling" before "Sibling Unit"
    assert lines_a[0].index(SIBLING_NAME_2) < lines_a[0].index(SIBLING_NAME)

    # dedup: repeating the same sibling twice must not duplicate it in the rendered list
    identity_dup = {
        "probable_links": [
            {"node_id": SIBLING_ID, "edge_id": "e1", "merge_evidence": ["relational"]},
            {"node_id": SIBLING_ID, "edge_id": "e1-again", "merge_evidence": ["source_asserted"]},
        ]
    }
    answer_dup = assemble_answer(_trace(_base_result(identity_dup)), ctx)
    dup_lines = _identity_lines(answer_dup.answer)
    assert len(dup_lines) == 1
    assert dup_lines[0].count(SIBLING_NAME) == 1


# ── 8. prompt presence (light) ─────────────────────────────────────────────────────────────────


def test_system_prompt_contains_identity_discipline_guidance() -> None:
    from chanakya.agent.loop import SYSTEM_PROMPT

    lowered = SYSTEM_PROMPT.lower()
    assert "separate axis" in lowered
    assert "probable_links" in SYSTEM_PROMPT
    assert "sibling" in lowered
