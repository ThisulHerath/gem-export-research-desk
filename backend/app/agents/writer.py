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