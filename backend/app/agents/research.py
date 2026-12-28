from ..graph.state import ResearchState
from ..tools.knowledge_search import search_knowledge_base


def research_agent(state: ResearchState) -> dict:
    findings = []

    for task in state.get("tasks", []):
        results = search_knowledge_base(task)

        for result in results:
            findings.append(
                f"Task: {task}\n"
                f"Finding: {result['text']}\n"
                f"Source: {result['source']}"
            )

    return {"findings": findings}