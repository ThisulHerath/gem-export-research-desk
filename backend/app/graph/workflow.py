from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

from .state import ResearchState
from ..agents.planner import planner_agent
from ..agents.research import research_agent
from ..agents.writer import writer_agent
from ..agents.judge import judge_agent


def dispatch_research(state: ResearchState) -> list[Send]:
    return [
        Send("research", {"task": task})
        for task in state.get("tasks", [])
    ]


def build_workflow():
    workflow = StateGraph(ResearchState)

    workflow.add_node("planner", planner_agent)
    workflow.add_node("research", research_agent)
    workflow.add_node("writer", writer_agent)
    workflow.add_node("judge", judge_agent)

    workflow.add_edge(START, "planner")

    workflow.add_conditional_edges(
        "planner",
        dispatch_research,
        ["research"],
    )

    workflow.add_edge("research", "writer")
    workflow.add_edge("writer", "judge")
    workflow.add_edge("judge", END)

    return workflow.compile()


research_workflow = build_workflow()


if __name__ == "__main__":
    initial_state: ResearchState = {
        "question": "How can a Sri Lankan gem dealer export sapphires?",
        "findings": [],
        "revision_count": 0,
    }

    result = research_workflow.invoke(initial_state)

    print(result["report"])
    print("\nApproved:", result["approved"])
    print("Review:", result["review_feedback"])