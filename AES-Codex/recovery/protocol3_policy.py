"""Protocol 3 review routing. Pure policy: no tools, storage, models or verdicts.

Findings are evidence-bearing reviewer statements; decisions belong to the
Overseer. Structural checks cannot establish that a factual claim is true.
"""

DISPOSITIONS = {"FIX", "DEFER", "DISMISS", "INVESTIGATE", "BLOCK"}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_finding(finding):
    _require(isinstance(finding, dict), "finding must be an object")
    _require(isinstance(finding.get("id"), str) and finding["id"], "finding ID missing")
    _require(finding.get("severity") in {"Critical", "High", "Moderate", "Low"},
             "invalid severity")
    for name in ("blocking", "repair_in_scope"):
        _require(type(finding.get(name)) is bool, "finding lacks boolean " + name)
    _require(finding.get("confidence") in {"Low", "Moderate", "High", "Very High"}, "invalid confidence")
    _require(finding.get("evidence_state") in {"Observed", "Verified", "Inferred", "Claimed",
                                             "Assumed", "Unknown / Unresolved"},
             "invalid evidence state")
    for name in ("trigger", "impact"):
        _require(isinstance(finding.get(name), str) and finding[name].strip(),
                 "finding lacks " + name)
    refs = finding.get("evidence_refs")
    _require(isinstance(refs, list) and refs and
             all(isinstance(ref, str) and ref.strip() for ref in refs),
             "finding lacks evidence references")


def decide_review(*, review_complete, findings, decisions, cycles_started,
                  cycle_limit, repair_authorized):
    """Return the next operation without changing evidence or the inputs.

AUDIT means existing-Overseer closeout, possibly a negative result; it never
means PASS. INSUFFICIENT_EVIDENCE is a routing reason, not a software defect.
"""
    _require(type(review_complete) is bool and type(repair_authorized) is bool,
             "completion and authority must be explicit booleans")
    _require(type(cycles_started) is int and type(cycle_limit) is int and
             0 <= cycles_started <= 2 and 0 <= cycle_limit <= 2,
             "invalid conventional remediation budget")
    _require(isinstance(findings, list) and isinstance(decisions, dict),
             "findings and decisions must be structured")
    for finding in findings:
        validate_finding(finding)
    ids = [f["id"] for f in findings]
    _require(len(ids) == len(set(ids)), "duplicate finding ID")
    _require(set(decisions) == set(ids), "every open finding requires one decision")
    fixes = []
    investigate = False
    repair_in_scope = True
    for finding in findings:
        row = decisions[finding["id"]]
        _require(isinstance(row, dict) and row.get("disposition") in DISPOSITIONS,
                 "invalid finding disposition")
        _require(isinstance(row.get("reason"), str) and row["reason"].strip(),
                 "decision requires a rationale")
        refs = row.get("evidence_refs")
        _require(isinstance(refs, list) and refs and
                 all(isinstance(ref, str) and ref.strip() for ref in refs),
                 "decision requires evidence references")
        disposition = row["disposition"]
        if disposition == "DEFER":
            _require(not finding["blocking"] and finding["severity"] != "Critical",
                     "cannot defer a blocking or Critical finding")
        elif disposition == "FIX":
            repair_in_scope = repair_in_scope and finding["repair_in_scope"]
            fixes.append(finding["id"])
        elif disposition == "INVESTIGATE":
            investigate = True

    result = {"action": "AUDIT", "fix_ids": [], "reason": "NO AUTHORIZED REPAIR"}
    if not review_complete:
        return result | {"action": "INSUFFICIENT_EVIDENCE", "reason": "REVIEW INCOMPLETE"}
    if not findings:
        return result | {"reason": "CLEAN COMPLETED REVIEW"}
    if investigate:
        return result | {"action": "INSUFFICIENT_EVIDENCE",
                         "reason": "BOUNDED INVESTIGATION REQUIRED"}
    if fixes:
        if not repair_in_scope:
            return result | {"reason": "REPAIR OUT OF SCOPE"}
        if not repair_authorized:
            return result | {"reason": "REPAIR NOT AUTHORIZED"}
        if cycles_started >= cycle_limit:
            return result | {"reason": "REMEDIATION CYCLE LIMIT REACHED"}
        return {"action": "REMEDIATE", "fix_ids": sorted(fixes),
                "reason": "OVERSEER AUTHORIZED FINDINGS"}
    return result
