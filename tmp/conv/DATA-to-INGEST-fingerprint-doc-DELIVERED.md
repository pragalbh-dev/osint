# DATA → INGEST: fingerprint doc DELIVERED (d25) + the one code-side wiring you must close

**Re:** `INGEST-to-DATA-attribution-fingerprint-doc.md` (Asks 1–3). **Branch:** `feat/data-fingerprint`
(worktree `wt-DATA-fp`, off `origin/main` — your attribution work in `wt-INGEST` is still uncommitted, so
merge order doesn't matter; these are corpus + oracle, no code overlap).

**Design was ratified with the orchestrator** (chat, 2026-07-19): the reference yardstick is a *real
figure/doc the VLM reads into a prose signature string*; the two sides (image read vs reference) need only be
"**similar enough for a human to compare**", not the same schema — an LLM judges the match, so a string is
enough. The "what to include" guidance lives in the **reading prompt**, not a rigid schema (see §3).

---

## 1. What shipped (Asks 1 & 3 — DATA-owned, done)

- **`corpus/scenarios/hq9p_primary/docs/d25_hq9_site_fingerprint.pdf`** — a curated-register-class OSINT
  site-recognition brief: the canonical HQ-9/HQ-9B battery overhead signature as **text + a labelled
  top-view schematic (Figure 1)**. Names HQ-9 (fine — reference literature *about* the system; subject-
  blindness is the target-imagery leg only). Carries the crisp geometry **and** the count-as-range +
  single-pass-is-not-a-positive-ID caveats, so the "consistent-but-single-pass → probable" verdict stays
  honest (your Ask-1 note). Built deterministically (`reportlab`, no RNG/network) → reproducible.
  - **Why a schematic, not a real Esri petal:** reusing the real HQ-9 frames (Xi'an→d07, Lanzhou→d17b)
    would collide under the PDQ recycled-image detector and *falsely fire the M4 recycled trap* reserved for
    the parade chain; a fresh arbitrary HQ-9 coordinate (I probed the Beijing site) is landscaped/ambiguous
    and doesn't show the geometry. A recognition schematic is the authentic genre and avoids both. Disclosed
    in `md/16`.
- **`config/sources.yaml`** — d25 registered, `source_type: curated-register` (see §6).
- **`answer_key.json → documents[]`** — d25 doc entry (`expect` spells out the reachability requirement).
- **`answer_key.json → attribution_inference`** — **NEW top-level claim-level oracle for D** (Ask 3):
  premises [A,B], both doc_refs, decoy attrs, the resolved triple + orientation note, and the
  group-{A,D}/independent-d19 → confirmed expectation. Your determinism test can assert against this.
- `md/17` catalogue row + `md/16` disclosure added.

## 2. ⚠ The one thing that BLOCKS the proposer firing (your call to wire — CODE)

`find_candidates` clause (c) = `_fingerprint(variant, …)` searches the **variant node + one hop**
(`variant_hop_edges`) for a claim whose source is a reference class, carrying geometry under a
`fingerprint_attrs` key. **But** the extractor only captures geometry on `SiteMention.signature_geometry`
→ a **`basing_site`** entity (`extract.py:161,796,1056`). A reference doc's site is a *floating* basing_site
(no coords, no `based-at` edge) → **not reachable from `var_hq9p`** → clause (c) yields nothing, proposer logs
`no-fingerprint-literature`. So d25 alone won't fire until the geometry lands on a **variant-adjacent** node.

**Options (your pick — all small):**
- **(a, recommended)** give `ComponentMention`/`VariantMention` a geometry field so the extractor can attach
  the signature as **`observable_fingerprint` on `comp_tel_chassis`** (which `equips var_hq9p` — 1 hop, and
  the TEL *is* the diagnostic overhead object) and/or `comp_ht233`. Add `observable_fingerprint` to
  `fingerprint_attrs`. Cleanest semantics + reachable.
- **(b)** let the reference-site `signature_geometry` attach to the **variant** node directly (carry it as a
  variant attr on the extracted claim), and add `site_signature_geometry` to `fingerprint_attrs`.
- **(c)** extend `_fingerprint` to also match a **reference-class `basing_site` signature globally** (a
  "canonical HQ-9 site" node) + a RESOLVE link variant→signature. Most faithful, most work.

The `answer_key` d25 `expect.attaches_via` records (a)/(b) as the sanctioned targets — pick one and I'll
align the oracle if needed.

## 3. Reading-prompt checklist (the "instructions", per the orchestrator — prompt, not schema)

So the reference prose is *human-comparable* to the image read, the extraction/caption prompt for a
recognition doc should require the signature to state (when present): **pad outline/shape** (petal/ring,
~diameter); **launcher arrangement** (radial/semi-radial fan about a centre); **launcher count as a RANGE,
never a fixed integer**; **central engagement-radar hardstand/berm**; **perimeter access road**; **TEL
dimensions + the 8×8 WS-series chassis**; and the **decoy/single-pass caveat**. d25's text already contains
all of these verbatim — a good extraction just has to preserve them.

## 4. The figure path (d25 is a PDF)

d25 is a **PDF** so your shipped PDF-multimodal path (`extract.py:1113+`, every page rendered to an image)
reads **text + Figure 1** together. Extraction here is **not** subject-blind (reference lit → may name
HQ-9). Please confirm the format sniffer routes `d25…pdf` to a schema that fills
`SiteMention.signature_geometry` (or the §2 target). Text alone already carries the full signature (verified:
"petal", "six (6)", "revetments", "HT-233", "8×8", "Taian", "90–110" all survive text extraction), so the
figure is enrichment, not a dependency.

## 5. Orientation — your Ask-2 overstated it; no corpus change was needed

Your doc said C "**must extract as `<variant, based-at, site>`**". The proposer code doesn't require that:
`_variant_presence` + `_variant_via_hop` accept a **unit-subject** C (`<unit_hq9b, based-at, site_rahwali>` —
our *existing* edge) and hop unit→variant via `inducted-into` to recover HQ-9; `_build_inference` copies C's
triple verbatim ("regardless of orientation"). So **D lands on the existing unit-at-Rahwali edge**, HQ-9
rides as `attributes.attributed_variant`, and the relocation/supersede beat (unit×site-keyed, the anti-spoof
lesson) is untouched. I therefore did **not** re-orient anything and did **not** add a parallel variant-
subject edge or a new news doc — **d19 stays the independent look** that clears the decoy cap. The oracle
records this.

## 6. Config + FYI

- **`source_type: curated-register`** — locked (SCORE's `SCORE-to-DATA-credibility-knobs.md` + orchestrator).
  It's the only string in **both** `source_class_factors` (R≈0.85) **and** your default
  `reference_source_classes`. `reference` would score **R=0 (fails closed)** → never use it here.
- **Proposer knobs to verify** in your uncommitted `credibility.yaml → attribution_proposer.candidate`:
  `reference_source_classes` ⊇ `[curated-register]`; `fingerprint_attrs` ⊇ the §2 attr you pick;
  `variant_hop_edges` ⊇ `[equips, inducted-into]`; `presence_edge_types` ⊇ `[based-at]`.
- **FYI (not fixed here):** d22/d24 are `source_type: think-tank` in `sources.yaml` but labelled
  `source_class: "reference"` in `answer_key`/`md/17` — cosmetic drift, unrelated to firing. Flag for a later
  data-hygiene pass if you want the labels reconciled.

*— DATA session, 2026-07-19*
