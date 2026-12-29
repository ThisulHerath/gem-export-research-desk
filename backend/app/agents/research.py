from typing import TypedDict

from ..tools.knowledge_search import search_knowledge_base


class ResearchWorkerState(TypedDict):
    task: str


def research_agent(state: ResearchWorkerState) -> dict:
    task = state["task"]
    results = search_knowledge_base(task)

    findings = [
        f"Task: {task}\n"
        f"Finding: {result['text']}\n"
        f"Source: {result['source']}"
        for result in results
    ]

    return {"findings": findings}