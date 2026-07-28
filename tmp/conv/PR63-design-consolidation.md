# PR #63 — what actually changed, at design level

> **⚠ READ `PR63-VERIFICATION-CORRECTIONS.md` FIRST.** Two adversarial verifiers re-measured every
> claim in this document against the code at `d60e5db` and found 25 issues — 3 fatal, 7 high. That file
> **overrides this one** wherever they disagree. Do not quote a number or a live/dormant label from here
> without checking it there.

*Internal working note for the project owner. Everything marked LIVE below I booted and measured myself
in `wt-SCOPE63` at HEAD `d60e5db`; everything marked DORMANT I looked for and could not find firing.
Where the four scout reports disagreed, I re-ran the check rather than picking a side.*

**The measurement baseline** (default boot, the configuration the app actually ships with — two Rahwali
documents held back for the demo): 281 nodes, 415 edges, 63 known gaps, 85 events, 841 seeded claims.
19 nodes confirmed, 197 probable, 63 possible. With the withheld documents included it is 294 / 424 / 78.
Before the PR it was 160 / 73 / 18 / 450 claims. Those are the numbers to quote from now on.

---

## 1. The one-paragraph scope

PR #63 describes itself as a resolution redesign in which "the resolved partition is byte-unchanged on
the frozen corpus, every mechanism additive/dormant." **That sentence was true for about the first thirty
of its 249 commits and is now false by a factor of five.** What actually merged is three pieces of work
stapled together on one branch. First, the resolution redesign proper — identity graded like any other
assessment. Second, a *structural replumb* of the knowledge layer that arrived later and was never in the
PR description: the graph now distinguishes a weapon **design** (shared by everyone who fields it) from an
**instance** of it (one operator's holding, at one place, at one time), which added two node types and four
edge types that did not exist before, so the partition could not possibly be byte-identical. Third — and
this is the one people will trip over — **the frozen corpus was itself re-recorded and grew by six
documents**, and that re-record was adopted as the new seed. So roughly half the visible change in the
graph is *data*, not resolver logic, and after the fact the two cannot be separated. The honest framing
is: this was a substrate change to the knowledge layer plus a data refresh, not an additive bolt-on. It
is a genuinely stronger system than what preceded it, and its own paperwork undersells it in almost every
document while the PR body oversells its safety.

---

## 2. The design changes that matter (ranked)

Ranked by how much each one would change a reviewer's assessment of the system, not by lines of code.

### 1. Identity became an evidence-backed assessment carried at possible / probable / confirmed — **LIVE**

**Old position.** A merge was the boolean output of a similarity score crossing a threshold. Two mentions
either became one node or they didn't, and if they didn't, the near-miss was thrown away.

**New position.** A merge is a *claim about the world* — "these two profiles are one entity" — and it
accumulates its own corroboration ledger and carries one of three statuses, exactly like any factual
claim. `possible` is a retained watch-list link deliberately kept *off* the analyst's desk; `probable`
is a candidate merge routed to a human; `confirmed` collapses the view while keeping the identity link
underneath for audit. Measured today: 73 completed merges, 194 items in the analyst's merge queue, and
**579 latent `possible` links** that under the old design would simply have been discarded as "not
similar enough" and left no trace.

**Why it's better for real-world OSINT.** The whole system's selling point is that it separates what is
confirmed from what is merely probable, and names what it doesn't know. Under the old design the graph's
own *skeleton* was exempt from that discipline — the shape of the graph was asserted with no evidentiary
standard at all, and every downstream confidence number was computed on top of an unexamined structural
guess. This closes the last place in the system where something was asserted without provenance.

**Load-bearing idea:** this is the candidate fifth. See the verdict below.

### 2. Identity assertions now go through the same credibility machine as any other claim — **LIVE**

**Old position.** A source saying "LY-80 and HQ-16 are the same missile" could only *raise* a merge score;
it could never, on its own, merge anything. That was a deliberate safety property (source-asserted identity
was structurally raise-only).

**New position.** A stated same-as claim is scored, pooled into independent looks by the *same*
independence machinery every other fact uses, and put through the *same* status assignment. It fuses only
if it reaches confirmed on enough independent groups — one document, at any grade, still cannot fuse
anything. Measured today it confirms exactly five pairs: LY-80 ≡ HQ-16, HQ-9/P ≡ HQ-9P, HQ-9/P ≡ FD-2000,
PAF ≡ Pakistan Air Force, CASIC ≡ China Aerospace Science and Industry Corporation.

**Why it's better.** The old rule was safety-by-blanket-distrust: because we couldn't grade an identity
assertion, we discounted all of them. That is the same reflex the project criticises elsewhere. Now the
grading machinery does the work, so a well-corroborated statement of equivalence counts for what it is
worth and a grade-E spoof counts for nothing. It is the cleanest single illustration of the whole thesis.

**Note for the owner:** *no scout except one caught this, and both the design note and the technical
deep-dive still assert the opposite* — the deep-dive says source-asserted identity "can never, by itself,
merge" a pair. That is now factually wrong, and it is wrong in the direction of underselling. It also
makes the design note's flagship LY-80/HQ-16 example wrong: the note says the only thing joining them is
a shared manufacturer and component set, when in the shipped system two independent credible sources
*say so*.

**Load-bearing idea:** #2 (credibility), extended to a new object.

### 3. The design/instance split — a weapon type is not a weapon deployment — **LIVE**

**Old position.** Identity was keyed on type-plus-name. "HQ-9" was one node. Every sighting of an HQ-9
anywhere, by anyone, piled onto it.

**New position.** The knowledge layer is stratified. A **design** (manufacturer, components, engagement
radar, chokepoints) is legitimately singular and shared by everyone who fields it — a supply-chain query
*wants* one HQ-9 node. An **instance** is operator-bound: a *presence* ("this operator's HQ-9, observed at
this site, in this window") born from observation evidence, or a *formation* (a designation-bearing unit
with a command chain) minted only when organisational evidence actually exists. Each fact is routed to
its layer at build time; merging happens only *within* a layer and never across operators. Measured today:
24 presence nodes and 24 design-links in the shipped graph, plus an operator node type. The old offline
"work out where units are based" pass was deleted and its derivation moved inside the rebuild, so the
basing edge is now recomputed from its two premise claims every time rather than frozen into the evidence
log as an invented claim.

**Why it's better.** Without it, the answer to "where does *Pakistan's* HQ-9 capability break" is
structurally unanswerable — Pakistan's logistics partner and China's collapse onto one name-keyed node and
every answer gets forced up to the shared design layer. This is the change that makes the use case's
headline question askable at all. It is also the structural answer to "how do you avoid fusing China's
HQ-9 with Pakistan's", which is the first thing a defence reviewer will ask.

**Load-bearing idea:** #1 (the bi-level graph) — this is a *second* axis of stratification inside the
knowledge layer, orthogonal to the evidence/knowledge split.

### 4. A false identity merge is a *fabrication path*, and the co-location cap is the rail that blocks it — **LIVE (23 pairs)**

**Old position.** Two co-located batteries that looked similar got merged; if they later showed at two
sites, the system read that as one unit moving.

**New position.** Sharing a site, a design and an operator is *presence* evidence, not *formation*
evidence — two batteries at one airfield share all of that by construction. So co-location alone is capped
at probable and stays in the analyst's queue. Confirming they are the same *unit* needs a unit-level
discriminator: a designation, a serial, witnessed continuity, or a human.

**Why this is the sharpest idea in the PR.** The reasoning behind it is worth memorising because it ties
resolution directly to the non-negotiable. Because "unit is based at site" is a *functional* fact keyed on
the unit, fusing two genuinely different co-located units does not merely produce one node too few. Their
two positions become one unit's before-and-after; the supersession machinery then promotes that pair,
**draws a relocation edge nobody ever reported**, marks the pair machine-adjudicated so it *leaves* the
analyst's queue, and **deletes the honest Known Gap on the unit count**, converting an "insufficient
evidence" into a "stale". One identity error becomes a fabricated movement assessment with the human
removed from the loop and the system's own admission of ignorance erased. That is the disqualifying
failure, arrived at from an unexpected direction. The corpus re-record deliberately plants this trap
(two truthful reports of 22 AD Regt and 47 AD Regt both at Pano Aqil), which makes it demonstrable live.

**Load-bearing idea:** this is anti-fabrication machinery — the non-negotiable itself, mechanised.

### 5. Hard walls are declared over attributes and computed from data — and the walls are credibility-gated — **LIVE (177 walls)**

**Old position.** The only real walls were geography and one hand-maintained list of forbidden pairs. A
stated disagreement about *which country* or *which service* was not a wall at all — just a small penalty.

**New position.** Each attribute is declared, per entity type, as *critical* (a stated disagreement is a
hard veto, applied before scoring, and it travels transitively), *supporting* (agreement helps, disagreement
queues, never blocks) or *neutral* (both values kept with provenance, no bearing on identity). Two mentions
that state different operating services can never merge, however similar otherwise. Measured: 177 walls,
e.g. "11 Air Defence Brigade" held apart from "22 Air Defence Squadron" because one states Pakistan Army
and the other Pakistan Air Force.

Three refinements make it honest rather than brittle: **the wall is itself credibility-gated** — a single
low-grade source cannot shatter a well-supported identity by asserting a conflict; below the grade floor
it routes the disagreement to a human instead (~50 such raises). **Absence is never conflict.** And where
a critical value is *stated but unreadable* — the two sides differ but at least one isn't in any declared
equivalence class, so the system cannot tell a genuine disagreement from a spelling variant — the honest
outcome is **neither wall nor fusion, plus a named gap** (40 such pairs today). That third state is the
generalisable principle: *a gap must bind the fusion path, not merely annotate it.*

**Note:** the config comment next to this mechanism still says it is "currently INERT on the frozen corpus
because no variant STATES operator_branch", and the technical deep-dive says the same. Both are now wrong —
the re-recorded corpus states it 74 times. The running code is the fact.

**Load-bearing idea:** #2 (credibility), applied to the graph's structure.

### 6. Time became a first-class primitive, so an update is not a contradiction — **LIVE for the timeline, DORMANT for the two mechanisms that consume it**

**Old position.** Each attribute held one value, first-claim-wins. A later, different value looked like a
contradiction — which meant a unit that had simply *moved* looked like two different units, and the system
systematically shattered every entity that had changed.

**New position.** Every value carries its reporting date and, where stated, a validity window; the reporting
date is an *upper bound* on validity, never the truth. Nothing is overwritten — a node becomes a timeline.
Measured: 213 nodes carry per-attribute history, 38 attributes hold more than one distinct asserted value
(one component's designation holds 13), 60 edges carry validity intervals. A better intelligence product in
its own right, quite apart from the identity use.

**The honest half.** The two mechanisms built *on top* of the timeline are dormant. The classifier that
decides whether a value series reads as an ordered change over time returns "ordered" **zero times** on this
corpus. So the **perishable-only confirmation cap** (a merge carried only by a here-today-gone-tomorrow
signal is held at probable) never fires, and the **explicit-transition witness** (a source that asserted both
the before *and* the after state counts as durable identity evidence) is called three times and hits zero.
Both are built, unit-tested and reachable — the corpus contains no datable value trajectory to exercise them.
**The design note currently leads its identity paragraph with the perishable cap.** That is the one sentence
in the note describing something a reviewer cannot see happen.

**Load-bearing idea:** #4 (adaptation) — this is the temporal substrate freshness and supersession sit on.

### 7. An unresolved identity tail is a reported collection gap, not hidden fragmentation — **LIVE (7 types named)**

**Old position.** Fragmentation was a defect to be fixed by merging more aggressively. The design corpus
explicitly retracts that framing.

**New position.** Merge aggressiveness is an *operator policy dial* encoding an organisation's data richness
and risk tolerance; the algorithm's job is to make the cost of each setting legible. Residual fragmentation
is *correct* where two documents genuinely cannot be correlated — what makes it safe rather than silent is
that it is reported as a measured gap that drives collection tasking. A live endpoint folds the identity tail
per entity type and names the types where unconfirmable links outnumber confirmed merges. It names seven
today. The starkest row is `unit`: 8 confirmed, 97 probable, 82 possible — an honest statement that the order
of battle is the part of this picture open sources least support.

**Why it's better.** This is the non-negotiable — "insufficient evidence, and here is what is missing" —
extended from facts to identity, and it plugs straight into the existing coverage/adaptation surface.

**Load-bearing idea:** #4 (adaptation). This is the strongest thing to say about adaptation in the demo.

### 8. Every gap now states when coverage is due, and refuses to invent a cadence — **LIVE (63/63)**

**Old position.** 34 of 37 gaps satisfied "name when next coverage is due" with a blank. To an analyst a
blank is indistinguishable from a field nobody filled in. The second clause of the non-negotiable was
structurally unmet.

**New position.** Every gap carries a derived coverage statement: the date and revisit interval where the
source registry supports one (23 of 63 today), otherwise *which source class could close it and why that
class has no revisit date*, otherwise that it is a structural limit rather than a collection lapse. And it
**refuses to invent** — a slot with no declared provider contributes nothing rather than inheriting a
satellite constellation's 7-day revisit, on the stated ground that a fabricated collection date is the worst
kind of fabrication because it is *actionable*.

**Load-bearing idea:** the non-negotiable, clause two, finally mechanised.

### 9. A wall must produce analyst work, not silence — **LIVE (39 + 2 + 7)**

**Old position.** A refusal to merge was invisible: no edge, no queue item, no gap — indistinguishable from
two mentions that never resembled each other.

**New position.** Three shapes. A candidate whose merge would *itself* fuse two clusters a wall holds apart
surfaces as a top-priority item (2 today). A subtler case — one fragment proposed as the same entity as
*both* sides of a wall, where each card individually looks like an ordinary question and the *absence* of the
deciding attribute is doing the work of permission — appends a caution naming the missing discriminator and
stating that at most one of the two can be true (39 today). And a cross-type refusal now raises a named gap on
*each* endpoint (7 today), because fusing would assert a type neither source states while fragmenting silently
hides the disagreement.

**Load-bearing idea:** #3 (HITL as attention-triage).

### 10. HITL gained a receipt — and an explicit, deliberate limit on analyst authority — **LIVE**

**Old position.** "An analyst decision mutates graph state." True in principle; the live path was broken in
four separate layers. The decision writer and the replay had drifted apart on record shape, so replay silently
skipped every real decision; the learned bar was keyed on *display names* rather than entity ids, so it mapped
to nothing; a human's reject only decorated a reasons field and never joined the hard veto channel, so the
resolver went on proposing the fusion the human had just refused; and a refused instruction said nothing at
all — it returned success because the *log append* succeeded.

**New position.** Decisions key on ids. A human's reject joins the same hard channel a machine wall uses. And
the acknowledgement is **derived by reading the rebuilt view** — what was received, whether it landed, on what
ground — never from "did the write succeed". Measured before the fix: 3 of 14 accepts left the view
byte-identical and said nothing; after, 14 of 14 acknowledged.

**The amendment worth stating out loud.** HITL is *not* unconditional authority. On the co-located battery
pair, an analyst pressing **accept** gets `applied: false`, with the co-location cap named as the ground —
because honouring it would manufacture the fabricated relocation described in item 4. The general rule the
project lands on: *an analyst can overrule a machine **inference**, but cannot instruct the system to assert an
identity the evidence forbids; the disagreement is surfaced rather than settled by seniority.* The reject
direction does propagate, does mutate the graph, and does survive rebuild.

**This is currently the note's largest exposure** — see §5.

### 11. Safety flags were deleted rather than defaulted on — **LIVE**

Three stages of this work had landed behind flags that shipped **off**, so the shipped build ran without the
machinery — and two of the dormant mechanisms were precisely the ones closing the fabrication path. Worse, one
flag gated all the *restraints* and none of the *authorisations*, so flag-off was strictly less safe than
flag-on. The resolution: the flags were **deleted, not defaulted true** — "that is the difference between *the
flag defaults to on* and *there is no flag*: the second cannot drift". A leftover staging marker in config is
now a loud construction-time error rather than a silently ignored key. Companion rule: **tunables** (thresholds,
caps, ceilings, floors) stay in config; **prohibitions** do not — "a boolean with no number to tune is a switch
for turning a prohibition off."

A related detail worth knowing: the caps are declared as **band names**, not multipliers, because at the shipped
thresholds a ×0.5 penalty drops a pair two bands and silently out of the analyst's queue entirely. "Contrast
means *not automatically*, never *not at all*."

**Load-bearing idea:** governance, and a good answer to "how do you know the thing you built is the thing that
runs".

### 12. A tripwire that cannot possibly fire now says so — **LIVE**

**Old position.** An armed tripwire reported that it was watching N nodes. Two of three shipped observables
were watching for a kind of relationship the graph holds **zero** of, and for nodes that do not exist — and
rendered as ordinary armed wires.

**New position.** A second monitoring question is asked: given that the wire can see everything, can the thing
it watches for occur here at all? Verdicts are derived from the trigger's own compiled shape using the very
helpers the evaluator uses at fire time, and are conservative in the safe direction — a verdict is returned only
when the missing thing can be *named*; everything undecidable falls through to "reachable", explicitly not a
clean bill of health. It distinguishes a *data* gap (self-healing — the next document arms it) from a
*modelling* fault (no volume of documents fixes it; a human must edit the ontology).

**Why it matters:** an armed tripwire that cannot fire converts an absence of alerts into an all-clear. That is
the monitoring-side twin of item 4.

**Load-bearing idea:** #4 (adaptation).

### 13. The flagship relocation beat went from firing nothing to firing — **LIVE**

Three defects, each invisible until the one in front of it cleared: one basing edge with an unstated site type
withdrew *every* supersession nomination the unit had (a veto cast by an unrelated edge); a half-bounded
interval ("based at Nur Khan *until* Oct 2021") was treated as undated; and "this unit's current position" was
decided by sorting internal ids, so the alert reported the unit's *oldest* basing as its before-state. The wire
now fires one alert: unit_hq9b, Rawalpindi → Rahwali, probable, four backing claims. Implementation detail, but
it is the hero beat, so it belongs on the list.

### 14. A "stale" label now requires the assertion to have once been established — **LIVE (partial, disclosed)**

Calling a superseded assertion *stale* asserts "we knew this and the world moved on". Applying that to something
that never reached confirmed tells the analyst a history that never happened. So retirement-to-stale is now
conditioned on the retired assertion having reached confirmed magnitude. Deliberately a **partial** close: it is
*not* also conditioned on having more than one independent look, because the full bar would flip this project's
own flagship relocation beat from "history" to "open question" across eight behavioural specs. The shortfall is
recorded in an internal marker that — the team then discovered — **reaches no analyst surface at all**. Disclosed,
not fixed. Fine to say out loud; not fine to claim as complete.

---

### Verdict: should "identity is itself an evidence-backed assessment" be promoted to a fifth load-bearing idea?

**Yes. Promote it.** Here is the argument, and the counter-argument I considered.

**The case against** is that it looks like a restatement of load-bearing idea #2 (credibility →
confirmed/probable) applied to one more object type, and that adding a fifth idea to a set of four that a
reviewer has to hold in their head is a real cost. Idea #1 already says the knowledge layer is *derived* from
the evidence layer, and one could argue that graded identity is just what "derived" honestly means.

**The case for, which I find decisive, has three legs.**

*First, it changes what the system is, not just how well it does something.* The other four ideas are about how
claims are handled. This one says the **graph's own skeleton is a claim**. Under the old design, the shape of
the graph — which mentions are one thing — was the single assertion in the system that carried no provenance,
no confidence and no route to a human, and every credibility number computed on top of it inherited that
unexamined guess. That is not a refinement of idea #2; it is the discovery that idea #2 had a blind spot at its
own foundation. A reviewer who is grading "credibility, triage, adaptation" will recognise that immediately.

*Second, it is load-bearing in the literal sense: remove it and the non-negotiable breaks.* Item 4 above is the
proof. A single false merge does not degrade the graph gracefully — it manufactures a movement assessment nobody
reported, removes the human from the loop by marking the pair adjudicated, and deletes the system's own
statement of ignorance. That is the disqualifying failure, reached through the structure rather than through the
text. None of the other four ideas prevents it. This is not architecture for its own sake; it is the load path.

*Third, it is what makes the answer to "how do you sustain judgement as sources close" different from
everybody else's.* Idea #4 currently answers that with freshness decay and an alias table. The strongest
version of that answer is now "the system reports the identity it cannot establish as a collection gap, per
entity type, with what would close it" — the `unit` row saying 8 confirmed against 179 unconfirmable is a more
sophisticated statement about the limits of open-source OSINT than anything else the demo produces.

**How to phrase it** (one line for the spine overview and the design note, no new machinery implied):

> **5. Identity is an assessment, not a preprocessing step.** Which mentions are one entity is itself a
> claim about the world — graded possible/probable/confirmed against its own corroboration, held apart by
> declared walls that are themselves credibility-gated, read across time so an update is not mistaken for a
> contradiction, and, where it cannot be earned, reported as a named collection gap rather than hidden as
> fragmentation or forced into tidy density. A false merge is not untidiness — it is a fabrication path.

**Do not** phrase it as "we rebuilt entity resolution". That reads as engineering. The point is that the
evidentiary discipline was turned on the system's own structure.

---

## 3. What did NOT change (and must not be claimed)

**Genuinely dormant — built, tested, reachable, no triggering data.**

- **The perishable-only confirmation cap.** Zero firings. The classifier it depends on returns "ordered"
  zero times on this corpus. *The design note leads its identity paragraph with this.* Either re-lead with
  the critical wall (177 firings) or keep it and say plainly that it is built and unexercised.
- **The explicit-transition witness** (a source asserting both before and after counts as durable identity
  evidence). Called three times, hits zero.
- **The withheld-escalation channel** — config-gated off by its own shipped ceiling. Zero entries. It only
  becomes live if an operator tightens one setting. Fine; the config says so.
- **Authoritative within-document coreference.** The list of coreference categories permitted to bind
  authoritatively is **empty in shipped config**. A document's own "the battery… it… the unit…" therefore
  never binds automatically. This is deliberate and well-reasoned — an authoritative bind merges at full
  confidence and bypasses all banding, so no cap restrains it — but it means the "within-document coreference
  is reading, not inference" idea is *specified and gated off*, not live. The weaker half is live: 18
  same-document contrast separations are drawn and 3 groupings were declined.
- **The discriminator ladder's top rung.** The design says a *differing designation* vetoes a formation merge.
  It ships as a *supporting* attribute, i.e. a soft penalty. What actually withholds a co-located formation
  merge is the co-location cap — i.e. the analyst decides, not the machine. Weaker than the ladder claims.
  Disclosed already; keep it disclosed.
- **Rarity-graded name similarity.** The mechanism that was supposed to grade names by how discriminating
  they are was deferred and has no implementation. Nothing depends on it, because what the safety argument
  rests on is the *ceiling* (a name alone never exceeds the weakest verdict), which holds whether the score is
  graded or flat. Must not be claimed.
- **Layered, operator-scoped chokepoints.** The argument that chokepoints split into design-inherent (inherited
  by every operator) and per-operator sustainment ones is **document-only**. The materiality configuration is
  byte-unchanged by this PR. Roadmap.
- **The last stage of the replumb** (cutting the name key out of node addressing; migrating analyst decisions to
  key on permanent evidence ids rather than derived node ids) is **not started**. Analyst decisions currently key
  on entity ids, which is an improvement on names but not the design target.

**What regressed or was deleted.**

- **Manufacturer and trading-org spelling variants no longer merge.** The name cap fires on 525 pairs and binds
  the fast bootstrap path as well as the scoring loop. The per-type auto-merge floor shipped in an earlier PR
  specifically to collapse "Taian" / "Taian (Wanshan) special-vehicle works" and the two SINO-GALAXY spellings —
  those now stand apart. This is a deliberate precision-first trade, but it is a trade, and the graph is more
  fragmented than before on exactly the types the previous work targeted. (Partly offset by item 2 above, which
  fuses five pairs on stated evidence instead.)
- **Seven corpus-facing acceptance tests fail on merged main.** I ran the suite twice, cleanly, and got the
  same seven both times — so they are not flaky. They are the frozen-corpus assumptions the re-record and the
  name cap invalidated: three per-type auto-merge tests expecting the CPMIEC and Taian/Wanshan spelling variants
  to collapse (they no longer do); two fragmentation tests; one merge-provenance test; and the relocation *spoof*
  test, which asserts that staging the planted spoof fires no relocation alert — but the legitimate Rahwali
  relocation now fires from the base evidence regardless of the spoof, so the assertion's premise no longer
  holds. Not yet reconciled. Nobody should claim a green suite. **The worked-query hero tests all pass.**
- **The headline golden-determinism fixture is deliberately red** under a strict expected-failure marker, with
  the stated reasoning that regenerating a golden to match new code is how a determinism gate stops being one.
  The property is still enforced by two sibling checks. Defensible, but a reviewer who greps will find a red
  test and needs the one-line explanation ready.
- **The frozen answer key was not updated** despite six new documents and a full re-extraction. It is
  EVAL-only and cannot corrupt the system, but any accuracy number derived from it now has an unstated
  denominator problem on top of the pre-existing one. Don't quote eval numbers.
- **The offline basing pass was deleted** — deliberately, its derivation moved inside the rebuild. Net good
  (the derived edge is now recomputed rather than frozen into the evidence log as an invented claim), and it
  gained a new cap so it can never reach confirmed, since it cites its two premise claims directly and would
  otherwise read as *better* corroborated than the sighting it rests on.

**One doc-versus-code contradiction inside the *new* material.** The decision ledger states that alias-table
membership "buys a comparison, never a merge". In the shipped resolver, alias equivalence remains a full-confidence
bootstrap that bypasses banding, and is explicitly exempt from the name cap. The code's reasoning is sound and
written down in the code: an alias link is a *curated or analyst-accepted statement* of equivalence, a rung above
a string match, and it is the mechanism by which an analyst's accepted merge sticks across rebuilds. But it is a
conscious departure from a decision recorded in the ledger, and it lives only in a code comment. Amend the ledger.

---

## 4. The design-corpus consolidation plan

Endgame rules apply: smallest change that works. **I am not proposing a spine rewrite.** Most of this is
one-line status corrections. Ordered by value-per-minute.

### Before the demo — do these

**(a) Fix the numbers in the design note.** Five places plus the architecture figure say 492 claims / 26
documents / 169 nodes / 80 edges / 20 gaps. Live is **841 claims / 32 documents / 281 nodes / 415 edges / 63
gaps** (default boot). The subject-lens figure (30/52/8) is also stale and needs re-deriving before it is
quoted. This is the one document a reviewer is guaranteed to read, and every number in it is falsifiable in
thirty seconds by running the app. *Highest value, lowest effort item in the whole list.* Consider making the
counts a generated line rather than typed prose, so this cannot rot again.

**(b) Fix the two places the design note is now factually wrong, not merely stale.**
  1. The LY-80 ≡ HQ-16 example — the merge is now carried by two independent sources *asserting* the
     equivalence, not by shared neighbours. As written it undersells the best mechanism in the PR.
  2. The unqualified claim that an analyst decision mutates graph state. Add the amendment: reject propagates
     and survives rebuild; accept can be refused when honouring it would assert an identity the evidence
     forbids, and the refusal is returned with its ground. Frame it as designed asymmetry, because it is one.

**(c) Re-lead the note's identity paragraph with a mechanism that fires.** Swap the perishable-cap sentence
(0 firings) for the credibility-gated critical wall (177) or the co-location cap (23), and add one sentence on
the design/instance split — currently the note does not mention presences at all, and it is the structural
answer to the most obvious defence-reviewer question.

**(d) Correct four status headers.** The redesign docs say "design proposal, not implemented / nothing here
changes the running system yet" and "PROPOSED… not implemented; not started" for machinery that is demonstrably
live. Read literally they invite a reviewer to discount the whole thing as vapour. Replace each with one honest
line — "shipped except the final name-key stage; see the progress board" — and point at the progress board,
which already records the true state. Two-minute edit, removes the worst misreading risk in the corpus.

**(e) Correct the one calibration doc whose headline is false.** The line asserting the resolved partition is
byte-unchanged and every mechanism dormant is where the PR body's framing came from. Rewrite the opening
sentence to state what actually moved. Anyone who reads it and then walks into the demo carries a
"nothing changed" belief into a visibly different graph.

**(f) Fix the technical deep-dive's Resolution chapter, if it is being shown to anyone.** It was last edited
two hours before the flag deletion and is stale in the *underselling* direction on four separate claims: that
the earned-identity machinery "ships off" (the flag no longer exists), that the critical wall is inert (177
firings), that the bridge alarm fires zero times (it fires), and that source-asserted identity can never merge
(it merges five pairs). If it is the appendix a reviewer is pointed at, this is second only to (a).

**(g) One line in the boot context.** The repo map still lists only the first ten spine docs, so the four new
design docs and the working-principles doc are unreachable from the file every agent reads first. Also correct
the corpus-size figure in the same table.

**(h) Delete or banner the superseded design-note snapshot.** A reviewer who clones the repo and opens the file
with the higher version number in its name gets a materially wrong picture — wrong counts, and a description of
the hero query permanently refusing, which stopped being true a week ago.

### Not before the demo — after, or never

- **Rewriting the marquee resolution doc.** It is two generations stale: it prints a merge formula, a band set
  and a three-outcome decision that no longer exist, and its open-questions list asks for things long since
  closed. It should eventually be retitled as the historical statement of the relational-ER commitment with all
  mechanism forwarded to the new docs — and every threshold in the replacement should be a *pointer* to config,
  never a printed number, since printing numbers is exactly how it rotted. But this is an hour of careful work
  and it is not what a reviewer opens first. **After.**
- **The same treatment for the detailed-design doc's resolution section**, which repeats the same superseded
  numbers with more authority. **After.**
- **The structural reorganisation** — collapsing resolution content out of seven documents into one current
  mechanism doc, demoting the implementation plan and calibration handoff out of the design folder into the plan
  folder, keeping the decision ledger as an appendix. Correct diagnosis, right long-term shape, **wrong week**.
  Do the status-header fixes now; do the reorganisation never, or after the deadline.
- **Add the fifth load-bearing idea to the spine overview** — worth doing, five minutes, but only if (a)–(d)
  are done first. The overview's build-order section also still reads as forward-looking on a finished system.
- **Reconciling the word "layer"**, which now means two different things in two config files and genuinely
  disagrees on one concrete type (one file routes a site to the design layer; the other selects an instance-layer
  scoring profile for it). They are genuinely different questions sharing a word. A careful reviewer could trip
  on it; most won't. **After.**
- **Striking two of the four self-corrections one design doc files against itself** — two were fixed by the very
  PR that shipped alongside it (place identity is now decided *before* the merge fixpoint, and the licensing quote
  now reaches the queue). Leaving fixed defects on the record makes the two honest ones look like boilerplate.
  Nice-to-have.
- **The UX brief** was untouched and now describes a surface the system no longer has. Internal document, not
  submitted. Just don't hand it to anyone.
- **Amend the alias decision in the ledger** to the shipped semantics. Correctness of the record, not demo risk.

### Length

The design note is roughly 5,500 words — about three times its 2–3 page budget — with no appendix boundary
declared. There is no room for the identity material until something is cut. The cuts are available: a
231-word paragraph defending the breadth of the work against an objection nobody has raised, a 226-word
roadmap paragraph about encoding analytic decision frameworks that are not built, a 129-word passage about
customising intake for a client that is a sales pitch rather than a design argument, and the second half of a
supersession paragraph that recites four conditions like a spec. That is ~600 words freed, which is roughly
what a properly-written identity section costs.

---

## 5. Risks to the demo and the non-negotiable

**Ranked by probability × damage.**

1. **A reviewer runs the app and the first paragraph of the design note is wrong by 70–400%.** Near-certain
   if unfixed, and it is the worst kind of error to be caught on because it costs nothing to fix and signals
   that nothing else in the document was checked either. Fix (a) above.

2. **A reviewer clicks accept on the flagship co-located pair and it is refused.** The note says, in bold, that
   an analyst decision mutates graph state and that an analyst can undo the machine's identity decisions. On
   the demo's own headline pair, accept returns "not applied". The refusal is *correct* — honouring it would
   fabricate the relocation — and the reasoning is genuinely impressive. But right now a reviewer *discovers*
   it rather than reading it, and a discovered contradiction reads as an overclaim caught, while a stated one
   reads as design judgement. Fix (b2). **This is the single most catchable contradiction in the deliverable.**

3. **The design note leads its identity claim with a mechanism that fires zero times.** If asked "show me",
   there is nothing to show. Not fatal — "built, and this corpus has no datable trajectory to exercise it" is
   an acceptable answer — but it is a weak place to put the lead sentence when 177 firings are available. Fix (c).

4. **The technical deep-dive actively contradicts the running system on four points, all in the direction of
   underselling.** If it is the appendix, a reviewer reads "the wall that would close this arrives later" about
   a wall that fires 177 times. Fix (f).

5. **Seven failing acceptance tests and one deliberately-red golden.** Nobody should say "the suite is green".
   Have the one-line explanation ready for the golden (regenerating a determinism fixture to match new code is
   how it stops being a determinism gate; the property is enforced by two sibling checks) and either fix or
   openly own the seven.

6. **The hero thread survives — but its quoted numbers have drifted.** Good news first: I ran the worked-query
   acceptance tests on merged main and **all six pass keyless**, including the ones asserting that the chain walks
   three hops, that every citation resolves to a real claim, that the chain terminates on an assertable link, and
   that a below-band link is reported rather than hidden. The structural shape of the demo thread holds. But the
   note quotes exact figures measured before the re-record, and at least one has moved: the 2021 Rawalpindi
   position's freshness factor is quoted as **0.107** and now measures **0.110**. Small, but it is the kind of
   number a reviewer reads off the screen and compares. The confidence and freshness figures for the post-reveal
   Rahwali position (0.790 / 0.774) and the "nine citations" count are all pre-re-record and I could not check them
   without running the reveal. **Re-run the walkthrough and re-derive every number in that section before the demo.**

7. **The hero unit's basing picture is noisier than the note implies — but the planted trap is handled correctly.**
   The flagship unit now carries seven basing relationships, not two: Rawalpindi and Rahwali plus Karachi, Pano Aqil,
   Sargodha, and two that are not really places at all but descriptive phrases the extractor emitted as sites ("air
   defense node in vicinity of a known PAF forward operating base", "fortified air defense site, Malir District").
   A reviewer who clicks the unit sees all seven. Two things make this survivable and one makes it a genuine asset:
   every one of them is graded — the descriptive pseudo-sites sit at *possible*, and **the Sargodha edge, which is
   backed by the planted false-attribution document, reads *insufficient*** — so the system is visibly refusing the
   trap rather than asserting it. Have that answer ready rather than being surprised by the fan-out; it is a better
   demonstration than a tidy two-site picture would be.

7. **On the non-negotiable itself, the change set is a net strengthening, not a risk.** Every gap now names when
   coverage is due (63/63, up from 4 of 18 with any date at all) and refuses to invent a cadence. A silently-refused
   analyst instruction now returns an explicit acknowledgement derived by reading the rebuilt view rather than by
   trusting the write. A derived basing edge is capped below confirmed so it cannot out-rank the sighting it rests
   on. The one anti-fabrication path this PR *opened* — deriving basing inside the rebuild, which could have made
   an inference read as better corroborated than its premises — was identified and capped in the same change.

8. **The residual honesty debt**, all already disclosed and all fine to state: independence is detected by
   publisher rather than by evidential lineage, so where one outlet openly reads another the system may count two
   looks where a strict reading sees one; the marker recording how thinly a retirement is evidenced reaches no
   analyst screen; and the identity coverage report is deliberately kept off the drawn graph so the graph stays
   byte-stable. State them; they cost nothing and they buy the reviewer's trust in everything else.

9. **A meta-point worth putting in the note.** The project's own diagnosis is that the characteristic failure
   mode of a system like this is *not hallucination* — it is **a computed judgement that never reaches the
   human**: a decision recorded and not applied, a gap register whose coverage field stated nothing, a watch-list
   tier no surface fetched, a wall's reasoning computed and then discarded for a fixed fallback string. Twice in
   one integration pass the defect was a *right* answer with no route to the analyst. The testing rule that fell
   out of it — tests must assert **arrival on a surface**, not mere computation — is the most quotable sentence
   in the whole change set and it belongs in the design note.

---

## 6. Decisions to log

Paste-ready for `DECISIONS.md`.

```
— PR #63 scope, honestly restated (2026-07-28). The PR body's claim that "the resolved partition is
  byte-unchanged, every mechanism additive/dormant" describes only its first ~30 commits and is false at
  the merge. What shipped is three things on one branch: the graded-identity redesign; a type/instance
  replumb of the knowledge layer (two new node types, four new edge types); and a full re-record of the
  frozen corpus, adopted as the new seed, plus six new documents. Measured default boot moved 160→281
  nodes, 73→415 edges, 18→63 gaps, 450→841 claims, 12→19 confirmed. Code and data changed together and
  cannot be separated after the fact. Nobody repeats the PR body's sentence to a reviewer.

— Identity is promoted to a FIFTH load-bearing idea of the spine (2026-07-28). "Identity is an
  assessment, not a preprocessing step." Rationale: under the prior design the shape of the graph was
  the one assertion in the system carrying no provenance, no confidence and no route to a human, and
  every credibility number was computed on top of it; and a single false merge is a fabrication path,
  not untidiness — it draws a relocation nobody reported, marks the pair machine-adjudicated so it leaves
  the analyst's queue, and deletes the honest Known Gap. Not a restatement of idea #2; it is the
  discovery that idea #2 had a blind spot at its own foundation.

— Source-asserted identity may now FUSE, through the ordinary credibility machinery (shipped, default
  ON). Previously structurally raise-only. A stated same-as claim is scored, pooled into independent
  looks by the same machinery every other fact uses, and fuses only on reaching confirmed across enough
  independent groups; one document at any grade still fuses nothing. Live: 5 pairs. SUPERSEDES the
  raise-only statement in the design note and the technical deep-dive, both of which still assert the
  opposite and are stale.

— HITL is not unconditional authority (amendment to spine/05). An analyst can overrule a machine
  INFERENCE, but cannot instruct the system to assert an identity the evidence forbids. On the co-located
  battery pair an explicit accept returns applied=false with the co-location cap named as the ground,
  because honouring it would manufacture a relocation nobody reported. The reject direction propagates,
  mutates the graph and survives rebuild. The disagreement is surfaced, not settled by seniority. OWED
  TO THE DESIGN NOTE, which currently claims analyst decisions mutate graph state without qualification.

— Prohibitions do not get flags; tunables do. Three stages shipped behind flags that defaulted OFF, and
  one of them gated all the restraints and none of the authorisations, so flag-off was strictly less safe
  than flag-on. The flags were DELETED rather than defaulted true — the difference between "defaults to
  on" and "there is no flag" is that the second cannot drift. A retired stage marker left in config is
  now a loud construction-time error. Thresholds, caps, ceilings and floors stay in config by rule.

— Caps are declared as BAND NAMES, not multipliers. At the shipped thresholds a ×0.5 penalty drops a pair
  two bands and silently out of the analyst's queue. A cap means "not automatically", never "not at all".

— The alias table's shipped semantics differ from the recorded decision, deliberately. The ledger says
  alias membership buys a comparison and never a merge; the shipped resolver treats alias equivalence as
  a full-confidence bootstrap exempt from the name cap, on the ground that an alias link is a curated or
  analyst-accepted STATEMENT of equivalence — a rung above a string match — and is the mechanism by which
  an accepted merge sticks across rebuilds. Amend the ledger to the shipped semantics: curated /
  analyst-vouched equivalence may bootstrap; a bare normalised-name coincidence may not.

— Deliberate regression accepted: manufacturer / trading-org spelling variants no longer auto-merge. The
  name cap binds the bootstrap path as well as the scoring loop, so the per-type auto-merge floor shipped
  earlier no longer collapses the Taian and SINO-GALAXY variants. Precision-first trade, taken knowingly;
  partly offset by the source-asserted fusion channel above. Disclosure item.

— Dormancy register for PR #63 (must not be claimed as demonstrable): the perishable-only confirmation
  cap and the explicit-transition witness (the succession classifier returns "ordered" zero times on this
  corpus); the withheld-escalation channel (off by its own shipped ceiling); authoritative within-document
  coreference (the permitted-category list ships EMPTY, deliberately — an authoritative bind bypasses
  banding, so no cap would restrain it); rarity-graded name similarity (deferred, no implementation); the
  discriminator ladder's top rung (a differing designation ships as a soft penalty, not a veto — what
  actually withholds a co-located formation merge is the co-location cap, i.e. the analyst); layered
  operator-scoped chokepoints (document-only; the materiality config is byte-unchanged); and the final
  name-key cut with its migration of analyst decisions onto permanent evidence ids (not started —
  decisions currently key on entity ids).

— Test-suite state at the merge (verified by two clean runs): seven corpus-facing acceptance tests fail,
  being the frozen-corpus assumptions the re-record and the name cap invalidated — three per-type
  auto-merge tests, two fragmentation tests, one merge-provenance test, and the relocation SPOOF test,
  whose premise no longer holds because the legitimate relocation now fires from the base evidence
  regardless of the spoof. All six worked-query hero tests PASS keyless. The headline golden fixture is
  deliberately red under strict-xfail, on the stated ground that regenerating a golden to match new code
  is how a determinism gate stops being one (the property is still enforced by two sibling checks). The
  frozen answer key was NOT updated despite six new documents and a full re-extraction — it is EVAL-only
  and cannot corrupt the system, but no accuracy number derived from it should be quoted.

— Doc-status correction owed (pre-demo). Four design docs carry "not implemented / not started" headers
  that the merged code contradicts, and one calibration doc asserts the partition is byte-unchanged and
  every mechanism dormant. Read literally they invite a reviewer to discount shipped, firing machinery as
  vapour. Correct the headers; do NOT reorganise the spine before the deadline.

— The characteristic failure mode of an auditable OSINT system is a computed judgement that never reaches
  the human — not hallucination. Adopted as a testing rule: tests assert ARRIVAL on a surface, not mere
  computation. Belongs in the design note.
```
