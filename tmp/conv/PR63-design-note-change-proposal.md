# PR #63 — design-note change proposal

> **⚠ SUPERSEDED by `PR63-design-note-changes.md`.** This proposal was written in the wrong register —
> it audits firing counts, keeps a dormancy register, and hedges capability sentence by sentence. A design
> note conveys design *choices* and the non-obvious *why*, not measurements or our own config defects.
> Kept only for the prose in EDIT 2 and EDIT 7, which the replacement draws on.

> **⚠ READ `PR63-VERIFICATION-CORRECTIONS.md` FIRST.** Two adversarial verifiers re-measured every
> claim in this document against the code at `d60e5db` and found 25 issues — 3 fatal, 7 high. That file
> **overrides this one** wherever they disagree. Do not quote a number or a live/dormant label from here
> without checking it there.

**Target file:** `artifacts/design-note.md` (NOT edited by this proposal — this is for the owner to approve)
**Written against:** the note as it stands at `d60e5db`, read in full.
**Every number below I measured myself** by booting `build_default_state().boot()` in this worktree at
`d60e5db`, instrumenting the resolver, and re-reading the resulting view. Where I could not establish
something I say so and do not propose prose for it.

---

## 1 · Rationale — what a grader currently cannot see, and what it costs us

The note's identity material was written on **2026-07-24**, the twentieth-oldest of the branch's 249
commits. It describes the resolution redesign as it was *planned*. Everything that then happened —
the implementation, the deletion of the staging flags, the type/instance replumb, the corpus re-record —
landed afterwards and is not in the note. The result is a deliverable that is **behind its own system in
four specific ways**, each of which costs us on a named graded axis.

**(a) Credibility — the numbers fail a thirty-second check.** The note says 492 claims / 26 documents /
169 nodes / 80 edges / 20 gaps, in five places including inside the architecture figure. The system boots
**841 claims / 30 documents / 281 nodes / 415 edges / 63 gaps**. A reviewer runs `make run`, looks at the
graph, and now has a reason to spot-check everything else in the document. This is the cheapest and
highest-value fix on the list.

**(b) Credibility — the note's marquee resolution example is no longer how the system resolves it.** The
note says of LY-80 ≡ HQ-16 that "the only thing that says so is that they hang off the same manufacturer
and the same component set." A source (d01) *states* the equivalence, and the merge is now carried by
that statement running through the credibility machine — priced, pooled into independent groups, confirmed
at 0.929. The strongest new idea in the change set is invisible in the note and the note is wrong in the
same sentence: **identity used to be the one assertion in this system exempt from its own credibility
layer, and it no longer is.**

**(c) Credibility — the note asserts an unconditional HITL authority the system deliberately refuses.**
The note states in bold that an analyst decision mutates graph state, and closes the identity section
"an analyst can undo the machine's identity decisions." On the flagship co-located pair an analyst
pressing *accept* gets `applied: false`. The refusal is correct — honouring it is exactly what would
manufacture the relocation — and the reasoning is one of the best things in the build. But right now it
is **discovered by a reviewer clicking accept**, not stated. Our own disclosures file flags this twice as
owed to the note. A discovered contradiction reads as an overclaim caught; a stated asymmetry reads as
judgement.

**(d) Triage and adaptation — the note leads its identity claim with the one mechanism that fires zero
times, and omits the three that fire hardest.** The current paragraph opens on perishable-only evidence
("a here-today signal such as a posture certain to change"). I instrumented it: **zero firings** — the
succession classifier never returns an orderable series on this corpus. Meanwhile the credibility-gated
critical wall fires **177 times**, the co-location cap **23**, the name ceiling **525**, the bridge-across-
a-wall cautions **39 + 1**, and 194 pairs reach the analyst's queue with 579 more retained as a watch-list
that a previous build discarded silently. If a reviewer says "show me", the note currently points at the
one thing that will not move.

**And the idea that ties it together is absent.** The reason identity handling belongs in a note about
*credibility, triage and adaptation* rather than in an engineering appendix is a causal chain the note
never draws: because basing is a **functional fact keyed on the unit**, one false merge does not cost a
node. Two positions become one unit's before-and-after; supersession promotes the pair; a **relocation
nobody reported is drawn**; the pair leaves the queue as machine-adjudicated; the honest gap on the unit
count is deleted. An `insufficient` becomes a `stale`. **One identity error is a fabricated assessment
with the human removed and the system's own admission of ignorance erased.** That is the non-negotiable,
and it is currently defended by machinery the note does not describe.

**My honest conclusion on scope.** The note is **5,516 words** excluding the figure — roughly eight pages
against a 2–3 page brief, with no appendix boundary in the file. That is a pre-existing condition, not
something this proposal can fix without surgery I would not attempt a week out. So this proposal is
**deliberately net-negative in words**: twelve edits that add the identity story, five that pay for it out
of prose a reviewer cannot check, and a recommended appendix boundary (§4) that makes the length claim
true on paper without deleting an argument. Only what is *load-bearing for the graded axes* goes in core.
Nine genuinely interesting things go to the appendix list in §5 instead.

---

## 2 · The edits, in order

Ordered by value-per-line. Edits **1–6** are the ones I would ship if only half of this is approved:
they fix things that are *wrong*. Edits **7–12** add the argument. Edits **13–17** pay for it.

---

### EDIT 1 — the headline counts and the fourth planted trap

**Anchor:** `## What this is`, third paragraph — the sentence beginning
*"The current graph is built from **492 sourced claims extracted from 26 documents**…"* through
*"…and the worked query below rejects the first by name."*

**Verdict:** REPLACE

**Final prose:**

> The current graph is built from **841 sourced claims extracted from 30 documents**, eight of them read
> by a vision model plus a schematic read out of a PDF, yielding a knowledge view of 281 nodes, 415 edges
> and 63 named evidence gaps — of which 294 edges are the resolution overlay itself, the merges and the
> walls drawn as product rather than hidden inside a preprocessing step. The subject lens an analyst
> actually works in scopes that to 83 nodes and 14 gaps. The corpus carries planted adversarial material
> rather than mere volume: a false attribution of the engagement radar to the wrong organisation, a decoy
> social cluster asserting a relocation that never happened, a byte-identical image reshared across three
> accounts, and — the hardest of the four — two entirely truthful reports of similar air-defence units at
> one cantonment, which a system that treats identity as string-matching fuses into a single unit that has
> apparently moved. Each is there to be rejected, and the worked query below rejects the first by name.

**Why this earns its space:** it is the only paragraph guaranteed to be checked against a running app, and
the fourth trap is the strictly best one for what is being graded — the failure it prevents is *fabricating
an assessment*, not merely believing a bad source.

---

### EDIT 2 — the HITL authority asymmetry

**Anchor:** `## Four load-bearing ideas`, idea 3 — the sentence beginning
*"Crucially, an analyst decision **mutates graph state** — a rejected merge stays rejected…"*

**Verdict:** REPLACE (that one sentence)

**Final prose:**

> Crucially, an analyst decision **mutates graph state** — a rejected merge stays rejected on the next
> rebuild, entering the same hard channel a machine wall uses rather than a comment field, and the
> downstream answer changes with it. Authority is not unconditional, and the exception is deliberate: on
> the two co-located batteries an analyst pressing *accept* is **refused**, because honouring it is
> precisely what would manufacture the relocation described above. An analyst can overrule a machine
> **inference**; they cannot instruct the system to assert an identity the evidence forbids. The refusal
> is acknowledged with a receipt naming the ground — derived by *reading the rebuilt view*, never from the
> fact that the write succeeded, because the latter reports success whenever the log append worked, which
> is exactly the claim that was false. The disagreement is surfaced rather than settled by seniority.

**Why this earns its space:** it converts the single most catchable contradiction in the deliverable into
the note's sharpest statement about what human-in-the-loop actually means.

---

### EDIT 3 — the LY-80 example, and identity entering the credibility machine

**Anchor:** `## From document to claim to graph`, the paragraph beginning *"**Resolution is the analytic
engine, not a cleanup step.**"* — replace from *"The corpus supplies both errors in their pure form."* to
the end of that paragraph (*"…not an asserted identity."*).

**Verdict:** REPLACE

**Final prose:**

> The corpus supplies both errors in their pure form. **LY-80 and HQ-16 share not one character, and are
> the same system** — an export designation and its domestic original. **FD-2000 and FT-2000 differ by a
> single character, and are unrelated.** Any measure of spelling gets both of these exactly backwards,
> which is why shared neighbourhood carries the weight. LY-80 is also where identity stopped being the one
> assertion in this system exempt from its own credibility layer. A source *states* that equivalence — so
> the statement is priced by source reliability, pooled into independent groups and put through the same
> status ladder as any other assertion, and it fuses because it reaches **confirmed** across two
> independent looks. One document, of any grade, could not have fused it. Previously a source saying two
> things were the same could only lift a pair into the queue and never merge it, which held stated
> identity to a *stricter* bar than the fact it asserted — an asymmetry with no defence once identity is
> itself an assessment. A curated or analyst-vouched alias and a shared hard identifier still seed
> identity directly, veto-gated so a known trap pair can never slip through; but a bare name
> *resemblance*, with nothing relational behind it, no longer buys a merge on its own. It enters as a
> *possible* link to be earned or discarded, and on this corpus that ceiling withholds 525 pairs.

**Why this earns its space:** it repairs a factual error in the note's flagship example and, in the same
breath, states the change that makes identity a first-class assessment rather than a similarity score.

---

### EDIT 4 — the identity mechanism paragraph, re-led by what fires

**Anchor:** `## From document to claim to graph`, the whole paragraph beginning *"**Identity is an
assessment, held to the same evidentiary bar as any other.** It is not a string verdict but an
evidence-backed hypothesis…"* (ends *"…so a unit that has moved is not mistaken for two units."*)

**Verdict:** REPLACE (in full — the replacement is two paragraphs)

**Final prose:**

> **Identity is graded, and the signals are typed by what they *mean* for identity** rather than averaged
> into one similarity number. A merge is carried at *possible*, *probable* or *confirmed* with its own
> corroboration ledger, and — exactly like a claim — it reaches *confirmed* only on genuinely independent
> support. A **critical** attribute, the kind that defines the thing, such as which service operates a
> unit, is a hard wall: when two mentions disagree on it no amount of other similarity may merge across,
> full stop. On this corpus that wall holds **177 pairs** apart, including a Pakistan Army brigade and a
> Pakistan Air Force squadron whose names are otherwise nearly the same string. The wall is itself
> credibility-gated, so one low-grade source cannot shatter a well-supported identity by asserting a
> conflict — below a grade floor the disagreement is routed to a human instead, which happens 50 times
> here. There is a third state, and it is the one we are most pleased with: where a critical value is
> *stated* but cannot be read — a service name in a spelling no equivalence class covers — the system does
> **neither**. Walling on an unreadable value would shatter a legitimate merge; fusing would assert an
> identity on a discriminator nobody can check. So the pair is held apart *without* a wall, put in front
> of a person, and the missing normalisation is raised as a named gap. A **supporting** attribute nudges
> the score and, on conflict, queues rather than blocks; a **neutral** one keeps both values with their
> provenance and touches identity not at all.
>
> **Sharing a place is not sharing an identity.** Two reports of the same design, at the same site, under
> the same operator, support one *presence* — and a presence asserts only presence. Reading them as one
> *formation* would undercount the adversary's order of battle, so co-location is capped below formation
> identity: confirming that two sightings are one unit needs a unit-level discriminator — a designation
> with its service, a serial, a witnessed continuity, or an analyst. That cap fires on **23 pairs** here,
> and it is the single mechanism standing between the co-located-battery trap and a fabricated movement
> report. The correct output is not a tidy graph; it is *presence at the cantonment confirmed, formation
> count unresolved between one and two, designation coverage needed.*

**Why this earns its space:** it replaces a paragraph describing an unfired mechanism with three that fire
on the demo corpus, and it names the co-location cap as anti-fabrication machinery — the link between
resolution and the non-negotiable.

---

### EDIT 5 — the retired position is not called history

**Anchor:** `## The relocation beat`, the paragraph beginning *"The consequence, measured on the real
corpus: the 2021 Rawalpindi position decays to a freshness factor of **0.107**…"*

**Verdict:** REPLACE

**Final prose:**

> The consequence, measured on the real corpus: the 2025 Rahwali position reads **probable** at confidence
> 0.791 and freshness 0.774, backed by **two independent groups** — a satellite pass and a separate textual
> confirmation — and a **supersedes edge is drawn from Rahwali to Rawalpindi**, so the relocation is
> visible and traceable in the graph itself rather than buried in an internal field. What the retired
> position is *not* called is the sharper half. It is marked superseded and leaves the current picture, but
> it is **not labelled stale** — because *stale* asserts "we knew this and the world moved on", which is a
> claim about the past, and this position never reached *confirmed*. Something never established cannot age
> into history; it retires as an overtaken *possible*. Turning the confirmed-versus-probable separation on
> the system's own retirements costs us the tidier sentence and is the correct reading.

**Why this earns its space:** the current numbers are stale in a way a reviewer can hit by clicking the
retired edge, and the replacement is a genuinely better story on the graded axis.

**Verify before sending:** I measured this by booting with both held-back documents seeded, which
reproduces the note's Rahwali figures exactly (0.791 / 0.774 / two groups / supersedes drawn). I did
**not** re-run the *staged* demo path (boot, then ingest live). Re-run the walkthrough once and confirm the
retired edge still reads `possible` + `superseded` there before this wording ships.

---

### EDIT 6 — the honest dormancy register

**Anchor:** `## What this system cannot do` — INSERT AFTER the paragraph beginning *"**Of the four
questions this map sets out to answer, sustainment is the one it currently does not.**"*

**Verdict:** INSERT AFTER

**Final prose:**

> **Parts of the identity machinery are built and are not exercised by this corpus, and we would rather
> name them than let a passing test count as a demonstration.** Two rules that read a value's history —
> that a merge resting only on a here-today signal such as an alert posture can never auto-confirm, and
> that one source stating both a before and an after *witnesses* a transition and counts as durable
> identity support — are wired, unit-tested, and fire **zero times** here, because no attribute in this
> corpus carries a datable series the succession test can put in order. Name similarity is *capped* rather
> than rarity-graded: a pair agreeing on nothing but its name can never exceed the weakest verdict, which
> is the part the safety argument rests on, but rewarding a distinctive name over a common one is designed
> and not built. The discriminator ladder's top rung is likewise weaker than the design states — a
> differing unit designation ships as a soft penalty rather than a veto, so what actually withholds a
> co-located formation merge is the cap, which means the analyst decides rather than the rule. And marking
> a superseded assertion *stale* is conditioned on its having reached the confirmed magnitude but not on a
> second independent look; that shortfall is recorded in an audit field that reaches no analyst screen, so
> what an analyst sees is *that* a position was retired, not how thinly the retirement is evidenced.

**Why this earns its space:** this is the honesty bar our own disclosures file sets, and four of these are
exactly what a sharp reviewer would otherwise find and we would otherwise appear to have hidden.

---

### EDIT 7 — promote identity to a fifth load-bearing idea

**Anchor:** heading `## Four load-bearing ideas`, and INSERT a new idea between idea 2 (*"**2. Credibility,
not collection.**"*) and idea 3 (*"**3. Human-in-the-loop as attention triage.**"*).

**Verdict:** REPLACE heading (`Four` → `Five`), INSERT new idea 3, renumber the existing 3 → 4 and 4 → 5
(numeral only, no other change).

**Final prose (the new idea 3):**

> **3. Identity is an assessment, not a preprocessing step.** Which mentions are one entity is itself a
> claim about the world, so it is graded on the same ladder as everything else — *possible*, *probable*,
> *confirmed* — carries its own corroboration ledger, and is held apart by declared walls no similarity
> score may cross. This is load-bearing rather than hygiene because of what a false merge actually does
> here. Unit-to-site basing is a *functional* fact keyed on the unit, so fusing two co-located batteries
> does not merely lose a node: their two positions become one unit's before-and-after, the supersession
> step promotes the pair, **a relocation nobody reported is drawn**, the pair leaves the analyst's queue
> marked machine-adjudicated, and the honest gap on how many units are there is deleted — an *insufficient*
> converted into a *stale*. One identity error is therefore a fabricated assessment with the human removed
> and the system's own admission of ignorance erased. Every other idea in this list operates on claims;
> this one says the **shape of the graph is a claim too**, and was previously the only assertion in the
> system with no provenance, no confidence and no route to a human.

**Why this earns its space:** without it the identity work reads as similarity tuning. With it, it reads as
the discovery that idea 2 had a blind spot at its own foundation — which is what it is.

---

### EDIT 8 — the design/instance split

**Anchor:** `## From document to claim to graph` — INSERT AFTER the second new paragraph created by EDIT 4
(*"…designation coverage needed."*).

**Verdict:** INSERT AFTER

**Final prose:**

> **And a name cannot tell a type from its instances.** "HQ-9" denotes two different kinds of thing: a
> *design* — manufacturer, components, engagement radar, the chokepoints that are properties of the design
> and are shared by everyone who fields it — and an *instance* of that design, an operator's holding at a
> place at a time, of which there are many and which are not each other. Keying identity on the name forces
> those into one node and throws away precisely what individuates instances — operator, geography,
> designation, date — before the machinery built to weigh them ever runs. So the knowledge layer is
> stratified and each fact is routed to the layer it belongs to: a design node is legitimately shared, an
> instance node is bound to its operator, and collapse happens only *within* a layer, never across one and
> never across operators. The test is a single question: does this fact change if a different air force
> fields the same design? On this corpus that materialises 24 instance-layer nodes, and it is what lets the
> map say *whose* dependency is missing rather than forcing every answer up to the design layer, where the
> operator boundary — and with it the question "where does Pakistan's capability break" — disappears.

**Why this earns its space:** it is the structural answer to the first question an order-of-battle reviewer
asks — how do you avoid fusing China's HQ-9 with Pakistan's — and it is the reason a `presence` node type
exists in a graph the note otherwise describes without one.

---

### EDIT 9 — coverage statements: the second clause of the non-negotiable

**Anchor:** `## The non-negotiable, mechanised`, first paragraph — the sentence beginning *"When the slots
are unfilled the system emits a gap object naming the empty slots…"*

**Verdict:** REPLACE

**Final prose:**

> When the slots are unfilled the system emits a gap object naming the empty slots, an **observability
> ceiling** (some facts are confirmable with more collection; some can never exceed *probable* from open
> sources), and a statement of when coverage is next due. That last clause is where the earlier build was
> weakest and it is worth being specific: most gaps carried an empty date, which to an analyst is
> indistinguishable from a field nobody filled in. All **63** now state it — 23 with a real revisit date
> and interval derived from the source class that could close them, and the rest naming which class *could*
> close the gap and why that class publishes no revisit interval, or saying that the fact is not observable
> in open sources at all, so the gap is a structural limit rather than a collection lapse. What the system
> refuses to do is invent a cadence: a slot with no declared provider inherits nothing, because a
> fabricated collection date is the worst kind of fabrication — it is actionable.

**Why this earns its space:** "and names when next coverage is due" is half of the one non-negotiable, and
until this change it was satisfied by a null in 34 of 37 cases.

---

### EDIT 10 — the characteristic failure mode

**Anchor:** `## The non-negotiable, mechanised` — INSERT AFTER the final paragraph of that section (the one
ending *"A fabricated edge is planning built on a guess nobody can see."*).

**Verdict:** INSERT AFTER

**Final prose:**

> One more thing belongs in this section, because it is where the engineering actually went. The failure
> mode a system like this has to be built against is **not hallucination** — it is a correct judgement with
> no route to the analyst: a decision recorded and never applied, a gap register whose coverage field
> states nothing, a watch-list tier no surface fetches, a wall whose ground is computed and then discarded
> in favour of a generic string. Every one of those was a real defect in this build, and not one of them
> would have failed a test that asserted only that the computation ran. So the tests assert **arrival on a
> surface**, not computation — and the same rule is turned on the instruments: a gate that cannot fail is
> a gate that lies, so the anti-fabrication gate asserts the absence of a *drawn relocation edge*, not
> merely the absence of a confirmed merge.

**Why this earns its space:** it is the most quotable and most defensible sentence in the whole change set,
and it reframes auditability as an engineering discipline rather than a prompt.

---

### EDIT 11 — adaptation: identity as a collection gap, and a tripwire that cannot fire

**Anchor:** `## Four load-bearing ideas`, idea 4 (idea 5 after EDIT 7) — the paragraph beginning
*"**4. Adaptation.** Perishable facts decay…"*

**Verdict:** REPLACE

**Final prose:**

> **5. Adaptation.** Perishable facts decay — a basing position sits on a garrison half-life of 540 days,
> while a manufacturing relationship does not decay at all — and coverage gaps are first-class objects that
> have to say when coverage is next due. The unresolved-identity tail is reported the same way: links the
> system can neither confirm as one entity nor safely wall apart are folded per entity type and named as a
> **collection gap**, which turns a fragmented graph from a resolver failure into a tasking. On this corpus
> the starkest row is the unit layer — eight confirmed identities against 179 links it cannot confirm — an
> honest statement that the order of battle is the part of this picture open sources least support. A
> tripwire that is armed but **structurally cannot fire** says so too, and names what is missing: two of
> our three shipped observables were in that state, because an armed wire that cannot fire converts an
> absence of alerts into an all-clear. It distinguishes the two cases, because they need different actions
> — one watches for an edge type the graph holds none of, which the next document repairs by itself; the
> other cannot fire from any change to the graph at all, and no volume of documents will fix it. This is
> what makes the system a monitor rather than a one-shot analysis: judgement stays honest as sources close
> and as the picture ages underneath it.

**Why this earns its space:** adaptation was the thinnest of the four ideas (an alias table and a decay
curve); these two mechanisms are what make it a claim about *sustaining judgement*.

---

### EDIT 12 — the two bridge shapes, and the reversibility qualifier

**Anchor:** `## From document to claim to graph`, the paragraph beginning *"The result still resolves to one
of three actions — merge, adjudicate, keep apart…"* — replace from *"Both pairs above go in front of a
person…"* to the end of the paragraph.

**Verdict:** REPLACE

**Final prose:**

> Both pairs above go in front of a person rather than being decided — and so do two subtler shapes. The
> first is a pair that looks like one entity yet would fuse two clusters a wall is deliberately holding
> apart. The second is the one that shape hides behind: a single thin fragment proposed as the same entity
> as **both** sides of a wall, where each card on its own reads as an ordinary merge question and the
> *absence* of the deciding attribute is quietly doing the work of permission. The second is the common
> one — 39 candidate cards carry that caution here, against one direct straddle — and each says plainly
> that at most one of the two proposals can be true and names the discriminator that would settle it.
> Every merge is a reversible overlay rather than a destructive collapse, so an analyst can reverse the
> machine's identity decisions in either direction the evidence allows — which, with the one refusal named
> above, is the difference between a human in the loop and a human watching.

**Why this earns its space:** it removes the last unqualified reversibility claim, and the two-hop shape is
a genuinely subtle triage mechanism that is measurably the more common of the two.

---

### EDIT 13 — the architecture figure

**Anchor:** the ```mermaid block in `## From document to claim to graph`.

**Verdict:** REPLACE (four node labels only — structure untouched)

**Final values:**

| node | from | to |
|---|---|---|
| `D` | `26 documents` | `30 documents` |
| `EV` | `492 sourced · exact spans` | `841 sourced · exact spans` |
| `R1` | `resolve identity` | `resolve identity<br/>graded · walled` |
| `KV` | `169 nodes · 80 edges · 20 gaps`<br/>`subject lens: 30 · 52 · 8` | `281 nodes · 415 edges · 63 gaps`<br/>`subject lens: 83 nodes · 14 gaps` |

**Why this earns its space:** the figure is where a skimming reviewer reads the numbers, and the `R1` label
is the cheapest possible place to carry the fifth idea.

---

### EDIT 14 — the declared type vocabulary

**Anchor:** `## From document to claim to graph`, the paragraph beginning *"**The schema is designed; the
instances are discovered.**"* — the type list.

**Verdict:** REPLACE (the list clause only)

**Final prose:**

> Entity and edge types are hand-authored — manufacturer, component supplier, variant, fire unit,
> formation, **presence** (one operator's design observed at one place in one time window), **operator**,
> basing site, import event, and *known gap* as a first-class node; edges for *manufactures*,
> *supplies-component*, *variant-of*, *imported-by*, *observed-at*, *based-at*, *instance-of*,
> *substitutable-by*, plus the resolution overlays *same-as*, *distinct-from* and the same-document
> *coref-distinct-from*.

**Why this earns its space:** the list is what a reviewer diffs against `config/ontology.yaml`, and without
`presence` the design/instance paragraph has no declared type behind it.

**Owner call:** the existing list also names `radar` and `port`, which are **not** declared node types
(radars are components; there is no port type). I removed both. If you would rather keep the list as-is I
would still remove those two — they are checkable and wrong today, independently of this PR.

---

### EDIT 15 — pay for it (1): delete the self-defence paragraph

**Anchor:** `## What we would do next`, the paragraph beginning *"Widening is cheap here for a reason worth
stating plainly, because it is easily mistaken for breadth-chasing."*

**Verdict:** COMPRESS to two sentences (231 words → 52)

**Final prose:**

> Widening is cheap because the system was built around a *view* rather than a target: every configurable
> seam answers to a pressure C created — a credibility judgement an analyst cannot retune is not auditable,
> an ontology welded into code cannot be corrected when a source proves it wrong, a tripwire that needs a
> developer is not a tripwire. Once one analyst's reasoning is data, **a different analyst's reasoning is a
> different configuration, not a different system.**

**Why this earns its space:** the original argues about the authorship process against an objection nobody
has raised, is entirely unfalsifiable, and restates the spine-plus-layer claim already made twice. It is
the weakest 231 words in the note and it pays for most of EDIT 4.

---

### EDIT 16 — pay for it (2): compress the analytic-frameworks roadmap

**Anchor:** `## What we would do next`, the paragraph beginning *"**Deeper still, encode the decision
frameworks themselves.**"*

**Verdict:** COMPRESS (226 words → 92)

**Final prose:**

> **Deeper still, encode the decision frameworks themselves.** What exists is a *substrate* that can host
> an agency's tradecraft — credibility kept decomposed, inference recorded as a claim with its premises,
> absence kept as evidence, observables declared as config — but not an encoding of the frameworks it is
> meant to carry. Analysis of competing hypotheses, a key-assumptions check, an indications-and-warning
> battery, the analytic standards that force confidence and sourcing to be *stated*: the system can support
> these; it does not run them, and the discipline still lives in the analyst's prose. Making them
> first-class is the largest depth investment left, and it is the fork — depth here, or the breadth moves
> below if the nearer goal is a client demo.

**Why this earns its space:** the original spends 226 words to say "we built a substrate that could host
ACH and does not." It buys credibility per word at a fraction of the identity material's rate.

---

### EDIT 17 — pay for it (3): three small compressions

| Anchor (opening words) | Verdict | Final prose |
|---|---|---|
| `## What we would do next` — *"**And, for a specific client, make the intake theirs.**"* | COMPRESS 129 → 34 | **And, for a specific client, make the intake theirs.** Because ingestion is source-typed rather than use-case-typed, wiring a scraper against the feeds a client already reads is a new source adapter in front of the extractor, not a new pipeline — and an analyst watching the system reason over the material they read every morning is the difference between a prototype and their own workbench. |
| `## The relocation beat` — *"Retiring a position is the ordered case, and it requires four things to line up…"* | COMPRESS 88 → 34 | Retiring a position is the ordered case, and it is earned rather than assumed: a newer claim must independently clear the assertable band with a clean deception check before it may retire an older one. Short of that the change becomes a **candidate held for a human**, with readable reasons attached: *newer below probable*, *deception gate: decoy risk*. One decoy-flagged look cannot retire a two-look position. Holding is the default. |
| `## Where it breaks at scale` — *"**The rebuild is linear in the log.**"* and *"…tolerable at 169 nodes, quadratic pain past that."* | REPLACE numerals | `at 492 claims` → **at 841 claims**; `tolerable at 169 nodes` → **tolerable at 281 nodes** |

**Why these earn their space:** the first is a sales pitch, the second is a spec recital that reads as an
implementation detail (the *tripwire-doesn't-name-its-own-answer* point immediately before it is excellent
and untouched), and the third is two more stale numbers a reviewer can check in the same thirty seconds as
the headline.

---

## 3 · Net line budget

Physical lines in `artifacts/design-note.md` (wrapped at ~100 chars ≈ 15 words/line). Words are the
figure that actually matters; lines are given because the file is line-wrapped.

| # | Edit | Words − | Words + | Net words | Net lines |
|---|---|---|---|---|---|
| 1 | Headline counts + 4th trap | 106 | 152 | **+46** | +3 |
| 2 | HITL authority asymmetry | 36 | 122 | **+86** | +6 |
| 3 | LY-80 + identity through credibility | 176 | 234 | **+58** | +4 |
| 4 | Identity mechanism, re-led (2 ¶) | 213 | 372 | **+159** | +11 |
| 5 | Retired position is not history | 118 | 130 | **+12** | +1 |
| 6 | Dormancy register (INSERT) | 0 | 197 | **+197** | +13 |
| 7 | Fifth load-bearing idea (INSERT) | 0 | 158 | **+158** | +11 |
| 8 | Design/instance split (INSERT) | 0 | 178 | **+178** | +12 |
| 9 | Coverage statements | 62 | 152 | **+90** | +6 |
| 10 | Characteristic failure mode (INSERT) | 0 | 128 | **+128** | +9 |
| 11 | Adaptation rewritten | 92 | 218 | **+126** | +9 |
| 12 | Two bridge shapes + qualifier | 96 | 158 | **+62** | +4 |
| 13 | Figure labels | 12 | 14 | **+2** | 0 |
| 14 | Type vocabulary | 44 | 62 | **+18** | +1 |
| 15 | Delete self-defence ¶ | 231 | 52 | **−179** | −12 |
| 16 | Compress analytic-frameworks ¶ | 226 | 92 | **−134** | −9 |
| 17a | Compress client-intake ¶ | 129 | 34 | **−95** | −6 |
| 17b | Compress supersession recital | 88 | 34 | **−54** | −4 |
| 17c | Scale numerals | 4 | 4 | **0** | 0 |
| | **TOTAL** | **1,533** | **2,491** | **+958** | **+59** |

**Where that leaves the note: 5,516 → 6,474 words.** I am not going to dress this up: **the note does not
fit 2–3 pages of core today and these edits make it longer, not shorter.** Two honest ways to read that:

**Option A — accept the note as an ~8-page document (my recommendation), and declare an appendix
boundary.** Insert a `---` and a `## Appendix — limits, scale and roadmap` heading immediately before
`## Where it breaks at scale`. That relabels 1,530 existing words as appendix without deleting a sentence,
and gives:

| | words | ≈ pages @700 w/p |
|---|---|---|
| Core (title → *What this system cannot do*, incl. all edits) | **4,732** | ~6.8 |
| Appendix (*Where it breaks at scale* + *What we would do next*, incl. edits 15–17a) | **1,335** | ~1.9 |

**Option B — hit 3 pages of core (~2,100 words), which requires cutting ~2,600 words.** The only place
that volume exists is `## From document to claim to graph`, which is 1,396 words today and 1,700 after
these edits. Halving it means dropping the ingestion-is-source-typed argument, the designed-vs-discovered-
ontology rejection, or the retrieval-and-refusal argument — each of which is directly graded. **I recommend
against it.** A tight, true note beats a short one, and the note reads as a document rather than a summary
already; the README links it as *the* note, and a reviewer who opens it is reading, not skimming.

**If only part of this is approved:** edits **1–6** are net **+558 words** and fix everything that is
*wrong*. Edits 15–17 (**−462**) can be taken without any of 7–12, which makes the wrong-fixing subset
almost exactly free.

---

## 4 · Appendix-only additions

True, interesting, and *not* worth core space. Each is one or two lines wherever the appendix lands (or in
`technical-deep-dive.md`).

1. **The adjudication receipt's measured origin.** Three of fourteen accepts on the booted corpus returned
   `200` and left the view byte-identical before the receipt existed. Good evidence that the fix was found
   by measurement rather than by reading code.
2. **The 579-pair `possible` watch-list.** Links a previous build discarded outright are now retained,
   scored, and deliberately kept *off* the analyst's desk — the thing that makes the third band real
   rather than a label. It reaches the analyst only through the coverage report, on purpose.
3. **The `/coverage` surface is deliberately kept out of the drawn graph** so the view JSON stays
   byte-stable for the determinism gate. A nice illustration of the "gates must be able to fail" rule.
4. **Per-attribute value timelines.** 213 nodes carry the full history of every value any claim asserted
   for an attribute, with report-bounded validity; 38 attributes hold more than one distinct value; 60
   edges carry a validity interval. A later conflicting value is another entry, not a silent overwrite.
5. **The derived-basing cap.** Moving basing derivation into the rebuild created a new hazard — the derived
   edge cites its premises *directly*, so ungated it would read as better corroborated than the sighting it
   rests on. A `derived-inference` gate holds it below confirmed. Worth stating because it is a fabrication
   path this change *opened* and closed in the same change.
6. **Prohibitions get no flag; tunables stay in config.** Three stages of this machinery shipped behind a
   flag that defaulted OFF, and that flag gated every *restraint* and none of the *authorisations* — so
   flag-off was strictly less safe than flag-on. The flags were deleted rather than defaulted true: a
   safety mechanism you can switch off is one the shipped build does not have. Caps are declared as **band
   names**, not multipliers, because any coefficient can drop a pair two bands and silently out of the
   queue.
7. **Within-document coreference is reading; cross-document identity is earned.** The contrastive half is
   live (18 same-document contrast separations, 3 declined groupings). The *authoritative* bind — which
   merges at full confidence and bypasses banding — ships with its permitted-category list **empty**, on
   purpose, because an uncapped fusion on a model-chosen label is the name-as-identity bug rebuilt on a
   different predicate.
8. **The extraction bake-off refused to name a winner.** Run live at five replications per model, it
   returned `NO_MEASURED_DIFFERENCE` — the gap was several times smaller than the run-to-run noise — and
   declined to rank. Dropping the undeliverable metric to force a verdict was refused. Our own
   insufficient-evidence rule turned on our own instrument. State it as a negative result, honestly
   reported; do not present it as a model-selection story.
9. **Test-suite state, if asked.** Seven corpus-facing acceptance tests fail on merged main — they encode
   frozen-corpus assumptions the re-record and the name ceiling invalidated (spelling-variant merges that
   the name cap now correctly withholds; a spoof test whose premise died because the legitimate relocation
   now fires regardless of the spoof). The golden determinism fixture is **deliberately red** under a
   strict-xfail: regenerating a golden to match new code is how a determinism gate stops being one, and the
   property is still enforced by two sibling checks. **Never say "green suite."**

---

## 5 · HONESTY CHECK

Every new capability-asserting sentence in §2, with its state on **our frozen corpus** and the exact hedge
used. Measured by me at `d60e5db` unless marked otherwise.

| Edit | Sentence asserts | State | Hedge used in the prose |
|---|---|---|---|
| 1 | 841 claims / 30 docs / 281 nodes / 415 edges / 63 gaps; 294 overlay edges; lens 83 nodes / 14 gaps | **LIVE — measured** | none needed; all five figures reproduced from a keyless boot |
| 1 | Fourth planted trap: two truthful reports of similar co-located units | **LIVE** — documents `n01`–`n06` are in the seeded corpus | stated as corpus content, not as a result |
| 2 | A rejected merge joins the same hard channel a machine wall uses and survives rebuild | **LIVE** | none |
| 2 | An analyst *accept* on the co-located pair returns `applied: false` with the ground named | **LIVE** — recorded as measured in `hitl/receipt.py` and the disclosures ledger; I did **not** re-drive the API myself | prose states the mechanism, not a count. **Owner: click accept on that pair once before the demo.** |
| 3 | LY-80 ≡ HQ-16 fuses because a *stated* equivalence reaches confirmed across two independent looks | **LIVE — measured** (0.929; 5 pairs fuse this way, incl. CASIC ≡ China Aerospace, PAF ≡ Pakistan Air Force, HQ-9/P ≡ FD-2000) | none |
| 3 | A bare name resemblance never buys a merge; 525 pairs withheld | **LIVE — measured** | none |
| 4 | The critical-attribute wall holds 177 pairs apart; the Army-vs-PAF example | **LIVE — measured**, and the example is a real wall reason string | none |
| 4 | The credibility floor routes a low-grade conflict to a human 50 times | **LIVE — measured** | none |
| 4 | The unreadable-critical third state: neither wall nor fusion, plus a named gap | **LIVE — measured** (50 raises; 107 cards carry unreadable-value reasons) | none |
| 4 | Co-location cap fires on 23 pairs | **LIVE — measured** | none |
| 4 | "presence at the cantonment confirmed, formation count unresolved, designation coverage needed" | **LIVE as a shape** — the cap holds the pair and the count gap exists | phrased as *the correct output*, i.e. the system's disposition, not as a quoted string from a screen |
| 5 | Rahwali probable @ 0.791 / freshness 0.774 / two groups; supersedes edge drawn | **LIVE — measured** with both held-back docs seeded | flagged in the edit: re-run the **staged** path before shipping |
| 5 | The retired position is marked superseded and is *not* labelled stale | **LIVE — measured** (`possible` + `superseded` flag) | stated as the measured consequence, with the reason (never reached confirmed) |
| 6 | Perishable-only confirmation cap and transition witness fire **zero** times | **WIRED, DORMANT** | *"are wired, unit-tested, and fire **zero times** here, because no attribute in this corpus carries a datable series the succession test can put in order"* — built-and-not-exercised, explicitly |
| 6 | Rarity-graded name similarity | **NOT BUILT** | *"is designed and not built"*; the *ceiling* that carries the safety argument is named as the part that exists |
| 6 | Differing designation vetoes | **NOT BUILT as a veto** | *"weaker than the design states — ships as a soft penalty rather than a veto, so what actually withholds … is the cap, which means the analyst decides rather than the rule"* |
| 6 | `stale` conditioned on a second independent look | **PARTIAL, audit-only** | *"recorded in an audit field that reaches no analyst screen, so what an analyst sees is *that* a position was retired, not how thinly"* |
| 7 | The fabrication chain: promote → draw relocation → leave queue → delete gap | **LIVE as a hazard the cap prevents** | written as what a false merge *would* do, i.e. the mechanism's justification — never as an observed output |
| 7 | Identity carries a corroboration ledger and three statuses | **LIVE — measured** (73 merges, 194 queued, 579 possible) | none |
| 8 | Facts route to their layer; collapse only within a layer, never across operators | **LIVE — unconditional in the rebuild, no flag** | none |
| 8 | 24 instance-layer nodes materialised | **LIVE — measured** (24 `presence` + 24 `instance-of`) | phrased as "24 instance-layer nodes" rather than naming a count of *units*, which they are not |
| 8 | Layered, operator-scoped **chokepoints** | **DOC-ONLY — materiality config unchanged by this PR** | **deliberately not claimed.** The prose says individuation *"lets the map say whose dependency is missing"* — which the individuation does — and stops there. Do not add a chokepoint-by-layer sentence. |
| 9 | 63 of 63 gaps carry a coverage statement, 23 with a real date | **LIVE — measured** | none |
| 9 | Refuses to invent a cadence | **LIVE** | none |
| 10 | Tests assert arrival on a surface | **LIVE as a practice** | stated as a testing rule we adopted, with the defects that produced it named as *"real defect[s] in this build"* — a confession, not a capability claim |
| 10 | The gate asserts the absence of a drawn relocation edge | **LIVE** | none |
| 11 | Identity tail folded per type and named as a collection gap; unit row 8 vs 179 | **LIVE — measured** (`GET /coverage`; 7 types named) | none. Note I quote the *unit row* rather than "seven types", because the seven include `source` and `known_gap`, which read oddly as collection gaps |
| 11 | Two of three observables are armed and cannot fire, and say so; data-gap vs engine-fault distinction | **LIVE — measured** (`no_coverage` on the replenishes wire; `never_fires` on the new-claim wire) | none |
| 12 | 39 two-hop bridge cautions, 1 direct straddle | **LIVE — measured** | none |
| 12 | An analyst can reverse identity decisions | **LIVE with one exception** | *"in either direction the evidence allows — which, with the one refusal named above"* |
| 14 | `presence` and `operator` are declared node types | **LIVE** — `config/ontology.yaml`, 15 node types / 25 edge types | none |

**Three things I deliberately did NOT put in the note, and would refuse to:**

- **Layered operator-scoped chokepoints** (spine/13 §9). The materiality block is byte-unchanged by this
  PR and one operator node exists. It is a design argument, not a capability. Roadmap.
- **Atom-keyed analyst decisions.** The design says decisions key on permanent evidence ids; the shipped
  build keys them on entity ids, and the migration is the one unstarted stage. No sentence should imply
  decisions survive a re-key by construction today.
- **Any accuracy, precision or recall figure.** The frozen answer key was **not** updated despite six new
  documents and a full re-extraction. It is EVAL-only and cannot corrupt the system, but every number
  derived from it now has an unstated denominator problem. Quote none.

---

## 6 · Knock-on edits — `artifacts/technical-deep-dive.md`

Stale in the **opposite** direction: it undersells the finished system. It was last edited at 19:26 on
2026-07-25; the commit that deleted the staging flag landed at 21:58 the same day, and ~90 commits
followed. Five corrections, all in the *Resolution* and *Credibility* chapters, all one or two sentences:

1. **~L646** — *"the thing that then refuses to fuse such a pair is stage machinery behind the
   `earned_identity` flag, which ships **off** … the wall that would close it arrives at the S3 cutover."*
   → **Wrong in both directions.** The flag does not exist (a config row carrying a retired stage marker is
   now a construction-time error), and the wall fires 177 times. Replace with the measured state.
2. **~L691 and the knobs table ~L1889** — *"Exactly one attribute is declared critical
   (`variant.operator_branch`) … inert today because no claim in the corpus actually states
   `operator_branch`"* → two attributes are declared critical (`unit.service_branch`,
   `trading_org.origin_country`); `operator_branch` is `supporting`; the corpus states these and the wall
   is live. Also fix *"0 perishable-true"* — four `(type, attribute)` pairs now declare
   `time_role: perishable`, though the consuming cap is dormant (say both).
3. **~L675 and ~L709** — *"source-asserted identity [is] structurally raise-only … can never, by itself,
   merge"* → superseded by `confirmed_identity_may_fuse` (config line 176, default on): a stated `same-as`
   that reaches confirmed across independent groups now fuses. Five pairs do.
4. **~L692** — *"it fires zero times on this corpus because no in-band pair straddles a wall"* → one direct
   straddle plus 39 two-hop cautions from the later mechanism.
5. **~L715 and ~L895** — *"the credibility machine confirms **12 nodes and 2 edges** at default boot (13 on
   the full corpus)"* → **19 nodes and 8 edges** at default boot; 21 nodes on the full corpus.

Lowest-effort framing for all five: they are the same edit — *"this shipped behind a flag that is now
deleted; here is what it does on the real corpus."* If the deep-dive is what a reviewer is pointed at as
the appendix, this is the second-highest-priority fix after the design note's headline numbers.

---

## 7 · Owner checklist before this ships

1. Approve or cut edits 7–12 (the argument). Edits 1–6 (the corrections) should ship regardless.
2. Decide Option A (declare an appendix boundary) or Option B (deep cut). My recommendation: A.
3. **Re-run the staged worked-query walkthrough once** and confirm three things by eye: the retired
   Rawalpindi edge reads `possible` + `superseded` (EDIT 5), the three-hop chain still resolves, and the
   nine-citation figure in `## The worked thread` still holds — that figure predates the re-record and I
   did not verify it.
4. **Click accept on the co-located pair once** so the `applied: false` receipt is something you have seen
   rather than something you are quoting (EDIT 2).
5. Delete or banner `artifacts/design-note-v2.md`. It is a superseded snapshot kept for a diff, README
   links only `design-note.md`, and a reviewer who opens the higher version number gets a materially wrong
   picture of the system.
