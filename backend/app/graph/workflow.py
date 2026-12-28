from langgraph.graph import StateGraph, START, END

from .state import ResearchState
from ..agents.planner import planner_agent
from ..agents.research import research_agent


def build_workflow():
    workflow = StateGraph(ResearchState)

    # Register the agents
    workflow.add_node("planner", planner_agent)
    workflow.add_node("research", research_agent)

    # Connect the workflow
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "research")
    workflow.add_edge("research", END)

    return workflow.compile()


research_workflow = build_workflow()


if __name__ == "__main__":
    initial_state: ResearchState = {
        "question": "How can a Sri Lankan gem dealer export sapphires?",
        "findings": [],
        "revision_count": 0,
    }

    result = research_workflow.invoke(initial_state)

    print("Question:", result["question"])

    print("\nResearch tasks:")
    for number, task in enumerate(result["tasks"], start=1):
        print(f"{number}. {task}")

    print("\nResearch findings:")
    for number, finding in enumerate(result.get("findings", []), start=1):
        print(f"\n--- Finding {number} ---")
        print(finding)