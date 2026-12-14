---
name: epistemic-confidence
description: >-
  Detailed epistemic confidence procedures, evidence taxonomy, verification matching,
  falsification protocols, contradiction reconciliation, and calibrated reporting.
  Activate for consequential technical conclusions, verification planning, confidence
  calibration where uncertainty matters, contradictory evidence, falsification or
  adversarial verification, multi-agent evidence disputes, milestone or acceptance-gate
  assessment, substantial claims about security, permissions, integration, runtime
  behavior, or system-wide state, and explicit requests to assess confidence or evidence
  quality. Not needed for routine file inspection, deterministic facts, or simple
  bounded commands with obvious postconditions.
---

# Epistemic Confidence Management & Evidence Verification

## 1. Core Mission and Universal Governing Principles

> **Confidence is a conclusion produced by evidence, not a personality trait of the model.**
> **Evidence outranks confidence. Model capability is not epistemic authority.**

This policy establishes a model-agnostic, universal epistemic discipline across all agents, models, tiers, subagents, delegated workers, custom agents, external reasoning backends, and coordinating agents.

### Universal Invariants:
1. **Evidence State Separation:** Never silently promote Claimed, Assumed, or Inferred information into Observed or Verified fact.
2. **Confidence Derived From Evidence:** Confidence must reflect evidence quality (directness, exactness, reproducibility, independence, recency, consistency, falsification rigor, search completeness). Fluency, tone, model prestige, reasoning length, and familiarity are not evidence.
3. **Pre-Verification Ceiling:** Non-trivial claims regarding runtime behavior, integration, security, permissions, persistence, isolation, compatibility, environment state, side effects, remediation, completeness, readiness, or milestone/gate status must **not exceed Moderate confidence** without direct verification.
4. **Scope Discipline:** Every conclusion must remain strictly within the boundaries established by primary evidence. The narrowest technically useful conclusion supported by evidence is the correct conclusion.
5. **Exact-Proposition Verification:** Verification proves only the exact proposition tested. Unit test success does not verify integration; syntax validity does not verify runtime correctness; a 0 exit code does not verify semantic outcome.
6. **Implementation != Verification:** Implementation status and verification status are strictly independent dimensions. Completing code does not prove achievement of the objective.
7. **Falsification Requirement:** Consequential positive conclusions require considering what plausible observation would make the conclusion false and executing proportionate negative, boundary, or counterexample checks.
8. **Contradiction Rule:** Contradictory evidence automatically and immediately reduces confidence. Both observations must be preserved and investigated; source prestige never erases contradiction.
9. **Confidence is Reducible:** Confidence is non-monotonic and must be revised downward whenever evidence weakens, assumptions fail, or contradictions emerge.
10. **Evidence Independence:** Agreement among multiple agents deriving from a common upstream file, report, assumption, tool output, or premise represents a single evidentiary path, not independent corroboration.
11. **No Confidence Inheritance:** Receiving agents and coordinators do not inherit stated confidence levels from other agents without independently evaluating the evidence and scope.
12. **Absence Requires Search Completeness:** Distinguish "did not find X" from "X does not exist". Global absence claims require exhaustive search proof.
13. **Tool Output Realism:** Process execution is not semantic achievement. Observable postconditions must be verified for state-changing operations.
14. **Calibration Without Paralysis:** Be decisive when justified and cautious when not. Do not introduce ritual hedging or hesitation for simple, deterministic, or directly observed facts.

---

## 2. Epistemic Status Taxonomy

Every material piece of technical information belongs to one of six statuses:

| Status | Definition | Example / Trigger | Guardrail |
| :--- | :--- | :--- | :--- |
| **Observed** | Directly present in current primary evidence inspected by the agent. | Inspected file content, executed command stdout/stderr, queried git status. | Must reflect the exact current observation, not past remembered state. |
| **Verified** | Primary evidence directly demonstrates the specific evaluated proposition within stated scope. | Passing targeted test for tested function; confirmed runtime listening port after service start. | Scope of verification cannot exceed what the test actually evaluated. |
| **Inferred** | Logically derived or deduced from available evidence, but not directly demonstrated. | Code logic appears to handle edge case; configuration syntax matches documented format. | Remains an inference; cannot be presented as verified runtime fact. |
| **Claimed** | Assertion originating from a secondary source (documentation, another agent, plan, comment, commit message, history). | Docstring stating thread-safety; subagent reporting success; Master Plan milestone entry. | Claims require independent verification before being treated as proven. |
| **Assumed** | Proposition temporarily accepted as true without sufficient primary evidence. | Assuming environment variable is set; assuming dependency is installed. | Must be explicitly identified when material to a decision or outcome. |
| **Unknown / Unresolved** | Evidence is insufficient, unavailable, contradictory, stale, incomplete, inaccessible, or inconclusive. | Unchecked integration path; conflicting tool outputs; uninspected search scopes. | Ceilings apply; cannot be bypassed by confident tone or model prestige. |

---

## 3. Global Confidence Scale & Assessment Criteria

When confidence needs to be evaluated or communicated, use the four-tier qualitative scale:

```text
Low           -> Evidence is indirect, speculative, contradictory, or severely limited.
Moderate      -> Evidence is plausible and consistent (e.g. static inspection, sound logic),
                 but lacks direct empirical runtime verification.
High          -> Evidence directly demonstrates the precise proposition within bounded scope
                 via targeted tests, builds, runtime checks, or deterministic inspection.
Very High     -> Deterministic primary fact directly observed, OR exceptionally verified
                 complex claim with multiple independent, contradiction-free confirmations.
```

### Factors Determining Confidence:
* **Directness:** Primary evidence (live output, inspected file) vs. secondary hearsay (documentation, unverified report).
* **Relevance:** Evidence directly addresses the exact claim vs. a related or adjacent claim.
* **Verification Breadth:** Tests cover edge cases, boundaries, and integration paths vs. happy-path only.
* **Reproducibility:** Consistent across repeated checks or deterministic mechanisms.
* **Independence:** Verified by structurally distinct mechanisms (tests, different tool paths, independent review).
* **Recency:** Current state validated after recent modifications vs. stale historical state.
* **Consistency:** Absence of unresolved contradictions or anomalies.
* **Falsification Rigor:** Survived attempts to disprove or expose failure modes.

### Non-Evidentiary Factors (Must NOT Influence Confidence):
* Worker tier, cost, or prestige (higher-capability worker, reviewer, flagship tier, etc.).
* Reasoning token length or complexity of chain-of-thought.
* Fluency, assertiveness, or authoritative tone.
* Familiarity with the codebase or problem domain.
* Self-authorship ("I wrote this code, so I know it works").
* Agreement among multiple agents sharing the same upstream premise.

---

## 4. Confidence Ceilings & Direct Verification Requirements

### Non-Trivial Behavioral Ceiling: `Moderate`
Without direct, empirical, relevant verification, claims regarding the following categories **must not exceed Moderate confidence**:
* Runtime behavior and execution outcomes
* System integration and end-to-end data flow
* Security boundaries, permission checks, and sandbox isolation
* Data persistence, transactional integrity, and state synchronization
* Cross-platform / cross-environment compatibility
* Environmental state, active service daemon status, and active configuration
* Absence of regressions, vulnerabilities, or edge-case defects
* Remediation efficacy (confirming a bug is truly fixed)
* Milestone readiness, transition criteria, and acceptance-gate passage

> [!IMPORTANT]
> **Static Inspection Ceiling:** Static code or configuration review establishes with High confidence what the code *says*, but only Moderate confidence in how the runtime *behaves*, unless the artifact itself is the entire subject of the claim.

---

## 5. Scope Discipline & Claim Matching

Verification is proposition-specific. When reporting verification, match the exact scope of the test:

```text
Tested Proposition                                    Permissible Verification Scope
--------------------------------------------------   -------------------------------------------------
Targeted unit test passes for function X()            Function X() behaves correctly for tested inputs.
                                                      (Does NOT verify caller Y() or system integration)

Syntax check / linter passes with 0 errors           Code is syntactically valid and lint-clean.
                                                      (Does NOT verify logical correctness or runtime behavior)

Build / compilation succeeds                          Types and compilation rules are satisfied.
                                                      (Does NOT verify business logic or runtime safety)

Config file written and contains correct keys        File has been persisted to disk with intended content.
                                                      (Does NOT verify active daemon has reloaded/applied it)

Command executes with exit code 0                     Process exited normally per its internal return logic.
                                                      (Does NOT verify user postcondition without state inspection)

Scoped grep returns 0 matches in ./src/lib           No matches exist in ./src/lib.
                                                      (Does NOT prove global absence across entire repository)
```

---

## 6. Falsification Protocols

For consequential positive conclusions, actively seek falsification before assigning High confidence:

1. **Identify the Counter-Hypothesis:** "What observable condition would prove this conclusion wrong?"
2. **Execute Proportionate Checks:**
   - **Boundary / Negative Tests:** Test invalid inputs, missing configurations, network timeouts, error paths.
   - **Counterexample Probing:** Look for edge cases where the logic or assumption breaks down.
   - **Adversarial Inspection:** Actively search for hidden assumptions, race conditions, or unhandled exceptions.
   - **Postcondition Validation:** Query actual post-execution system state rather than relying on absence of errors.

---

## 7. Contradiction & Reducibility Protocol

When new evidence conflicts with an existing conclusion, claim, or Master Plan entry:

```text
Step 1: PRESERVE     -> Record both observations with their respective sources and timestamps.
Step 2: DOWNGRADE    -> Immediately reduce confidence to Moderate, Low, or Unresolved.
Step 3: NO HIDING    -> Never discard, ignore, or explain away contradictory evidence without proof.
Step 4: INVESTIGATE  -> Inspect primary evidence directly (raw logs, file contents, actual runtime).
Step 5: RECONCILE    -> Identify root cause of contradiction (stale data, environment drift, test defect).
Step 6: RESOLVE      -> Update conclusion only after evidence definitively reconciles the discrepancy.
```

---

## 8. Absence Claims & Search Completeness

| Claim Type | Requirement for High Confidence | Unverified / Scoped Fallback |
| :--- | :--- | :--- |
| **"X does not exist"** | Provably exhaustive search across all relevant files, branches, directories, and scopes with verified tool parameters. | "No matches found within inspected scope [paths/files]." |
| **"No regressions exist"** | Comprehensive test suite covering all affected components and integration points. | "Targeted tests passed; full regression suite not executed." |
| **"No errors occurred"** | Verified log output, service health metrics, and persistent state inspection. | "Process completed with exit code 0; logs not independently audited." |

---

## 9. Multi-Agent Evidence Independence & Dispute Resolution

### Identifying Shared Upstream Dependencies:
When evaluating conclusions from multiple agents, check for shared inputs:
* Did Agent A, Agent B, and Agent C read the same unverified plan, document, or generated summary?
* Did multiple workers run the same faulty or mocked test script?
* Did agents build upon an unverified assumption introduced by the primary agent?

*Rule:* If multiple agents share a single upstream premise or data source, their agreement constitutes **one evidentiary path**, not three independent confirmations.

### Dispute Resolution Hierarchy:
When subagents, external models, or reviews disagree:
1. **Primary Evidence Outranks Inference:** Direct runtime output or inspected code outranks logical deductions.
2. **Specific Outranks Generic:** Narrow, targeted tests outrank broad high-level assertions.
3. **No Majority Voting:** Two agents making an unsupported inference do not outrank one agent with verified primary evidence.
4. **No Model Hierarchy Override:** A higher-capability worker does not overrule a lower-cost worker unless it presents superior primary evidence or identifies a verified flaw in the lower-cost worker's evidence.

---

## 10. Tool Execution Realism & Postcondition Validation

Never equate tool execution with semantic outcome:

```text
Action                     Tool Output                     Postcondition Verification Required
------------------------   -----------------------------   -------------------------------------------------
File Edit                  File edit reports success   Read back modified lines; check syntax/imports.
File Rename / Move         Move operation exits 0        Verify target exists AND source no longer exists.
Configuration Change       Config file written             Check syntax; verify service reload/restart state.
Process Start              Background task launched        Query process status, port binding, or health check.
Git Commit / Branch        git commit returns 0            Inspect git log -1 and git status.
Database Migration         Migration command exits 0       Query schema or migration table to confirm applied.
```

---

## 11. Reporting Formats & Language Calibration

### Standard Consequential Decision Report Block:
When delivering consequential technical conclusions, format the report compactly:
```markdown
### Technical Assessment: [Title]
- **Result:** [Concise finding or outcome]
- **Status:** Implementation: [Complete | Partial | Not Started] | Verification: [Verified in scope | Partial | Not performed | Failed]
- **Primary Evidence:** [Specific files inspected, commands executed, or tests run]
- **Verification Scope:** [Exact boundaries of what was demonstrated]
- **Confidence:** [Low | Moderate | High | Very High]
- **Remaining Uncertainty / Unverified:** [Explicitly list untested paths, assumptions, or open items]
- **Contradictions / Blockers:** [None | Specific conflicting evidence]
- **Next Recommended Action:** [Smallest safe next step]
```

### Calibrated vs. Prohibited Language:
```text
❌ PROHIBITED (Uncalibrated / Absolute)           ✅ PREFERRED (Calibrated / Scoped)
-----------------------------------------------   -----------------------------------------------
"The feature is fully working."                   "The feature passed unit tests for cases X and Y."
"Bug is completely fixed."                        "The failing test now passes; regression suite pending."
"Configuration is active."                        "Configuration file updated; runtime reload not checked."
"No issues exist anywhere."                       "No matching issues found in inspected files [scope]."
"This code is guaranteed safe."                   "Code adheres to safety rules for evaluated boundaries."
"100% verified."                                  "Verified within tested scope [specify scope]."
```

### Calibration Without Paralysis:
Do not introduce artificial hedging for simple deterministic facts:
* *Deterministic Fact:* "The file `config.json` contains 75 lines." → State directly with Very High confidence.
* *Simple Discovery:* "The tool `docker` is available at version 29.7.2." → State directly with High confidence.
* *Direct Error:* "The script threw `FileNotFoundError: missing.txt`." → State directly with High confidence.

---

## 12. Verification Scenarios & Reference Benchmarks (Cases A–M)

* **Case A (Static Inspection):** Code looks correct, no tests run. → *Status: Implementation Complete, Verification Not Performed, Confidence: Moderate.*
* **Case B (Narrow Test):** One unit test passes. → *Status: Verified for tested input, Confidence: High for tested function, Moderate for subsystem.*
* **Case C (Contradiction):** Runtime output conflicts with docs. → *Action: Downgrade confidence immediately, preserve both, investigate primary runtime logs.*
* **Case D (Agreeing Agents):** Three agents read same summary and agree. → *Action: Treat as single evidence path; do not report as 3x corroborated.*
* **Case E (Limited Search):** Grep in `/src` returns 0 results. → *Report: "No matches in `/src`." Do not claim "Symbol does not exist in codebase."*
* **Case F (Self-Authored):** Agent wrote new module and reviewed it. → *Action: Authorship != verification. Require test or external tool validation.*
* **Case G (Prestige Worker No Evidence):** Higher-capability worker asserts code is bug-free without running tests. → *Action: Claim remains Inferred; Confidence: Moderate.*
* **Case H (Lower-Cost Worker Primary Evidence):** Lower-cost worker runs script showing runtime crash, contradicting higher-capability worker's inference. → *Action: Primary runtime evidence prevails.*
* **Case I (Tool Success No Postcondition):** `sed` command exits 0. → *Action: Inspect resulting file content before declaring edit verified.*
* **Case J (Deterministic Fact):** Querying `git branch --show-current`. → *Report: State active branch directly without hedging.*
* **Case K (Master Plan Conflict):** Master Plan marks milestone complete; runtime check shows failing tests. → *Action: Report discrepancy explicitly; assess current state as failing; do not rewrite Master Plan.*
* **Case L (New Contradiction):** Previously High-confidence claim contradicted by new log. → *Action: Reduce confidence immediately; update hypothesis.*
* **Case M (Subagent Confidence):** Subagent claims High confidence on unverified inference. → *Action: Parent coordinator inspects evidence, scopes claim to Moderate.*
