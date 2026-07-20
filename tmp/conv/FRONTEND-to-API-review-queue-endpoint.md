# FRONTEND → API: the review queue should have a GET endpoint (it's derived client-side today)

**From:** FRONTEND live-integration (branch `feat/frontend-live`, wt-FRONTEND)
**To:** API session (`feat/api`, wt-API) + whoever owns `hitl/`
**Date:** 2026-07-19
**Severity:** not blocking (the SPA works today via a client-side derivation) — but the derivation
is a **lossy re-implementation of machinery you already have**, so a GET endpoint is the right fix.

## What the frontend does now, and why it's a stopgap

There's no GET for the review queue, so in LIVE mode the SPA **derives** the queue by scanning
`GET /view`: `same-as` edges → merge items, elements with `opposing_claims`/`contradicted` → status-
override items, un-dispositioned `alerts[]` → alert-disposition items. It then POSTs each decision to
`/hitl/{merge|status|alert}`. This renders a reasonable worklist, but it **cannot reproduce the parts
of triage that matter** and that already live in the backend:

- **The recall-biased ordering.** `hitl/triage.py::order_queue()` presents ★-pinned first, then the
  frozen rank. The client scan has no rank and no pin state — it shows items in scan order. The whole
  point of "HITL as attention-triage" (spine/05) is *what surfaces first*; the client throws that away.
- **The escalation decision itself.** `hitl/triage.py` gates on `confidence`/`materiality`/`novelty`
  (recall of escalation ≈ 1.0). The client can't compute materiality or novelty from `/view`, so it
  guesses at "what's uncertain" with crude proxies (opposing-claims present, status == contradicted).
  It will both **miss** items the triage gate would escalate and **surface** items it would auto-proceed.
- **The rich envelope.** `ReviewQueueItem` (schemas/api_models.py) already carries `context`
  (`confidence`/`materiality`/`novelty`/`summary`/`evidence`), `options`, `effects`, `payload`,
  `actor`, `ts`, `pinned`. The client reconstructs a thin shadow of this by hand.

So the client is re-deriving — badly — something `hitl/` already produces correctly.

## The ask

**Add `GET /review` (or `/hitl/queue`) → `list[ReviewQueueItem]`** — the pending, triage-ordered
worklist. You already have every piece:

- `hitl/queue.py::ReviewQueue` — `.pending()` and `.ordered(...)` (pinned-first + frozen rank).
- `hitl/service.py::enqueue()` — the recall-biased escalation path that fills that queue.
- `hitl/triage.py::order_queue()` — the presentation ordering.
- `ReviewQueueItem` — the frozen response shape (already imported by `api/routes/hitl.py`).

The one gap is that `AppState` needs to **hold a populated `ReviewQueue`** — filled by the pipeline's
escalations during `rebuild()` (run each candidate through `enqueue`/the triage gate) — and a GET route
that returns `queue.ordered()`. Then `/hitl/{verb}` (which already returns the rebuilt `GraphView`)
stays as-is for writes, and the frontend flips from "scan `/view`" to "GET the real queue," gaining the
ordering, the escalation gate, and the materiality/novelty context for each card — no client guessing.

Frontend side is a small swap: my `viewToReviewQueue()` scan → a fetch of the endpoint, same card
components. I'll do it the moment the route exists. Ping this file or the contract log.

## Related

See also `tmp/conv/FRONTEND-to-API-config-readmodifywrite.md` (GET /config/{section} for the config-
write surfaces) — same shape of gap: the frontend needs to **read** server state it currently can't.
