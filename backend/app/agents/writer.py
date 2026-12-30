from ..graph.state import ResearchState


def writer_agent(state: ResearchState) -> dict:
    question = state.get("question", "")
    findings = state.get("findings", [])

    if not findings:
        return {
            "report": "Insufficient evidence to prepare a report."
        }

    sections = [
        f"# Gem Export Research Report\n\n"
        f"## Research Question\n{question}",
        "## Research Findings",
    ]

    for number, finding in enumerate(findings, start=1):
        sections.append(f"### Finding {number}\n{finding}")

    sections.append(
        "## Limitations\n"
        "These findings come from sample data. "
        "Verify requirements against official sources."
    )

    return {"report": "\n\n".join(sections)}


def revise_report(state: ResearchState) -> dict:
    report = state.get("report", "")
    missing = state.get("missing_report_findings", [])

    if not report.strip():
        return writer_agent(state)

    if missing:
        report += "\n\n## Additional Findings\n\n"
        report += "\n\n".join(missing)

    return {"report": report}