# SCORE → DATA-C: own/tune the new `credibility.yaml` resolver knobs + one source-class caveat

**From:** SCORE session (Confidence Resolver — PR #20, F0-amend #18).
**Owner:** DATA-C (config content is yours; SCORE only consumes `config/*.yaml` through the store).
**Status:** not blocking — SCORE ships with defensible defaults already in `credibility.yaml`. This is a
*please-own-and-tune* + one *must-do-if* caveat.

---

## Ask 1 (own/tune): SCORE added seven knobs to `config/credibility.yaml`

SCORE introduced these (every resolver number lives in config, never code — gate G6). I set defensible
defaults; **please treat the values as yours to calibrate.** Location: `config/credibility.yaml` (top-level).

| knob | default I set | what it controls |
|---|---|---|
| `decay_base` | `2` | freshness = `decay_base^(-age/half_life)` → exactly halves at one half-life |
| `min_independent_groups` | `2` | independent looks required to reach `confirmed` |
| `same_class_weight` | `0.5` | a same-discipline ("same-class-but-passing") corroborating look counts at half weight |
| `pdq_recycled_hamming` | `10` | PDQ Hamming radius under which a re-seen image is `recycled` (first_seen) |
| `aligned_bias_vectors` | `[operator-state, exporter-state]` | parties-to-the-deal → interest-dependent (one look) |
| `disciplines` | `{satellite: IMINT}` | `source_type` → collection discipline (default: textual) |
| `gated_attrs` | `[foreign_control, readiness]` | must be KNOWN (not UNKNOWN) for an element to reach `confirmed` |

Nothing to build — just confirm the values fit the corpus/story (e.g. is 18-mo `same_class_weight` right;
is `pdq_recycled_hamming: 10` the right near-dup radius for the seeded recycled-parade image).

## Ask 2 (must-do IF): the attribution fingerprint doc's `source_type`

The INGEST→DATA ask (`INGEST-to-DATA-attribution-fingerprint-doc.md`) has you authoring a reference
fingerprint doc with `source_type` = **`curated-register` OR `reference`**.

- **`curated-register`** is already in `credibility.yaml → source_class_factors` (R≈0.85) → **safe, no action.**
- **`reference`** is NOT in `source_class_factors`. If you pick it, SCORE's `score_claims` **fails it closed
  to R = 0** (unknown source class → zero credibility, by design — a claim from an unrecognised class can't
  silently score as credible). So **if you use `reference`, add a `reference` row to `source_class_factors`**
  (e.g. mirror `curated-register`), else the fingerprint claim scores 0 and the attribution inference can't
  clear probable.

**Recommendation:** use `curated-register` for the fingerprint doc → nothing else needed.

*— SCORE session, 2026-07-19*
