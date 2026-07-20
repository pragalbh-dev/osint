# PROPOSAL — In-document coreference clustering (derived-overlay)

**Status:** PROPOSAL, parked. Not to be built yet.
**Owners when built:** INGEST (emits clusters), RESOLVE (honors clusters), HITL (split control).
**Trigger to build:** we observe a coreference miss on the 6 frozen scenarios — a descriptive/
elliptical reference orphaned, or same-document surface-variants of one entity failing to unify in
RESOLVE. Until then this stays on the shelf; do not add speculative complexity to a path that already
handles the easy cases.
**Scope:** **in-document only.** Cross-document resolution is explicitly out of scope for this proposal
(clusters are formed inside one document, from that document's own context). Live ingestion is fine
because every cluster is self-contained to the doc being ingested.

---

## 1. Why this exists (the problem)

Extraction has one thing RESOLVE will never have: **the document's local discourse context.** On one
page, `CPMIEC`, `China Precision Machinery Import-Export Corporation`, and `the export agency` can all be
the same actor — and only something reading the prose knows that. RESOLVE, as designed, is a context-free
attribute scorer: it matches on name/alias/attribute similarity over isolated claim strings. A descriptive
or elliptical reference (`the agency`, `the Karachi facility`, `it`) has no string for RESOLVE to match —
so that mention is **orphaned**. The coreference signal is available for free at extraction and is
**unrecoverable** once we're past it.

We considered three cheaper fixes and rejected each:

- **Emit a pairwise `same-as` claim and let RESOLVE consume it.** Rejected: a scoring RESOLVE won't
  blindly accept a same-as edge — it re-litigates it on attribute similarity, i.e. it re-derives, without
  context, the exact decision the extractor already made *with* context. The signal is thrown away at the
  handoff. **Do not route a decision made with more information through a layer that has less.**
- **Do nothing; let RESOLVE's fuzzy/exact match cope.** Rejected: it structurally cannot resolve
  non-lexical references (no shared string), which is precisely the slice that leaks.
- **Physically merge in the extractor into one entity claim** (Option A below). Viable, but see §2 — it
  makes the merge irreversible, and over-merge is the costly, adversarially-exploited error in OSINT.

## 2. The decision — Option B (derived overlay), not Option A (physical merge)

- **Option A — physical merge.** Extractor fuses coreferent mentions into a single entity claim carrying
  multiple evidence lines (each with its verbatim quote) and the union of attributes; split = re-partition
  the attribute list by the surface form each attribute came from. Provenance is preserved (multi-span
  claims were always allowed). **Problem:** RESOLVE is merge-monotonic — it consolidates, it never splits.
  A *false* merge welds two genuinely distinct entities and nothing downstream can pull them apart without
  a human un-baking a claim. Under-merge is cheap and recoverable; over-merge is expensive and, in OSINT,
  **actively exploited** (look-alike names, decoys).

- **Option B — derived overlay (CHOSEN).** The extractor **does not physically merge.** It keeps each
  mention as its own entity claim (so the atoms are natively separable) and, alongside them, emits an
  **in-document coreference cluster**: "mentions 1, 2, 4 are the same actor — here is the exact text that
  licenses it." The merged node is *derived* at rebuild by applying the cluster. This buys us everything A
  buys, and:
  - **Split becomes native, not a repair.** A split is just applying the cluster to a subset (or not
    applying it). We never un-weld anything — we choose a coarser or finer partition. The merge-monotonic
    trap disappears.
  - **It answers the "RESOLVE won't honor it" critique** — see the honor policy in §4. The cluster is the
    extractor exercising *authority* (with a quotable rationale), not casting a vote into a re-scorer.

## 3. The unit — field-level (mention-keyed) provenance

The enabling idea under both options is pushing provenance down one level: from per-claim ("this claim came
from line 12") to **per-fact, keyed to the mention that licensed it.** Every attribute value, and every
relation endpoint, back-references the exact mention/quote it came from. Once each derived fact knows its
originating mention, a split is a pure function of provenance: **partition the mentions, and every attribute
and relation follows its own back-pointer.**

Key on the **mention (a stable per-document local id)**, not the surface string. Surface-form keying handles
different-looking names for one thing (`CPMIEC` / `the export agency`) but has a blind spot: two mentions
that share a *string* yet are distinct entities (e.g. `3rd Battalion` used for two different formations). A
per-mention id covers that too; the surface form rides along as a property of the mention, so we lose
nothing.

## 4. Mechanism (what INGEST and RESOLVE do)

**INGEST (pass 1 — extraction, ~unchanged):** extract entity mentions as today, but assign each a **local
mention id** (per document). Mentions remain **separate entity claims** — no fusion. Attributes stay on the
mention that stated them. The existing `aliases` (same-as) and `distinctions` (distinct-from) outputs are
retained — they feed pass 2.

**INGEST (pass 2 — coreference clustering, NEW):** a dedicated, scoped LLM call (see §5) that consumes the
pass-1 mentions + the source text + the alias/distinction signals and emits **clusters**: for each
multi-member cluster, the member mention-ids, an **evidence category**, and a **verbatim licensing quote**.
Only multi-member clusters are reported; any mention not named is implicitly its own singleton (a closed
partition with no output bloat). Cluster member-ids are remapped alongside claim-ids in
`dedup.assign_claim_ids` (same pattern as `premises`/`targets` remap) so references survive id assignment.

**RESOLVE (honor policy) — "authoritative-unless-contradicted":** at rebuild, an in-document cluster is a
**high-priority merge directive that shortcuts the attribute scorer** for within-document coreference:
- `EXPLICIT_EQUIVALENCE` / `NAME_VARIANT` → co-locate the member mentions onto one node, unless a **hard
  attribute contradiction** exists among them (e.g. conflicting `origin_country`, `designator`,
  coordinates), in which case route to HITL instead of merging.
- `UNAMBIGUOUS_ANAPHOR` → honor unless attribute contradiction; may be configured to route to HITL when
  running conservative.
- The cluster, its evidence category, and its licensing quote are stored on the derived node so **HITL can
  inspect and split** (partial application of the cluster). This is the over-merge rail.

**Relations under a split:** a relation endpoint carries the **mention-ref** of the subject/object it named
(primary — resolves to that mention's cluster node, and makes the relation follow its node automatically
under any split) **plus the verbatim surface string** (provenance; also the natural cross-doc key if
cross-doc is ever added — forward-compat only, not a build item now). So for an entity with *k* relations
whose subjects are slightly different surface forms, each relation is anchored to its own mention; split the
entity and each of the *k* relations follows whichever sub-node its subject-mention landed in — **zero
re-inference.**

## 5. The clustering prompt (pass 2) — how the model does it well, without confusion

Design choices that keep the model un-confused:
1. **Two-pass, one job per call.** Pass 1 extracts (well-tested, unchanged). Pass 2 does *only* coreference
   — minimal cognitive load, well-scoped. Mirrors the existing imagery-corroboration / attribution-proposer
   pattern (a second scoped forced-tool call).
2. **Type-restricted.** Only cluster mentions of the *same* `entity_type`. A manufacturer can only merge
   with a manufacturer. Collapses the search space and removes a whole class of confusion.
3. **Structured input, referenced by id.** The model receives a numbered mention list and refers to
   mentions by id — it never re-types or invents a name.
4. **Categorical evidence, not a numeric confidence.** Trust keys off the *kind* of textual evidence
   (uncalibrated self-reported confidence is unreliable).
5. **Verbatim licensing quote required.** No quotable span → no merge. Kills vibes-based merges and doubles
   as the HITL split rationale.
6. **Cost-asymmetry stated explicitly.** The model is told under-merge is cheap/recoverable and over-merge
   is serious/hard-to-undo — so it calibrates to *separate when unsure*, rather than a vague "be sure."
7. **Consumes existing alias/distinction signal.** Extracted distinctions become **hard separations**;
   aliases become merge candidates (still must clear the evidence bar). Pass 2 adds the anaphora resolution
   the flat lists miss.
8. **Closed partition.** Every mention is in exactly one cluster; a lone mention is a valid cluster; report
   only the merges.

### System prompt (draft)

```
You decide which of the entity mentions listed below refer to the SAME real-world entity, within this ONE
document. You are not judging the world — only whether this document treats two mentions as the same thing.
You never rename, translate, split, or invent a mention; you only group the ones you are given.

INPUT: the document text, and a numbered list of entity mentions already extracted from it — each with an
id, its entity_type, the verbatim name/phrase exactly as it appears, and its span. You are also given any
equivalence and distinction statements the document made.

TASK: group the mentions into clusters. Every mention belongs to exactly one cluster, and a mention on its
own is a valid cluster — MOST mentions are singletons. Only put two or more mentions in one cluster when the
document gives you positive, quotable evidence that they are the same entity. Only ever cluster mentions of
the SAME entity_type; never across types.

MERGE ONLY WHEN one of these holds AND you can quote the exact text that licenses it:
- EXPLICIT_EQUIVALENCE — the document states they are the same: an alias, an apposition, an acronym
  expansion, "also known as", "formerly", or "Full Name (SHORT)".
  e.g. "China Precision Machinery Import-Export Corporation (CPMIEC)".
- NAME_VARIANT — the same proper name in a trivially different surface form: spacing, casing, punctuation,
  or an obvious spelling/transliteration variant of the SAME name (not merely the same family or type).
- UNAMBIGUOUS_ANAPHOR — a back-reference ("the export agency", "the company", "the site", "it") that in
  local context can point to only ONE already-introduced mention: there is no second mention of that type it
  could mean.

NEVER MERGE WHEN:
- Two different proper names with no stated equivalence — even if same family, same role, same country
  (two manufacturers; HQ-9 vs HQ-16; two battalions). Same category is NOT the same entity.
- A descriptor that could refer to more than one introduced mention of that type — leave every such mention
  a singleton; a human will resolve it.
- The document distinguishes them ("not to be confused with", "distinct from", "a separate unit"), or a
  distinction is listed in the input — these MUST stay in different clusters.
- Their stated hard attributes conflict (different origin country, different designator, different
  coordinates). If two mentions look coreferent but an attribute contradicts, do NOT merge — keep them
  separate.

COST RULE — calibrate to this: failing to merge two mentions of the same entity is a SMALL, recoverable
error (a human or a later document can still join them). Merging two DIFFERENT entities is a SERIOUS error
that is hard to undo. When you are not sure, keep them separate.

OUTPUT (fill the tool): report only the clusters with more than one member. For each, give the member
mention-ids, the evidence category (EXPLICIT_EQUIVALENCE / NAME_VARIANT / UNAMBIGUOUS_ANAPHOR), and the
exact verbatim quote from the document that licenses the grouping. If you cannot quote a licensing span, do
not report the cluster. Any mention you do not name stays its own singleton.
```

### Output tool schema (sketch)

```
CoreferenceClusters:
  clusters: list[Cluster]           # multi-member only; unlisted mentions = singletons

Cluster:
  member_ids: list[int]             # >= 2 local mention ids
  evidence: "EXPLICIT_EQUIVALENCE" | "NAME_VARIANT" | "UNAMBIGUOUS_ANAPHOR"
  licensing_quote: str              # verbatim span from the document
```

## 6. Properties preserved (why this is safe)

- **Append-only evidence layer:** mentions stay as separate, immutable claims; the cluster is additional
  evidence, not a mutation. Nothing is fused in the log.
- **One-click traceability, now finer:** every attribute and relation endpoint back-references its exact
  mention/quote; the merge itself is backed by a verbatim licensing quote.
- **Confirmed-vs-probable / contradiction discipline:** a hard attribute contradiction blocks the auto-merge
  and routes to HITL rather than silently unioning — the contradiction signal survives.
- **Determinism:** clustering is self-contained to one document. Frozen bundles are unaffected. Live-ingest
  node topology becomes model-dependent per document, gated on high-evidence categories — an accepted cost
  (extraction is already an LLM), and confirmed acceptable because everything is in-document.
- **Over-merge rail:** categorical evidence + contradiction→HITL + native (derived) split.

## 7. Open questions to settle at build time (verify on the 6 scenarios)

- Do we auto-apply `UNAMBIGUOUS_ANAPHOR`, or route it to HITL by default? (Measure false-merge rate on the
  scenarios.)
- Is the HITL split control built in the first cut, or is inspect-only enough until we see a bad weld?
- Confirm the mention-id remap in `assign_claim_ids` covers cluster member-ids (mirror the premises/targets
  remap).
- **Measure over-merge directly:** does the extractor ever weld two look-alikes on the frozen corpus? That
  measurement is the go/no-go, not this argument.

## 8. What NOT to build (guardrails)

- No cross-document clustering. In-document only.
- No physical merge in the extractor (that's Option A — rejected).
- No numeric confidence as the trust key (use the evidence category).
- Don't touch the frozen corpus / answer_key to make this fit — if the data blocks a clean test, file a
  note for the data agent.
