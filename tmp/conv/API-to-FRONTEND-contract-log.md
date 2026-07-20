# API ⇄ FRONTEND — contract change log

**Purpose.** The frontend builds against the **F0-frozen contract** (`backend/chanakya/schemas/` —
`api_models.py` + `view.py`; endpoints per master §4.8). That contract is authoritative **in code**, and
the live OpenAPI spec the API serves (`GET /openapi.json`, browsable at `/docs`) is generated directly
from those same shapes — so the frontend should generate its types from the live spec and cannot drift.

**How to use this file.** The API session appends an entry here **every time it locks or changes a
contract** the frontend consumes: what changed, the decision + why, and a code reference. The frontend
agent watches this file and reconciles. Additive/optional changes need no frontend change to keep working
(fields are just newly available); breaking changes are called out explicitly with a **BREAKING** tag.

Newest entries on top.

---

## 2026-07-20 · new `GET /pending` + `GET /pending/{doc_id}` (additive, non-breaking)

**Endpoints:** `GET /pending`, `GET /pending/{doc_id}` (new; read-only, keyless, offline).

**Change:** the boot seed can now deliberately **withhold** documents (`config/sources.yaml` →
`SourcesConfig.withheld_from_seed`, env override `CHANAKYA_SEED_WITHHOLD`). These two endpoints expose
that withheld set and hand out the claim bundles that release it:

* `GET /pending` → `{scenario, documents: [{doc_id, source_type, citation_url, bundles[], claim_count,
  available, ingested}]}`. `ingested` is read off the live evidence log, not a client guess.
* `GET /pending/{doc_id}` → `{doc_id, bundles[], bundle: [ClaimRecord dicts]}` — post straight back as
  `POST /ingest {"bundle": …}`. 404 for any doc not on the declared withheld list.

**Why:** the relocation tripwire's whole claim is that an analyst is warned when evidence **arrives** —
undemonstrable if the evidence is in the graph at boot. Withholding `d18_rahwali_pass1` +
`d19_rahwali_confirm` makes the reviewer's own click the arrival. The endpoints exist because the
prebuilt image gives a reviewer no local files to drag into the drop zone.

**Impact on frontend:** **additive.** `LiveIngest` gained an "Awaiting ingest" list that renders
`GET /pending` and posts `GET /pending/{doc_id}` through the existing `ingestLive` → `POST /ingest` lane
(no second ingest path). Types: `PendingDocument` / `PendingResponse` / `PendingBundle` in
`frontend/src/api/types.ts`; `api.pending()` / `api.pendingBundle()` in `client.ts`. `/pending` added to
the Vite dev proxy list. A deployment that withholds nothing returns an empty `documents` and the panel
renders nothing — no frontend change needed to keep working.

**Decision (principle → choice → alternative rejected):** *config-driven & extensible, not hardcoded* +
*keep the demo deterministic* → **declare the withheld set in `config/sources.yaml`** so it is auditable
in the same file that registers the sources, with an env escape hatch. Rejected: (a) env-var-only — the
withholding would be invisible to anyone reading the repo; (b) deleting the bundles from the seed
directory — that destroys the frozen baseline and breaks `make beat`. Holding a doc back also holds back
its derived `__basing` bundle, reusing `ingest.seed.bundle_belongs_to_doc` (EVAL's copy deleted, now one
definition shared by the boot seed and the harness).

**Refs:** `backend/chanakya/api/routes/pending.py`; `backend/chanakya/api/state.py`
(`resolve_withheld_docs`, `seed_evidence_keyless(withheld_docs=)`); `backend/chanakya/ingest/seed.py`
(`bundle_belongs_to_doc`, `bundles_for_doc`, `seed_store_from_bundles(exclude_docs=)`);
`backend/tests/api/test_withheld_seed.py`. Reviewer walkthrough: `tmp/conv/REVIEWER-DEMO-INGEST.md`.

---## 2026-07-19 · `IngestRequest` gains `source_type` (additive, non-breaking)

**Endpoint:** `POST /ingest`.

**Change:** `IngestRequest` (in `backend/chanakya/schemas/api_models.py`) gains an optional field
**`source_type: str | None = None`**.

**Why:** the **keyed** live-extraction path (raw doc → extract → append) needs the source's credibility
class to route extraction and score the resulting claims — INGEST's `ingest_document(source_type=…)`
requires it. The **keyless** bundle path ignores it (the bundle already carries per-claim provenance).

**Impact on frontend:** **non-breaking, additive.** Only relevant to the keyed raw-doc form: when you POST
`raw_text`, also send `source_id` + `source_type` (one of the `sources.yaml` `source_type` vocabulary
values). Bundle uploads are unaffected.

**Also note (behaviour, not a shape change):** the keyed raw-doc path is **guarded** by the server env
`CHANAKYA_ENABLE_EXTRACTION` (default **off**) so a public deployment doesn't burn model quota per visitor.
When off, a raw-doc POST returns **403** steering to the keyless `bundle` path; enabled-but-no-key → **400**.
The keyless bundle path is always available. `doc_path` is rejected (a CLI/SHIP concern, not a hosted read).

**Refs:** `backend/chanakya/schemas/api_models.py` (`IngestRequest.source_type`);
`backend/chanakya/api/routes/ingest.py`. In-PR F0-amendment on `feat/api` (additive/optional; no rebase).

---

## 2026-07-19 · `ProvenanceDrawer` gains `claims` (additive, non-breaking)

**Endpoint:** `GET /evidence/{id}` (the provenance drawer, product/03 C).

**Change:** `ProvenanceDrawer` (in `backend/chanakya/schemas/api_models.py`) gains an optional field
**`claims: list[ClaimRecord] = []`**.

**Why:** the drawer's `clusters` + `opposing_claims` referenced backing claims **by id only**, but the
frozen shape carried no way to reach each claim's **exact source location** (`doc_ref` = file + line /
table row / PDF page+bbox / image region / video frame). The graded non-negotiable is "one click jumps to
the exact source." So the drawer now embeds the **resolved evidence atoms** it references — each
`ClaimRecord` is product/03 **A** in full (source id, `doc_ref`, `kind` = observed/inferred/retraction,
the assertion payload, the three dates, extraction method+confidence, integrity flags). The frontend
indexes `claims` by `claim_id` to render each cluster row and wire its "jump to source" link.

**Impact on frontend:** **non-breaking, additive.** Existing bindings keep working; `claims` is simply now
available. Recommended: render the cluster rows from `claims` (each has `doc_ref` for the deep link) rather
than from the bare id lists.

**Decision (principle → choice → alternative rejected):** *one-click-to-source non-negotiable + "response
bodies validate against frozen models" (no ad-hoc composite)* → **embed the full existing evidence-atom
shape** (`ClaimRecord`, which already equals product/03 A) as an additive optional drawer field. Rejected:
(a) a new lean display-only claim projection — a second shape both sides must adopt, for no extra signal;
(b) a separate per-claim endpoint — N+1 round-trips + an endpoint beyond the frozen §4.8 list. *(User
approved "take the best decision; frontend can adapt and be informed via this log," 2026-07-19.)*

**Refs:** `backend/chanakya/schemas/api_models.py` (`ProvenanceDrawer.claims`);
`backend/chanakya/api/routes/node.py` (`GET /evidence/{id}` resolves the ids → atoms).
Filed as an in-PR F0-amendment on `feat/api` (additive/optional; siblings need no rebase).

---

## 2026-07-20 · consumer note (no change requested): the frontend now reads `same-as` `attrs.breakdown`

**Endpoint:** `GET /view` → `EdgeView` where `type == "same-as"` (candidate merges).

**Not a contract change** — nothing was added or renamed. Logging it because a field that used to be
resolver-internal is now **load-bearing for the UI** and must not be dropped as "debug detail".

The review queue's merge card (★ marquee control point) renders its *Matched on* rows straight from
`attrs.breakdown` — the per-signal merge score (`attribute`, `relational`, `temporal_consistency`,
`source_asserted`), each shown with its raw 0..1 value — and derives its *Differs on* case partly from the
signals that scored **exactly 0**. `merge_confidence` bands the queue-row badge. Before this, live rows
were all "Merge · Close call · Same system, or two?" and the card showed two names; the resolver's own
explanation was already on the wire and simply unread.

**Ask of API/RESOLVE:** keep `attrs.breakdown` populated on candidate `same-as` edges (and keep the signal
key names stable — they are `resolve/rconfig.SIGNALS`). If the breakdown is ever omitted the card degrades
honestly (it prints "No positive identity signal was recorded for this pair"), but the ★ control point
loses its argument.

**Still open (pre-existing, filed by FRONTEND):** no `GET /config` route, so the client cannot read the real
merge bands from `config/resolution.yaml`; the row badge therefore bands via the app's existing
`credibilityToDots` tiers rather than the resolver's own thresholds.

**Refs:** `backend/chanakya/view/pipeline.py::_resolution_edges` (emits it);
`frontend/src/api/adapters.ts::viewToReviewQueue` (consumes it). Branch `qa/t3a-review-queue`;
full write-up in `tmp/conv/T3a-review-queue.md`.
