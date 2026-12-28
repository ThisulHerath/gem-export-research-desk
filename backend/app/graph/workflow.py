from langgraph.graph import StateGraph, START, END

from .state import ResearchState
from ..agents.planner import planner_agent


def build_workflow():
    workflow = StateGraph(ResearchState)

    workflow.add_node("planner", planner_agent)

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", END)

    return workflow.compile()


research_workflow = build_workflow()


if __name__ == "__main__":
    initial_state = {
        "question": "How can a Sri Lankan gem dealer export sapphires?",
        "findings": [],
        "revision_count": 0,
    }

    result = research_workflow.invoke(initial_state)

    print("Question:", result["question"])
    print("\nResearch tasks:")

    for number, task in enumerate(result["tasks"], start=1):
        print(f"{number}. {task}")