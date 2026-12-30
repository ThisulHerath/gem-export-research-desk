from ..graph.state import ResearchState


def judge_agent(state: ResearchState) -> dict:
    report = state.get("report", "")
    findings = state.get("findings", [])
    tasks = state.get("tasks", [])

    issues = []

    if not findings:
        issues.append("No research findings were provided.")

    for task in tasks:
        if not any(
            finding.startswith(f"Task: {task}\n")
            for finding in findings
        ):
            issues.append(f"No finding for task: {task}")

    for finding in findings:
        source_lines = [
            line.removeprefix("Source:").strip()
            for line in finding.splitlines()
            if line.startswith("Source:")
        ]

        if not any(source_lines):
            issues.append("A finding is missing its source.")

    if issues:
        return {
            "approved": False,
            "review_action": "insufficient_evidence",
            "review_feedback": "\n".join(issues),
            "missing_report_findings": [],
        }

    missing = [
        finding
        for finding in findings
        if finding not in report
    ]

    if missing or not report.strip():
        return {
            "approved": False,
            "review_action": "revise",
            "review_feedback": "The report omitted available findings.",
            "missing_report_findings": missing,
        }

    return {
        "approved": True,
        "review_action": "approve",
        "review_feedback": "Report passed the initial review.",
        "missing_report_findings": [],
    }