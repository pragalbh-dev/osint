# MONITOR — safe-bet observable: "new procurement signal" (relocation-independent demo insurance)

**Author:** orchestrator (Pragalbh) · **Date:** 2026-07-20
**For:** MONITOR agent (primary), DATA-C/EVAL (staging), FRONTEND (feed wiring)
**Status:** proposed — a fallback demo beat so "observables work" does NOT ride on the Phase-4
relocation chain landing. Additive config only; touches nothing the relocation beat touches.

---

## Why this exists

The flagship tripwire `obs-basing-relocation` (Rawalpindi → Rahwali) sits on top of the entire
Phase-4 fix chain: INGEST occupancy lane (§2.3), the `edge_instance` key rewrite (§2.1), SCORE's
derived-supersede floor + deception gate, the derivation proposer (D-P4.3), the `match_on` grouping
fix (MON-3), and the temporal-axis rework (MON-2). If any link slips, the demo has **no** working
observable — because the two seeded secondaries are both inert on the real corpus:

- `obs-followon-interceptor-order` (new_edge on `replenishes`) — **0 `replenishes` edges, 0
  `interceptor_stockpile` nodes** in the rebuilt view (SC-4b: D-2.7's sustainment minting never
  landed). Never fires.
- `obs-spares-tender-probable-induction` (`on: new_claim`) — compiles to **arm-only** (a claim lives
  in the evidence log, not the rebuilt view). Cannot fire from a view delta by design.

So today, if relocation slips, we demo the observable panel with nothing behind it.

This doc defines a **third observable that fires on the single most reliable thing the pipeline
does** — ingest a document, a new node appears in the view — and rides on **none** of the broken
machinery.

---

## The observable

**Analyst meaning:** "A new procurement / import event has entered the HQ-9/P supply-chain graph."
This is a genuine OSINT monitoring beat (new customs transaction touching the target chain), not a
demo prop.

Add to `config/observables.yaml` (one entry, no code):

```yaml
  - observable_id: obs-new-procurement-signal
    subject: lens-hq9p-pk
    trigger:
      "on": new_node
      node_type: contract_import_event
    severity: notify
    disposition: [real, noise, needs-more]
```

**Compiles to** `EXISTS / node / type_filter=contract_import_event` (`compile_trigger`, the
`on in {new_edge,new_node}` branch). The `_exists` detector keys on **node id**, never on
`edge_instance` — so it is completely outside the §2.1 defect that kills the crossing detector.

**Optional companion** (edge-level view of the same event, if you'd rather key on the relationship):
`on: new_edge`, `edge_type: imported-by`. Pick one to avoid double-counting; `new_node` is cleaner
because the event node is the thing an analyst wants to click.

### Why it fires, verified against the real view

`view_full.json` (real extracted bundles) has **5 `contract_import_event` nodes**, backed by real
claims:

| event | source claim | doc |
|---|---|---|
| KPQA-HC-2020-118834 / -118835 / -119011 | `d05-customs-manifest-row{12,35,68}` | **d05** (customs BoL — the signal) |
| AHQ/AD-PROC/[REDACTED]/2023 | `d06-spares-tender-l1` | d06 |
| FD-2000/HQ-9 family | `d03-quwa-analysis-l8` | d03 |

Plus 7 `imported-by` and 5 `exported-by` edges. The type is **live and populated** — the opposite of
the two seeded secondaries.

---

## Why it's the safe bet (dependency contrast)

| Needs… | Relocation beat | **This beat** |
|---|---|---|
| INGEST occupancy lane on `ImageryGeoint` (§2.3) | ✅ required | ❌ no |
| `edge_instance` key rewrite (§2.1, two producers) | ✅ required | ❌ no (node-id keyed) |
| SCORE derived-supersede floor + deception gate | ✅ required | ❌ no |
| derivation proposer (D-P4.3) | ✅ required | ❌ no |
| `match_on` crossing-group fix (MON-3) | ✅ required | ❌ no (EXISTS, not crossing) |
| temporal-axis rework (MON-2) | ✅ required | ❌ no |
| **ingest a doc → a new node appears** | ✅ | ✅ **← the only thing it needs** |

It also **self-scopes**: every `contract_import_event` is by definition a supply-chain event, so even
if MON-1's scope resolution still degrades to unscoped (lens anchors not resolving), the tripwire
watches exactly the right thing anyway. No dependency on the AR-2 anchor resolver landing.

---

## The bonus: it demonstrates the SAME grain-from-chaff triage — independently

The corpus already ships the chaff to prove credibility on this beat, with **zero** new data work:

- **Fires on** d05 — a BoL where the consignee is a **front company (Shell / D7 deception)** that only
  reaches HT-233 by **relational** (not string) resolution. Firing on it shows the tripwire follows
  resolved identity, not surface text.
- **Stays silent on** the planted customs distractors:
  - `cd04` — civilian electronics, **same HS 8526** as d05 (HS-code collision must NOT pull it in).
  - `cs03` — a **2017** shipment (stale → not a current supply signal).
  - `cd18` — a name-similar freight forwarder (keep-separate).

So the fallback isn't a weaker story — it's the **same** "finding the grain in the chaff" flex the
brief grades, running on a robust mechanism.

---

## Staging (DATA-C / EVAL)

Uses the **same staged-live-ingest harness** the relocation beat needs (D-P4.5 — "driven live by an
ingest, not a scripted reveal"), just with a customs doc instead of the imagery doc:

1. **Baseline view** = corpus with **d05 held back** (and hold cd04 back too, for the silence demo).
2. **Arm** the observable → back-scan (`arm()` runs the EXISTS detector against the current view)
   reports the procurement events already present → proves it's real, not a mock.
3. **Live-ingest d05** → `rebuild()` → `evaluate(prev, new)` → the new `contract_import_event`
   node(s) fire as `notify` alerts. ("Three new import line-items just landed in the HQ-9/P chain.")
4. **Live-ingest cd04** → tripwire **stays silent** (HS-collision distractor never resolves into the
   lane). This is the credibility half.
5. Disposition (`real / noise / needs-more`) routes to the adjudication service like any alert.

If you'd rather not perturb the frozen scenario, an alternative is a fresh synthetic-from-real BoL row
as the "new arrival" — but that's a DATA-C corpus change; the held-back-d05 path needs **no** data
edits and is the recommended default.

---

## Two small dependencies — both independent of relocation, both needed for ANY observable demo

These are the *only* things standing between this and a visible demo. Neither touches the relocation
chain; both are already scoped as Phase-4 MONITOR/FRONTEND items.

- **MON-5 (frontend reads the live alert feed).** `WatchView.tsx` / `AlertCard.tsx` currently render
  frozen demo constants and hardcode the "armed" badge; the feed is already typed and already on
  `GET /view`. Until this lands, **no** observable — relocation or this one — shows live in the UI.
  So it's not extra risk; it's shared risk you were carrying anyway, now on a much smaller surface.
- **MON-4 (alert provenance).** Alerts carry no claim ids / doc refs yet. For one-click traceability
  the alert should link to the backing claim (here: `d05-customs-manifest-row68`). Small, benefits
  every observable equally. Nice-to-have; the alert subject already carries the resolved instance, so
  the beat is demonstrable without it.

---

## Honest boundary (for the design note)

This beat proves **arrival monitoring** — a new material fact entering the graph trips a
declarative, config-defined, lens-scoped tripwire that an analyst dispositions. It does **not** prove
**state-change** monitoring (a fact *changing over time*) — that's the relocation beat, and it stays
the flagship. Framing for the call: *"observables are declarative and live — here's the robust
arrival case on the supply chain today; the relocation state-change beat is the same machinery on a
harder temporal question."* If relocation lands, this becomes the warm-up; if it slips, this is the
beat. Either way the observable panel is never empty.

---

## Acceptance

- `obs-new-procurement-signal` in `config/observables.yaml`; `explain()` reports `mode: exists`,
  `element_kind: node`, `fires_from_view_delta: true`.
- Arm-time back-scan returns the existing procurement events (≥1).
- Staged ingest of d05 → ≥1 `notify` alert whose subject is the new `contract_import_event`.
- Staged ingest of cd04 → **no** alert.
- Frontend WatchView renders the fired alert from the live feed (MON-5).
- No change to any file the relocation beat depends on (INGEST lanes, `edge_instance`, supersede,
  crossing detector, temporal axis).
