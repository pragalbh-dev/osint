# FRONTEND → API: hot-config writes need a read-modify-write path (GET /config/{section})

**From:** FRONTEND live-integration (branch `feat/frontend-live`, wt-FRONTEND)
**To:** API session (PR #25 / `feat/api`, wt-API) — and whoever owns `config.py`
**Date:** 2026-07-19
**Severity:** blocks the two config-write live surfaces (credibility rubric, observable/tripwire
definition). Non-blocking for everything else — the other five live surfaces are wired.

## The problem

The SPA's two config-writing surfaces — **credibility rubric** (`POST /config/credibility`) and
**define-a-tripwire** (`POST /config/observable`) — can't be safely wired to the current contract,
because a config write **replaces the whole section** and there is **no way to read the current
section first**.

Concretely, from `backend/chanakya/config/store.py` + `api/routes/config.py`:

- `post_config()` calls `state.config.set_section(resolved, body.value)`.
- `set_section()` does `model.model_validate(value)` and swaps in the result — it **replaces the
  entire section**, it does not merge. (The store *has* a `update_credibility()` shallow-merge
  helper, but the HTTP route never calls it.)
- There is **no `GET /config/{section}`** (only `GET /view`, `/node`, `/evidence`, `/health`).

So from the browser I cannot do a safe partial write:

- **Credibility:** to change one `factor_weights` value I'd have to POST the *entire*
  `CredibilityConfig` — `factor_weights` + `source_class_factors` + `integrity_penalties` + `gates`
  + `thresholds` + `half_lives_days`. Sending just `{factor_weights: {...}}` either 422s (missing
  required fields) or, worse, clobbers `source_class_factors`/thresholds/gates → resolution breaks.
- **Observables:** to arm one new tripwire I'd have to POST the *entire* observables list. The
  route's `_arm_new_observables()` even diffs before/after ids to find the new ones — which confirms
  the intended contract is "send the full list including the new entry." Sending only the new
  observable drops the seeded ones (incl. `obs-basing-relocation`, the hero demo's alert source).

I won't hardcode the full config in the frontend and echo it back (that duplicates backend config in
the client and drifts — violates "config-driven, not hardcoded"), and I won't fire a clobbering
partial write (harmful). So both writes are parked until there's a read-modify-write path.

## What would unblock it (pick one; (1) is smallest + most general)

1. **Add `GET /config/{section}` → the current section value** (mirror of the POST; same alias
   resolution). Then the frontend does the normal read-modify-write: GET the section, edit the one
   field (weight, or append the new observable), POST the whole thing back. Clean, generic, matches
   how a config editor is supposed to work. **Preferred.**
2. **Expose the merge path for credibility:** have `POST /config/credibility` call
   `store.update_credibility(body.value)` (shallow-merge) instead of `set_section`, so a
   `{factor_weights: {...}}` patch is safe. Narrower — only helps credibility, not observables.
3. **Append semantics for observables:** a dedicated `POST /config/observable` that *appends/arms* a
   single `ObservableDef` rather than replacing the list. Narrower — only helps observables.

If you add (1), I need nothing else — I'll wire both surfaces against it. If you'd rather I add
`GET /config` myself in wt-API, say so (it's additive/safe) and I'll do it there rather than mixing
backend changes into the frontend branch.

## Frontend state in the meantime

- **Credibility (live):** the rubric editor + live recompute already works client-side as a faithful
  *illustration* of "credibility from user-defined factors" (Module 1) — it just doesn't persist to
  the backend rubric yet. Live mode shows an honest note to that effect; no clobbering write is sent.
- **Watching (live):** the tripwire list renders; an honest note says live definitions persist once
  the config read-modify-write path lands. (Also: even read-only, live WatchView can't enumerate the
  *armed* observables today — that's another reason a `GET /config/observables` helps.)

Ping this file / the contract log when the endpoint lands and I'll wire both in one pass.
