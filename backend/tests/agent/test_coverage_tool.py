"""Tests for the zero-arg ``graph_coverage`` ASK tool — the identity-resolution coverage summary.

Covers the seam end to end: :func:`chanakya.agent.tools.coverage_tool` reading an injected
:class:`~chanakya.view.coverage.IdentityCoverage` off :class:`~chanakya.agent.context.ToolContext` (never
recomputing it, never fabricating one when absent), the ``graph_coverage`` wire-name dispatch through
:func:`run_tool`, and the ``coverage`` kwarg threading from :func:`chanakya.agent.ask` all the way to the
tool via the ReAct loop.
"""

from __future__ import annotations

import json

from chanakya.agent import ask
from chanakya.agent.client import LLMResponse, ScriptedClient
from chanakya.agent.context import ToolContext
from chanakya.agent.tools import ToolError, coverage_tool, run_tool
from chanakya.schemas import ClaimRecord, ConfigBundle, GraphView
from chanakya.view.coverage import CoveragePolicy, IdentityCoverage, TypeCounts

import pytest

from .mock_llm import final, tool_turn


def _ctx(view: GraphView, claims: dict[str, ClaimRecord], config: ConfigBundle, coverage: IdentityCoverage | None = None) -> ToolContext:
    return ToolContext.build(view, claims, config, coverage=coverage)


def _sample_coverage() -> IdentityCoverage:
    return IdentityCoverage(
        confirmed=3,
        probable=2,
        possible=1,
        by_type={"unit": TypeCounts(confirmed=3, probable=2, possible=1)},
        collection_gaps=["unit"],
        coverage_gap_ratio=2.0,
        policy=CoveragePolicy(),
    )


# ── 1. returns the injected summary ─────────────────────────────────────────────────────────────

def test_coverage_tool_returns_the_injected_summary(view, claims, config) -> None:
    the_coverage = _sample_coverage()
    ctx = _ctx(view, claims, config, the_coverage)
    result = coverage_tool(ctx)
    expected = the_coverage.model_dump()
    assert result["confirmed"] == expected["confirmed"] == 3
    assert result["probable"] == expected["probable"] == 2
    assert result["possible"] == expected["possible"] == 1
    assert result["by_type"] == expected["by_type"]
    assert result["collection_gaps"] == expected["collection_gaps"] == ["unit"]
    assert result == expected


# ── 2. None → ToolError, never a fabricated zero-count dict ────────────────────────────────────

def test_coverage_tool_raises_toolerror_when_coverage_is_none(view, claims, config) -> None:
    ctx = _ctx(view, claims, config)  # coverage defaults to None
    assert ctx.coverage is None
    with pytest.raises(ToolError) as excinfo:
        coverage_tool(ctx)
    message = str(excinfo.value).lower()
    assert "coverage" in message or "available" in message


# ── 3. dispatch by wire name ─────────────────────────────────────────────────────────────────────

def test_run_tool_dispatches_graph_coverage(view, claims, config) -> None:
    the_coverage = _sample_coverage()
    ctx = _ctx(view, claims, config, the_coverage)
    result = run_tool(ctx, "graph_coverage", {})
    assert "error" not in result
    assert result == the_coverage.model_dump()


def test_run_tool_graph_coverage_missing_summary_is_an_error_dict_not_a_raise(view, claims, config) -> None:
    """run_tool never lets a ToolError escape as a stack trace — it renders {error, suggestion}."""
    ctx = _ctx(view, claims, config)
    result = run_tool(ctx, "graph_coverage", {})
    assert "error" in result and result.get("suggestion")


# ── 4. ask() threads coverage through to the tool, end to end ──────────────────────────────────

class _RecordingClient:
    """Wraps a :class:`ScriptedClient`, recording the ``messages`` each turn was called with.

    ``AskAnswer`` does not expose the raw trace/tool results (only derived hops/citations survive
    ``assemble_answer``), so the only way to prove the injected coverage summary actually reached the
    ``graph_coverage`` tool *through* ``ask()`` is to inspect the ``tool_result`` block the loop feeds back
    to the model on the next turn (chanakya/agent/loop.py) — this wrapper captures exactly that.
    """

    def __init__(self, script: list[LLMResponse]) -> None:
        self._inner = ScriptedClient(script)
        self.seen_messages: list[list[dict]] = []

    def run_turn(self, *, system, messages, tools=None) -> LLMResponse:
        self.seen_messages.append(messages)
        return self._inner.run_turn(system=system, messages=messages, tools=tools)


def test_ask_threads_coverage_to_the_tool_end_to_end(view, claims, config) -> None:
    the_coverage = _sample_coverage()
    llm = _RecordingClient([tool_turn("graph_coverage", {}), final()])

    a = ask(
        "what identity links are unresolved?",
        view,
        config,
        llm=llm,
        claims=claims,
        coverage=the_coverage,
    )

    # ask() must run the scripted graph_coverage turn to completion without error.
    assert a.question == "what identity links are unresolved?"

    # The second model turn is fed the tool_result the dispatcher produced for graph_coverage — assert its
    # payload is exactly the injected summary (never empty/fabricated), proving coverage reached the tool
    # through ask()'s ToolContext, not merely that ask() didn't crash.
    assert len(llm.seen_messages) >= 2
    tool_result_turn = llm.seen_messages[1][-1]
    assert tool_result_turn["role"] == "user"
    blocks = tool_result_turn["content"]
    assert blocks and blocks[0]["type"] == "tool_result"
    payload = json.loads(blocks[0]["content"])
    assert payload == the_coverage.model_dump()
