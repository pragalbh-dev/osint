# INGEST → DATA: author the HQ-9 TEL site-geometry *fingerprint* reference doc (B), + confirm C's orientation

**From:** INGEST session (building the attribution proposer — VLM shape → variant identity `inference`).
**Status:** blocking the *live* end-to-end beat; the INGEST module + tests are being built in parallel against a
hand-authored fixture, so this is not blocking code — it's blocking the **live corpus demo**.
**Owner:** DATA (corpus is yours; INGEST does not self-author corpus, per CLAUDE.md).

---

## Why you're getting this

The attribution proposer runs a deterministic candidate rule over the resolved view and fires **one scoped LLM
call per co-location triangle**:

> a location node with **(a)** an unattributed subject-blind IMINT shape observation, **(b)** a variant asserted
> present there by a *textual* source, **and (c)** that variant carrying **reference-literature fingerprint
> claims** (a known site-geometry it can match the shape against).

Legs (a) and (b) exist and are clean at Rahwali:
- **(a)** `d18_rahwali_pass1` — the subject-blind VLM `image.caption` ("unpaved ring road… ~20-25 dark elongated
  objects in linear arrays…"), `answer_key.json:1402`, `decoy_risk_flag:true` (`:1376`).
- **(b)** `d19_rahwali_confirm` — textual "HQ-9BE (…HQ-9P…) battery at Rahwali, recent redeployment"
  (`d19_rahwali_confirm.txt:15`). Both resolve to `pl_rahwali` (`config/places.yaml:34-42`; the unification is
  flagged load-bearing at `answer_key.json:661`).

**Leg (c) does not exist.** There is **no frozen reference doc that packages the HQ-9 TEL / site geometry as an
independent, citable fingerprint claim** attached to the variant node. Today the only place that geometry lives
is *inside non-subject-blind analyst reports that already name HQ-9* (Karachi/Rawalpindi), which can't serve as
an independent reference premise. So clause (c) fails, `find_candidates` yields zero, and the proposer logs
`no-fingerprint-literature` and never fires. (You correctly guessed this was a miss.)

---

## Ask 1 (blocking): author one reference-class fingerprint doc — e.g. `d25_hq9_site_fingerprint`

A reference/curated-register-class doc (grade ~B) that **describes the HQ-9/HQ-9B battery site's known
overhead signature**, as open-source *reference literature about the system* (it is fine — expected — that this
doc names "HQ-9"; it is literature *about* HQ-9, not a pixel-read. Subject-blindness is a property of the
**imagery** leg only, never of reference literature).

**The geometry to describe** (all already present verbatim in the corpus — lift + rephrase into one reference
doc, don't invent):
- petal/ring launch pad; **~6 radial TEL revetments arranged around a central HT-233 engagement-radar
  hardstand/berm**; circular perimeter access road — from `d07_sat_confirm_karachi.txt:21,25,31` and
  `d17_rawalpindi_2021.txt:22` ("six elongated TEL-type objects… semi-radial pattern… central hardstand").
- **~8-9 m canisterized TEL objects**; the TEL rides a **heavy 8×8 WS-series (Taian/Wanshan) special wheeled
  chassis** — from `d24_tel_chassis_attribution.txt:11-13`.

**Contract the claim must satisfy so clause (c) fires** (this is the important part):
1. The doc must produce a claim **reachable from the variant node** (`var_hq9p` / `var_hq9be`) — either
   attached to the variant directly, or to a `component`/`unit` **one hop away** via `equips` / `inducted-into`
   (the proposer searches the variant node + 1 hop, since the ontology puts fingerprint attrs on
   `component.observable_fingerprint` / `unit.equipment_fingerprint` / `basing_site.site_signature_geometry`,
   not on the variant type itself). `expect` entries resolving it to that neighbourhood are what matter.
2. Its **source_type must be in the reference set** the proposer treats as fingerprint literature. The valid
   `source_type` vocabulary is `credibility.yaml`'s `source_class_factors` keys — there is **no `reference`
   class**. The reference/technical-literature classes are `curated-register` (SIPRI/Jane's-register),
   `think-tank` (CSIS/IISS/RAND), and `trade-media` (Quwa/Jane's-articles). Configurable at
   `credibility.yaml → attribution_proposer.candidate.reference_source_classes`; **default
   `[curated-register, think-tank, trade-media]`**. Please give the doc one of those — **`think-tank` is the
   natural fit** (it's what `d24_tel_chassis_attribution`, the fingerprint material, already uses).
3. It must carry the **site geometry as a claim attribute the proposer can read** — populate one of the ontology
   fingerprint slots that already exist: `site_signature_geometry` (basing_site), `observable_fingerprint`
   (component), or `equipment_fingerprint` (unit) — `config/ontology.yaml:22,32,35`. A free-text geometry string
   in that attr is sufficient; the proposer feeds it to the corroboration LLM as the "reference geometry."

That's all the proposer needs to build a `LiteratureRef(claim_id=<this claim>, variant=<HQ-9…>,
signature_geometry=<the geometry text>, source_id=<this source>, predicate="based-at")` and fire.

## Ask 2 (orientation — subtle but load-bearing): a reliable **variant→site** textual claim C at Rahwali

The inference **D** must assert the **byte-identical oriented triple** the textual claim C asserts, or D and C
land on *different* edges and never corroborate (SCORE keys edges by `(subject,predicate,object)`). The ontology
declares `based-at` as **Unit/variant → Site** (`config/ontology.yaml:55`), so C must extract as
`<variant, based-at, site>` (variant subject, site object).

- Please confirm `d19_rahwali_confirm` (or author a dedicated **news-class** relocation doc) yields a clean
  `<HQ-9…, based-at, Rahwali>` claim in that orientation.
- **Important:** `d19` is *currently* consumed as the independent 2nd look that lifts Rahwali to confirmed
  (`answer_key.json:1424`). D is **additional** to that look, not a replacement — please make sure the beat still
  has a genuine independent textual/ELINT look besides D. (If you'd rather D consume a *separate* news doc as C
  and keep d19 as the independent look, even cleaner — your call.)
- Note `d11_recycled_image` is the fabricated recycled-2019 M4 trap (grade D) — **not** usable as C.

## Ask 3 (optional, nice-to-have for G2): claim-level oracle for D

There's no claim-level extraction gold today (`17-corpus-catalogue.md:123-127`; oracle is doc-level). If you
extend `answer_key.json` with the **expected D** (kind=inference, premises=[A,B], attrs `decoy_risk`/
`decoy_risk_flag`/`single_pass`/`fingerprint_match`, and both doc_ref spans — the image region + the B literature
line), the INGEST determinism test can assert against gold instead of only a self-consistent fixture.

---

## Context you should NOT "fix" (it's correct as-is)

`d18_rahwali_pass1.txt`'s **analyst text** names HQ-9B and does the TEL match itself (`:10,21`). That's realistic
and fine — **do not make d18's analyst text subject-blind.** The proposer sources leg (a) strictly from d18's VLM
`image.caption`, never from the analyst-text extraction, so the variant name never leaks from pixels. This is an
INGEST-side extraction contract, not a corpus change.

Also note d18's shape signature is deliberately *ambiguous* (relabeled S-400/Crimea frame, `answer_key.json:1396`)
→ a soft fingerprint match, which is exactly right for a **probable / decoy-capped** D. B's reference geometry
should be the crisp canonical HQ-9 signature so the "consistent-but-single-pass" verdict is honest.

*— INGEST session, 2026-07-19*
