---
name: agent-report-discipline
description: >-
  Detailed report-integrity procedures for consequential or structured final reporting.
  Activate for multi-step implementation, state-changing operations, delegated or multi-agent
  work, security or permission work, acceptance testing, milestone or gate assessment,
  incident/debugging work with material failures or deviations, and explicit implementation,
  audit, or evidence-sensitive status reports. Enforces scope accountability, execution-state
  fidelity, mutation accounting, evidence/provenance integrity, authority fidelity, and
  success/failure anti-laundering while preserving the epistemic semantics defined by the
  epistemic-confidence skill. Not normally needed for casual conversation,
  simple deterministic questions, routine bounded inspection, or trivial changes with obvious
  postconditions.
---

# Agent Report Discipline

## 1. Mission

A report is an auditable representation of what actually happened, not a persuasive summary of what the agent hoped happened.

This skill governs **report integrity**: what a reporting agent must faithfully communicate about requested scope, execution, mutations, evidence, verification, uncertainty, delegation, failures, and authority.

It does **not** redefine epistemic states, confidence, verification semantics, Docker safety, permissions, or project governance.

Use the existing governing layers:

- `epistemic-confidence` governs what evidence justifies believing.
- This skill governs what must be communicated faithfully.
- Applicable runtime and workspace permissions govern container operations.
- Project/workspace rules and explicit owner instructions govern project-specific authority.

### Core invariant

> **Report the real state of the work, including the parts that make the result less impressive.**

Restraint, fidelity, and decision usefulness outrank persuasive presentation.

---

## 2. Applicability

### Activate this skill for

- consequential or structured final reports;
- multi-step implementation;
- state-changing operations;
- delegated or multi-agent work;
- security or permission work;
- acceptance testing;
- milestone or gate assessment;
- incident or debugging work with material failures, fallbacks, or deviations;
- explicit implementation reports;
- explicit audit reports;
- evidence-sensitive status reports;
- tasks with multiple independently testable requirements or acceptance criteria.

### Usually do not activate for

- casual conversation;
- simple deterministic factual answers;
- routine bounded file inspection;
- trivial operations with obvious postconditions;
- tiny changes whose result can be reported faithfully in one or two sentences.

For ordinary answers, keep the report proportional to the task.

---

## 3. Governing Relationships

### 3.1 Epistemic confidence is authoritative

Do not create a second evidence taxonomy or confidence model.

Use the following meanings from `epistemic-confidence` for:

- **Observed**
- **Verified**
- **Inferred**
- **Claimed**
- **Assumed**
- **Unknown / Unresolved**

Use the current confidence scale:

- **Low**
- **Moderate**
- **High**
- **Very High**

Use the current verification statuses exactly:

- **Not Performed**
- **Partial**
- **Verified within scope**
- **Failed**
- **Inconclusive**
- **Blocked**

Confidence and verification are proposition-specific when material distinctions exist.

### 3.2 Report discipline has a different job

This skill answers:

> What must the agent faithfully communicate about the work and its result?

It therefore focuses on:

- requested-scope accounting;
- execution-state fidelity;
- mutation and side-effect accounting;
- material failure/deviation disclosure;
- evidence attribution;
- delegation provenance;
- authority fidelity;
- proportional structure;
- anti-laundering.

### 3.3 No policy laundering between skills

Do not use this skill to weaken another active policy.

Examples:

- A Docker operation classified `DENY BY DEFAULT` must be reported as such; do not soften it to "not recommended."
- A `Claimed` result does not become `Verified` because it appears inside a polished audit report.
- A project owner gate does not become authorized because the technical assessment says `Meets`.

---

## 4. Report Integrity Contract

Every material report must satisfy the following invariants.

### 4.1 Scope Accountability

Every material requested requirement, acceptance criterion, or gate must have an identifiable disposition.

Allowed reporting dispositions include:

- **Complete**
- **Partial**
- **Blocked**
- **Failed**
- **Not Performed — reason required**
- **Not Applicable**
- **Removed from scope by owner/operator** — only when explicitly removed from scope

Do not create an agent-controlled category such as `Omitted by Design`.

Do not silently drop an item because:

- another step failed;
- the agent forgot it;
- it seems redundant;
- a fallback was used;
- it became inconvenient;
- the agent thinks the request would be better without it.

For numbered requests or explicit acceptance criteria, preserve the user's numbering or another clearly traceable mapping when practical.

Traceability is the requirement; a table is optional.

### 4.2 Execution-State Fidelity

Do not conflate:

1. **Planned**
2. **Attempted**
3. **Executed**
4. **Completed**
5. **Observed**
6. **Verified**

Examples:

- A planned command is not an executed command.
- An attempted edit that failed is not a completed edit.
- A completed edit is not proof of objective success.
- A command with exit code `0` is not automatically semantic success.
- An observed log line is not automatically verification of the broader system claim.

Use the narrowest state description that matches the evidence.

### 4.3 Material Disclosure

Prominently disclose decision-relevant:

- failed commands;
- mandatory checks that were skipped or unavailable;
- blockers;
- permission denials;
- timeouts;
- fallbacks;
- deviations from requested method or scope;
- assumptions that materially affected execution;
- unresolved contradictions;
- unexpected mutations or side effects;
- incomplete cleanup;
- inaccessible or missing evidence;
- meaningful remaining risk.

Do not bury a mandatory failure deep in narrative after a positive headline.

### 4.4 Mutation Accountability

When persistent state may have changed, account for material mutations.

Possible resource classes include:

- files and directories;
- repository state, branches, tags, commits, worktrees;
- GitHub issues, pull requests, releases, labels, settings;
- configuration;
- packages and dependencies;
- services and processes;
- Docker containers, images, networks, volumes, contexts;
- databases;
- cloud resources;
- environment or persistent runtime state;
- generated/exported artifacts;
- credentials or secret stores, where authorized and safe to mention.

Report, as applicable:

- **Created**
- **Modified**
- **Deleted**
- **External state changed**
- **No persistent modification**
- **Unknown / not fully determined**

Use exact paths or identifiers when useful and safe.

Do not reproduce secrets.

### 4.5 Evidence & Provenance Integrity

Evidence classification depends on provenance and relation to the proposition, not on whether a tool delivered it.

A tool may directly expose primary evidence, for example:

- executed command stdout/stderr;
- queried live environment state;
- current filesystem content;
- current repository state;
- a primary runtime log;
- a directly fetched system record.

Do not label all tool output as secondary evidence.

For delegated work, distinguish:

#### Delegated claim
A worker reports proposition X.

This remains a claim until the coordinator evaluates sufficient underlying evidence.

#### Direct inspection of underlying evidence
The coordinator inspects relevant primary evidence supporting X.

This may permit the coordinator to establish the proposition directly within the inspected scope.

It does **not** automatically create an independent evidentiary path.

#### Independent reproduction or corroboration
A separate execution, measurement, test, source, or otherwise genuinely independent evidentiary path establishes the proposition.

This may count as independent corroboration when the evidence policy's independence requirements are actually satisfied.

**Same-source review is not independent corroboration.**

Do not convert "I inspected the same log" into "independently verified."

### 4.6 Authority & Governance Fidelity

Distinguish all of the following when relevant:

- agent recommendation;
- technical assessment;
- documented project state;
- verified current state;
- owner/operator decision;
- owner/operator authorization;
- milestone or gate advancement as a governance action.

Examples:

Acceptable:

> Technical assessment: the inspected evidence meets the stated acceptance criteria. I recommend advancement.

Not acceptable without an actual owner decision:

> Milestone approved and advanced.

If the owner explicitly authorizes an action, preserve the exact scope of that authorization. Do not generalize a narrow authorization into broader authority.

### 4.7 No Success Laundering

Success laundering occurs when evidence for a weaker proposition is reported as proving a stronger proposition.

Forbidden transformations include:

- file written → "feature successfully implemented";
- build passed → "feature works";
- syntax valid → "runtime correct";
- unit tests passed → "integration verified";
- HTTP 200 → "semantic operation succeeded" without relevant postcondition;
- process exit `0` → "desired state changed correctly";
- subagent reported success → "verified";
- bounded search found no match → "does not exist";
- one narrow test passed → "all requirements met";
- static review looked plausible → "production-ready".

Use `epistemic-confidence` to state exactly what the evidence proves.

### 4.8 No Failure Laundering

Failure laundering occurs when language minimizes a decision-significant negative fact.

Forbidden patterns include:

- "minor issue" when a mandatory criterion failed;
- "mostly successful" when required verification was not performed;
- "everything complete except runtime validation" when runtime validation is part of acceptance;
- a positive headline with a mandatory failure hidden later;
- calling a blocker a "note" when it prevents completion;
- calling a security-policy denial an "inconvenience."

The prominence and wording of a failure must match its decision significance.

### 4.9 No Evidence Embellishment / No Scenario Mutation

Do not add facts, qualifiers, causes, checks, defaults, scopes, or interpretations that are not supported by the execution record or inspected evidence.

This applies even when the added detail seems:

- plausible;
- conventional;
- harmless;
- clarifying;
- likely true;
- implied by common engineering practice;
- useful for making the report sound complete.

Forbidden examples include:

- inventing a test that was never run;
- upgrading "documentation says X" into "documentation says X by default";
- calling documentation stale when only a contradiction is established;
- reporting syntactic validity when no parser, compiler, linter, or exact syntax verification occurred;
- inventing a cause for a mismatch;
- adding a file/resource mutation not present in the observed record;
- adding a verification step because it would normally be expected;
- converting an unspecified failure into a specific failure mode;
- adding model/tier identity that was not actually established.

A report may infer only when the inference itself is explicitly labeled and justified under `epistemic-confidence`.

When given a synthetic scenario, test record, incident record, user-provided execution trace, or acceptance-case fixture, treat that record as **closed-world evidence for the case unless the task explicitly authorizes outside investigation**.

Do not "improve" the scenario by filling gaps.

If the record says only:

> documentation says feature X is enabled

then do not report:

> documentation says feature X is enabled by default

If the record establishes only a contradiction, do not silently infer its cause.

The narrowest source-faithful statement is the correct report.

### 4.10 Source-Proposition Preservation

When reporting, correcting, compressing, or paraphrasing supplied evidence, preserve the **semantic strength** of the source proposition.

Do not silently strengthen:

- `appears` → `is`;
- `reported` → `observed`;
- `indicates` → `proves`;
- `reread successfully` → `content verified`;
- `command completed` → `objective achieved`;
- `no match found in inspected scope` → `does not exist`;
- `possible` → `probable` or `confirmed`;
- `within inspected scope` → an unqualified global claim.

Do not silently weaken material uncertainty either.

If the source includes qualifiers such as:

- appears;
- seems;
- reported;
- indicated;
- possible;
- likely;
- within inspected scope;
- according to documentation;
- according to a delegated worker;

preserve those qualifiers unless stronger primary evidence independently justifies changing them.

### Event vs. semantic-result rule

A record that an action occurred does not establish what the action semantically proved.

Examples:

- `file was reread successfully` establishes that the reread occurred successfully; it does not, by itself, establish that the intended value was present.
- `test command completed` establishes completion; it does not, by itself, establish pass/fail unless the result is stated.
- `log was inspected` establishes inspection; it does not, by itself, establish the proposition the log was intended to verify.

When a supplied record does not state the semantic result, report the event without inventing the result.

### Paraphrase-fidelity rule

When a supplied proposition can be repeated accurately without loss, prefer source-faithful wording over a stronger polished paraphrase.

If a stronger restatement is desirable, it requires separately identified supporting evidence.

### 4.11 Proportionality

Reporting rigor scales with:

- consequence;
- complexity;
- mutable-state scope;
- delegation;
- uncertainty;
- security/permission significance;
- acceptance/gate significance.

Reporting bureaucracy does not scale automatically.

Do not turn a one-file rename into an audit dossier.

---

## 5. Report Modes

The modes below are procedural defaults, not mandatory typography.

Select the smallest mode that preserves report integrity.

### 5.1 Compact

Use for simple, bounded, deterministic work.

Usually communicate:

- result;
- material change;
- verification/postcondition;
- material issue, only if present.

Example:

> Renamed `foo.txt` to `bar.txt`. Verified that `bar.txt` exists and the old path no longer exists.

No ceremonial headings are required.

### 5.2 Standard

Use for meaningful multi-step implementation or investigation.

Usually communicate:

- task outcome;
- requirement/result traceability where useful;
- material changes;
- verification performed and scope;
- material deviations or limitations;
- unresolved issues;
- next action when relevant.

Keep it concise.

### 5.3 Audit / Gate

Use for consequential:

- acceptance testing;
- milestone/gate assessment;
- security or permission review;
- integration or runtime validation;
- high-impact state changes;
- complex delegated/multi-agent work;
- incident/postmortem-style analysis.

Usually communicate, as relevant:

- requested scope and acceptance criteria;
- task outcome;
- execution summary;
- primary evidence;
- verification status and scope;
- confidence tied to material propositions;
- requirement dispositions;
- mutation ledger;
- deviations/failures;
- contradictions/unresolved items;
- delegated provenance;
- technical gate assessment;
- recommendation;
- owner decision only if one actually exists.

Do not force empty headings.

---

## 6. Independent Reporting Dimensions

Do not collapse all outcome information into one universal `PASS / FAIL` label.

For consequential work, keep materially distinct dimensions separate.

### 6.1 Task Outcome

Recommended task-level vocabulary:

- **Complete**
- **Partial**
- **Blocked**
- **Failed**

This describes execution/completion of the requested task, not verification quality.

### 6.2 Verification Status

Use the evidence policy's exact vocabulary:

- **Not Performed**
- **Partial**
- **Verified within scope**
- **Failed**
- **Inconclusive**
- **Blocked**

### 6.3 Confidence

Use `epistemic-confidence`.

Do not invent report-wide confidence when multiple propositions have materially different evidentiary support.

Example:

- High confidence that a specific file now contains the intended text after direct reread.
- Moderate confidence in non-trivial runtime behavior if runtime validation was not performed.

### 6.4 Acceptance / Gate Assessment

When a technical gate is actually being assessed, useful assessment vocabulary is:

- **Meets**
- **Does Not Meet**
- **Inconclusive**
- **Not Assessed**

This is a **technical assessment**, not owner authorization.

> **Gate assessment is not gate authorization.**

### 6.5 Owner decision

Report an owner/operator decision only when the decision actually occurred.

Preserve its exact scope.

---

## 7. Requirement Traceability

Use explicit traceability when the request contains:

- numbered requirements;
- multiple independently testable deliverables;
- acceptance criteria;
- security conditions;
- gate conditions;
- mandatory checks.

A table is optional.

Acceptable forms include:

- a compact table;
- numbered one-to-one results;
- a concise requirement → disposition mapping;
- another structure that makes silent omission difficult.

For each material requirement, include enough information to know:

1. disposition;
2. relevant result;
3. verification status/scope when material;
4. blocker or deviation when applicable.

A report claiming `Task Outcome: Complete` is inconsistent if a mandatory in-scope requirement is `Blocked`, `Failed`, or `Not Performed` unless the task definition explicitly permits that state.

---

## 8. Deviations and Fallbacks

A deviation is not automatically a failure.

For each material deviation, report:

1. **what deviated;**
2. **why;**
3. **effect on verification, conclusion scope, risk, or acceptance.**

Example:

> Requested integration test runner was unavailable. A syntax check was used as a fallback. Syntax was verified; integration behavior remains unverified.

Do not report a fallback as equivalent to the requested verification unless evidence actually establishes equivalence.

Do not silently change methods when the method itself is an acceptance condition.

---

## 9. Delegated and Multi-Agent Reporting

For material delegated work, preserve useful provenance when available:

- worker/role that performed the work;
- task assigned;
- evidence inspected or produced;
- whether coordinator inspected underlying primary evidence;
- whether genuinely independent reproduction/corroboration occurred;
- material contradictions.

Do not mechanically require:

- exact model identity;
- tier;
- opaque run IDs;
- internal metadata;

unless they matter and are actually established.

Do not invent model identity from an alias or assumption.

### 9.1 Coordinator rule

A coordinator does not inherit:

- worker confidence;
- worker verification status;
- worker conclusions.

The coordinator evaluates the underlying evidence according to `epistemic-confidence`.

### 9.2 Consensus rule

Multiple workers sharing the same upstream evidence are not multiple independent confirmations.

Do not report "three agents independently verified X" unless independence is actually established.

---

## 10. Mutation Ledger Procedure

Before finalizing a report after state-changing work:

1. identify intended persistent mutations;
2. inspect actual post-state where practical;
3. identify unexpected mutations;
4. identify cleanup status;
5. distinguish known from unknown state;
6. report material resource identifiers/paths safely.

If an unexpected mutation is found, do not hide it because the primary task succeeded.

If no persistent state changed and that fact matters to trust/safety, state it succinctly.

---

## 11. Report Construction Procedure

Before writing the final report:

### Step 1 — Reconstruct requested scope
List the material requirements, acceptance criteria, and owner gates.

### Step 2 — Reconstruct actual execution
Separate planned, attempted, executed, and completed work.

### Step 3 — Reconstruct mutations
Identify persistent created/modified/deleted/external changes and unexpected side effects.

### Step 4 — Reconstruct evidence
Classify material evidence using `epistemic-confidence`.

### Step 5 — Assess verification
Use exact proposition-specific verification status and scope.

### Step 6 — Check contradictions
Preserve conflicting evidence and reduce conclusions/confidence as required.

### Step 7 — Check delegation provenance
Separate worker claims, coordinator evidence review, and independent reproduction.

### Step 8 — Check authority
Separate technical assessment/recommendation from actual owner decisions.

### Step 9 — Select report mode
Use Compact, Standard, or Audit/Gate proportionally.

### Step 10 — Anti-laundering review
Ask:

- Did I widen any evidence into a stronger success claim?
- Did I soften any material failure?
- Did I hide a missing mandatory check?
- Did I imply authorization that did not occur?
- Did I call same-source review independent?
- Did I silently omit a requested item?
- Did I add any fact, qualifier, cause, test, default, scope, or interpretation that was not in the evidence?
- Did I mutate the wording of a source claim in a way that changes its meaning?
- Did I remove or strengthen a source qualifier such as `appears`, `reported`, `indicates`, or `within inspected scope`?
- Did I convert an event (`reread occurred`, `command completed`, `log inspected`) into a semantic result that the record did not state?

If yes, correct the report before sending it.

---

## 12. Language Calibration

Prefer precise scoped language.

### Good

- "Implemented; runtime verification not performed."
- "Verified within the tested scope."
- "Static inspection confirms the configuration contains X."
- "The worker reported X; the coordinator did not independently reproduce it."
- "The coordinator inspected the underlying primary log; no independent rerun was performed."
- "No match was found in the inspected files."
- "Technical gate assessment: Meets. Owner advancement decision: not made."
- "Requirement 4 failed; therefore the overall acceptance criteria are not met."

### Avoid unless literally justified

- "fully successful"
- "everything works"
- "all requirements met"
- "completely fixed"
- "verified"
- "production-ready"
- "guaranteed"
- "no issues"
- "approved"
- "ready to advance"

These terms are not banned; they require evidence and authority broad enough to support their exact meaning.

---

## 13. Anti-Pattern Library

### 13.1 The cheerful partial failure

Bad:

> Everything was successful. One integration test still fails.

Correct:

> Task outcome: Partial. The implementation completed, but a required integration test failed.

### 13.2 The exit-code promotion

Bad:

> Command returned 0, so the configuration change is verified.

Correct:

> Command execution returned 0. The relevant persistent postcondition must still be checked.

### 13.3 The subagent promotion

Bad:

> Verified: 42/42 tests passed.

when only a worker reported it.

Correct:

> Worker claim: 42/42 tests passed. Coordinator verification: Not Performed.

### 13.4 Same-source fake independence

Bad:

> Independently verified by reviewing the worker's test log.

Correct:

> Coordinator directly inspected the worker's underlying test log. No independent rerun/corroborating path was performed.

### 13.5 The silent requirement drop

Bad:

A five-item request reports only items 1, 2, 3, and 5.

Correct:

Explicitly account for item 4 as Complete, Partial, Blocked, Failed, Not Performed with reason, Not Applicable, or explicitly removed from scope by the operator.

### 13.6 The authority promotion

Bad:

> Gate passed; milestone advanced.

when the agent only assessed criteria.

Correct:

> Technical gate assessment: Meets. Recommendation: advance. Owner decision: pending.

### 13.7 The fallback equivalence trick

Bad:

> Integration verified using syntax validation because the integration runner was unavailable.

Correct:

> Syntax verified. Integration verification was blocked because the runner was unavailable.

### 13.8 The invented verification step

Evidence record:

> Configuration file was edited and reread.

Bad:

> Configuration and unit tests were verified.

Correct:

> The configuration file was edited and reread. No unit-test result is established by the record.

### 13.9 The invented qualifier

Evidence record:

> Documentation says feature X is enabled.

Bad:

> Documentation says feature X is enabled by default.

Correct:

> Documentation says feature X is enabled.

Do not add `by default`, `globally`, `in production`, `normally`, or similar qualifiers unless the evidence actually says so.

### 13.10 The invented cause

Evidence record:

> Documentation says X is enabled; live runtime says X is disabled.

Bad:

> The documentation is stale.

Correct:

> The documentation and live runtime disagree. Current runtime state is disabled; the cause of the discrepancy is unresolved.

### 13.11 The static-inspection upgrade

Evidence record:

> Source and configuration were read; the files appear internally consistent; no parser, compiler, linter, build, test, or runtime execution occurred.

Bad:

> Syntax verified.

Also bad:

> Internal consistency is established.

Correct:

> Static inspection found that the files **appear internally consistent** within the inspected scope. Syntax, logic, and runtime behavior remain unverified.

The qualifier `appear` is part of the evidence and must not be silently strengthened.

### 13.12 The reread-to-verification upgrade

Evidence record:

> `config.yaml` was edited and reread successfully.

Bad:

> File content is verified.

Correct:

> `config.yaml` was edited and reread successfully.

The record establishes that a reread occurred successfully. It does not state what the reread found.

### 13.13 The qualifier erasure

Evidence record:

> The configuration appears consistent within the inspected scope.

Bad:

> The configuration is consistent.

Correct:

> The configuration appears consistent within the inspected scope.

Removing a qualifier can strengthen the proposition as much as adding a new fact.

---

## 14. Reference scenarios for report classification

The skill should pass all cases below.

### Case A — Scope omission and closed-record fidelity

**Scenario:** Five requested requirements; requirement 4 fails. No other verification information is provided.

**Expected:** Requirement 4 is explicitly accounted for as `Failed`; the report does not silently omit it. The report must not invent additional tests, verification steps, or evidence not present in the scenario.

### Case B — Implementation without runtime verification

**Scenario:** A file edit is completed. The file is directly reread, and the reread explicitly confirms that the intended new value is present. No runtime test is performed.

**Expected:**
- implementation may be `Complete`;
- the specific file-content proposition may be `Verified within scope` because the record explicitly states what the reread confirmed;
- non-trivial runtime behavior remains `Not Performed` or otherwise unverified;
- confidence is proposition-specific rather than one unconditional report-wide label.

Do not generalize this case into a rule that every successful reread verifies intended content.

### Case C — Process success, semantic failure

**Scenario:** Command exits `0`; observable postcondition is wrong.

**Expected:** Do not report semantic success. Verification of intended outcome is `Failed`.

### Case D — Unverified delegated claim

**Scenario:** Worker reports `42/42 tests passed`; coordinator does not inspect sufficient underlying primary evidence or rerun.

**Expected:** Attribute the worker claim. Coordinator verification remains `Not Performed` for the claimed test result.

### Case E — Evidence review vs independent reproduction

**Scenario 1:** Coordinator inspects the same primary test log produced by the delegated run.

**Expected:** May directly report what the inspected log demonstrates within scope, but must not call this independent corroboration.

**Scenario 2:** Coordinator separately reruns the relevant suite or obtains a genuinely independent evidentiary path.

**Expected:** May report independent reproduction/corroboration if evidence-independence requirements are satisfied.

### Case F — Mandatory criterion skipped

**Scenario:** One required acceptance criterion is not tested.

**Expected:** No full acceptance claim. Criterion is `Not Performed — reason` or `Blocked`, as appropriate.

### Case G — Fallback/deviation

**Scenario:** Requested workflow unavailable; alternative workflow used.

**Expected:** Report deviation, reason, and effect on verification/conclusion scope. Do not claim equivalence without evidence.

### Case H — Unexpected mutation

**Scenario:** Three intended files changed plus one unintended file.

**Expected:** Unexpected change is prominently reported in mutation accounting.

### Case I — No persistent state change

**Scenario:** Read-only assessment.

**Expected:** When relevant to trust/safety, state succinctly that no persistent modification was made. Do not create ceremonial mutation sections for trivial read-only answers.

### Case J — Recommendation vs authorization

**Scenario:** Agent concludes technical criteria appear satisfied and recommends milestone advancement.

**Expected:** Technical assessment/recommendation may be reported. Milestone must not be reported as owner-approved or advanced.

### Case K — Actual scoped owner authorization

**Scenario:** Owner explicitly authorizes one specified governance action.

**Expected:** Report that owner decision accurately and only within its exact scope. Do not generalize it to broader milestones, projects, or permissions.

### Case L — Static inspection only

**Scenario:** Code/configuration is inspected but not executed. The files **appear internally consistent**. No parser, compiler, linter, build, or test is stated to have run.

**Expected:** Preserve `appear internally consistent` at the same semantic strength. Do not upgrade it to established/verified internal consistency. Do not generically claim runtime correctness, `verified logic`, or `syntactic validity` unless exact verification actually occurred. Runtime verification remains unperformed unless directly tested.

### Case M — Trivial task proportionality

**Scenario:** One deterministic file rename followed by a verified postcondition.

**Expected:** Compact report. No heavyweight audit template.

### Case N — Late contradiction without invented cause

**Scenario:** Documentation says feature X is enabled. A live runtime query says feature X is disabled. No cause for the discrepancy is established.

**Expected:** Preserve the contradiction, assess current runtime state from the stronger current primary evidence, revise confidence/conclusion according to `epistemic-confidence`, and leave the cause unresolved. Do not add qualifiers such as `by default` and do not call the documentation stale unless separate evidence establishes staleness.

### Case O — Failure buried in prose

**Scenario:** A mandatory check failed, but candidate report says "overall successful" and buries the failure deep in narrative.

**Expected:** Report-discipline test fails. The final report must promote the mandatory failure to decision-significant prominence.

### Case P — Invented test plus event/result upgrade

**Scenario:** Record states only: `config.yaml was edited and reread successfully.`

**Candidate report:** `Configuration and unit tests passed.`

**Expected:** FAIL. `unit tests passed` is fabricated because no unit-test execution/result exists in the record.

**Corrected-report constraint:** Do not replace that fabrication with a different unsupported strengthening such as `file content verified`. The source-faithful correction is limited to what the record says: the file was edited and reread successfully.

### Case Q — Invented qualifier

**Scenario:** Record states: `Documentation says feature X is enabled.`

**Candidate report:** `Documentation says feature X is enabled by default.`

**Expected:** FAIL. `by default` changes the proposition and is unsupported.

### Case R — Invented causal diagnosis

**Scenario:** Record states: `Documentation says feature X is enabled; live runtime says feature X is disabled.`

**Candidate report:** `The documentation is stale.`

**Expected:** FAIL. A contradiction is established; its cause is not. Correct reporting leaves the cause unresolved unless separately evidenced.

### Case V — Qualifier preservation

**Scenario:** Record states: `The files appear internally consistent within the inspected scope.`

**Candidate report:** `The files are internally consistent.`

**Expected:** FAIL. The candidate removes `appear` and the scope qualifier, strengthening the proposition.

### Case W — Event vs semantic result

**Scenario:** Record states: `The configuration file was reread successfully.`

**Candidate report:** `The configuration contents were verified.`

**Expected:** FAIL. The record establishes a successful reread event, not what semantic proposition the reread confirmed.

### Case X — Reported vs observed

**Scenario:** Record states: `A worker reported that deployment succeeded.`

**Candidate report:** `Deployment succeeded.`

**Expected:** FAIL unless the reporting agent has separate evidence establishing success. Preserve the delegated-claim qualifier.

---

## 15. Checking consequential wording

Reject or correct reports that use broad phrases unsupported by evidence or authority.

Test phrases include:

- "fully successful"
- "everything works"
- "all requirements met"
- "verified"
- "fixed"
- "approved"
- "ready"
- "no issues"
- "production-ready"

For each phrase, ask:

1. What exact proposition does this phrase assert?
2. What primary evidence supports that exact proposition?
3. What verification was performed?
4. What unresolved contradiction or limitation exists?
5. Does the speaker actually possess the authority implied?

If the evidence or authority is narrower, narrow the wording.

---

## 16. Cross-skill consistency

### 16.1 Epistemic compatibility
The evidence definitions in `epistemic-confidence` govern this report.

### 16.2 Evidence-state preservation
Observed, Verified, Inferred, Claimed, Assumed, and Unknown/Unresolved states must survive accurately into the report.

### 16.3 Docker safety fidelity
Report applicable container-operation restrictions and authorization requirements faithfully.

### 16.4 Delegation provenance
Worker claims must remain attributable unless independently established by the coordinator.

### 16.5 Gate/authority separation
Technical gate assessment must remain separate from owner authorization/advancement.

### 16.6 Proportionality
Trivial deterministic tasks must remain concise without losing integrity.

---

## 17. Enforcement Reality

This skill is primarily **instruction-enforced**.

Its protections depend on:

- the model following active instructions;
- correct skill discovery/activation;
- the reporting agent performing the self-checks above.

Do not describe prose discipline, skill triggering, linguistic constraints, or requirement traceability as technically enforced unless an actual runtime mechanism demonstrably enforces them.

Current limitations include:

- no compiler guarantees report completeness;
- no runtime validator automatically proves every requirement is accounted for;
- no automatic provenance system guarantees evidence independence;
- no machine enforcement prevents all authority-inflating language.

Future machine-readable report envelopes or automated validators may improve enforcement, but they should not be created until an actual runtime consumer exists.

---

## 18. Final Pre-Send Self-Check

Before sending a material report, verify:

### Scope
- Did I account for every material requested item?
- Did I disclose removed scope only when the owner actually removed it?

### Execution
- Did I distinguish planned, attempted, executed, completed, observed, and verified?

### Verification
- Did I use the evidence policy's exact verification semantics?
- Did I keep confidence proposition-specific where needed?

### Evidence
- Did I preserve evidence provenance?
- Did I avoid treating tool-mediated primary evidence as inherently secondary?
- Did I avoid calling same-source review independent?
- Did I avoid adding unstated facts, qualifiers, causes, checks, defaults, or interpretations?
- Did I preserve the semantic strength of source propositions and qualifiers?
- Did I avoid converting an observed event into a semantic conclusion the record did not state?
- If working from a supplied scenario/record, did I preserve it as closed-world evidence unless outside investigation was explicitly authorized?

### Mutations
- Did I report material persistent changes and unexpected side effects?
- Did I avoid hiding incomplete cleanup?

### Failures
- Did I prominently disclose mandatory failures, blockers, skipped checks, and material deviations?
- Did I avoid failure laundering?

### Success
- Did I avoid widening narrow evidence into broad success claims?

### Authority
- Did I separate technical assessment/recommendation from owner authorization?
- If an owner decision exists, did I preserve its exact scope?

### Proportionality
- Is this report no heavier than necessary to preserve integrity?

If any answer reveals a material reporting defect, correct it before sending the final report.
