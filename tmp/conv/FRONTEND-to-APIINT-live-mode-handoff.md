# Handoff → API-integration agent: wire the frontend's LIVE mode to the real backend

**You are picking up:** connecting the already-built analyst-workbench SPA to the live
FastAPI backend. The UI is done and merged-in-PR (#26). Your job is the **data layer** —
make the same screens render from the real API instead of the frozen demo fixtures, without
breaking the deterministic demo.

**Where the code is:** branch **`feat/frontend`**, worktree
`/home/synaptic/data-science/research/rough/osint/wt-FRONTEND`, app at `frontend/`.
Work on `feat/frontend` (or a branch off it); the API lives on `feat/api` / `wt-API`.

**Read first (10 min):** `frontend/README.md` · `frontend/src/api/{types,client,hooks}.ts` ·
`frontend/src/store/workbench.ts` · `frontend/src/demo/scenario.ts` · and the running log
`tmp/conv/API-to-FRONTEND-contract-log.md` (the API agent appends contract changes there;
poll it — additive changes are safe, anything tagged **BREAKING** needs reconciliation).

---

## The golden rule

**Do not break demo mode.** The graded call runs on `mode: 'demo'` — a deterministic,
backend-free reproduction of the HQ-9/P hero thread. It must stay byte-identical every run.
LIVE mode is **additive**: a second data source behind the same components. When live data is
missing/erroring, fall back to demo rather than showing a broken screen. The demo is the
safety net for the graded Ask beat.

---

## How the seam is built today

- **Store** (`src/store/workbench.ts`) already carries `mode: 'demo' | 'live'`, `setMode`,
  `liveView`, `setLiveView`. Default is `'demo'`.
- **API client** (`src/api/client.ts`) — typed methods for every frozen endpoint:
  `api.health/view/evidence/node/ask/ingest/hitl/config`. Same-origin in prod; dev proxy in
  `vite.config.ts` forwards `/view /ask /evidence/ /hitl/ /ingest /config/ …` to `:8000`.
- **Types** (`src/api/types.ts`) — hand-mirrored from the frozen `schemas/{api_models,view}.py`.
  Already includes the logged additive fields: `ProvenanceDrawer.claims`,
  `IngestRequest.source_type`.
- **Hooks** (`src/api/hooks.ts`) — `useHealth`, `useGraphView`, and `useLiveSync(subject)` which
  (in live mode only) pulls `GET /view` into `store.liveView`. **`useLiveSync` is written but
  not yet mounted** — mounting it is step 1.

**The gap you're closing:** the surfaces currently render straight from `src/demo/scenario.ts`
fixtures. Live mode means: when `mode==='live'`, those same surfaces read from API responses
instead. The cleanest way is an **adapter layer** (below), not rewiring each component.

---

## Backend reality (as of this handoff — re-check the contract log)

Only **`GET /health`** and **`GET /view`** have live routes. Everything else
(`/evidence/{id}`, `/node/{id}`, `/ask`, `/ingest`, `/hitl/*`, `/config/*`) is a **frozen
Pydantic shape with no handler yet**. So live mode lands **incrementally, endpoint by
endpoint**, as the API agent ships each route. Build the adapters against the frozen shapes now;
switch each surface to live the moment its route exists.

**Hosted ingest is keyless:** raw-doc extraction is env-gated OFF (`CHANAKYA_ENABLE_EXTRACTION`,
403 when off). The live ingest path is the **pre-extracted `bundle`** upload, not `raw_text`.

---

## The integration surface

| UI surface | Component | Endpoint | Response shape | Route live? |
|---|---|---|---|---|
| Map pins + graph nodes/edges | `stage/MapView`, `stage/GraphView` | `GET /view?subject=` | `GraphView` (`nodes[]`,`edges[]`,`known_gaps[]`,`alerts[]`) | ✅ **yes** |
| Provenance drawer | `drawer/Drawer` | `GET /evidence/{id}` | `ProvenanceDrawer` (`clusters[]`,`claims[]`,`sufficiency`,…) | ❌ shape only |
| Node inspector (future) | (n/a yet) | `GET /node/{id}` | ⚠️ **no frozen response model** — see open Q | ❌ |
| Ask answer + refusals | `panel/views/HeroAnswer`,`GapsView` | `POST /ask` | `AskAnswer` (`hops[]`,`refusal`,`observed/inferred`) | ❌ shape only |
| Review queue list | `rail/Rail` (badge+rows) | ⚠️ **source unclear** — see open Q | `ReviewQueueItem[]` | ❌ |
| Review card decisions | `panel/views/{Merge,Override,Alert}Card` | `POST /hitl/{merge\|status\|alert}` | `HitlDecision` in | ❌ shape only |
| Ingest drop / doc chips | `rail/Rail` | `POST /ingest` (bundle) | `IngestResult` (`alerts_fired[]`) | ❌ shape only |
| Credibility rubric | `panel/views/CredView` | `POST /config/credibility` | `ConfigWriteResult` | ❌ shape only |
| Watching / tripwires | `panel/views/WatchView` | `POST /config/observable` (write) | `ConfigWriteResult` | ❌ (read-only in UI today) |

---

## Recommended approach — an adapter layer, not a rewrite

Add `src/api/adapters.ts`: pure functions mapping API shapes → the component-facing shapes the
fixtures already define (`PinDef`, `GraphNodeDef`, `HeroHop`, `GapBlock`, the `DRAWER` shape,
`QueueItem`, `CredSource`, …). Then add thin **view-model hooks** (e.g. `useStagePins()`,
`useAnswer(q)`, `useDrawer(id)`) that return **demo fixtures when `mode==='demo'`** and
**adapter(API) when `mode==='live'`**. Components consume the hook; they don't know which mode
they're in. This keeps the demo path untouched and confines all live logic to two files.

Key mapping notes:
- **Status → visual grammar:** `NodeView.status` ∈ confirmed/probable/possible/contradicted/
  stale/insufficient maps to the existing `statusBorder()`/status components. `freshness.decay_factor`
  → fresh/aging/stale bin. `materiality.chokepoint_status==='candidate'` → the dashed halo.
  `sufficiency.ceiling` (confirmable/probable-max/never-observable) → the three refusal tones.
- **Provenance "N sources · M looks":** `M looks` = `confidence.independence_groups.length`;
  render each cluster from `ProvenanceDrawer.clusters` and resolve each `claim_id` against the
  embedded `claims[]` (has `doc_ref` for the "jump to source" deep-link). **Don't compute the
  count from raw source rows** until the source-vs-account question (below) is settled.
- **Refusal is an answer:** `AskAnswer.refusal != null` → render the refusal layout, never an
  error state. `AskAnswer.answer === null` with a refusal is the insufficient-evidence path.
- **Selection stays store-driven:** the "four doors" (pin, node, card, chip) already route
  through `store.select(id)`; live mode just changes what `id` resolves to.

---

## Open questions — resolve WITH the API agent via the contract log (don't guess)

1. **Where does the review queue come from?** The frozen list has `POST /hitl/*` for *writeback*
   but no obvious **GET** for the pending queue. Is it a field on `GET /view` (alongside
   `alerts[]`), or a new `GET /review` / `GET /hitl`? Ask; it blocks the rail queue + all three cards.
2. **`GET /node/{id}` has no frozen response model.** The endpoint is named but `api_models.py`
   defines no `NodeResponse` (only `ProvenanceDrawer` for `/evidence`). Confirm whether the node
   inspector reuses `NodeView` from `/view` or needs its own shape.
3. **"5 sources · 2 independent looks" — is a source a document or an account?** This is the
   product's most-quoted number and it's rendered in the drawer header. The demo counts
   *documents*. Confirm the backend's `clusters`/`claims` count the same way before you derive it
   live, or the headline number will silently diverge from the demo.
4. **HITL writeback response shape.** `POST /hitl/*` takes `HitlDecision`; the *response* (does the
   decided item return an updated view? a new queue?) isn't modeled per-verb. Confirm so the badge
   3→2 drop and the answer-recompute ("same question, different answer") wire correctly.

File these as questions in `tmp/conv/API-to-FRONTEND-contract-log.md` (or a new
`FRONTEND-to-API-*.md`) so the API agent answers in-channel.

---

## How to run & test

- **Backend:** run the API (`wt-API`) on `:8000` so `/health` + `/view` respond. In dev,
  `cd frontend && npm run dev` (Vite proxy handles the rest). In prod the SPA is served
  same-origin from `frontend/dist`, so no CORS either way.
- **Flip to live:** call `store.setMode('live')` (add a small dev-only toggle, or a `?mode=live`
  URL param in `src/main.tsx` alongside the existing deep-link params).
- **Headless QA** (the gstack `browse` tool is blocked by this host's sandbox — drive Chrome
  directly): `~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell --no-sandbox
  --screenshot=/tmp/x.png --virtual-time-budget=6000 "http://127.0.0.1:4173/?mode=live&stage=graph"`.
  Deep-link params already supported: `panel`, `card`, `stage`, `drawer`, `ingest`, `merge`,
  `expanded` (see `src/main.tsx`).
- **Watch for the Zustand trap:** never write a store selector that returns a fresh array/object
  each call (`.filter`/`.map`/`{…}`) — it infinite-loops under `useSyncExternalStore` (React #185,
  the one runtime bug we hit). Derive such values in-component from a stable slice, or memoize.

---

## Suggested order (each step independently shippable)

1. Mount `useLiveSync` + a dev mode-toggle; confirm `GET /view` populates `store.liveView`.
2. Adapter: `GraphView` → stage (pins + graph) render from live `/view` in live mode. **Biggest
   win — it's the one live route today.**
3. `GET /evidence/{id}` → drawer (once its route lands; the additive `claims[]` deep-link is ready).
4. `POST /ask` → HeroAnswer + refusals.
5. Review queue (after open-Q #1) → rail + cards; wire `POST /hitl/*` writeback.
6. `POST /ingest` (bundle) → rail drop; surface `alerts_fired` into the queue.
7. `POST /config/{credibility,observable}` → CredView sliders + Watching (make it writable).

## Definition of done

Live mode renders every surface from the API with demo as fallback; demo mode is untouched and
still deterministic; all four open questions resolved in-channel; no console errors; each live
surface verified in a headless screenshot; contract-log additions folded into `src/api/types.ts`.
