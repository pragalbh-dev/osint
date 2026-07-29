# Design-note changes from PR #63 — the design choices, and the non-obvious why

**This supersedes `PR63-design-note-change-proposal.md`**, which was written in the wrong register: it
audited firing counts, kept a dormancy register, and hedged capability sentence by sentence. A design note
conveys **what we chose and why the non-obvious choices are right**. Configuration and calibration defects
are engineering follow-ups (`PR63-VERIFICATION-CORRECTIONS.md`), not note content.

Reading the note as it stands, most of PR #63's thinking is **already in it** — status-graded identity,
attribute roles, the credibility-gated wall, succession, the bridge-across-a-wall candidate, the
unresolved tail as a gap. So this is a short list. Seven changes, one of them structural.

One governing principle for all of them: **where the note currently stakes a design claim on a specific
observed output, replace the output with the choice it was illustrating.** A design note that says "the
answer prints X" can be falsified by one run; one that says "a rejected attribution is printed with its
status rather than dropped" states the actual decision and cannot.

---

## 1 · STRUCTURAL — identity becomes the fifth load-bearing idea

`## Four load-bearing ideas` → `## Five load-bearing ideas`, and add this after idea 4.

**Why it earns the promotion.** The other four govern how *claims* are handled. Under the original design
the *shape of the graph* was the one assertion in the system carrying no provenance, no confidence and no
route to a human — and every credibility number was computed on top of it. This is not idea 2 applied to
one more object; it is the discovery that idea 2 had a blind spot at its own foundation. It is also the
sharpest available answer to the brief's "sustaining judgement as sources close": the system reports the
identity it *cannot* establish, per entity type, rather than presenting a tidier graph than the evidence
supports.

> **5. Identity is an assessment, not a preprocessing step.** Which mentions are one entity is itself a
> claim about the world, and it is held to the same bar as everything else: carried at *possible*,
> *probable* or *confirmed*, earned from genuinely independent support, walled where the evidence forbids a
> merge, and — where it cannot be earned — reported as a named gap rather than guessed at. Most systems
> treat resolution as cleanup that happens before the analysis. Here it *is* the analysis, and getting it
> wrong is not untidiness but a fabrication path: because facts are keyed to entities, fusing two units
> turns their two locations into one unit's before-and-after, so the system draws a relocation nobody
> reported, marks the pair settled so it leaves the analyst's queue, and deletes the honest gap that stood
> there. An *insufficient* silently becomes a *stale*, with no human anywhere in the way. That is why
> identity carries the same evidentiary discipline as the facts it organises, and why the default on a
> close call is to hold rather than to merge.

Then, in the body, the paragraph beginning *"**Identity is an assessment, held to the same evidentiary bar
as any other.**"* now repeats the idea it used to introduce. Keep its mechanism content, re-lead it:
change the bold opener to **"What moves identity, and what may not."** and delete its first sentence.

---

## 2 · The choice the note is missing entirely — a design is shared, a deployment is not

The ontology now separates the *design* of a system from an *instance* of it in the field. Nothing in the
note mentions this, and it is the structural answer to the most obvious question a defence reviewer asks.

Insert into the body, after *"**The schema is designed; the instances are discovered.**"*

> **A design is shared; a deployment is not.** The type vocabulary separates the *design* of a system from
> an *instance* of it fielded somewhere, and identity may collapse only within a layer, never across one.
> This is not tidiness; it is the answer to a question the corpus asks directly. Pakistan's HQ-9/P and
> China's HQ-9 genuinely share a design lineage, a design authority and much of a component set — every
> relational signal we rely on says *same thing* — while the batteries fielded under them are emphatically
> not the same units, and fusing them would place Chinese equipment into a Pakistani order of battle by
> inference alone. Shared engineering and shared deployment are different questions, so they are different
> layers of the graph, and the relational reasoning that is right for the first is not permitted to answer
> the second.

---

## 3 · A source that states an equivalence is scored, not privileged

The note currently says a curated alias or exact name "seeds identity directly" and a bare resemblance
enters as *possible*. It does not say what happens when a **document asserts** that two designations are
one system — which is the interesting case, because it is where the credibility machine and the identity
machine meet.

Append to the paragraph beginning *"**Resolution is the analytic engine, not a cleanup step.**"*

> **A source that states an equivalence is scored, not privileged.** When a document asserts that two
> designations are one system, that assertion is a claim like any other: priced by its source's
> reliability, pooled into independence groups, and able to settle identity only on reaching *confirmed*
> across genuinely separate looks — so no single document, at any grade, redraws the skeleton of the graph
> on its own word. We rejected both obvious alternatives. Trusting a stated equivalence outright hands the
> graph's structure to whichever source happened to assert it. Refusing it outright — letting a stated
> same-as only ever *raise* a candidate — says that a sourced assertion counts for less than a line an
> operator typed into a configuration file, which inverts the evidence hierarchy the rest of the system
> runs on. Applying the same discipline with no exception carved out for identity is the whole point of
> treating identity as an assessment.

---

## 4 · Sameness of setting is not sameness of thing

The single most tempting wrong merge in this domain, and the rail that blocks it. This is the mechanism
that makes idea 5's fabrication argument concrete, and it is the one to *show* on the call.

Insert into the identity mechanism paragraph, after the critical/supporting/neutral attribute treatment.

> **Sameness of setting is not sameness of thing.** The most dangerous merge here is also the most
> tempting: two reports of the same equipment, at the same site, under the same service, which are in fact
> two batteries. Agreement about *where* something is is presence evidence, not formation evidence — so
> co-location is capped below the identity it resembles. It can raise a pair to *probable* and put it in
> front of a person; it cannot settle one. This is where the fabrication argument stops being abstract:
> because basing is keyed to the unit, a wrong merge here does not yield a merely untidy node, it yields a
> movement report.

---

## 5 · The analyst can always withhold, and cannot manufacture

The note currently says flatly that an analyst decision mutates graph state, and that an analyst can undo
the machine's identity decisions. The truer and far more interesting position is an **asymmetry** — and it
is a deliberate design choice about where human authority stops, which is exactly the kind of thing this
note exists to state.

Replace the closing sentence of the identity treatment (*"Every merge is a reversible overlay … a human
watching."*) with:

> **The analyst can always withhold, and cannot manufacture.** A rejection is absolute and permanent: it
> enters the same hard channel a machine-derived wall uses, survives every rebuild, and the downstream
> answer changes with it. An instruction to *merge* is honoured only where the evidence permits one —
> asked to fuse a pair the evidence forbids, the adjudication service declines and returns the ground for
> declining rather than complying. That asymmetry is deliberate, and it is the single place the system does
> not defer to its operator: the non-negotiable is a property of the system rather than a setting, and an
> analyst who could assert an identity by hand could fabricate a relocation by hand. Identity is held as an
> overlay rather than a destructive collapse precisely so that both directions stay inspectable — a merged
> entity keeps its members and the per-signal reasoning that joined them.

Also amend idea **3**'s "an analyst decision **mutates graph state**" with a half-sentence: *"— with one
deliberate asymmetry, described below."*

---

## 6 · The failure mode we design against is not hallucination

This is the most quotable judgement in the whole change set, and it belongs in the note because it explains
*why the system is shaped the way it is*. Add as a short closing paragraph to `## The non-negotiable,
mechanised`.

> **The failure mode we design against is not hallucination.** It is a judgement the system computed and no
> human ever saw: a decision recorded and never applied, a gap object whose next-coverage field stated
> nothing, a wall whose reasoning was computed and then replaced by a fixed string on its way to the
> screen. More than once during integration the defect was a *correct* answer with no route to the analyst.
> So the rule governing the tests is that a mechanism must be shown to **arrive on a surface**, not merely
> to run — because a right answer that reaches nobody is indistinguishable, to the analyst, from one that
> was never computed.

---

## 7 · Config carries tunables; it does not carry prohibitions

One sentence, and it sharpens the hot-config story the note already tells. Append to the paragraph
about analyst-editable configuration (idea 2's "changes one weight and the whole graph reprices").

> **Config carries tunables; it does not carry prohibitions.** Weights, half-lives, thresholds, ontology
> types and watch conditions are all analyst-editable, because a judgement an analyst cannot inspect and
> retune is not auditable. The restraints are not editable: there is no setting that disables a wall, lifts
> a cap, or turns off the sufficiency check. The distinction matters because a switch that gates a
> restraint is a switch that will eventually be turned off by someone who believes they are only disabling
> a feature — a safety property that can be configured away is a default, not a property.

---

## 8 · Make the illustrations robust (no new claims — the same claims, unfalsifiable by one run)

These are not new design content. Each replaces a specific observed output with the design choice it was
there to illustrate, so the note stops being hostage to one run of one corpus.

| Where | Now | Change to |
|---|---|---|
| `What this is`, and the figure | 492 claims · 26 documents · 169 nodes · 80 edges · 20 gaps · lens 30/52/8 | Re-derive from a live boot before shipping. Better: make the counts a generated line, not typed prose. Consider leading with substantive relationship edges and naming the identity overlay separately, since merges and walls are first-class edges and would otherwise inflate the figure. |
| `The worked thread` | "three hops, nine citations, **every hop resting on an edge that clears the assertable band**" | The design choice, which is the better story: a hop that does not clear the band is **printed as such in place** rather than quietly upgraded or hidden — the chain carries its weakest link visibly instead of laundering it. Then re-derive the hop and citation counts. |
| `The worked thread`, and `The non-negotiable` | the planted false attribution "is printed in the answer as **weighed and not carried**", naming the organisation | Keep the choice, drop the dependence on one label in one run: a rejected attribution is printed alongside the answer **with its status and its citation** rather than silently dropped, so the analyst sees what the system walked past instead of trusting that it did. |
| `The relocation beat` | the retired position "decays to **0.107** and reads **stale** — history, not an evidence gap" | Keep the distinction — *a decayed once-established fact is history, not an absence of evidence* is a genuine design choice and a good one. Drop the specific number and label: a freshness figure here depends on which documents have been ingested at the moment you look, so quoting one invites a mismatch on screen. |
| `From document to claim to graph` | "**seven** deterministic tools" | Re-derive; it is eight. Same class of thirty-second-checkable detail. |
| `The schema is designed` | type list names `radar`, `port`, `variant-of`, and "fire unit, formation" as separate types | Re-derive from the ontology config — this list's whole value is that a reviewer can diff it. Include `trading org`, which carries the front-company thread the ingestion argument two paragraphs earlier rests on. |

---

## Budget

Items 1–7 add roughly 620 words; item 8 is net neutral. The note already runs well past its 2–3 page core
budget with no declared appendix boundary, so if the additions must be paid for, the cheapest ~600 words
sit in `What we would do next`: the paragraph defending the breadth of the work against an objection nobody
has raised, the roadmap paragraph on encoding analytic frameworks that are not built, and the
client-intake passage, which is a sales argument rather than a design one. Alternatively, declare an
appendix boundary after `What this system cannot do` and let the roadmap live below it.

## What deliberately did *not* make it in

Stated for the record, so the omissions are choices rather than oversights.

- **Firing counts for every mechanism.** A design note argues from the choice, not from a tally on one
  frozen corpus. Counts belong in the live app, where a reviewer can read them off the screen.
- **A dormancy register.** Whether a given restraint has been exercised by *our* corpus is a property of
  the corpus, not of the design. The `What this system cannot do` section already carries the limitations
  that are genuinely about the design — extraction confidence, negative evidence, calibration, sustainment,
  transaction-time-only rewind — and those are the honest ones.
- **Anything about configuration or fixture defects.** Engineering follow-ups; they are in
  `PR63-VERIFICATION-CORRECTIONS.md` and do not belong in a document about design choices.
