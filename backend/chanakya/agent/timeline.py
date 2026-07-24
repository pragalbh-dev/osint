"""Classified attribute timeline for the ASK agent — a thin adapter over the RESOLVE succession core.

The view retains, per node, a *raw* value-history (``NodeView.attr_history[attr]``: every value any claim
asserted for an attribute, time-ordered, with no verdict attached). This module surfaces that history to
the reasoning agent **classified** — SINGLE / ORDERED / CONTRADICTION / UNORDERABLE — by reusing the pure
succession classifier (:func:`chanakya.resolve.succession.classify_succession`) one layer later: on the
view's ``AttrValueClaim`` series instead of RESOLVE's ``AttrClaim`` series. The two carriers are
near-identical, so a trivial per-entry adapter bridges them and **all** ordering / contradiction reasoning
stays in exactly one place — it is never reimplemented here (the classifier is the single source of truth).

Pure / deterministic: no clock, RNG, network, or parse — the classifier already sorts, so the output is
stable across runs and independent of input order. G5: this emits no numeric confidence and never blends
truth with identity — it is a temporal-shape verdict only.
"""

from __future__ import annotations

from typing import Any

from chanakya.resolve.entities import AttrClaim
from chanakya.resolve.succession import classify_succession
from chanakya.schemas import AttrValueClaim, DateValue, canonical_iso_bounds


def _iso(value: DateValue | None) -> str | None:
    """Latest ISO bound of a date value — mirrors ``tools._resolve_claim``'s event/report emission exactly
    (``canonical_iso_bounds(value)[1]``; ``None`` stays ``None``).

    Reimplemented here rather than imported from ``tools`` on purpose: ``tools`` imports this module, so
    reaching back into it would create a tools→timeline→tools cycle. Both read the same offline helper,
    so the serialised shape is identical.
    """
    return canonical_iso_bounds(value)[1]


def classify_attr_timeline(series: list[AttrValueClaim]) -> dict[str, Any]:
    """Classify one node attribute's retained value series into a wire-ready timeline dict.

    Adapts each view :class:`AttrValueClaim` into the RESOLVE :class:`AttrClaim` the classifier consumes
    and defers ALL ordering / contradiction reasoning to :func:`classify_succession` — this helper only
    reshapes the verdict onto the wire. Returns::

        {"status": "single"|"ordered"|"contradiction"|"unorderable",
         "current": {"value", "claim_id"} | None,   # None for contradiction/unorderable
         "series": [{"value","claim_id","event_time","report_time","valid_from","valid_until"}, ...]}

    ``series`` is oldest→newest (the classifier's ``ordered``). An empty input ⇒ ``status == "single"``,
    ``current is None``, ``series == []``.
    """
    result = classify_succession(
        [
            AttrClaim(
                value=c.value,
                claim_id=c.claim_id,
                event_time=c.event_time,
                report_time=c.report_time,
            )
            for c in series
        ]
    )
    # ``valid_from``/``valid_until`` live only on the view's ``AttrValueClaim`` (not on ``AttrClaim``), so
    # carry them across by claim_id. They are per-claim (identical for any entries sharing a claim_id), so
    # the lookup is safe and total; the classifier's ``ordered`` is 1:1 with the input, so every entry is
    # preserved — value/claim_id/times come from the ordered claim, the validity window from the source.
    valid_by_id = {c.claim_id: (c.valid_from, c.valid_until) for c in series}
    ordered_series: list[dict[str, Any]] = []
    for ac in result.ordered:
        valid_from, valid_until = valid_by_id.get(ac.claim_id, (None, None))
        ordered_series.append(
            {
                "value": ac.value,
                "claim_id": ac.claim_id,
                "event_time": _iso(ac.event_time),
                "report_time": _iso(ac.report_time),
                "valid_from": valid_from,
                "valid_until": valid_until,
            }
        )
    current = (
        {"value": result.current.value, "claim_id": result.current.claim_id}
        if result.current is not None
        else None
    )
    return {"status": result.status, "current": current, "series": ordered_series}
