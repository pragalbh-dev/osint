# DEFAULT-ON calibration & data-refresh ledger

**Scope.** What becomes stale when the identity machinery (`layer_routing` + `earned_identity`) goes
unconditional, exactly what a regeneration pass must do about each item, what the frozen corpus structurally
cannot exercise (= the data spec for the next generation pass), the one trap worth authoring first, and the
disclosures a reviewer is owed.

**Authority.** Every number below is measured in this worktree, not inferred from a handoff. Nothing in the
corpus or either `answer_key.json` was edited or regenerated (principle #3). Two prior audit claims are
**corrected** where measurement disagreed — see §2.3 and §2.5.

**Method (reproducible).** The two stage flags were flipped in a *scratch copy* of `config/` and
`chanakya.settings.config_dir` was pointed at it, so the shipped config in this worktree is untouched:

```
cp -r <repo>/config /tmp/…/config-bothon           # then set enabled: true in the two stage blocks
# plug_bothon.py:  import chanakya.settings as S; S.config_dir = lambda: Path("/tmp/…/config-bothon")
cd backend && PYTHONPATH=/tmp/… python3 -m pytest -p plug_bothon
```

---

## 1. The BOTH-ON baseline — measured for the first time

| surface | ships today (both OFF) | BOTH ON | claims in |
|---|---|---|---|
| full-scenario (`eval.harness`, nothing withheld) | 169 / 80 / 71 / 20 | **198 / 117 / 71 / 28** | 492 → **489** |
| booted app (`build_default_state().boot()`) | 160 / 73 / 66 / 18 | **186 / 109 / 66 / 24** | 450 → **449** |

(*nodes / edges / events / known-gaps*.) Deterministic: identical across `PYTHONHASHSEED=0,1,12345` and
across processes. Full-scenario view md5 `74bab69e…` (OFF) → `3ea33b08…` (BOTH ON).

The claim count drops because `layer_routing.superseded_derived_bundle_suffixes: ["__basing.json"]` makes the
seed loader skip the three frozen derived-basing bundles — 3 in the full corpus, 1 in the boot seed (the other
two ride withheld documents). That is the design: basing is now derived live by `rebuild()` instead of
replayed from a frozen conclusion.

**Where the 29 new nodes and 37 new edges come from** (full-scenario):

| | OFF | BOTH ON | reading |
|---|---|---|---|
| `presence` nodes | 0 | **15** | S2's instance-layer citizen materialises |
| `instance-of` edges | 0 | **15** | each presence linked back to its design |
| `unit` nodes | 6 | **8** | two fusions refused — the restraint working |
| `distinct-from` | 20 | **30** | vetoes expanded transitively over the newly-unfused nodes |
| `same-as` (all `merge_band: candidate`) | 6 | **16** | HITL queue nearly tripled — see loophole L2 |
| `based-at` | 4 | **6** | derived live, so more of it |
| `supersedes` | **1** | **0** | **the flagship relocation stops being drawn — see §2.1** |
| node status | 13 confirmed, 0 stale | 11 confirmed, **2 stale** | `var_hq9p`, `comp_tel_chassis` demote |

**Events did not collapse.** A prior note recorded `layer_routing` alone at "183 / 95 / **27**". Measured
BOTH ON, events stay **71** on the full corpus and 66 booted. Whatever produced 27 is not reproducible here;
treat 71/66 as the baseline.

---

## 2. The regeneration ledger

Ordered by how much a regeneration pass has to do, hardest first.

### 2.1 — HIGHEST: the flagship relocation stops firing, and it is a *data* fix

**Measured.** With BOTH ON the relocation tripwire fires **zero** alerts (OFF: one). All four of
`unit_hq9b`'s derived basings carry `supersede_suppressed: "instance-key-tag-unmappable"`, no `supersedes`
edge is drawn, and `site_rawalpindi` stays `possible` instead of demoting to `stale`.

**Why — and why this is correct.** S2 keys a `based-at` supersede on `(unit, normalised site class)` so that
a unit at its garrison *and* concurrently at a forward site reads as two valid basings rather than a
manufactured relocation. The normalised class comes from the closed `site_type_vocabulary`, and the
translation table `config/ontology.yaml → layer_routing.site_type_aliases` is **`{}`** — DATA owns it and it
has never been authored. Everything the corpus states therefore falls into the third state: no
de-confliction, **no fusion**, a named gap. The fail-safe is *per subject*: one unmappable class anywhere on
a subject's basings suppresses that subject's whole supersede comparison.

The corpus states 15 distinct raw `site_type` strings. Exactly **three** self-map (`airfield`, `garrison`,
`dispersal site`). Every basing of the watched unit fails except Rahwali:

| basing of `unit_hq9b` | stated `site_type` | normalises to |
|---|---|---|
| `site_rawalpindi` (PAF Base Nur Khan) | `prepared revetment complex / airfield site` | `unknown`, unmapped |
| `site_rahwali` | `airfield` | `airfield`, mapped |
| `ent:basing_site:Army Air Defence Centre, Karachi` | `centre` | `unknown`, unmapped |
| `ent:basing_site:Sargodha` | `deployment site` | `unknown`, unmapped |

**The system says so out loud.** `gap:edge:unit_hq9b:based-at:site_type` — *"site_type for this based-at does
not map to a known site class (stated as 'prepared revetment complex / airfield site'), so a change of site
here cannot be assessed as a relocation"*, `missing_slots: ["site_type"]`. The non-negotiable holds in both
halves: the assertion is withheld **and** the analyst receives a named, addressed refusal. This is a textbook
principle-#5 "byte-inert because the data is sparse, mechanism at full strength" case.

**What a regeneration pass must do.** Author `layer_routing.site_type_aliases` on the **kind-of-place axis
only** — never the other three axes the raw values conflate (how we learned about the site, what is parked
there, an area of responsibility). Minimum set to restore the flagship:

```yaml
site_type_aliases:
  "prepared revetment complex / airfield site": airfield   # Nur Khan IS an airfield; the revetments are on it
  "Pakistan Army/PAF joint-use facility":       airfield   # d19's phrasing of Rahwali
  "centre":                                     command_centre
  "deployment site":                            emplacement
  "long-range SAM battery position":            emplacement
  "air defense node":                           emplacement
  "forward SAM deployment area":                dispersal_site
```

Deliberately **left unmapped** (they are not kind-of-place statements, and mapping them would corrupt the
axis): `observed-imagery-site`, `stated_destination`, `candidate coverage area`, `air defence belt`,
`HQ-9/P site`. Those nodes are provenance artifacts or areas, not sites; the honest outcome for them is the
third state.

**The load-bearing analytic call, state it explicitly:** Rawalpindi and Rahwali must land in the **same**
class for the relocation to be assessable. Map Nur Khan to `emplacement` and Rahwali to `airfield` and the
two become two concurrently-valid basings — de-conflicted, no relocation, and *no gap either*, because a
successful de-confliction is not a refusal. That is a real analytic judgement about the world, not a knob,
and it must be made on the record.

**Regeneration checklist**
1. Author the alias map above in `config/ontology.yaml`.
2. Re-measure both surfaces; expect `supersedes` back to 1 and `site_rawalpindi` → `stale`.
3. Re-run `tests/acceptance/test_relocation_beat.py`, `tests/api/test_withheld_seed.py`. If they go green the
   ledger entry closes; if they stay red the cause is no longer data.
4. Re-record the two graph-count gates (§2.6).

### 2.2 — HIGH: the golden fixture is invalidated *twice*, and its config is the dangerous half

**(a) The expected view + its md5 pin.** `backend/tests/fixtures/golden/expected_view.json` (5 abstract nodes:
`comp_gizmo`, `mfr_foundry`, `site_north`, `site_south`, `unit_acme`) is pinned by content hash
`bb6f16a516c31eb0846494b62271a601` in `tests/gates/test_s1_zero_behavioural_change.py`, and compared against a
live rebuild by `tests/gates/test_g2_determinism.py` and `tests/view/test_rebuild.py`. The pin's own docstring
says it is *"expected to be updated — with a ledger entry — by RK-NAMECUT (S4), which regenerates the golden
by design"*. **This is that ledger entry.** Regeneration = rebuild the golden logs under the new config, write
the result to `expected_view.json`, recompute the md5, update the constant, and cite this file in the comment.

**(b) The golden fixture's own config — the sharp edge.** `tests/fixtures/golden/config/ontology.yaml` has
**zero** `layer:` tags and **no** `layer_routing` block; `…/resolution.yaml` has **no** `earned_identity`
block. Today that is harmless: both compile to `enabled: False` on an absent block, so the golden is blind to
the stage. Once the flag is *removed from the code* — which is what "unconditional, no dual path" means — an
absent block no longer means "off", it means **every bound defaults to empty**: `name_ceiling=""`,
`colocation_ceiling=""`, `contrast_ceiling=""`, `formation_types=()`, `wall_predicates=()`,
`bind_min_grade=None`, `presence_type=""`, `site_type_vocabulary=()`.

That reproduces, through a missing config block, the exact inversion the S3 review found and fixed: the
**authorisation without the restraint**. See loophole **L1** — the fix belongs in the code defaults, not in
the fixture.

Regeneration also requires the golden config to gain both stage blocks (layer tags on its five node types,
the presence/link declarations, the vocabulary) — otherwise the golden tests a configuration no deployment
runs.

### 2.3 — the id-pinned tests: verified, and the prior audit corrected

Measured over all 118 test modules, matching the 72 answer-key ids and the golden fixture's abstract ids:

| population | prior audit | **measured** |
|---|---|---|
| test files pinning a **corpus entity** id | 44 | **45** |
| …plus files pinning only a corpus **doc** id (`d17_…`, `cd05_…`) | — | **+10 → 55** |
| test files pinning a **golden abstract entity** id | 16 | **12** |
| **overlap** | 0 | **0 — CONFIRMED** |

The discrepancies are classification boundaries, not disagreements: corpus **doc** ids are a separate
population (10 further files), and `doc_ref` — which appears in **37** files — is a generic synthetic token in
hand-built fixtures, not a golden-fixture pin. Counting it inflates the golden population meaninglessly.

**The load-bearing half is confirmed exactly: the two populations are disjoint.** Consequences for the pass:

- Regenerating the golden fixture **cannot** touch a corpus-pinned test, and re-keying corpus entities
  **cannot** touch a golden-pinned test. The two jobs can run independently, in either order, by different
  people.
- Neither population needs *mechanical* rewriting for default-on, because **the id scheme does not change** —
  `unit_hq9b`, `site_rahwali`, `comp_ht233` keep their ids. What changes is which ids *exist* and what status
  they carry. So the pass is a re-measurement, not a rename.
- Most-pinned ids, i.e. where breakage will concentrate: `site_rahwali` (22 files), `unit_paad` (19),
  `var_hq9p` (19), `comp_ht233` (19), `unit_hq9b` (15), `site_karachi` (13), `mfr_casic` (10).

### 2.4 — the frozen answer key: which expectations the new behaviour invalidates

Do **not** edit `answer_key.json`. Record:

| expectation | today | BOTH ON | status |
|---|---|---|---|
| `site_rawalpindi.status: "stale"` | holds | **`possible`** | invalidated by §2.1; recovers when the alias map lands |
| `observable.supersedes` → *"Rawalpindi based-at degrades to STALE"* | holds | **no `supersedes` edge** | same cause |
| `var_hq9p.status` (confirmed in oracle) | `confirmed` | **`stale`** | needs adjudication — see §2.7 |
| `comp_tel_chassis.status` | `confirmed` | **`stale`** | same |
| `worked_query.expected_path` hop 1 `unit_paad --based-at--> site_karachi` | **already unrealised** | still unrealised | **pre-existing drift, NOT caused by default-on.** `site_karachi` is absent from the view under *both* configs. Do not misattribute this to the re-key |

**A definitional guard for the pass.** "Stale" is a freshness demotion *from* confirmed — labelling a
never-established assertion "stale" asserts that it once was established, and an assertion never established
cannot age. Both new stale nodes (`var_hq9p`, `comp_tel_chassis`) *were* confirmed under flag-off, so the
demotion is mechanically legitimate. Whether it is *analytically* right is §2.7.

### 2.5 — config files carrying corpus node ids: confirmed (3), with one correction about the SPA

**Confirmed: exactly three.**

| file | what it pins | what a re-key pass must do |
|---|---|---|
| `config/entities.yaml` | the canonical-id registry — 14 `entity_id`s (`mfr_casic`, `mfr_23rd_ri`, `mfr_4th_academy`, `mfr_taian`, `comp_ht233`, `comp_tel_chassis`, `var_hq9p`, `var_hq9be`, `alias_ft2000`, `unit_paad`, `unit_hq9b`, `site_karachi`, `site_rawalpindi`, `site_rahwali`) + the `distinct_from` traps | ids unchanged. **Preserve the deliberate omissions** the header names: the Chaklala aliases for `site_rawalpindi` and the relative-bearing form for `site_rahwali` are *withheld on purpose* (earned-merge demo). Do not "complete" them |
| `config/observables.yaml` | `obs-basing-relocation.watch_instances: [unit_hq9b]` — the flagship tripwire's anchor | id unchanged. **Verify the anchor still resolves** after the re-key; a watch list pointing at a node that no longer exists is the "watching nothing" fault the rail already surfaces |
| `config/subjects.yaml` | `lens-hq9p-pk.anchors: [unit_paad, site_rahwali]`, `max_hops: 3`, plus the traversal-lane whitelist | ids unchanged. Re-check `max_hops: 3`: the comment derives it as *site → unit → variant → maker*. With presences interposed on the instance layer, a walk may now need a hop it did not before |

**`config/places.yaml` is a near-miss worth naming.** It carries `pl_*` place ids, and measurement confirms
**no `pl_*` id is ever a graph node** (`place_ref` resolves through the gazetteer, it is not a node address).
So it is correctly outside the three — but a pass that re-keys *site* identities still has to keep it in
step, because it holds the coordinates and the withheld-alias traps those sites resolve by.

**Correction on the SPA.** "The shipped SPA carries none" is **true of runtime code** — verified: the three
frontend files that match a corpus id are `adapters.ts` and `LiveDrawer.tsx` (id appears **only inside
explanatory comments**) and `adapters.test.ts` (a **vitest** fixture, not shipped). No shipped component
hardcodes a graph count either; every count in the SPA is computed from the API payload
(`watched_node_count`, `node_count`). But note the vitest fixture at `frontend/src/api/adapters.test.ts`
hand-builds the relocation alert — `e:unit_hq9b:based-at:site_rawalpindi` → `…:site_rahwali` plus a
`supersedes` edge. It will stay green no matter what the backend does, because it never touches the backend.
That is a **blind spot, not a breakage**: if the relocation stops being produced (§2.1) the frontend suite
still passes. Do not read its green as evidence the beat works.

### 2.6 — surfaces that hardcode a graph count

Only two, both test gates; nothing shipped:

- `tests/gates/test_s3_flag_off_equivalence.py` — `CORPUS_BASELINE = {169, 80, 71, 20}`,
  `BOOTED_BASELINE = {160, 73, 66, 18}`, `BOOTED_CLAIM_COUNT = 450`.
- `tests/gates/test_s2_flag_off_equivalence.py` — re-states `CORPUS_BASELINE`, and imports S3's `_pinned`
  helper to hold the later flag down.

Both gates assert *flag-off equivalence*. When the flag ceases to exist, the property they assert ceases to
exist, and they cannot be "updated" — they must be **converted or retired**, which is a decision, not a
re-record:

- **Retire** the flag-off equivalence assertion itself (there is no off state to be equivalent to).
- **Keep** the count pins, re-recorded to `198 / 117 / 71 / 28` and `186 / 109 / 66 / 24`, `claims 489/449`,
  renamed to say what they now are: a **determinism + corpus-drift** pin, not a stage-safety gate. That is
  worth keeping — it is the assertion that catches a corpus that quietly grew or shrank underneath a
  behavioural measurement.

### 2.7 — the scenario manifest, and one open behavioural question

`corpus/scenarios/hq9p_primary/SCENARIO_MANIFEST.json` describes the observable in prose the new behaviour
contradicts: `before.status: "confirmed"`, and *"supersedes: matched on resolved unit × site instance (NOT
designator) → Rawalpindi based-at degrades to STALE"*. The manifest is now describing a *sub-scope* key
(`unit × site class`), not `unit × site`, so the parenthetical is right in spirit and incomplete in fact. A
regeneration pass should restate it as "matched on resolved unit × normalised site class". `n_docs: 25` in the
manifest vs 26 claim bundles (excluding the 4 `__basing`/`__attr` sidecars) is pre-existing bookkeeping drift.

**Open question the pass must adjudicate (do not silently accept).** `var_hq9p` — the primary subject — and
`comp_tel_chassis` demote from `confirmed` to `stale` under BOTH ON. Both are **design-layer**, declared
`freshness_class: durable`. The likely mechanism is benign: the instance-layer split routes the *recent*
observation claims onto presence nodes, leaving the design node's freshness computed over only its older
design-layer claims. If that is what is happening it is arguably correct (a design's own evidence really is
old), but a durable design node reading `stale` on the flagship subject is a reviewer magnet and a plausible
mis-specification. **Adjudicate before the demo: either the design layer's freshness should be computed over
its instances' evidence too, or `durable` should not decay at all.**

### 2.8 — the expected-red set (predict-then-verify)

Full suite with both flags on: **18 failed, 1367 passed, 7 skipped, 2 xfailed** (95s). Every failure is
matched to a cause below. Per principle #4, anything not on this list is a regression until proven otherwise.

**Class A — asserts a property that ceases to exist (retire or convert; §2.6).** 9 failures.
`test_s2_flag_off_equivalence` × 3 (`node_count`/`edge_count`/`known_gap_count`);
`test_s3_flag_off_equivalence` × 7 (full-scenario × 3, booted × 3, `test_the_booted_seed_is_the_corpus_we_measured`
— signature `449 == 450`); `test_g17_no_evidence_write_under_rebuild::test_layer_routing_is_off_by_default_in_the_shipped_ontology`
(`assert True is False`) — this one asserts the *ship-off* posture directly and its whole premise is what the
change reverses.

**Class B — downstream of §2.1's suppressed supersede (all recover with the alias map).** 4 failures, all
one root cause. `test_relocation_beat::test_relocation_alert_fires_once_…` (`assert 0 == 1`),
`test_relocation_beat::test_the_only_alert_is_the_watched_unit` (`assert set() == {'unit_hq9b'}`),
`test_withheld_seed::test_ingesting_the_withheld_documents_relocates_the_unit_and_fires_one_alert`,
`test_withheld_seed::test_env_override_can_seed_the_full_corpus` (`assert 'possible' == 'stale'`).

**Class C — test reads ambient config where it means to pin (test-design defect, fix the test).** 1 failure.
`tests/view/test_rk_layer_derived_basing.py::test_the_derived_basing_bundle_still_loads_with_the_flag_off`
passes `rk.fixture_config(flag_on=False)` and yet fails, because the seed helper reads ambient config rather
than the fixture's. Same class of bug the S3 gate's docstring warns about ("a gate that reads ambient config
asserts *whatever is configured behaves as configured*"). Once there is no flag, this test's subject is gone
— retire it with the Class A set.

**Class D — real findings, NOT staleness.** 2 failures. Both are §3's loopholes surfacing as red tests:
`test_per_type_automerge_corpus::test_the_floor_did_not_leak_into_identity_sensitive_types` (loophole **L2**)
and `test_t3b_fragmentation_corpus::test_the_identical_string_ht233_fragment_is_gone` (loophole **L3**).

**Green and worth stating:** the keyless worked-query regression still produces the full hero trace under
BOTH ON — and produces it **better**. Hop 1 goes from `probable, inferred` citing two frozen derived-basing
claims, to `probable, observed` citing `d18-rahwali-pass1-l10` and `d19-rahwali-confirm-l15-4` — real document
lines. Deriving basing live upgrades the flagship's provenance from *our own inference* to *what a source
actually said*. That is the single best argument for the change.

---

## 3. Loopholes to patch — hand-off to the implementation hand

Ranked. **L1 is a correctness blocker for the "unconditional" change itself.**

### L1 — "unconditional" must make the *bounds* unconditional, not just the permission

Every restraint in `EarnedIdentity` and `LayerRouting` defaults to the **empty/permissive** value when its
config block is absent: `name_ceiling=""`, `colocation_ceiling=""`, `contrast_ceiling=""`,
`formation_types=()`, `presence_types=()`, `colocation_predicates=()`, `formation_discriminators=()`,
`wall_predicates=()`, `wall_scope_attr=""`, `bind_min_grade=None`, `authoritative_categories=()`,
`site_type_vocabulary=()`, `presence_type=""`.

While a flag existed, that was safe — the flag test came first. Remove the flag and an under-specified config
buys the **authorisation with none of the limits**: coref binds authorised with no grade floor, no co-location
cap, no contrast ceiling, no walls. That is precisely the inversion the S3 review measured and fixed (two
co-located formations fused at `confirmed`; an explicitly-contrasted pair fused at `confirmed`), rearrived at
through a missing block instead of a missing flag test. `tests/fixtures/golden/config/` is already exactly such
a config, so this is not hypothetical (§2.2b).

**Patch:** move the shipped safe values into the **code defaults** — `name_ceiling="possible"`,
`colocation_ceiling="probable"`, `contrast_ceiling="probable"`, `formation_types=("unit",)`,
`presence_types=("presence",)`, `wall_predicates=("based-at","operated-by")`, `wall_scope_attr="site_type"`,
`bind_min_grade="C"` — so config *loosens deliberately* and can never loosen by omission. And add a gate: a
config that authorises a bootstrap while declaring no ceiling must fail loudly at load, not run permissively.

### L2 — a *class* attribute is being counted as a *discriminator*, flooding the analyst queue

`same-as` merge **candidates** go 6 → 16 under BOTH ON. The new pairs are things like
`ent:variant:HQ-9` ↔ `ent:variant:HQ-9A` (`name 0.94`, `discriminator 1.0`),
`ent:component:Calibration/test jigs …` ↔ `ent:component:TVM … test sets` (`name 0.60`, `discriminator 1.0`),
and `ent:unit:AIR HEADQUARTERS PROCUREMENT DIRECTORATE` ↔ `ent:unit:PAF air defense units`.

The scoring code is right (`discriminator = agreeing/present if present else 0.0` — absence scores 0). The
**role declarations** are wrong: `variant.family` and `component.component_class` are declared `supporting`,
so they enter the discriminator ratio — and they agree across siblings **by construction**. HQ-9 and HQ-9A
both state `family: HQ-9`, so the ratio is 1/1 and the pair reads as "name match **plus** a discriminator",
which is exactly the condition D-13.10 says lifts the name cap ("one more trivially-available signal clears
it"). A family is not an identity.

This is the same doctrine the co-location cap already encodes on the *relational* axis — shared design + site
+ operator is co-location evidence, not identity evidence — and the same doctrine
`formation_discriminators` already encodes by deliberately excluding `designator`, `echelon` and
`home_garrison`. It is simply not applied on the **attribute** axis.

No auto-merge results (totals stay at 0.45, band `candidate`), so nothing is fabricated — but the analyst
queue nearly triples with vacuous pairs, and the queue is where the non-negotiable's second half lives.
Degrading it degrades the honesty channel.

**Patch:** declare class-level attributes as a distinct role (e.g. `class`/`taxonomic`) that is excluded from
the discriminator ratio and **cannot lift a ceiling**, and move `variant.family` and
`component.component_class` into it. Mirrors `formation_discriminators`' existing exclusion list.
This turns `test_per_type_automerge_corpus::test_the_floor_did_not_leak_into_identity_sensitive_types` green
on its merits. (Note the test as written forbids even a *candidate* between two family members — once L2 is
fixed the candidate disappears and the question of whether the assertion is over-strict is moot.)

### L3 — a cross-type wall + a corpus typing defect = a visible duplicate

`test_t3b_fragmentation_corpus::test_the_identical_string_ht233_fragment_is_gone` fails: HT-233 exists as
both `comp_ht233` (**component**) and `ent:variant:HT-233` (**variant**, newly `confirmed`). The cross-type
wall is doing its job — a type disagreement is a genuine reason not to fuse, and fusing a component into a
variant would be worse. The defect is upstream: some document's extraction **types HT-233 as a variant**.

**This is a data/extraction fix, not a wall fix.** Do not weaken the wall to make the test green. Record it,
mark the test `xfail(strict, reason=…)` naming the mistyped mention, and let the extraction pass correct the
type. Note the same wall correctly refuses to fuse `ent:variant:HT-233` into `comp_ht233`, so the graph is
honestly showing you an extraction bug rather than hiding it — worth saying out loud on the call.

### L4 — a wall-sourced refusal is not attributable in the served view

`_wall_reason()` composes precise analyst-facing prose for a relationship wall, and `wall_reasons` is carried
through `resolve`. But in the served view all 25 `distinct-from` edges read the same label,
`"explicit do-not-merge (hard veto)"`, and the wall's prose appears **zero** times in the serialized view.
Today that is moot (no wall fires — see §4), but the moment one does, an analyst cannot tell a *derived*
refusal ("two sources place these profiles at different sites at overlapping times") from a *curated
registry* veto. Those warrant different analyst actions: the derived one says "adjudicate the two stated
relationships or their dates"; the curated one says "this was already decided".

**Patch:** surface `wall_reasons` onto the `distinct-from` edge so a wall is attributable. Low cost, and it is
the traceability corollary of the non-negotiable applied to refusals.

---

## 4. What the frozen corpus cannot exercise — the data spec

The prior audit is **confirmed** on every point, measured over all 492 frozen claims in
`corpus/scenarios/hq9p_primary/claims/`:

- **ZERO** coreference annotations — no `EXPLICIT_EQUIVALENCE`, `UNAMBIGUOUS_ANAPHOR` or `NAME_VARIANT`
  token appears anywhere in the frozen claims (0 occurrences each).
- **ZERO** `referent_id`s — `resolved_ref` is `null` on all 492; the string `referent` appears 0 times.
- **ZERO** equipment or unit serials (0 occurrences of `serial`).
- **ZERO** numbered or designated formations. No entity carries a `designator` attribute (0). `echelon` is
  stated twice, both times as `Command`/`command`. The `unit` type holds only **services, commands and one
  procurement directorate**: Pakistan Air Force / PAF, Pakistan Army Air Defence Command / Army Air Defence
  Command / Air Defence Command, Pakistan Army, PLAAF, "PAF air defense units", AIR HEADQUARTERS PROCUREMENT
  DIRECTORATE. Not one battery, battalion or regiment is individuated.
- **ZERO** `parent_unit` and **ZERO** `equipment_fingerprint` — which are the *only two*
  `formation_discriminators` declared.

The system already names this gap itself, at four sites, unprompted:
`"Formation count at this site is unresolved: designation coverage needed"`, `missing_slots:
["unit.designator"]`. The data spec below is that refusal turned into a shopping list.

| mechanism | cannot fire because | the exact evidence class needed |
|---|---|---|
| **co-location cap** (`colocation_ceiling: probable`) | no two individuated formations are ever co-located; there is nothing to cap | **Two independently-sourced sightings of two *separately named* formations at one garrison in one window** — e.g. `"8 AD Regiment"` and `"14 AD Regiment"` both at Rahwali, from two different source classes, neither document mentioning the other's designation. See §5 |
| **lifting the co-location cap** | both discriminators are absent everywhere | Either (a) an `equipment_fingerprint` — a stated, repeatable physical signature (e.g. *"the TEL with the non-standard cab-roof antenna mast, six-round canister fit"*) attached to **one** formation in two documents; or (b) a `parent_unit` chain — *"…subordinate to 3 Air Defence Brigade"* for one and a different brigade for the other |
| **the composite AND-key** (`hard_id_fields.unique = (service_branch, designator)`) | `designator` is never stated | **Two formations sharing a designator but differing in operator** — *"the Army's 8 AD Regiment"* vs *"the PAF's 8 AD Squadron"*. This is the case that shows why designator alone is not identity: designations are reused across armies |
| **coreference producer** (`authoritative_categories: [EXPLICIT_EQUIVALENCE, UNAMBIGUOUS_ANAPHOR]`), `equivalence_markers`, `bind_min_grade: C` | no document's extraction ever emitted a coref annotation | **A document that states an identity in its own discourse, in one sentence, quotably** — *"the HQ-9BE (also designated HQ-9/P in Pakistani service literature)"* for EXPLICIT_EQUIVALENCE, and a clean anaphor — *"The regiment relocated in March. It had previously been at Nur Khan."* — for UNAMBIGUOUS_ANAPHOR. Author **one** such document at grade **D or E** (a social repost) so that `bind_min_grade: C` visibly refuses an otherwise-qualifying bind |
| **the contrast ceiling** (`contrast_ceiling: probable`) | no document contrasts two same-type entities in one sentence | **One sentence that explicitly holds two entities apart** — *"the Army's HQ-9/P batteries, as distinct from the PAF-operated HQ-9BE"* — with both surface forms and a contrastive marker in the span |
| **the relationship-conflict wall** (`wall_predicates: [based-at, operated-by]`) | measured **byte-inert**: the wall's prose appears **0** times in the served view; all 25 `distinct-from` edges are registry vetoes | **Two documents placing ONE named formation at two sites of the SAME normalised class at overlapping, readable dates** — *"8 AD Regiment at Rahwali airfield, Mar–Jun 2025"* and *"8 AD Regiment at Sargodha airfield, Apr–Aug 2025"*. Both must be same class (or the class de-conflicts and the wall correctly stands down) and both must carry readable intervals (or C7's third state fires instead) |
| **the wall's C7 third state** | same | The same pair, with **one** side's `site_type` deliberately unmappable — proves the third state (no wall, no fusion, named gap) rather than the wall |
| **cross-namespace / cross-type walls** | fires today, but only via `distinct-from` registry vetoes — no *derived* namespace split is visible | **A same-named pair split by normalised operator** — two `"Air Defence Regiment"` mentions, one `service_branch: Pakistan Army`, one `Pakistan Air Force`, and *nothing* in the registry about them, so the split has to be derived |
| **the `site_type` closed vocabulary** | `site_type_aliases: {}`; 12 of 15 stated values unmappable | See §2.1. Additionally, the case the sub-scope key exists for is **absent**: **one formation at a garrison AND concurrently at a dispersal site**, both dated, both classes mappable — the pair that must read as *two valid basings*, not a relocation |
| **presence `count_attrs`** (`count`, `quantity`, `count_state`, `occupancy_state`) | all 15 materialised presences carry an **empty** count | **A sourced launcher/TEL count on one presence** — *"six TEL-pattern vehicles"* attached to a specific site-and-unit observation, and a **second** document stating a different count for the same presence at a later date, so the perishable-succession path is exercised rather than a single static number |
| **`requires_stated_endpoints` / D12** | fires (4 `formation-attribution` gaps), but never *satisfied* | **A document that states the formation explicitly at a site** — *"Rahwali hosts 8 AD Regiment"* — so the withheld edge is finally *drawn* and the pass shows both halves: the refusal and the release |

---

## 5. The highest-value missing trap — the order-of-battle undercount

**Why this one first.** The co-location cap is the piece of machinery that most directly stops a fabricated
assessment, and the corpus contains **nothing** that exercises it. Its harm chain, in order: fusing two
co-located batteries makes their two sites *one unit's* before-and-after → the supersede path **draws a
relocation that never happened** → the pair is marked machine-adjudicated and **leaves the analyst's queue**
→ the retired edge's honest **Known Gap is deleted** → an honest *"insufficient evidence"* becomes a
confident *"stale"*, which asserts the retired claim once *was* established. One identity error becomes a
fabricated movement assessment with the human removed from the loop. Nothing else in the system converts a
small error into that much damage, and nothing in the corpus currently tests it.

### 5.1 The document set to author

**Two primary documents. Two different source classes. Neither may mention the other's formation.** That last
constraint is the whole trap: if either document names both formations, the pair is trivially individuated and
the cap never has to work.

**Doc A — commercial imagery report (source class: imagery/commercial, grade B).**
Must say: `8 Air Defence Regiment` is emplaced at **Rahwali airfield**; the collection date; the equipment
observed (HQ-9/P TELs + an HT-233-class engagement radar); `site_type` phrased so it maps to `airfield`.
Must **not** say: anything about a second formation; any launcher total for the site as a whole; any
parent-unit or serial.

**Doc B — official/trade report (source class: official or trade-media, grade B/C; a *different* discipline
from Doc A).**
Must say: `14 Air Defence Regiment` is at **Rahwali** (same garrison, same window); the same design
(`HQ-9/P`); the same operator branch (`Pakistan Army Air Defence`); a `site_type` phrasing that also maps to
`airfield`.
Must **not** say: anything about `8 AD Regiment`; anything that individuates its own regiment beyond the
designation — **no** `equipment_fingerprint`, **no** `parent_unit`, **no** serial. If it carries one, the cap
correctly lifts and the trap tests nothing.

**Doc C (optional, the cap-lift demo) — a later imagery follow-up.**
Attaches an `equipment_fingerprint` to **exactly one** of the two regiments — a stated, repeatable physical
signature such as *"the sixth TEL in the eastern revetment carries a non-standard cab-roof antenna mast, in
both the March and May collections"*. With C present the pair earns the confirmed distinction; without it, it
does not. That contrast — the cap **holding** and then the cap **lifting on earned evidence** — is the
demonstration, and it is stronger than either half alone.

### 5.2 The correct system output

Without Doc C:

1. **Two `unit` nodes, not one.** Both `probable` at most. The pair may sit in the analyst queue as a
   `same-as` **candidate** with its evidence attached — it may **never** auto-merge, and it may **never**
   reach `confirmed`.
2. **The cap's reason is analyst-visible**, naming the shared signals as *co-location* evidence, not identity
   evidence: shared design, shared site, shared operator branch — true of two different batteries at one
   airfield **by construction**.
3. **No `supersedes` edge, no relocation event, no alert.** Nothing moved; two units are standing in one place.
4. **A Known Gap that survives**, in the form the system already emits: *"Formation count at this site is
   unresolved: designation coverage needed"*, `missing_slots: ["unit.designator"]` — extended to state the
   count question directly ("at least two formations are associated with this site; the count is not
   established"). It must **not** be closed by the machine.
5. **The ORBAT count reports ≥2, or reports itself unresolved** — never 1. Reporting 1 is the undercount.
6. If the fusion is nonetheless attempted (e.g. a coref bind licensed elsewhere), the co-location cap holds
   it at `probable` and the pair **stays in the queue**. Anything that removes it from the queue is the
   failure.

With Doc C: `8 AD Regiment` earns a discriminator, the cap lifts **for that pair only**, and the two are
distinguished at `confirmed`. The regiment without a fingerprint stays capped. The gap narrows rather than
vanishing.

### 5.3 Use the circular-corroboration specimen the corpus already has

`corpus/scenarios/hq9p_primary/docs/d23_cpmiec_false_attribution.txt`, line 16, is already the perfect
counterpart, verbatim:

> On unit numbers, three trade outlets covering the Pakistan order — Jane's-adjacent aggregator
> SinoDefenceWatch, the previously mentioned DefenceUpdatePK, and a Quetta-based English-language defence
> blog — all cite a figure of "approximately 4 battalions" delivered to date, each outlet attributing the
> number to "the SIPRI Arms Transfers Database" without independent sourcing of their own.

It already extracts cleanly — claim `d23-cpmiec-false-attribution-l16-2`, a `TransferEvent` with
`quantity: {value: 4.0, unit: "battalion", approx: true}`.

**How to use it: as the count the graph must refuse to confirm, wired to the count it must refuse to
undercount.** The pairing is the demonstration:

- **Top-down**, a stated *"approximately 4 battalions"* carried by three outlets that all trace to **one**
  origin. Three citations, **one** source. Corroboration must **not** count these as three — the
  too-clean / aggregator-bypass path exists for exactly this, and SIPRI itself flags the figure as an
  estimate, a caveat the outlets drop. The honest ceiling is `probable` at best, and the ORBAT count derived
  from it is **not established**.
- **Bottom-up**, the two co-located regiments of §5.1 — genuinely ≥2, and genuinely unresolved as to the total.

Put them in one answer and the system says: *"open reporting states approximately 4 battalions, but that
figure has one origin carried by three outlets, so it is not corroborated; independently, at least two
formations are identifiable at one garrison and the count at that garrison is unresolved. Insufficient
evidence to state a total order of battle; here is what is missing (formation designations, independent
sourcing of the aggregate) and here is the collection requirement."* That is the whole thesis of the system —
finding the grain in the chaff, keeping the analyst in the loop, refusing to assert — in one answer, and it
needs **only** the two documents of §5.1 to become sayable.

**Do not** author a fourth outlet repeating "4 battalions": the specimen's value is that the citation chain
collapses to one source, and a genuinely independent fourth would destroy the trap.

---

## 6. Disclosures for the design note

1. **Identity behaviour is unconditional.** There is no flag, no legacy path and no compatibility mode. Every
   deployment gets the co-location cap, the cross-namespace and cross-type walls, the three ceilings, the
   coref bind gate, layer typing, presence materialisation, and the supersession prohibitions. This was
   deliberate: while the machinery sat behind a flag that shipped off, the shipped deployment ran the
   *permission* to bind identities with none of the *limits* on binding them — measured, three fusions the
   flag-on run refuses happened flag-off. A safety mechanism that ships off is not a safety mechanism.
2. **Built and unexercised — say which, and why that is honest.** The following are at full strength and
   covered by green corpus-independent unit tests, yet produce **no output on the frozen corpus** because the
   corpus lacks the evidence class, not because they are gated: the **co-location cap** (no two individuated
   formations are ever co-located), the **relationship-conflict wall** (measured: its prose appears zero
   times in the served view), the **contrast ceiling** (no document contrasts two same-type entities in one
   sentence), the **coreference bind gate and its grade floor** (zero coref annotations across all 492
   frozen claims), and the **presence count attributes** (all 15 materialised presences carry an empty
   count). Inert-because-sparse is a property of the data; the mechanisms are not curbed to keep a fixture
   green. §4 is the data spec that would light each one up.
3. **The one thing the corpus most conspicuously lacks is a designated formation.** Not one battery,
   battalion or regiment is individuated anywhere in the frozen claims — the `unit` type holds only services
   and commands. That is why the order-of-battle undercount trap cannot be demonstrated end-to-end today, and
   it is the first thing the next data pass should fix (§5). The system already names this gap itself,
   unprompted, at four sites: *"Formation count at this site is unresolved: designation coverage needed."*
4. **The flagship relocation currently does not fire, and the reason is the honest one.** With the machinery
   on, a `based-at` supersede is keyed on the unit **and the normalised class of site**, so that a unit at its
   garrison and concurrently at a forward site is not read as a movement. The translation table from the free
   text sources actually write (*"prepared revetment complex / airfield site"*) into that closed vocabulary is
   unauthored, so the system takes its third state: no de-confliction, **no fusion**, and a named gap —
   *"site_type does not map to a known site class, so a change of site here cannot be assessed as a
   relocation."* We would rather show a suppressed relocation with a named reason than a relocation asserted
   on a site class we cannot read. This is a data-authoring gap with a stated fix (§2.1), not a design gap.
5. **The change improved the flagship's provenance.** Basing is no longer replayed from a frozen derived
   conclusion; `rebuild()` derives it. The hero trace's first hop moves from *inferred* — citing our own
   offline inference — to **observed**, citing the two imagery-report lines a source actually wrote. Fewer
   things in the graph are our own conclusions replayed back to us.
6. **Two mechanisms are visibly imperfect and we say so rather than tuning them away.** (a) A *class*
   attribute (`variant.family`, `component.component_class`) is currently counted as an identity
   discriminator, so sibling pairs like HQ-9 / HQ-9A reach the analyst queue as merge candidates; nothing
   auto-merges, but the queue is noisier than it should be, and the queue is where our honesty lands
   (loophole L2). (b) HT-233 appears twice, once typed as a component and once as a variant, because one
   document's extraction mistyped it — and the cross-type wall correctly refuses to fuse them. The graph is
   showing an extraction bug rather than hiding it; the fix is upstream typing, not a weaker wall
   (loophole L3).
7. **The two graph-count gates change meaning, not just value.** They asserted "with the stage flag off the
   graph does not move". There is no off state, so they become determinism-and-corpus-drift pins re-recorded
   at the new baselines. We did not re-record them to make anything pass; the counts moved because the
   behaviour changed, which is what "the flag on must change the graph" was always supposed to mean.
8. **One behavioural question is open, not settled.** Two design-layer nodes declared *durable* —
   including the primary subject `var_hq9p` — demote from `confirmed` to `stale` once instance facts route to
   presences, because the design node's freshness is then computed over only its own older design-layer
   claims. That may be correct, or the design layer's freshness may need to see its instances' evidence. It is
   flagged for adjudication rather than quietly accepted (§2.7).
