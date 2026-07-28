# PR #63 consolidation — verification corrections (BINDING)

Two adversarial verifiers re-measured every claim in `PR63-design-consolidation.md` and
`PR63-design-note-change-proposal.md` against the code at `d60e5db`. They reproduced ~40 numbers exactly
and found **25 issues: 3 fatal, 7 high, 10 medium, 5 low**.

**This file overrides both documents wherever they disagree.** Do not paste a number or a
live/dormant label from either document without checking it here first.

Three of these are not documentation problems — they are things a reviewer can falsify on screen in
under a minute. Fix those before the design note ships.

---

## FATAL 1 — the credibility floor on the critical wall fires ZERO times, not 50

Both documents claim the credibility floor on the critical-attribute wall routes a low-grade conflict to
a human "50 times". Instrumented at default boot: the wall returns **177 walls and 50 raises, and all 50
carry the *unreadable-value* reason**, not the below-floor reason. Not one below-floor raise exists — the
715 candidate reasons bucket exhaustively with no below-floor bucket. The 50 belongs to the *third state*
(stated-but-unreadable critical value), which the next sentence already correctly claims. One number was
spent twice, and the mechanism given the credit fires zero times.

**Correct statement:** the credibility floor is wired and, on this corpus, never triggered — every stated
critical conflict here is attested above the floor on both sides. The 50 belongs to the unreadable-value
third state.

## FATAL 2 — CPMIEC no longer exists as a node; it is fused into CASIC

The resolver fuses `CPMIEC`, `China National Precision Machinery Import & Export Corporation` and
`China Precision Machinery Import-Export Corporation` into `mfr_casic`, display name "China Aerospace
Science and Industry Corporation" (merge_confidence 0.541). No node in the view carries "cpmiec" or
"precision machinery" in its name. `config/entities.yaml` does not authorise it as an alias and there is
no `distinct_from` between them. The acceptance test fails with "fragmented across []".

**This is the corpus's planted export-agent/manufacturer conflation trap, and the entity layer fell for
it.** The *claim* layer still holds — `supplies-component mfr_casic → comp_ht233` reads `insufficient`
and the gap is named — so the defence is at the assertion level, not the identity level. But the design
note currently says in two places that the system rejects this trap by name, and the worked query prints
the rejected line as "China Aerospace Science and Industry Corporation" — the same organisation the
carried hop names.

**Fix, preferred:** add a CPMIEC registry entry with `distinct_from: [mfr_casic]` in
`config/entities.yaml`. A curated wall is exactly the mechanism the note advertises; it restores the
node, makes the rejected line read "CPMIEC", and converts the defect into a live illustration of "a
curated wall no similarity score may cross." **Fallback:** rewrite both note passages to say the refusal
is at the claim layer. Either way, add this to the demo-risk list — it is currently absent from it.

## FATAL 3 — hop 2 of the worked chain reads `insufficient`, against a note promising every hop clears the band

`config/credibility.yaml` sets `assertable_status: [confirmed, probable]`. The keyless worked query
returns hop 2 — "The PAF HQ-9B fire unit operates HQ-9BE" — as **`insufficient`**. So the chain runs
through a link the system refuses to assert, in the same sentence where the note promises it does not.
Citations measure **11, not nine**. Nothing guards this: the acceptance test checks only that the *final*
hop is in band, so all six worked-query tests pass green with an insufficient middle hop.

**The measured truth is a better story:** "three hops and eleven citations, with the middle hop printed as
`insufficient` rather than quietly upgraded — the graph does not confirm which HQ-9 variant this unit
fields, so the chain carries that weakness visibly instead of laundering it." Then either strengthen the
test to check every hop, or add one asserting a below-band hop is *labelled*.

---

## HIGH 4 & 8 — authoritative coreference is NOT off; 37 binds fire at full confidence

Both documents claim the authoritative-coreference permitted-category list "ships empty, deliberately."
**False, and false in the unsafe direction, inside the section whose whole purpose is candour.** There are
two config keys: the top-level one is empty, but `earned_identity.authoritative_categories` ships
`[EXPLICIT_EQUIVALENCE, UNAMBIGUOUS_ANAPHOR]` and the resolver unions both — the config's own comment says
so. Instrumented: **37 authoritative binds at confidence 1.0, bypassing banding** (CASIC≡China Aerospace,
CPMIEC≡China Precision Machinery, Taian≡Wanshan, three ORIENT spellings, PAF≡Pakistan Air Force,
TELs≡launchers, ADGES≡Air Defence Ground Environment System). Declined count is 6, not 3.

**Correct — and a stronger story than "we turned it off":** two categories are authorised to bootstrap
identity at full confidence, each behind a deterministic structural gate the resolver re-derives plus a
source-grade floor; 37 fire here. `NAME_VARIANT` is permanently excluded, because an authoritative name
variant would rebuild the exact-name auto-merge lane the name cap exists to delete. The safety argument
rests on the *restraints being unconditional* — co-location cap, name ceiling, contrast ceiling,
relationship wall, referent decline, document scoping all apply to an authoritative bind — which is
exactly why the flags were deleted rather than defaulted true.

## HIGH 5 — the manufacturer/trading-org merge "regression" did not happen

The consolidation claims spelling variants "no longer merge" and logs it as an accepted regression.
**Not what the code does.** The 73-pair merge set collapses them extensively: CPMIEC / China Precision
Machinery / Second Academy / 中国航天科工二院 / CASIC → `mfr_casic`; BIRM + Beijing Institute of Radio
Measurement → `mfr_23rd_ri`; Wanshan → Taian → `mfr_taian`; ORIENT ELECTRO/ELECTRONIC → ORIENT ELECTRO
(PVT) LTD; SINO-GALAXY IMPEX → SINO-GALAXY IMP/EXP.

**Correct:** three per-type acceptance tests fail as **fixture drift, not regression** — the pinned
canonical ids moved because the clusters grew *further* than the fixtures expect. One records a genuine
two-way split of the Taian/Wanshan chassis maker. Delete the regression ledger entry; log the Taian split
as the one real fragmentation.

## HIGH 6 — an applied merge cannot be reversed on any shipped surface

The proposal's reversibility sentence ("an analyst can reverse identity decisions in either direction") is
unreachable. `POST /hitl/merge` resolves its subject by scanning for a drawn `same-as` edge; all 131 drawn
same-as edges are `merge_band: candidate`, and an *accepted* merge leaves no drawn edge at all — members
survive only inside `resolved_from`. Driving `split` against the CPMIEC pair, the reversed order, and the
bare node id all return **404**. The `split` verb and `split_merge` effect exist in code but nothing in
the view can be named to invoke them.

**Correct:** an analyst can reject a proposal, and the rejection enters the same hard channel a machine
wall uses and survives every rebuild. Reversing an already-applied merge is in the decision vocabulary but
has **no surface today** — the merged node exposes its members and per-signal ledgers, so the merge is
auditable, and splitting it is the next control point rather than a shipped one. This belongs in the
dormancy register, not as a capability sentence.

## HIGH 7 — the CASIC/CPMIEC fusion is missing from the demo-risk list

Consolidation §5 item 8 calls the change set "a net strengthening, not a risk" on the non-negotiable and
lists no false merge anywhere. Add FATAL 2 above to §5, ranked high, and soften the claim that each
planted trap "is there to be rejected" — one of the four is currently rejected only at the assertion
level.

## HIGH 9 — the design/instance split does not do what the proposed core paragraph says

EDIT 8 claims collapse happens "never across operators" and that this is the answer to "how do you avoid
fusing China's HQ-9 with Pakistan's." Three clickable problems: (1) the 24 `presence` nodes are keyed
`design@site`, all carry `provisional: true`, twelve have **no site at all**, and **none carries an
operator** — there is exactly 1 operator node and 2 `operated-by` edges; `config/ontology.yaml` itself
says the type is "ontology-only until extraction is extended." The restraint that *is* live is
namespace-keyed and fires 2 cross-namespace + 9 cross-type times. (2) The framing question refutes itself
on one click: `var_hq9p` today holds HQ-9, HQ-9/P, HQ-9P, Hongqi-9, HQ-9-family, FD-2000 and HIMADS as
**one node**.

**Fix:** move EDIT 8 to the appendix and rewrite as a design statement with the state named — the layer
split is declared, 24 provisional presences materialise, the cross-operator restraint is namespace-keyed
and fires, operator nodes are ontology-only pending extraction. Drop the China-vs-Pakistan framing.

## HIGH 10 — resolution is eating core page-space it does not earn

EDIT 7 (the fifth load-bearing idea) already carries the entire judgement argument, and better. EDITs 4,
8 and 12 then spend ~700 core words re-stating the mechanism inventory with counts attached — a resolution
spec, which is the classic failure mode of these submissions, in a note graded on credibility, triage and
adaptation where resolution is a *means*.

**Keep in core:** EDIT 7, EDIT 4's *second* paragraph only (co-location is not identity — the
anti-fabrication link, and the mechanism you can show), plus EDITs 2, 6, 9, 10, 11.
**Move to appendix:** EDIT 4's first paragraph (attribute-role taxonomy, grade floor, third state — all
excellent, all machinery), EDIT 8 entirely, EDIT 12's two-hop shape (keep only its reversibility
qualifier in core, which is the judgement half). Recovers ~560 core words without deleting an argument.
**Strike** appendix item 7 (it states FATAL 4/8's false claim).

---

## MEDIUM

| # | Wrong | Right |
|---|---|---|
| 11 | Consolidation says **32 documents**; proposal says 30 | **30.** 38 filenames minus 8 `.png` siblings of the same doc. Say "30 documents, eight carrying an image read by a vision model, plus one PDF schematic." |
| 12 | Consolidation: "**2** direct wall straddles" | **1** direct straddle, 39 two-hop bridge cautions, 7 cross-type refusals. Proposal has this right. |
| 13 | Proposal budget total: −1,533 / net +958 / lands at 6,474 words | Removed column sums to **−1,633**; per-row net sums to **+858**; note lands at **6,374**. Baseline verified: 5,516 ex-figure words. |
| 14 | EDIT 14 names `variant-of` as an edge type | Not one of the 25 declared edge types. Use `instance-of`, `equips`, `design-authority-for`, `operated-by` — all declared, all carry the argument. |
| 15 | "Rawalpindi freshness measures 0.110" | **0.110 pre-reveal, 0.546 post-reveal** (the confirming doc cites the old position as a premise). The sentence sits in the post-reveal paragraph. Any figure here must name its boot state. Of the three "unchecked" numbers: 0.774 is exact, 0.790 should read **0.791**, only the citation count was genuinely unverified — and it is **11**. |
| 16 | EDIT 1 leads with "415 edges, of which **294** are the resolution overlay" | Technically exact but rhetorically the worst number in the note — a 5× bookkeeping inflation in the one paragraph guaranteed to be checked against the app. And "drawn as product" is half false: the frontend ships `proposals: false`, so 131 merge proposals are **off by default**. Lead with **121 relationship edges** + a **294-edge identity overlay**, walls on by default, proposals one click away "because 131 unsettled questions at once buries the walls." |
| 17 | "The co-location cap fires on 23 pairs — two batteries at one airfield" | The count is right; what it counts is not. Most 23 are echelon-vs-service confusions (`Air Defence Command\|Pakistan Army`). Only ~5 have the described shape. Say "withholds five formation merges at one cantonment — the fourth planted trap — plus eighteen where the only agreement is neighbourhood." |
| 18 | Option A yields a 6.8-page core | **~7.8 pages.** EDITs 15/16/17a all sit *inside* the appendix side of the boundary, so the table credits −408 words to the wrong side. Measured: core 4,162 / appendix 1,542 today → core ≈ **5,428** after. **The compressions do not pay for the additions at all** — they pay for roadmap prose. This makes HIGH 10 mandatory, not stylistic. Alternative: compress the four rejected-alternative recitals (GraphRAG / vector / free-form query / discovered ontology) to two sentences each, ~600 words. |
| 19 | EDIT 14 fixes 2 of 4 checkable errors in the type list | Still names "fire unit, formation" as two where the ontology declares one `unit`; still **omits `trading_org`** — the type carrying SINO-GALAXY and ORIENT ELECTRO, i.e. the front-company thread the ingestion argument rests on. |
| 20 | EDIT 5 drops 0.107 without saying why | Add to its verify-note: 0.107 was the *pre-ingest* freshness; post-ingest it is 0.546. The section describes the post-ingest state, so no freshness number for the retired edge belongs in it. |

## LOW

- **21.** LY-80 ≡ HQ-16 pools into **three** independence groups, not two (two is the configured bar).
  One of the three is the planted false-attribution document — its identity assertion is truthful, but a
  reviewer following the citation chain lands there. Be ready to say why a document that lies about the
  radar's manufacturer is still admissible on a designation equivalence.
- **22.** The 177-wall example gloss is wrong: `11 Air Defence Brigade` vs `22 Air Defence Squadron`
  differ in both numeral and echelon word, so they are not "nearly the same string"; the genuinely
  near-string walls (`PAF` vs `Pakistan Air Force`, 9 pairs) are the *over*-walling the config warns
  about. Lean on the consequence instead: fusing would silently move an asset between services and every
  downstream count would inherit it.
- **23.** Three mutually exclusive gap baselines are in circulation (4-of-18, 34-of-37, and the note's
  20). Only **34 of 37** is sourced (a strict-xfail reason string). Use: "on the pre-re-record corpus, 34
  of 37 gaps carried a bare null coverage date; all 63 now state one, 23 with a real revisit date."
  Delete 4-of-18.
- **24.** The hero unit's seven basing links are flagged as a risk but no note sentence was added. Add one
  to `What this system cannot do`: some place mentions arrive as descriptions the gazetteer cannot
  resolve, they enter as *possible*, the missing normalisation is named as a gap, and of the hero unit's
  seven links two are unresolvable descriptions and two read *insufficient* — including the one asserted
  by the planted false-attribution document. Converts a blemish into the thesis.
- **25.** `From document to claim to graph` still says "**seven** deterministic tools". There are **eight**
  (`graph_analyze` is the eighth). Same 30-second-checkable class as the counts, and it sits three
  sentences from the citation-validator claim. Also worth stating in prose: `graph_analyze` is the same
  general analysis the keyless worked query drives — the honest answer to "is the flagship a
  special-cased path?", currently only in a code docstring.

---

## What survived unchallenged

Both verifiers independently reproduced: 281/415/841/63/19 default boot and 294/424/78/21 full corpus;
73 merges / 194 queued / 579 possible; 177 critical walls; 525 name caps; 23 co-location caps; 39 two-hop
cautions; 7 cross-type refusals; 63/63 coverage statements with 23 real dates; the `unit` row at 8
confirmed vs 179 unconfirmable; 213 timeline nodes / 38 multi-value attributes / 60 interval edges; 5
fusing identity pairs incl. LY-80≡HQ-16 at 0.929; 24 presence + 24 instance-of + 1 operator; 15 node
types / 25 edge types; 2-of-3 observables reporting no_coverage/never_fires; Rahwali at probable
0.791/0.774 with 2 groups and a drawn supersedes; the retired Rawalpindi edge at `possible` + `superseded`
(so the note's "reads stale — history, not an evidence gap" is flatly false); accept on the co-located
pair returning `applied:false` and reject drawing a wall; 7 failing acceptance tests; 6 worked-query tests
green; the strict-xfail golden; materiality byte-unchanged; the answer key untouched.

The **fifth load-bearing idea** verdict (identity is an assessment, not a preprocessing step) survived
both passes intact, and the grader-verifier called EDIT 7 and EDIT 2 "the two best paragraphs anyone has
written about this system." The perishable-cap dormancy is confirmed real — the succession classifier
returns `ordered` zero times.
