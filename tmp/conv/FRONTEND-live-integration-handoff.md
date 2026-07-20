# Handoff → next FRONTEND agent: finish wiring LIVE mode to the real backend

**You are picking up** the frontend LIVE-mode integration mid-stream. Two of ~six surfaces are
done and demo-verified; this note tells you the pattern, what's built, what's left, how to run it,
and the one deferred item (the evidence-document click-through) the orchestrator asked to flag.

**Where the code is:** branch **`feat/frontend-live`**, worktree
`/home/synaptic/data-science/research/rough/osint/wt-FRONTEND`, app at `frontend/`.
The branch was cut from **`origin/main`** (which now has BOTH `frontend/` and `backend/`, since
PRs #25 API + #26 frontend are merged). **The branch is UNCOMMITTED** — all work below is in the
working tree only. Commit only when the orchestrator asks. The branch is a few commits behind
`origin/main` (EVAL landed the `hq9p_primary` claim bundles + RCA work) — **rebase before any PR.**

Predecessor handoff (the original brief): `tmp/conv/FRONTEND-to-APIINT-live-mode-handoff.md`.
API contract log (watch it): `tmp/conv/API-to-FRONTEND-contract-log.md`.

---

## The golden rule (unchanged)

**Do not break demo mode.** The graded call runs `mode:'demo'` — a deterministic, backend-free
reproduction of the HQ-9/P hero thread; it must stay byte-identical. LIVE mode is **additive**: a
second data source behind the same (or a sibling) component, chosen by `store.mode`. When live data
is **absent/erroring**, fall back to demo; when it's **fetched-but-empty**, render empty (an empty
live graph is the honest state, not a reason to show fake demo data).

---

## Confirmed decisions (do not re-litigate)

1. **Option A — no AI in these surfaces.** The demo's analyst "prose" (the drawer's "why probable",
   the cards' "if you accept…", the per-hop findings) is just the DESIGNER's readable formatting of
   the structured response. So each live surface **deterministically formats the structured API
   fields** into the demo's visual grammar. No LLM here; no request to the API for prose fields.
   (Exception: the `/ask` **answer paragraph** is genuinely written by the backend agent — display
   it as-is; the hops and refusal are still formatted from structure.)
2. **All backend routes are actually BUILT.** A static audit of `backend/chanakya/api/routes/`
   confirmed every endpoint is REAL or delegates to a substantially-built package — `/view`,
   `/node` (returns `NodeView`), `/evidence/{id}` (returns `ProvenanceDrawer` with `clusters`+
   `claims`), `/ask` (real ReAct agent + deterministic hero path + refusal), `/ingest` (bundle real;
   keyed raw-doc path is 403-guarded by `CHANAKYA_ENABLE_EXTRACTION`), `/hitl/{status,alert,merge}`
   (each RETURNS the full rebuilt `GraphView` and rebuilds), `/config/{section}`. **Nothing is
   blocked on the backend** — remaining work is pure frontend wiring. The original handoff's
   "shape-only, no handler" line was a stale snapshot.
3. **e2e is HELD.** The backend has a data-corruption bug the orchestrator is fixing; do NOT boot
   the backend for e2e yet. Build + unit-test against the frozen shapes, and demo-verify offline
   (the demo needs no backend). When the backend is healthy, boot it and screenshot each live
   surface (the bundles are committed on `origin/main`, so `/view` will be populated after a rebase).

---

## The seam pattern (follow it for every remaining surface)

Three layers, so components don't know which mode they're in and the demo path stays untouched:

1. **Adapter** (`src/api/adapters.ts`) — PURE functions mapping an API shape → a display shape.
   No React, no store. Unit-tested in `src/api/adapters.test.ts` (vitest; `npm test`).
2. **View-model hook / fetch hook** (`src/api/viewmodel.ts`, `src/api/hooks.ts`) — mode-aware.
   Returns demo fixtures BY REFERENCE in demo mode (so demo is byte-identical and mount effects run
   once), adapted API data in live. **Zustand-safe**: subscribe to primitives + the stable
   `liveView` ref; derive arrays with `useMemo`; NEVER return a fresh array/object from a store
   selector (the `useSyncExternalStore` infinite loop — React #185, the one runtime bug we hit).
3. **Component** — either refactor the existing one to read via the hook with all demo-specific
   choreography gated behind `mode==='demo'` (what we did for the stage), OR build a sibling live
   component chosen by a small host (what we did for the drawer, since it was too hero-coupled to
   refactor safely). Prefer the sibling+host approach when the demo component hardcodes hero ids.

---

## What's DONE (2 surfaces) — file-by-file

### Mode seam (foundation)
- `src/main.tsx` — `?mode=live` URL param boots into live (default stays demo).
- `src/App.tsx` — mounts `useLiveSync()` (mirrors `/view` into `store.liveView`; no-op in demo);
  renders `<DrawerHost/>`; renders `<ModeToggle/>` only under `import.meta.env.DEV`.
- `src/components/dev/ModeToggle.tsx` — dev-only DEMO/LIVE toggle (never in the prod graded build).
- `src/store/workbench.ts` — `select()` now opens the drawer for ANY node in live mode; demo path
  (only `rahwali` opens) unchanged.
- `package.json` — added **vitest** devDep + `"test": "vitest run"` (repo had no test runner).

### 1. Stage (map + graph) ← `GET /view`
- `src/api/adapters.ts` — `viewToPins`, `viewToGraphNodes`, `viewToGraphEdges`, `viewToGraph`,
  `formatCoord` (NB: demo pin coords use a **double space** between halves), `statusToGraphKind`,
  `edgeToKind`.
- `src/api/viewmodel.ts` — `useStagePins()`, `useStageGraph()`.
- `src/components/stage/MapView.tsx`, `GraphView.tsx` — refactored to source data via the hooks;
  ALL hero choreography (Rawalpindi→stale, Rahwali confirm, "moved→" line, `ht233` halo, `e_moved`)
  gated to demo. Demo graph = frozen `preset` layout; **live graph = `cose`** (non-deterministic —
  demo owns determinism, that's fine) with candidate-chokepoint halos re-parked behind their nodes.
- Verified: demo map + graph screenshots identical (halo correct); live-no-backend falls back to demo.

### 2. Provenance drawer ← `GET /evidence/{id}`
- `src/api/adapters.ts` — `evidenceToDrawerModel(ProvenanceDrawer) → LiveDrawerModel` (+ types
  `LiveDrawerModel`/`LiveDrawerCluster`/`LiveClaimRow`, helpers `dateValueToString`,
  `credibilityToDots`, `docRefsOf`). 27 tests (48 total, all green).
- `src/api/hooks.ts` — `useEvidence(id, enabled)` (fetches only when a node is selected AND the
  drawer is open).
- `src/components/drawer/LiveDrawer.tsx` — NEW data-driven drawer: clusters = "independent looks",
  one row per backing claim with its exact source LOCATOR, the "why not confirmed / next coverage"
  block, integrity + opposing caveats, and an "insufficient evidence to assess" state on error.
- `src/components/drawer/DrawerHost.tsx` — renders demo `Drawer` in demo mode, `LiveDrawer` in live.
  The demo `Drawer.tsx` is **untouched / byte-identical**.
- Verified: demo drawer identical; live-no-backend shows the insufficient-evidence state (no crash).

**Resolved open questions (from the route audit — no API amend needed):** review queue has NO GET
endpoint by design; `/hitl/*` returns the full rebuilt `GraphView`; `/node/{id}` reuses `NodeView`;
"N sources · M looks" → M = `clusters.length` (independent looks), N = distinct `source_id`.

---

## What's REMAINING (4 surfaces) — build in this order, same seam pattern

1. **Ask answer + refusals** ← `POST /ask` (`AskAnswer`) → `panel/views/HeroAnswer.tsx`,
   `GapsView.tsx`. Display `answer` as-is (agent prose). Format each `hops[]` entry
   (`edge, src, dst, observed_or_inferred`) into a readable hop line. `refusal != null` → render the
   refusal/gap layout (from `missing`, `next_coverage_due`, `known_gap`, `reason`) — a refusal is an
   answer, never an error. These components are hero-coupled (they key off `selHeroRevised` / the
   merge decision) — expect a sibling+host or heavy demo-gating.
2. **Review queue + 3 cards** ← derive the queue **client-side from `/view`** (there is NO queue GET):
   scan for `same-as` edges → merge items; low-confidence / borderline elements → status-override
   items; un-dispositioned `alerts[]` → alert-disposition items. Write each decision via
   `POST /hitl/{merge|status|alert}` with the element's own id as `subject`; the response is the full
   rebuilt `GraphView` (so the badge 3→2 drop and "same question, new answer" fall out). Touches
   `rail/Rail.tsx` (badge+rows) and `panel/views/{Merge,Override,Alert}Card.tsx`. Remember the
   Zustand trap — `Rail.tsx` already shows the safe pattern (subscribe to `decided`, filter inline).
3. **Ingest drop** ← `POST /ingest` (bundle path; keyless). `rail/Rail.tsx` drop zone → POST a
   pre-extracted `bundle`; surface `alerts_fired[]` into the queue. `raw_text`/`doc_path` paths are
   403-guarded on the hosted deploy — use bundle only.
4. **Credibility rubric** ← `POST /config/credibility`; **Watching/tripwires** ← `POST
   /config/observable` (`ConfigWriteResult`). `panel/views/CredView.tsx` (make sliders write) and
   `WatchView.tsx` (make it writable). Config writes trigger a rebuild server-side → refetch `/view`.

Fold any new/confirmed contract fields into `src/api/types.ts` as you go.

---

## ⚠️ The evidence-document thing (deferred — needs coordination)

In the LIVE drawer, each claim row already **displays its exact source locator** (file + page / line
/ row / frame / region / span, built by `docRefLabel()` in `LiveDrawer.tsx` from the claim's
`doc_ref`). So a claim is **visibly traceable** to its precise spot. **But clicking it does NOT yet
open the raw document** — there is currently **no document-serving route** to jump to. This is the
one gap in the "every claim one-click-traceable to its exact source" non-negotiable for live mode
(demo fakes this with static links).

**To close it (two parts):**
- **Backend/SHIP (coordinate via `tmp/conv/`):** add a route (or a static mount) that serves the raw
  corpus doc referenced by `doc_ref.file`, ideally deep-linkable to the `page`/`line`/`span`/`region`
  /`frame`/`bbox` (e.g. `GET /source/{file}` returning text/PDF/image, or a viewer page that accepts
  the locator as params). Decide whether it serves from `corpus/scenarios/<scenario>/docs/` and how
  images/PDFs are handled. This is an API/SHIP decision — file a note to that agent.
- **Frontend (here):** once that route exists, turn `docRefLabel()`'s output in `LiveDrawer.tsx` into
  a real link/button that opens the served doc at the locator (new tab or an in-app source viewer).
  Also wire the demo drawer's currently-static "jump to source" affordances if a unified viewer lands.

Until then, the locator-as-displayed-reference is the honest interim state — do not fake a
click-through to a URL that 404s.

---

## How to run & verify

- **Demo (offline, no backend):** `cd frontend && npm run build && npm run preview -- --port 4173`.
  Deep-links: `?stage=graph`, `?drawer=1`, `?panel=hero`, `?card=merge`, `?ingest=d18,d19`, `?mode=live`.
- **Dev against a live backend (when the corruption fix lands):** run the API on `:8000`
  (`cd backend && make install` once, then boot uvicorn — the app keyless-seeds from the committed
  `hq9p_primary` bundles), then `cd frontend && npm run dev` (Vite proxy forwards `/view /ask
  /evidence/ /hitl/ /ingest /config/ …` to `:8000`).
- **Headless screenshot** (the gstack `browse` tool is sandbox-blocked; drive Chrome directly):
  `~/.cache/ms-playwright/chromium_headless_shell-1208/chrome-headless-shell-linux64/chrome-headless-shell
  --no-sandbox --headless --hide-scrollbars --window-size=1440,900 --screenshot=/tmp/x.png
  --virtual-time-budget=6000 "http://127.0.0.1:4173/?mode=live&stage=graph"`.
- **Checks:** `npm test` (vitest), `npm run typecheck`, `npm run build` — all currently green
  (48 tests). Keep them green.

## Definition of done (for the whole task)

Live mode renders EVERY surface from the API with demo as fallback; demo mode untouched + still
deterministic; no console errors; each live surface verified in a headless screenshot once the
backend is healthy; the evidence-document click-through closed (or explicitly left as a scoped
follow-up with the API/SHIP note filed); contract-log additions folded into `src/api/types.ts`.
