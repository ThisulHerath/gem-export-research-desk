from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

from .state import ResearchState
from ..agents.planner import planner_agent
from ..agents.research import research_agent
from ..agents.writer import writer_agent
from ..agents.judge import judge_agent


MAX_REVISIONS = 1


def dispatch_research(state: ResearchState) -> list[Send]:
    return [
        Send("research", {"task": task})
        for task in state.get("tasks", [])
    ]


def route_review(state: ResearchState) -> str:
    if state.get("approved", False):
        return "finish"

    if state.get("revision_count", 0) >= MAX_REVISIONS:
        return "finish"

    return "revise"


def revise_report(state: ResearchState) -> dict:
    update = writer_agent(state)

    return {
        **update,
        "revision_count": state.get("revision_count", 0) + 1,
    }


def build_workflow():
    workflow = StateGraph(ResearchState)

    workflow.add_node("planner", planner_agent)
    workflow.add_node("research", research_agent)
    workflow.add_node("writer", writer_agent)
    workflow.add_node("judge", judge_agent)
    workflow.add_node("revise", revise_report)

    workflow.add_edge(START, "planner")

    workflow.add_conditional_edges(
        "planner",
        dispatch_research,
        ["research"],
    )

    workflow.add_edge("research", "writer")
    workflow.add_edge("writer", "judge")

    workflow.add_conditional_edges(
        "judge",
        route_review,
        {
            "finish": END,
            "revise": "revise",
        },
    )

    workflow.add_edge("revise", "judge")

    return workflow.compile()


research_workflow = build_workflow()


if __name__ == "__main__":
    initial_state: ResearchState = {
        "question": "How can a Sri Lankan gem dealer export sapphires?",
        "findings": [],
        "revision_count": 0,
    }

    result = research_workflow.invoke(initial_state)

    print(result.get("report", ""))
    print("\nApproved:", result.get("approved", False))
    print("Review:", result.get("review_feedback", ""))
    print("Revisions:", result.get("revision_count", 0))