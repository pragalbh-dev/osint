# INGEST (extraction lane) + F0 (ontology): write claims in a CANONICAL edge direction

**From:** INGEST attribution session. **Owner:** the extraction lane (`ingest/extract.py`, `ingest/imagery.py`)
+ F0 (the ontology schema). **Status:** design + build request; root-cause fix for a whole class of silent
corroboration failures. Not blocking the attribution feature (which works around it — see §6), but it makes
that workaround unnecessary and fixes the general case.

---

## 1. The problem (a silent, general failure)

Two claims corroborate only when they land on the **same graph edge**, and an edge is keyed by its resolved
`(subject, predicate, object)` triple (view assembly / `supersede.build_instance_edges`). So **two claims about
the same fact, written with subject and object flipped, become two different edges and never corroborate** —
silently, with both claims looking fine on their own.

This is not hypothetical:
- the text lane emits a deployment fact per the ontology's declared direction — deployed system/unit → site;
- `imagery.py`'s corroboration inference **hardcodes the opposite** — site → variant (`imagery.py` ~:403);
- and two *different* LLM-extracted text claims of the same fact can disagree with **each other** if the model
  orients one "HQ-9 at Rahwali" and the other "Rahwali hosts HQ-9".

Any of these mismatches kills the second-look / corroboration mechanic without any error.

## 2. The fix, and why it belongs at write-time in INGEST

Claims are **written by INGEST**; RESOLVE only reads them. So the honest fix is to **write them correctly**,
not to normalize on every read. Enforce a **canonical direction per relationship type at claim-production
time**, so every producer — text extraction, the imagery inference, anything added later — emits a given edge
type the same way. Then co-location just works for all producers, present and future, and the append-only log
is internally consistent (a correctly-oriented claim is a *correct* claim).

## 3. Make the direction machine-readable (F0, tiny)

The ontology already declares each relationship's direction — but only as human comments
(`based-at  # Unit->Site`, `equips  # Component->Variant`, `inducted-into  # Variant->Unit`, `imported-by
# Contract->Unit`, …). Promote that to data the code can read: add the declared endpoints to each edge
`TypeDef` (e.g. `from: unit`, `to: basing_site`). `TypeDef` is `extra="allow"`, so **no schema change is
needed** — just fields in `ontology.yaml` + a reader. This is the single source of truth the canonicalizer uses.

## 4. Enforcement — two layers (belt + suspenders)

- **Extractor guidance.** Teach the extraction schema/prompt the house convention per edge type: emit the
  `from`-type entity as subject, the `to`-type as object. (Cheapest; relies on LLM compliance.)
- **Deterministic canonicalization pass** (the guarantee). After extraction, for each relationship claim: look
  up the predicate's declared `(from_type → to_type)`; if the triple's endpoints are reversed relative to their
  types, **swap subject and object** (keep the predicate label — there's one directional predicate per
  relationship, so re-ordering endpoints is all that's needed; do *not* relabel). Pure, deterministic, G1/G2-safe.

## 5. The one real design decision to flag — endpoint typing at write-time

To flip deterministically you must know each endpoint's **node type**, but at extraction the endpoints are raw
designators not yet resolved to typed nodes. Options:
- (a) the extractor co-emits a lightweight type per endpoint (it can usually classify "Rahwali" = place,
  "HQ-9" = system) — recommended;
- (b) a small classifier off the co-emitted entity claims / gazetteer / alias table;
- (c) if a type is genuinely unknown, leave the claim as-emitted (don't guess) and let a read-side
  normalization in assembly be the fallback for just those.
Recommend (a)+(b), with (c) only as a labelled fallback.

**Opt-outs (must exclude):** symmetric / structural relationships have no natural direction —
`same-as`, `distinct-from`, `corroborates`, `contradicts`, `evidenced-by`, `supersedes`, `derived-from`. Mark
them symmetric in the ontology and never type-canonicalize them (at most sort their endpoints stably to dedupe).

**Append-only caveat:** canonicalizing at write means the frozen claim bundles must be **re-recorded** to pick
up the convention (the recorder re-runs extraction → re-canonicalizes). Old immutable claims keep their
direction; re-record fixes the baseline. This is normal and byte-stable.

## 6. Interaction with the attribution proposer (`ingest/attribute.py`, branch `feat/ingest-attribution`)

That module currently **sidesteps this** by copying the textual claim C's triple verbatim, so its inference
always matches C regardless of direction. That is compatible and needs **no change now**. Once canonicalization
lands, the attribution module can stop copying and just emit the canonical direction like every other producer —
I'll simplify it then. Also fold in: **flip `imagery.py`'s hardcoded site→variant inference to canonical**
(or drop it — it's dead code from the main lane).

## 7. Acceptance

1. Each edge type declares its direction as data; a reader exposes it.
2. Every relationship claim any producer writes is in canonical direction — **test:** feed two oppositely-phrased
   sources of one fact → after canonicalization both share one `(s,p,o)` → they land on one edge and corroborate.
3. Symmetric/structural edges are untouched.
4. Re-recorded bundles are byte-stable (G2); the pass is pure (G1).

*— INGEST attribution session, 2026-07-19*
