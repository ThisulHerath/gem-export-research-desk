from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

from .state import ResearchState
from ..agents.planner import planner_agent
from ..agents.research import research_agent
from ..agents.writer import writer_agent, revise_report
from ..agents.judge import judge_agent


MAX_REVISIONS = 1


def dispatch_research(state: ResearchState) -> list[Send]:
    return [
        Send("research", {"task": task})
        for task in state.get("tasks", [])
    ]


def route_review(state: ResearchState) -> str:
    action = state.get("review_action")

    if action == "revise":
        if state.get("revision_count", 0) < MAX_REVISIONS:
            return "revise"

    return "finish"


def revise_with_count(state: ResearchState) -> dict:
    update = revise_report(state)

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
    workflow.add_node("revise", revise_with_count)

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
            "revise": "revise",
            "finish": END,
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
    print("Action:", result.get("review_action"))
    print("Review:", result.get("review_feedback", ""))
    print("Revisions:", result.get("revision_count", 0))