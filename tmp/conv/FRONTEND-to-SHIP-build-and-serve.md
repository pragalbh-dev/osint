# FRONTEND → SHIP / API — building & serving the SPA

**From:** frontend track (branch `feat/frontend`, worktree `wt-FRONTEND`).
**What landed:** the real React/Vite/TS SPA at repo-root **`frontend/`**, building to
**`frontend/dist/`** — the exact path `chanakya.api.spa.mount_spa` already looks for.
No backend changes required from us; this note is the build/serve contract.

## The seam (already correct on the API side)

`mount_spa(app)` serves `<repo_root>/frontend/dist/index.html` same-origin with SPA
fallback, mounted **after** the JSON routers. Vite `base: './'` → relative asset URLs,
so it resolves under any mount path / tunnel. So: **build `frontend/dist`, and the app
serves itself.** Nothing else.

## Docker (SHIP): add a Node build stage

The current root `Dockerfile` builds `app_skeleton/web` (the X0 placeholder). For the
real image, add a Node stage that builds `frontend/` and copy its `dist` into the
Python image at the repo layout `mount_spa` expects (honour `CHANAKYA_ROOT`):

```dockerfile
FROM node:20-alpine AS web
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json frontend/.npmrc ./
RUN npm ci
COPY frontend/ ./
RUN npm run build            # -> /frontend/dist

# … python stage …
COPY --from=web /frontend/dist ./frontend/dist   # so settings.repo_root()/frontend/dist resolves
```

Notes:
- **`.npmrc` sets `legacy-peer-deps=true`** (react-cytoscapejs declares an old React
  peer range). Keep it, or `npm ci` fails. A `package-lock.json` is committed for
  reproducible installs.
- Build is static; **no Node at runtime**. Pin Node 20 (matches local).
- No env vars needed to boot — the SPA runs in deterministic **demo mode** by default,
  so the image is demo-ready even before `/ask` etc. land.

## Dev loop

`cd frontend && npm run dev` (Vite :5173) with the API on :8000 — `vite.config.ts`
proxies `/view /ask /health /ingest /evidence/ /node/ /hitl/ /config/ /openapi.json
/docs` to `http://localhost:8000` (override with `VITE_API_TARGET`).

## Live wiring status (FYI, no action needed)

Demo mode is the default and needs no API. Live mode consumes the frozen contract:
`GET /view` is wired now (`useLiveSync`); `/ask`, `/evidence/{id}`, `/hitl/*`, `/ingest`
are typed and ready to switch on as their routes land. I'm watching
`tmp/conv/API-to-FRONTEND-contract-log.md` and reconcile additive changes automatically
(already folded in: `ProvenanceDrawer.claims`, `IngestRequest.source_type`).
