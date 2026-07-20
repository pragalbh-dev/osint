# Chanakya OSINT — Design Note

**AI-based OSINT Analysis & Monitoring System** · IAF iDEX ADITI 4.0, Problem Statement 18
**Use Case C** — an auditable order-of-battle & supply-chain map of one adversary air-defence capability
**Subject:** HQ-9/P (Pakistan), enriched with China HQ-9 · **Author:** Pragalbh (Senior Data Scientist take-home)

---

## 0 · Warranted belief is the scarce thing

An analyst's first question about a piece of intelligence is never *what do you have*. It is *why should I
believe it, and what breaks if you're wrong*. Open sources make that question harder rather than easier:
they are abundant, cheap to fabricate, trivially recycled, and produced overwhelmingly by parties with an
interest in the answer. Volume is not the bottleneck. Warranted belief is.

That has a consequence most OSINT systems dodge. If trust is computed *after* the fact — a score stapled to
a finished assertion — it can be neither audited nor undone, and the system's confidence becomes an opinion
it cannot defend. Trust has to be a property of the structure, not a column in the output.

So the system keeps two levels and refuses to confuse them. Beneath is an **evidence layer**: an append-only,
immutable ledger of *sourced claims* — *Source S, dated D, asserts ⟨subject, predicate, object⟩*. It is
written once and never revised. Above it is the **knowledge layer** the analyst actually reads: resolved
entities, edges, statuses, confidences. That layer is **derived** — recomputed from the ledger by a pure
function of (evidence, analyst decisions, configuration). Nothing in it is hand-edited, and no status is
stored; a node's confidence *is* a function of the claims beneath it.

Almost everything the brief asks for as a feature is, in this arrangement, a consequence rather than a
component. One-click traceability, because a node is nothing but a view over its claims. *Confirmed* held
apart from *probable*, because status is computed from evidence rather than asserted by a writer. Analyst
overrides that survive and propagate, because an override is an appended decision the next recompute honours.
Reproducibility, because the same ledger yields the same picture. And — the one that matters most — "insufficient
evidence to assess" becomes a legitimate computed output rather than an embarrassing hole, because a
structure that derives belief from evidence can notice when the evidence isn't there.

*(Figure 1.)*

## 1 · Nothing is a fact; everything is someone's assertion
*Ontology & the unit of analysis*

Open sources do not deliver facts. They deliver assertions by interested parties: a ministry announces, a
trade journal reports, an importer files a manifest, a satellite pass shows a shape. A document is a bundle
of such assertions with a byline attached; a text chunk is a fragment of one. Neither is an object you can
believe, doubt, corroborate, contradict, retract, or age.

The only object with all of those properties is the assertion itself. So that is the atom the system stores:
*this source, on this date, said this about that*. Turning a customs row, a tender lot and an academic
sentence into that one shape is the substantive work — it is what "find the right unit of analysis rather
than blindly chunking" actually means, and it is why chunk-and-embed is the wrong move: it dissolves exactly
the who-said-what-when structure that every downstream judgement depends on.

Choosing that atom decides most of what follows. Because claims are stated in a vocabulary, the system needs
a designed one — entity and edge *types*: manufacturer, variant, fire-unit, radar, basing-site; *manufactures*,
*imported-by*, *based-at*, *supplies-component*. Because claims are made about the world rather than about
our schema, the *instances* are discovered from sources, and a genuinely new type is proposed to the analyst
rather than invented silently by a model. That is how a schema can be both designed and defensible while the
graph it holds is discovered — the two are not in tension once you separate vocabulary from content.

And because a claim knows nothing about who will ask, a **subject cannot be a database**. There is one graph
over all source material; "HQ-9/P" is a set of anchor entities plus a traversal pattern — a *lens* applied at
query time. Which is also the honest answer to extensibility: another subject, or the strategic intent use
case, is a new lens and a scoring module over the same evidence, not a second system.

For this use case the modelled spine is the one the operational task demands — **manufacturer → import →
induction → basing → sustainment**. We model what those questions require and no further; the richness
belongs in the machinery of provenance and judgement, not in taxonomy for its own sake.

## 2 · The evidence that matters never announces itself
*Ingestion, resolution, retrieval*

A front company exists precisely so that its filings do not mention the weapon system it is importing. A
dual-use HS code is chosen precisely because it looks like radar parts for anyone. The evidence that
eventually proves decisive is, at the moment it arrives, indistinguishable from noise — it does not mention
the subject, does not look relevant, and would not survive a keyword filter.

So relevance cannot be a gate. It is a *conclusion*, reached late, and any system that decides it at the door
has already deleted what it was hunting. Ingestion is therefore **source-typed, never subject-typed** — a
customs document is processed identically regardless of who is asking — and nothing is discarded. Relevance
instead accrues softly: typed at extraction, scored by proximity to the subject at query time, weighted by
credibility at assessment. Extraction itself is held to a strict boundary: the model records what a source
*states*, including an alias the source explicitly asserts, but never resolves what it leaves unstated. It
does not quietly collapse a front company into its parent or launder hedged language into confidence. The
pipeline has to **earn** its resolutions; being handed them is how you end up grading your own homework.

If relevance is emergent, then whatever produces it is doing the analysis. That is **resolution** — and it
follows that resolution is not a data-cleaning chore bolted onto ingest but the analytic engine itself. It
also follows that string similarity cannot carry it. Identity in this domain is *relational*: two designators
that touch the same units, the same sites and the same suppliers are probably the same thing, whatever their
spellings, and two that look nearly identical may be unrelated systems. So identity is decided by a blend
weighted toward shared neighbourhood, alongside attribute similarity, temporal consistency, and what sources
explicitly assert — and the outcome lands in one of three bands: confident merge, an adjudication queue, or
kept apart. The band boundary is set precision-first, because the failure modes are not symmetric: a missed
merge costs recall that iteration and a human can recover, while a confident wrong merge silently corrupts
the order-of-battle and is invisible thereafter. FD-2000 against the unrelated FT-2000 belongs in a human's
queue, not in an auto-merge. And every merge is a reversible overlay rather than a destructive collapse,
because an analyst who cannot undo the machine's identity decisions is not really in the loop.

Retrieval inherits the same discipline. If every claim in an answer must be defensible, then the component
that *composes* the answer cannot also be the component that *judges* it. So a question is answered by a
bounded think-act-observe loop in which the model plans the traversal and deterministic tools do the
counting, path-finding and materiality — the model never tallies chokepoints in its own head. Citations are
verified by entailment rather than existence: it is not enough that a cited claim exists, it must actually
support the sentence it is attached to. An empty result routes to a reasoned insufficiency rather than a
confident negative. For the same reason we deliberately decline GraphRAG-style community summarisation:
routing answers through an LLM's summary of the corpus severs the line back to the exact source, which is
the one thing this system cannot trade away.

## 3 · Agreement is the most gameable signal in intelligence
*Credibility & corroboration*

Three sources agreeing feels like strong evidence. It is the easiest thing in open-source intelligence to
manufacture. Plant one photograph and let two accounts reshare it; issue one press release and watch four
outlets reprint it; have two organs of the same state say the same thing. In each case the count rises and
nothing has been independently observed. A system that scores confidence by counting sources is not
measuring truth — it is measuring how hard someone tried.

So corroboration cannot be a count of *sources*. It has to be a count of *independent origins*, and
independence has to be checked on the axes an adversary actually exploits: **origin** (an aggregator inherits
its upstream's identity — four outlets reprinting one wire are one source), **discipline** (imagery, signals
and text fail in uncorrelated ways; two texts do not), and **interest** (two aligned parties are one
interested party). Confidence is pooled only across groups that clear all three. This also forces
corroboration to be a *separate* step, after resolution — it is a property of a set of claims about a
resolved thing, not an ingredient in any single claim's credibility.

Each individual claim is scored on its own before that: source reliability derived from an analyst-set rubric
of factors — authority, process, directness, track record, grounded in the Admiralty scale — attenuated by
integrity signals and by freshness. The rubric matters more than the numbers. A hardcoded table of
"government = 0.9, social = 0.3" is a hidden editorial judgement wearing a configuration costume; deriving
the class values from named factors an analyst can see and change is what makes credibility genuinely
user-defined rather than nominally so.

The same reasoning rules out a purely multiplicative treatment of deception. Anything that multiplies can be
averaged away — enough weak corroboration will drag a discounted claim back up to *confirmed*, which is
exactly the outcome a deception operation is designed to produce. So the deception signals act as **caps, not
coefficients**: an adversary's denial, or a single sensor pass that could be looking at a decoy, holds the
assessment at *probable* no matter what else accumulates. A cap can only be lifted the honest way — by a
second, discipline-independent look.

Which leads to the point the whole design turns on. A system that always produces an answer has answers worth
nothing, because you cannot tell the well-founded ones from the confabulated ones. **Not knowing has to be a
computed output.** Each assessment type declares the evidence it *requires*; an unmet requirement generates
an explicit statement of what is missing and when coverage is next expected — generated, not hand-written —
and can be recorded as a first-class **Known Gap** node carrying an observability ceiling: is this
temporarily uncovered, or permanently unobservable? That distinction converts an absence from an
embarrassment into prioritised collection tasking. It is also what produces the honest answer at the end of
the supply chain: the HT-233 engagement radar is reported as a chokepoint **candidate** whose substitutability
is *unknown*, not a fabricated sole-source. In a hand-built graph, a node with one inbound edge is a fact
about our coverage, not a fact about the adversary. Printing ignorance as a finding is the failure mode this
system exists to avoid.

Manipulated media is the same problem with pixels. A recycled parade photograph re-captioned as a fresh
deployment and boosted by coordinated reshares defeats corroboration precisely because it *is* corroborated —
so it has to be caught upstream of the count, by near-duplicate detection against everything seen before and
by the timing signature of coordinated amplification. We treat media integrity as three orthogonal
contributions — what the content claims, what the artifact shows, where it has been before — combined into a
penalty rather than a binary real/fake verdict, because a confident fake-detector is itself an unfalsifiable
assertion.

## 4 · Attention is scarcer than data, and truth has a half-life
*Human-in-the-loop & adaptation*

There is no shortage of things to look at; there is a shortage of analysts to look at them. That reframes what
the human is for. The analyst is not a rubber stamp at the end of a pipeline — the analyst is the scarce
resource the system is built to spend well. Triage *is* the product.

Which makes escalation a single service rather than per-stage code: an ambiguous merge, a contested status, a
fired alert, a proposed new entity type all queue through the same path, so wiring a new decision point costs
almost nothing. It makes the routing deliberately asymmetric — tune the precision of what proceeds
automatically, but keep the recall of escalation near total, because a signal silently dropped to save
analyst time is the one failure nobody will ever notice. And it makes propagation non-negotiable: an override
that does not change the downstream answer is theatre. Here, rejecting a claim demotes the node it supported
and changes what the next query returns, because the decision is appended to the same ledger the picture is
derived from.

The second force is time. Intelligence perishes, and it perishes at different rates — who designed a system
is durable, where a mobile battery sits is not. A system that never forgets will eventually tell you with
full confidence where something was in 2019. So confidence decays on a per-relationship half-life, and it
decays *visibly* in two steps: first the claim is restated as *confirmed as of* its date, then, once coverage
has lapsed beyond that half-life, it is demoted to *probable (stale)*. Nothing silently remains confirmed.

That same machinery is what makes this monitoring rather than a one-off study. An **observable** is an
analyst-declared condition over the derived picture — armed in the application, without a restart — so that a
fire-unit changing bases trips a wire and lands on someone's desk with its evidence attached. And the loop
closes back: adjudicated merges become alias knowledge, so the ambiguity a human resolved once resolves
itself the next time. Sources close and adversary methods change; the system's job is to degrade visibly
rather than to keep asserting.

## 5 · The whole argument, on one question
*The worked thread*

*"Trace this deployed HQ-9/P battery at Karachi back to its component supplier and name the chokepoint."*

The agent walks **basing-site → fire-unit → variant → engagement-radar → manufacturer**, each hop carrying
its own citation and observed activity held apart from inferred. What the analyst watches along the way is
the argument above, executing: an induction implied by a spares tender stands at *probable* while a basing
confirmed by imagery stands at *confirmed*; a cloud-covered pass returns *insufficient evidence* with the
next coverage window named, rather than a guess; a recycled photograph is refused despite its two reshares; a
look-alike designator stops for adjudication instead of quietly merging. The answer names HT-233 as a
chokepoint *candidate* and hands it over as collection tasking. It lands on a confidence-coded map and a
click-through supply-chain graph, every node one click from the document that produced it.

*(Figure 2.)*

## 6 · The limits are part of the design
*Key tradeoffs*

Finished air-defence systems are genuinely invisible in public customs data — Russia classified its trade
data in 2022, China publishes only aggregates, Pakistan has no bill-of-lading feed, India carves out defence
imports. There is no version of this exercise where that trail is real, so pretending otherwise would be the
dishonest option. The corpus is therefore built from real specimens used as *format and messiness* templates
with entities varied synthetically, and the generator is kept **blind to the ontology** — it emits raw
artifacts, never our clean fields — so the pipeline cannot be accused of extracting what we planted. Messiness
is applied as named, enumerable corruption operators rather than an instruction to a model to "make it messy."

The satellite frames that *confirm* things are real imagery of genuine air-defence sites, relabelled to
scenario locations and recorded as such. That is deliberate: a fabricated confirming image is precisely what
this system is supposed to catch, so the frames that must show a site show real morphology, at a resolution
honest about what it can resolve, with synthetic pad coordinates — we do not publish novel geolocations of
live batteries.

The calibration constants — weights, thresholds, half-lives — are coarse, sensible defaults rather than
values fitted to data. They are analyst-tunable by construction, and principled calibration against a labelled
corpus is a next step we name rather than a claim we make.

## 7 · What the bet costs
*Four more weeks · where it breaks at scale*

Every architecture buys something and mortgages something, and it is worth being explicit about which is
which here. Deriving the entire picture from an append-only ledger is what makes provenance, reversibility
and reproducibility nearly free — and it is also the thing that breaks first. A full recompute is linear in
the ledger; at a few hundred entities that is milliseconds, but past roughly a million edges the recompute
has to become incremental and the derived graph has to persist, which moves it behind a graph store while the
interface above stays put. Entity lookup is alias, keyword and fuzzy matching today, on the reasoning that
the discriminating signal in this domain is relational rather than semantic — a front company is *designed*
not to resemble its parent — but at corpus scale, embedding-based candidate generation earns its place
offline to protect resolution recall. The bounded agent's hop budget and beam width widen with the graph too.

With four more weeks, the highest-value addition is the **intent layer**: reasoning from observed activity to
probable intent, with most-likely and most-dangerous courses of action, explicit per-judgement confidence, the
indicators that would confirm or deny each, and a marked dissenting view. It is cheap here specifically
because the atom was chosen well — events and inferences are already first-class claim kinds, so it is a new
lens and a scoring module rather than a rebuild. After that: a second independent scenario an evaluator picks
live; calibration of the credibility constants; live source feeds in place of a frozen corpus; and letting
source reliability *learn* — the track-record factor already sits at a neutral prior, and the decision ledger
already records the confirmations and refutations it would consume.

---

# Appendix

## A · Coverage crosswalk

| PS-18 module | Where addressed |
|---|---|
| M1 · Source credibility (user-defined factors) | §3 — factor rubric + independence-gated corroboration |
| M2 · Open-source content analysis | §1–2 — source-typed ingest → sourced claims → resolved graph |
| M3 · Social-media content analysis | §2 (social ingested like any source) + §3 (coordinated amplification) |
| M4 · Images & video analysis | §3 — three-axis media integrity; near-duplicate + imagery observation |
| M5 · Report extraction + GIS output | §5 — cited assessment + confidence-coded map & graph |

| Design-note element (deliverable) | Section |
|---|---|
| Ontology | §1 · Appendix B |
| Ingestion / resolution / retrieval design | §2 |
| Credibility & corroboration logic | §3 · Appendix C |
| Key tradeoffs | §6 · Appendix E |
| What you'd do with four more weeks | §7 |
| Where it breaks at scale | §7 |

| Assignment "it should…" | Section |
|---|---|
| Ingest 2+ source types; find the right unit of analysis | §1, §2 |
| Entities / relationships / events under a designed ontology; queryable graph; resolve identity | §1, §2 · App. B |
| Score credibility + require corroboration (M1); flag manipulated or AI-generated media (M4) | §3 |
| Define ≥1 observable that fires an alert on a condition | §4 |
| Answer one multi-hop question via an agent, citing exact source evidence | §2, §5 |
| Present intuitively — a short cited assessment (M5) + ≥1 visualisation | §5 |

## B · Ontology at a glance

- **Node types (this use case):** manufacturer, design-authority, component-supplier, variant, radar,
  fire-unit, formation, basing-site, port, contract/import-event, exercise-event, place, **Known-Gap**.
- **Edge grammar:** *manufactures*, *supplies-component*, *variant-of*, *imported-by*, *inducted-into*,
  *based-at* (a state derived from events), *substitutable-by* (three-state: sole-source / has-alternates /
  UNKNOWN), plus the resolution overlays *same-as* and *distinct-from*.
- **Two scores, two objects, never averaged:** `merge_confidence` (identity, carried on a *same-as* edge) vs
  `assertion_confidence` (truth, carried on the resolved node or edge). This is what lets the system say "the
  unit is certainly real; its current basing is only probable."

## C · The credibility arithmetic

```
per claim      claim_credibility = R(source) × Π(integrity_signals) × freshness(age, edge_type)
                 R(source) = rubric(authority, process, directness, track_record)      # Admiralty A–F
pooling        group claims by independent origin; take the max within a group, then
               assertion_confidence = 1 − Π_g (1 − c_g)      # noisy-OR across independent groups only
status gates   adversary_denial               → cap at PROBABLE
               single-pass decoy_risk          → cap at PROBABLE  (liftable by a 2nd independent clean look)
               a required evidence kind absent → INSUFFICIENT     (a refusal, off the confidence scale)
               otherwise                       → CONFIRMED / PROBABLE / POSSIBLE by threshold
axes           POSSIBLE = low magnitude (assertion_confidence < 0.50)
               INSUFFICIENT = assessability failure — orthogonal, so a fully-corroborated assertion can
               still be INSUFFICIENT if a required evidence kind is missing entirely
```

**Resolution merge score:** `attribute 0.30 + shared-neighbourhood 0.40 + temporal 0.15 + source-asserted
0.15`. Bands: ≥ 0.85 auto-merge · 0.55–0.85 → adjudication queue · the model proposes candidates and alias
rules but can never push a pair across the auto-merge line. **Freshness:** per-edge-type half-life; durable
relationships (design authority) skip decay, perishable ones (basing) decay fast; the reference "now" is an
explicit `as_of` input, so the graph can be rewound to *what did we know when*.

## D · Calibration status

The weights, thresholds and half-lives above are coarse, sensible defaults chosen from tradecraft
convention rather than fitted to labelled data — they are exposed as analyst-tunable configuration by
construction. A sensitivity analysis over the credibility constants, and calibration against a labelled
corpus, are named next steps rather than completed work.

## E · Honest disclosures

| Choice | Why it is deliberate |
|---|---|
| Corpus text is **synthetic from real templates** | The real finished-system customs trail for these countries does not exist publicly; format-fidelity plus a generator blind to the ontology removes the circularity objection |
| Confirming imagery is **real sites, relabelled** | A fabricated confirming image is what the system should catch; real morphology, honest resolution, synthetic pad coordinates, recorded in the answer key |
| The chokepoint is a **candidate, not confirmed** | In-degree of one in a hand-built graph is a coverage artifact, not a sole-source fact; it ships as collection tasking |
| Corruption operators are **curated and audited** | Named and enumerable, not "make it messy"; honest that they are steered rather than a deterministic transform |
| Constants are **uncalibrated defaults** | Analyst-tunable by design; calibration is named as future work, not claimed |

## F · Stack & reproducibility

- **Source of truth:** append-only SQLite (evidence ledger + decision ledger) plus versioned configuration →
  a pure `rebuild()` → an in-memory NetworkX knowledge view. No model call ever runs inside `rebuild()`; the
  LLM is a cited, versioned *proposer* and deterministic rules dispose.
- **Extraction:** LLM-only into the one claim schema, live at ingest, with a seeded baseline so the system
  boots and runs without a key; no per-source parsers.
- **Retrieval:** bounded ReAct loop over ~7 graph tools, materiality precomputed at rebuild, entailment-based
  citation validation, refusal as a first-class outcome; no runtime embeddings.
- **Serving:** FastAPI serving JSON and the built React/Vite SPA same-origin; Cytoscape.js graph explorer and
  a Leaflet map with vendored tiles; one multi-stage Docker image on an always-on instance behind a
  Cloudflare Tunnel. Reviewers can run the prebuilt image or `git clone && make run` and get the same thing.

---

*Figures — rendered at PDF time.*

```mermaid
%% Figure 1 — Trust as a property of the structure
flowchart TB
  subgraph SRC[Heterogeneous open sources]
    S1[Customs / tender]:::src
    S2[Official / press / NOTAM]:::src
    S3[Social media]:::src
    S4[Satellite imagery]:::src
  end
  S1 & S2 & S3 & S4 --> EX[Extraction → sourced claims]
  EX --> EL[(Evidence layer\nappend-only · immutable)]
  DEC[(Decision ledger\nanalyst overrides)] --> RB
  CFG[(Versioned config\ncredibility · freshness · ontology · observables)] --> RB
  EL --> RB{{rebuild&#40;&#41;\npure function — no model calls}}
  RB --> KL[Knowledge layer\nresolved entities · confirmed / probable / stale · Known Gaps]
  KL --> AG[Bounded multi-hop agent\ndeterministic tools · entailment-checked citations]
  KL --> OBS[Observable evaluator\nanalyst-declared tripwires]
  AG --> AN((Analyst))
  OBS --> AN
  AN -->|accept / reject / override| DEC
  classDef src fill:#eef,stroke:#557;
```

```mermaid
%% Figure 2 — One question, end to end
flowchart LR
  Q["Trace the Karachi HQ-9/P battery to its\ncomponent supplier · name the chokepoint"] --> T
  subgraph T[Multi-hop trace — every hop cited]
    direction LR
    A[basing-site] --> B[fire-unit] --> C[variant] --> D[radar\nHT-233] --> E[manufacturer]
  end
  T --> CR{Credibility · corroboration · integrity}
  CR -->|imagery-confirmed| CF[CONFIRMED basing]
  CR -->|tender-implied only| PR[PROBABLE induction]
  CR -->|cloud-covered pass| IE[INSUFFICIENT + next coverage due]
  CR -->|recycled photo + reshares| RJ[REFUSED — coordinated amplification]
  CR -->|look-alike designator| HL[Analyst adjudication]
  CF & PR & IE & RJ & HL --> OUT[Confidence-coded map + supply-chain graph\nHT-233 = chokepoint CANDIDATE → collection tasking]
```
