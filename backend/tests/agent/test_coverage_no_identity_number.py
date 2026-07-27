"""D-2 / G5 invariant: NO identity-confidence NUMBER may ever reach the reasoning model.

The revamped coverage report (:class:`chanakya.view.coverage.IdentityCoverage`) carries a ``withheld``
roster — one :class:`~chanakya.view.coverage.WithheldLink` per unresolved (``possible``) identity pair —
and each entry has a ``confidence: float | None``. Identity must be surfaced to the model as a *label +
reasons*, never as a number, so :func:`chanakya.agent.tools.coverage_tool` STRIPS the ``confidence`` field
from every ``withheld`` entry (keeping ``a``, ``b``, ``reason``) before returning the summary.

These tests assert that stripping is total and that the rest of the coverage summary is untouched, with a
load-bearing recursive guard proving the ``confidence`` key appears NOWHERE in the whole returned payload.
"""

from __future__ import annotations

from chanakya.agent.context import ToolContext
from chanakya.agent.tools import coverage_tool
from chanakya.schemas import ClaimRecord, ConfigBundle, GraphView
from chanakya.view.coverage import CoveragePolicy, IdentityCoverage, TypeCounts, WithheldLink


def _ctx(view: GraphView, claims: dict[str, ClaimRecord], config: ConfigBundle, coverage: IdentityCoverage) -> ToolContext:
    return ToolContext.build(view, claims, config, coverage=coverage)


def _coverage_with_withheld() -> IdentityCoverage:
    """An IdentityCoverage carrying two withheld links (one float confidence, one None) plus real counts."""
    return IdentityCoverage(
        confirmed=3,
        probable=2,
        possible=2,
        by_type={"unit": TypeCounts(confirmed=3, probable=2, possible=2)},
        collection_gaps=["unit"],
        coverage_gap_ratio=2.0,
        withheld=[
            WithheldLink(a="n1", b="n2", confidence=0.72, reason="name-only"),
            WithheldLink(a="n3", b="n4", confidence=None, reason="co-location without a discriminator"),
        ],
        policy=CoveragePolicy(),
    )


def _find_confidence_key(obj: object, path: str = "$") -> str | None:
    """Recursively scan ``obj`` for any dict key whose name contains the substring ``"confidence"``.

    Returns the first offending path (belt-and-suspenders for the D-2 invariant across the *entire* coverage
    payload), or ``None`` if no such key exists anywhere. Substring match is deliberately stricter than an
    exact ``== "confidence"`` check — it also catches any keyed re-introduction like ``merge_confidence``.
    """
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(key, str) and "confidence" in key:
                return f"{path}.{key}"
            found = _find_confidence_key(value, f"{path}.{key}")
            if found is not None:
                return found
    elif isinstance(obj, (list, tuple)):
        for i, item in enumerate(obj):
            found = _find_confidence_key(item, f"{path}[{i}]")
            if found is not None:
                return found
    return None


# ── 1. the confidence float is stripped from every withheld entry ────────────────────────────────

def test_coverage_tool_strips_confidence_from_every_withheld_entry(view, claims, config) -> None:
    cov = _coverage_with_withheld()
    ctx = _ctx(view, claims, config, cov)

    result = coverage_tool(ctx)

    withheld = result["withheld"]
    assert len(withheld) == 2  # both links survive as entries — only the number is removed
    for entry in withheld:
        assert "confidence" not in entry, f"confidence leaked to the model: {entry!r}"


# ── 2. pair (a, b) and reason are preserved with their original values ────────────────────────────

def test_coverage_tool_preserves_pair_and_reason(view, claims, config) -> None:
    cov = _coverage_with_withheld()
    ctx = _ctx(view, claims, config, cov)

    result = coverage_tool(ctx)
    withheld = result["withheld"]

    assert withheld[0]["a"] == "n1"
    assert withheld[0]["b"] == "n2"
    assert withheld[0]["reason"] == "name-only"
    assert withheld[1]["a"] == "n3"
    assert withheld[1]["b"] == "n4"
    assert withheld[1]["reason"] == "co-location without a discriminator"


# ── 3. only withheld[].confidence changed; the rest of the summary is byte-identical ──────────────

def test_coverage_tool_leaves_the_rest_of_the_summary_intact(view, claims, config) -> None:
    cov = _coverage_with_withheld()
    source = cov.model_dump()  # untouched reference — the tool serialises a fresh copy, never this object
    ctx = _ctx(view, claims, config, cov)

    result = coverage_tool(ctx)

    # Every top-level field except the withheld roster is unchanged vs the source model_dump().
    assert result["confirmed"] == source["confirmed"]
    assert result["probable"] == source["probable"]
    assert result["possible"] == source["possible"]
    assert result["by_type"] == source["by_type"]
    assert result["collection_gaps"] == source["collection_gaps"]
    assert result["coverage_gap_ratio"] == source["coverage_gap_ratio"]
    assert result["policy"] == source["policy"]

    # And the ONLY difference from the source is that each withheld entry lost its confidence key.
    expected = {**source, "withheld": [{k: v for k, v in link.items() if k != "confidence"} for link in source["withheld"]]}
    assert result == expected


# ── 4. LOAD-BEARING: the confidence key appears nowhere in the whole returned payload ─────────────

def test_coverage_tool_return_has_no_confidence_key_anywhere(view, claims, config) -> None:
    cov = _coverage_with_withheld()
    ctx = _ctx(view, claims, config, cov)

    result = coverage_tool(ctx)

    offending = _find_confidence_key(result)
    assert offending is None, f"a 'confidence' key reached the model at {offending} — D-2/G5 violated"


# ── 5. no-withheld case returns normally (no crash), withheld is empty/absent ─────────────────────

def test_coverage_tool_handles_empty_withheld(view, claims, config) -> None:
    cov = IdentityCoverage(
        confirmed=3,
        probable=2,
        possible=1,
        by_type={"unit": TypeCounts(confirmed=3, probable=2, possible=1)},
        collection_gaps=["unit"],
        coverage_gap_ratio=2.0,
        policy=CoveragePolicy(),
    )  # withheld defaults to []
    ctx = _ctx(view, claims, config, cov)

    result = coverage_tool(ctx)

    assert result.get("withheld", []) == []
    # counts still round-trip untouched, and no stray confidence key sneaks in on the empty path
    assert result["confirmed"] == 3
    assert _find_confidence_key(result) is None
