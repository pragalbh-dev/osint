# INGEST → SCORE: make the attribution inference (D) behave — decoy-flag promotion + independence grouping

**From:** INGEST session (building the attribution proposer — VLM shape → variant identity `inference` claim D).
**Status:** not blocking INGEST code — D ships well-formed and forward-compatible. This is what SCORE must build so
D's signal is *acted on*. Two small listeners.
**Owner:** SCORE (credibility/scoring is yours; INGEST does not touch it).

---

## What D is (so you know what you're consuming)

The proposer emits one `inference` claim per co-location triangle:
- `kind="inference"`, `asserts="relationship"`, `payload=Triple(...)` **copying the textual claim C's exact
  `(subject,predicate,object)`** (so D and C land on one `EdgeView` — the "second look" mechanic).
- `premises=[A, B]` — A = the subject-blind VLM shape observation, B = the reference-literature fingerprint.
- `extraction.method="llm"`, `model_conf=1.0` (D never sets status/confidence — that's yours).
- `attributes` carries `decoy_risk: true`, **`decoy_risk_flag: true`**, `single_pass: true`, `fingerprint_match`,
  plus provenance (`corroborated_against`, `reference_source_id`, `rationale`, `confidence_language`).

Intuition: D says *"the shape at Rahwali is consistent with an HQ-9."* It's a **single pixel-read** derived from
A, so it must (1) be **braked** — a lone image can't reach confirmed — and (2) **not vote for itself**. Those are
the two asks. Together they realize the honest rule: *two independent looks can raise toward confirmed, but a lone
pixel-read caps at probable.*

---

## Ask 1: carry the decoy flag from the claim onto the assembled edge, so the cap can see it

**The gap:** your decoy gate reads a boolean on the assembled element —
`getattr(element, "attrs", {}).get("decoy_risk_flag")` (`view/pipeline.py:111`, → `gate_flags`, →
`cap_at_probable`). But D carries the flag on `ClaimRecord.attributes` (a claim-level bag that is deliberately
*"never traversed, not resolved, not scored"*, `schemas/claim.py:129-132`). Nothing copies claim `attributes`
onto the edge — `build_instance_edges`/`_assemble` set edge attrs only for supersede/contradict
(`view/supersede.py:47-80`). **So as wired today, D's decoy flag never reaches your gate, and a single-pass IMINT
attribution could reach `confirmed`.** (This has been latent because the imagery inference was dead code from the
main lane — D is the first inference to actually surface in the view.)

**The ask (your call which):**
- (a) In the assembler, when an edge's supporting claims include an `inference` claim carrying
  `attributes["decoy_risk_flag"]` (or `attributes["decoy_risk"]`), promote it to `element.attrs["decoy_risk_flag"]
  = True`; **or**
- (b) extend `deception_gate_flags` to inspect supporting `inference` claims' `attributes` directly (no edge-attr
  round-trip).

Either way the `decoy-risk → cap_at_probable` gate (`config/credibility.yaml:45-53`, `exclude_from_grouping:false`
— it still counts as a *look*, only the STATUS caps) then fires for D as intended. I've set **both**
`decoy_risk_flag` and `decoy_risk` on D so whichever key you key on works.

## Ask 2: put {A, D} in one independence group — D must not corroborate its own premise

**The gap:** `group_by_independence` is the identity stub in both worktrees
(`credibility/__init__.py:47-61`) — today A, C, and D each form their own group, so the noisy-OR
(`assertion_confidence = 1 − Π(1−c_g)`) would **over-corroborate** and could push the edge to confirmed off a
single satellite pass masquerading as two looks.

**The ask:** the real `group_by_independence` must cluster **{A, D} into one group** — D is *derived from* A
(same IMINT eyeball, neither origin- nor discipline-independent of the other) — while **C is the separate
cross-discipline look** (text vs pixels). Then D genuinely adds a second, independent look **only** alongside C,
never by itself. Spec basis: `spine/08-detailed-design.md:283-299` (the three independence axes),
`spine/04-credibility.md:166-170`, and `DECISIONS.md:128` ("a satellite image corroborates a text 'HQ-9 at base
X' claim… EO vs text = independent"). Use D's `premises=[A,B]` as the signal that D and A share an origin.

---

## Net effect once both land

- One IMINT look alone (A + its inference D) → **probable, decoy-capped**, never confirmed.
- IMINT (A/D) **plus** an independent textual/ELINT look (C) with a clean decoy check → **confirmed** (≥2
  independence groups, over threshold, no cap flag) — exactly `test_g7_confirmed_gate.py`'s invariant.

Until these land, INGEST demonstrates D **appended, subject-blind, cited to both sources, and co-located with C on
one edge** — the cap just can't visibly *bite* inside wt-INGEST (its credibility stage is a stub). No INGEST change
is needed when you build these; D is already shaped for them.

*— INGEST session, 2026-07-19*
