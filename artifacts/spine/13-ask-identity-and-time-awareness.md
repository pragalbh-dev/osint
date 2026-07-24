# ASK identity- & time-awareness — implementation plan (agent-side)

**Status:** plan, not built. Companion to `09-retrieval-and-tools.md` (the ASK agent's tool surface) and to
the resolution redesign (`10-*` decisions, `11-*` build sequence, `12-*` data-refresh ledger). This doc is
the *agent-side* consequence of that redesign: the redesign changed the **graph the ASK agent reads**, and
the agent was deliberately not touched. This plan closes that gap.

**Where it lives.** Worktree `wt-ASK-IDENTITY`, branch `feat/ask-identity-aware`, branched off
`design/resolution-redesign` (so it inherits the whole redesign — code, tests, docs). Frontend/view
surfacing and the demo corpus/answer-key are handled **in parallel by other hands**; this plan is the agent
only. Every load-bearing claim below was verified against the branch code this session (working-principle
#6/#7), with `file:line` recorded inline.

---

## 0. North star — the one shift, stated the way the user framed it

The redesign turns **identity into a graded, evidence-backed assessment** (`confirmed` / `probable` /
`possible`), the same discipline the system already applies to facts. The ASK agent must extend its honesty
from facts to identity — **but its reasoning currency stays claim-assertion confidence** (the axis it works
at today). Identity status is *not* a second thing the agent computes a finding on; it is **context that
governs how the agent combines evidence across two clusters that might be one entity**:

- **confirmed** same-as → treat as one entity; facts pool; the timeline settles recency *within* the node.
- **probable** same-as → may say "likely the same," but each fact stays attributed to its own cluster; a
  finding must not *depend* on them being one. Agreeing facts corroborate; differing facts → pick the more
  recent/credible **or** present both — always traced.
- **possible / no edge** → two entities; if both are relevant, **present both with honest tracing** (this is
  the honest default; the "possible" link is only a hint they *might* be one).
- **distinct-from** (walled) → genuinely different; **never conflate**.

The **timeline** is the tie-breaker *within* pooled facts — "current value Y as of 2023, previously X in
2019: an *update*, not a contradiction." The universal fallback everywhere is **present both, let the
analyst reason** — the non-negotiable, applied to identity and time. **The agent never fabricates an
identity**: asserting a probable/possible merge as one confirmed entity is the fact-level disqualifier,
committed at the identity layer.

**Two hard constraints this plan never crosses:**
- **G5 — the two scores are never blended.** Identity confidence (`merge_confidence`) is surfaced as its
  *own labelled axis*, never mixed into a claim's truth confidence.
- **Determinism — the LLM plans, the tools compute.** The agent never judges recency or identity "in its
  head"; the tools hand it a *pre-classified* timeline and a *pre-labelled* identity status. It reports; it
  does not adjudicate.

All changes are **query-time (agent layer)**. Nothing here touches `rebuild()`, so gates G1/G2 (rebuild
purity, `/view` golden byte-stability) are untouched by construction.

---

## 1. What already exists to build on (verified) — so the plan isn't hand-wavy

| Capability we need | What's already there (verified) | What's genuinely new (agent-side) |
|---|---|---|
| **Probable identity links, with the "why"** | `view/pipeline.py:215-262` renders `partition.candidates` as `EdgeView(type="same-as")` carrying `merge_confidence`, `claim_ids`, `attrs.merge_band="candidate"`, and `attrs.identity_ledger` (the merge-corroboration reasons). | `agent/tools.py` `_edge_brief` **strips** all of it — the agent sees only "a same-as edge exists." Un-strip + surface identity status + the ledger. |
| **Confirmed merges** | Collapsed to one node; `merge_confidence`/`breakdown` stamped on `node.attrs["resolved_from"]` (`pipeline.py:184-212`). Leaks uncurated via `get_node`'s raw-attrs passthrough; unnamed in the prompt. | Curate it: "this node is a confirmed merge of N mentions — here is the identity evidence," as a first-class field, not a raw-dict leak. |
| **Identity status axis** | `Partition.identity_status(a,b) -> confirmed|probable|possible|None` (`schemas/stage_io.py:101-117`), the authoritative axis Stage 3C/4 consume. | No **labelled** identity-status field reaches the agent (the view distinguishes tiers only by edge presence + `merge_band`). Surface a clean label. |
| **Edge timeline + verdict** | `view/supersede.py:62-161` writes `ordered`/`contradiction`/`candidate_supersede`/`pending_*` verdicts onto `EdgeView.attrs`; `EdgeView.time_interval` carries the validity interval. | `_edge_brief` strips both. Surface the verdict + interval on path hops, neighbours, and edge evidence. |
| **Attribute timeline** | `NodeView.attr_history[attr]` on the wire — raw, oldest→newest `AttrValueClaim`s (`value, claim_id, event_time, report_time, valid_from, valid_until`); **sorted only, no verdict** (`pipeline.py:267-294,359`). | Surface it on `get_node`/`query_graph`, **and** compute the update-vs-contradiction verdict at query time by reusing the succession classifier. |
| **Succession classifier** | `resolve/succession.py:109-144` `classify_succession(list[AttrClaim]) -> SuccessionResult(status ∈ {SINGLE,ORDERED,CONTRADICTION,UNORDERABLE}, ordered, current)`. Pure, offline, rebuild-safe. Today called only by resolver scoring. | A thin adapter (view `AttrValueClaim` → the classifier's input) invoked **at the tool layer** so the agent gets the verdict without any rebuild/view change. |
| **Coverage report** | `GET /coverage` → `IdentityCoverage` (overall + `by_type` confirmed/probable/possible + `collection_gaps` + `policy`). Pure, keyless (`view/coverage.py`, `api/routes/coverage.py`). | No agent tool reads it. Add one so "what don't we know / what's unresolved" is answerable. |
| **Identity bridge in the validator** | `agent/validate.py` `_judge_entails` bridges raw-surface ↔ resolved-entity so an alias isn't flagged as a mismatch (PR #44). | Make it **status-gated**: auto-bridge only across `confirmed`; a sentence conflating a `probable`/`possible` pair must be **caught**, not waved through. |
| **Honest refusal / present-both machinery** | `check_sufficiency`, the `query_graph` `indeterminate` partition, `assemble.py` refusals, `KnownGap`. The "present both, insufficient" surfaces already exist. | Point them at identity contradictions and unearned merges too; render identity-hedged answers. |

Two invariants hold throughout: **query-time only** (no rebuild touch) and **G5** (identity axis never
blended into truth). Both are load-bearing and constrain every stage.

---

## 2. Stages (dependency-ordered, smallest verifiable increment)

Order encodes leverage + risk: **A and B are live on the wire today, additive, low-risk → first and
demonstrable immediately. C is target-first (dormant on the demo until the data pass lands the B1/B2/B5/R
cards) but has no external dependency. D guards C.**

### Stage A — Attribute value-history awareness *(live now)*
*Scope corrected (see §6, decision S-1): this is about `#63`'s genuinely-new **attribute** value-history, not
the relocation beat. The relocation Rawalpindi→Rahwali is detected by the **monitor/tripwire** (a graph-diff
over states as evidence arrives) and rides on the pre-`#63` edge-supersede "relocation trick" — it is not an
ASK deliverable and not `#63`'s time-work. The cross-cluster **recency tie-breaker** moves to Stage C (its
home is identity-combination).*
- **A1 (attribute timelines).** Surface `NodeView.attr_history` on `get_node`/`query_graph`, and attach a
  query-time **verdict** via a thin adapter over `classify_succession` (SINGLE/ORDERED/CONTRADICTION/
  UNORDERABLE). The tool hands the agent the classified series; the agent never orders it itself. Covers the
  Card B4 case (a perishable attribute asserted at different times = update; at the same time = contradiction).
- **A2 (prompt).** A short block: read the timeline; **an update is not a contradiction**; on a genuine
  same-time contradiction (`CONTRADICTION`/`UNORDERABLE`) present both or return insufficient — never
  silently pick; each value cites its own claim.
- **A3 (assemble).** Timeline-aware sentences with **per-value** citations (current value + "previously …",
  or "sources disagree: …") built deterministically from the classified series.
- **A4 (edge validity, minor).** Optionally surface `EdgeView.time_interval` + the pre-existing
  `view/supersede` verdict through `_edge_brief`, so a "where is it based *now* vs before" answer can read
  the edge's own timeline. A reporting nicety, explicitly **distinct** from the monitor's relocation beat.

### Stage B — Coverage awareness *(live now)*
- **B1 (tool).** `graph_coverage` reads the `/coverage` summary (overall counts, `by_type`,
  `collection_gaps`, `policy`).
- **B2 (prompt).** For "what don't we know / what's unresolved / where are the collection gaps" questions,
  call it; feed the honest gap surface (ties into the existing `KnownGap`/insufficiency language).
- **B3 (assemble).** Render a coverage answer (and let a coverage gap strengthen an insufficiency refusal).

### Stage C — Identity-status awareness *(target-first; dormant until the data pass)*
- **C1 (status field — normalized across representations).** Surface identity status as its **own labelled
  axis** (`confirmed`/`probable`/`possible`), never blended into truth confidence (G5). Key point (decision
  S-2): the tools **key on the status, not the view representation.** Confirmed today = one collapsed node
  carrying `resolved_from`; confirmed *later* (if the view retains the audit edge) = two nodes + a confirmed
  same-as edge; probable = two nodes + a candidate edge; possible = coverage-only. The tool layer maps all of
  these to one uniform label, so the agent reasons identically whichever shape the view chooses — my agent
  work is decoupled from the parallel view work.
- **C2 (the "why").** Surface the merge-corroboration reasons — `identity_ledger` on candidate edges,
  `resolved_from` on confirmed nodes — as curated provenance, analogous to `get_evidence` for facts.
  *(Open decision D-1: extend `get_evidence` to same-as edges vs. a dedicated `graph_explain_identity`.)*
- **C3 (see both clusters + their onward edges).** Keep `find_paths`/domain traversal **excluding** the
  resolution lane (so supply/chokepoint paths never route *through* identity — decision S-3). Instead, at a
  node on the path, surface its candidate-identity **siblings' onward edges**, each tagged with the sibling
  cluster, the identity status of the link, and the edge's timeline verdict. This is the mechanism that makes
  the fragmented-trace fork (below) a set of **tool-computed facts** the agent reasons over, not a guess.
  *(Open decision D-3.)*
- **C4 (prompt — combination + tie-breaker + fragmented trace).** The four-state combination discipline
  (confirmed=pool; probable=name-but-don't-rest, present both/pick recent, traced; possible/none=present both;
  distinct-from=never conflate); reasoning stays at claim confidence. Includes the **recency tie-breaker**
  (moved here from Stage A): when facts pool across a merge, an *ordered* time difference is an update (report
  current + history); a *same-time* clash is a contradiction (present both). And the **fragmented-trace
  handling** (decision S-4, §6): how a trace continues when it meets two unmerged clusters mid-path.
- **C5 (assemble).** Identity-hedged rendering: "A and B — assessed *probably* the same unit — …", present
  both branches when the bridge won't bear the weight, and route a broken-by-fragmentation trace to a
  first-class insufficiency that names *"identity not confirmed"* as the gap (feeding Stage B's coverage
  surface). The identity assessment itself stays one-click traceable to its ledger.

### Stage D — Validator status-gating *(guards C)*
- **D1.** Make the identity bridge in `validate.py` status-aware: auto-bridge only across `confirmed`
  identity; a sentence that attributes cluster-A's fact to a merely-`probable`/`possible` cluster-B is a
  conflation → caught. A legitimate *present-both* answer (each sentence cited by its own cluster's claims)
  must still pass. This *enforces* §0's behavior even when the planner slips.

---

## 3. Method (three surfaces, per working-principles #2)

For each sub-stage the orchestrator freezes the contract, then: a **corpus-blind code implementer** writes
the change (thresholds/labels on general principle, never having booted the corpus); an **independent test
hand** writes validation from *this doc / the data-pass card*, not from the code; **fixtures** are authored
independently. The orchestrator integrates, measures, and commits each sub-stage as a bisectable commit
(human author, no AI trailer).

- **Primary defence is corpus-independent unit tests** — the identity machinery is dormant on the demo
  corpus (partition byte-unchanged; `probable`/`possible` empty until the data pass), so correctness must
  not depend on corpus data. Fixtures mirror the data-pass cards: a walled distinct pair (B1), a `probable`
  candidate carrying a conflict flag (B2/B5), a `confirmed` merge (B5 durable), an `ordered` attribute
  series and a same-time `contradiction` (B4), an edge supersession (R).
- **Predict-then-verify** any frozen-fixture movement. Expectation: **none** for these query-time changes —
  the `/view` golden is unaffected (we don't touch rebuild). Watch the agent-layer goldens (`test_ask`,
  `test_tools`, `test_tool_specs`) and treat any *unpredicted* move as a regression.
- **Keyless honesty preserved**: the keyless path still returns a first-class capability refusal, never a
  fabricated identity/timeline answer.

---

## 4. Open decisions (recommendation given; proceed unless overridden)

1. **The identity "why" surface (C2).** *Recommend:* extend `get_evidence` to accept a same-as edge and
   return its identity ledger — one provenance door for both facts and identity; the agent already knows to
   call it. (Alt: a separate `graph_explain_identity` tool — more discoverable but one more primitive.)
2. **Number vs. label (C1).** *Recommend:* surface identity as the **label** axis (`confirmed`/`probable`/
   `possible`) plus the ledger reasons; keep the raw `merge_confidence` **number off the model**, consistent
   with `graph_analyze`'s "a numeric confidence is never returned to the model" invariant. The number stays
   available for the UI/audit layer.
3. **Resolution-lane traversal (C3).** *Recommend:* keep `find_paths`/domain traversal excluding same-as
   (identity edges must never appear inside a supply/chokepoint trace), and instead surface identity links on
   node lookups / a dedicated affordance — so the agent can *reason about* identity without *walking through*
   it.

---

## 5. Sequencing & dependencies

- **A, B** — independent of each other and of the data pass; live on the wire; do first (immediate,
  low-risk, demonstrable).
- **C** — no external/view dependency (probable edges already rendered), but target-first: visibly changes
  demo answers only once the data pass lands B1/B2/B5/R. Build to target; verify on corpus-independent
  fixtures now.
- **D** — with/after C (it guards C's new bridging).
- **Out of scope (other hands):** rendering the `possible` tier as per-node edges (view/frontend — the
  present-both default covers it without this); the demo corpus/answer-key that makes C non-dormant (data
  pass, in flight).

---

## 6. Decisions & the scenarios that motivated them

Recorded pre-implementation so the independent test hand asserts *behaviour*, not code. Each is a decision +
the concrete scenario that forced it.

- **S-1 — Stage A is attribute value-history, not the relocation beat.** *Scenario:* "isn't the
  Rawalpindi→Rahwali relocation the time story?" *Decision:* No. The relocation is detected by the
  **monitor/tripwire** as a graph-diff over states, and its edge-supersede mechanism **predates `#63`**;
  `#63`'s genuinely-new time-work is the **attribute** value-history + the update-vs-contradiction verdict.
  ASK's time job is (a) reporting an attribute that changed, and (b) being the **recency tie-breaker** when
  facts pool across a possibly-same pair — and (b) belongs in Stage C, not A.

- **S-2 — The agent keys on identity *status*, not on view *representation*.** *Scenario:* disagreement over
  whether a confirmed merge is one collapsed node or two nodes joined by a confirmed same-as edge. *Verified
  fact (branch code):* today confirmed **collapses to one node** with the merge ledger stamped as
  `resolved_from`; the retained-confirmed-edge is the redesign's *design intent* but is **deferred**.
  *Decision:* the tool layer normalizes collapsed-node / candidate-edge / coverage-only into one status
  label; the agent's rule is `confirmed → pool regardless of shape`. This decouples the agent from the
  parallel view work — correct whichever representation the view lands on.

- **S-3 — The pathfinder never walks the resolution lane.** *Scenario:* a supply/chokepoint trace passing a
  unit. *Decision:* domain traversal is built only from real-world edges; a same-as/distinct-from edge is
  bookkeeping, never a hop. Two failures this prevents: a **nonsense hop** ("…supplied-to → *is-the-same-as*
  → …") and, worse, **silent laundering** of an unconfirmed merge into a domain finding inside a path. The
  agent still *reasons about* identity via node/identity lookups — it just never *routes through* it. Keeping
  same-as out is precisely what turns a mid-path fragmentation into a **visible, governable fork** (S-4)
  instead of a silent bridge.

- **S-4 — Fragmented-trace handling (two unmerged clusters mid-path).** *Scenario:* a trace reaches a unit
  represented as two clusters whose same-as is unconfirmed (confirmed would already pool — S-2). *Governing
  rule:* never silently cross an unconfirmed identity; what the agent may *conclude* from a bridge is capped
  by status; the fallback is present-both / insufficient.
  - **Case 1 — both clusters carry the next hop.** Same hop → they corroborate (trace continues; the shared
    neighbour even strengthens the identity). Different hop → the recency tie-breaker: *ordered* in time =
    update (report current + history); *same-time* = contradiction (present both). Because identity is only
    probable, keep the hedge and don't let a load-bearing finding rest on the bridge alone.
  - **Case 2 — only one cluster carries the next hop (asymmetric).** **probable** → continue *conditionally
    and visibly* ("on the hypothesis these are the same unit — probable, not confirmed — the chain reaches
    Z"), flagged, guardrail-backstopped. **possible / no edge** → the bridge isn't earned; the trace
    **breaks at the fragmentation** and returns insufficient, naming *"the two profiles are not confirmed the
    same unit"* as the missing piece — which is a **collection gap / next-coverage task**, not a dead end.
  - *Insight:* today a fragmented unit is a **silent false dead-end**; identity-awareness turns it into either
    an honest **recovered** trace (hedged) or an honest **tasked gap**. The probable/possible tier is what
    *enables* the recovery — it is a capability, not merely a caveat.

- **S-5 — Stage D guards the conclusion, it doesn't leash the reasoning.** *Scenario:* "does the guardrail
  stop the agent presenting a chosen/both answer over a probable merge?" *Decision:* No. It operates on the
  **final sentences + their citations** and catches exactly one shape — attributing cluster-A's fact to
  cluster-B as flat fact when A≡B is only probable/possible (the bridge auto-grants only across *confirmed*).
  A present-both answer (each clause cited by its own cluster) and a reasoned-choice-with-hedge both **pass**
  — and "a legitimate present-both answer must pass" is an explicit test the guardrail has to satisfy, so we
  prove it doesn't over-block.

---

## 7. Delivered (2026-07-24)

Built on `feat/ask-identity-aware` (off `design/resolution-redesign`), three-hands per §3, corpus-independent
unit tests, each stage a bisectable commit. **Full backend suite: 1067 passed, 8 skipped, 3 xfailed, 0
failures** — the 3 xfails are pre-existing and unrelated (the two golden-`expected_view.json` regenerations
pending the data pass, + the known based-at supersede refinement); this work introduced none. All changes are
**query-time / agent-layer** — `rebuild()` is untouched, so G1/G2 (rebuild purity, drawn-view golden) hold.

- **A — time.** A1: `get_node.timeline` (classified by reusing `resolve/succession.classify_succession`) +
  `_node_brief.contested_attrs`. A2+A3: prompt block + `_from_get_node` timeline rendering (update ≠
  contradiction; genuine clash → present both). **A4 (edge validity) DEFERRED** — minor; relocation is the
  monitor's graph-diff, not ASK's (decision S-1).
- **B — coverage.** B1: `graph_coverage` tool; the summary is computed once at the `/ask` route (the only
  place holding the logs) exactly as `GET /coverage` does, and threaded to `ToolContext`. B3: `_from_coverage`
  builder + `COVERAGE_PREFIX` full-skip citation exemption (a derived aggregate, not a world-claim).
- **C — identity.** C1: `agent/identity.py` + a curated `identity` field on `get_node`/`_edge_brief`/
  `get_evidence` — a **label + corroboration-signal names, never a number** (G5/D-2); the `resolved_from`
  float leak is closed. **C3 FOLDED into C4** as prompt discipline (no dedicated fragmented-expand tool — the
  pieces already exist via C1's `probable_links` + `neighbors`; honesty lives in C4+D; building dormant recall
  machinery was not warranted). C4+C5: identity prompt block (two-axis discipline, four-state combination,
  fragmented-trace handling) + `Identity:` rendering + its full-skip exemption.
- **D — the guard, reframed by adversarial analysis.** The assembler + entailment validator were confirmed
  **sound** (the three hypothesised laundering vectors — distinct-from/probable name-collision, and the coarse
  bridge — are all blocked: confirmed merges collapse to one node; probable/possible/distinct stay separate
  nodes; `find_paths` excludes the resolution lanes; the deterministic checks fail closed). The **real** hole
  was one layer up: **`_reachable`** (the anchored pool behind `query_graph` and the `graph_analyze`
  analyses) walked *all* incident edges, so an anchored analysis could reach across a `distinct-from` wall (or
  an unconfirmed `same-as`) and nominate a walled sibling's component as the subject's critical chokepoint —
  and pass validation, because the `Chokepoint:` line is NLI-exempt. That asserts an **unearned identity** —
  the non-negotiable. **Fix:** `_reachable` now restricts to `ctx.traversable` (domain) lanes, mirroring
  `find_paths`. So the true Stage D is a **root-cause reachability fix**, not the validator bridge-gating first
  hypothesised — a good example of why the guard was verified adversarially before being built.

### Secondary follow-ups (optional, NON-safety — noted, not built)
- `_from_neighbors` renders resolution-lane edges as rough flat hops (no `Identity:` framing) — cosmetic.
- A `neighbors` answer that includes a **claimless** `candidate same-as` edge is **over-refused** (the uncited
  tag-along line sinks the whole answer) — a *recall* cost, not a safety hole; surfaces only once the data
  pass adds candidate edges. Cheapest sweep: have `_from_neighbors` skip or explicitly label resolution-lane
  edges. Left for a targeted follow-up.

### Dormancy (honest)
Per the redesign's calibration ledger, the probable/possible identity tiers and most attribute timelines are
**dormant on the current frozen corpus** (partition byte-unchanged) — the identity/timeline surfaces light up
once the §B data-pass cases land. Correctness does not depend on that: every mechanism is pinned by
corpus-independent unit tests.
