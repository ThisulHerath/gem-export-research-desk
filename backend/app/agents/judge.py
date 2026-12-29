from ..graph.state import ResearchState


def judge_agent(state: ResearchState) -> dict:
    report = state.get("report", "")
    findings = state.get("findings", [])
    tasks = state.get("tasks", [])

    issues = []

    if not findings:
        issues.append("No research findings were provided.")

    if not report:
        issues.append("The report is empty.")

    for finding in findings:
        if "Source:" not in finding:
            issues.append("A finding is missing its source.")

    for task in tasks:
        if not any(task in finding for finding in findings):
            issues.append(f"No finding for task: {task}")

    approved = len(issues) == 0

    return {
        "approved": approved,
        "review_feedback": (
            "Report passed the initial review."
            if approved
            else "\n".join(issues)
        ),
        "revision_count": state.get("revision_count", 0),
    }