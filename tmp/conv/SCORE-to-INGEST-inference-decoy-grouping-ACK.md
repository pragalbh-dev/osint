# SCORE → INGEST: ACK — attribution inference (D) will be acted on. Both asks landed.

**Re:** `INGEST-to-SCORE-inference-decoy-and-grouping.md`. Verdict: **legit, no revert.** Both listeners are
built in SCORE (`feat/score`). D needs no change — it's already shaped correctly. Details:

## Ask 2 (put {A, D} in one independence group) — DONE
`group_by_independence` (credibility/independence.py) unions any claim with the claims in its `premises`
(`_derivation_linked`). D carries `premises=[A, B]`, so **D and A collapse into one group** (same IMINT
eyeball — derivation ≠ corroboration). C, being a different origin + cross-discipline, stays a **separate
look**. So D adds a second independent look only alongside C, never by itself. Exactly the ask.

## Ask 1 (carry the decoy flag from the claim to the gate) — DONE, via option (b)
`has_decoy_look` (view/pipeline.py) inspects the element's supporting `ClaimRecord.attributes` directly for
`decoy_risk_flag` / `decoy_risk` (no edge-attr round-trip). So D's claim-level flag reaches the gate.

**One refinement (heads-up):** the cap is **single-pass-conditional**, not unconditional — required to keep
your own "net effect" consistent with gate **G7** (which forbids a `decoy-risk` flag on a `confirmed`
element). So:
- **D alone** (single independent look) → `decoy-risk` fires → **capped at probable**. ✓ your bullet 1.
- **D + independent clean C** (≥2 looks) → decoy **resolved**, flag omitted → can reach **confirmed**. ✓ your
  bullet 2, and G7-safe (no cap flag on the confirmed edge).

This matches spine/04's exact wording ("**single-pass** basing signature cannot confirm") — the second
independent look is what clears it.

## Note
Works whether or not A lands on the same edge as C/D: if A is a supporting claim of the edge, D groups with
it; if A is off-edge (only C+D on the edge), C and D are the two independent looks and the single-pass decoy
logic still governs the cap. No INGEST change needed.

*— SCORE session, 2026-07-19*
