"""Curated *identity* views for the answer agent (Stage C1) — the resolution layer, LABELLED not scored.

The graph carries, per entity, whether an identity is a **CONFIRMED merge** (two profiles collapsed to one
node, recorded in ``node.attrs["resolved_from"]``) or a **PROBABLE** same-as link (a ``candidate`` same-as
edge an analyst still has to adjudicate), plus the merge-corroboration *ledger* naming *which* independent
signals said the profiles co-refer. The tools that feed the model either strip that (so it can't reason
about identity at all) or leak the raw ``merge_confidence``/``breakdown`` **floats** (a hard-rule violation:
G5 / decision D-2 — no identity confidence number ever reaches the model).

These pure helpers thread the needle: they surface the identity **label** (``confirmed`` / ``probable`` /
``distinct``) and the corroboration-signal **names** (the *why*), and drop every float. Identity lives under
its own ``identity`` key — never overloading the *truth* ``status`` axis (which is the separate
confirmed/probable/possible-*about-a-fact* axis).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # annotation-only; avoids any import edge into the view/schema layer at runtime
    from chanakya.schemas import EdgeView, NodeView

    from .context import ToolContext


def _evidence_names(ledger: list[dict[str, Any]] | None) -> list[str]:
    """The SORTED, unique corroboration-signal NAMES from an ``identity_ledger`` — floats dropped.

    An ``identity_ledger`` (``resolve/scoring.py``) is ``[{"signal": str, "value": float}, ...]``: which
    independent identity signals (``attribute`` / ``relational`` / ``temporal_consistency`` /
    ``source_asserted``) corroborated a merge. We keep only the ``signal`` names — the *why* — and drop the
    float ``value``s (D-2: no scores to the model). ``[]`` when there is no ledger.
    """
    if not ledger:
        return []
    return sorted({e["signal"] for e in ledger if isinstance(e, dict) and e.get("signal")})


def node_identity(ctx: ToolContext, node: NodeView) -> dict[str, Any] | None:
    """The curated identity view of a node, or ``None`` when it has NO identity structure.

    Two visible tiers (``possible``-tier links are in-memory only, never on the view — omitted by design):

    * CONFIRMED merge — ``node.attrs["resolved_from"]`` (absorbed refs). We surface the *count* and the
      union of corroboration-signal names, never any float.
    * PROBABLE link — a ``candidate`` ``same-as`` edge incident to the node. We surface the sibling id, the
      edge id (so the analyst can open it), and its corroboration-signal names.

    Shape (each key omitted when empty; ``None`` when the whole thing would be empty)::

        {"confirmed_merge_of": N,
         "merge_evidence": [signal names],
         "probable_links": [{"node_id", "edge_id", "merge_evidence": [signal names]}]}
    """
    identity: dict[str, Any] = {}

    resolved_from = node.attrs.get("resolved_from") or []
    if resolved_from:
        identity["confirmed_merge_of"] = len(resolved_from)
        merge_evidence: set[str] = set()
        for entry in resolved_from:
            if isinstance(entry, dict):
                merge_evidence.update(_evidence_names(entry.get("identity_ledger")))
        if merge_evidence:
            identity["merge_evidence"] = sorted(merge_evidence)

    probable: list[dict[str, Any]] = []
    for e in ctx.incident_edges(node.id, "both"):
        if e.type == "same-as" and (e.attrs or {}).get("merge_band") == "candidate":
            probable.append(
                {
                    "node_id": ctx.other_end(e, node.id),
                    "edge_id": e.id,
                    "merge_evidence": _evidence_names((e.attrs or {}).get("identity_ledger")),
                }
            )
    if probable:
        probable.sort(key=lambda p: p["node_id"])  # deterministic
        identity["probable_links"] = probable

    return identity or None


def edge_identity(edge: EdgeView) -> dict[str, Any] | None:
    """The curated identity view of a same-as / distinct-from edge, or ``None`` for a domain edge.

    A ``candidate`` ``same-as`` edge is always the PROBABLE tier (a confirmed merge collapses to one node,
    so no confirmed same-as edge exists on the view). A ``distinct-from`` edge is the explicit DISTINCT
    veto, carrying its reason. Domain edges have no identity view. No floats — signal names + label only.
    """
    if edge.type == "same-as":
        return {"status": "probable", "merge_evidence": _evidence_names((edge.attrs or {}).get("identity_ledger"))}
    if edge.type == "distinct-from":
        return {"status": "distinct", "reason": (edge.attrs or {}).get("reason")}
    return None
