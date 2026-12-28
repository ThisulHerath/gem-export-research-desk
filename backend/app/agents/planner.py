from pydantic import BaseModel, Field

from ..graph.state import ResearchState


class ResearchPlan(BaseModel):
    tasks: list[str] = Field(
        min_length=1,
        max_length=5,
        description="Focused research tasks for the report.",
    )


def planner_agent(state: ResearchState) -> dict:
    question = state.get("question", "").strip()

    if not question:
        raise ValueError("A research question is required.")

    plan = ResearchPlan(
        tasks=[
            f"Research industry background relevant to: {question}",
            f"Research licensing requirements relevant to: {question}",
            f"Research export procedures relevant to: {question}",
            f"Research compliance guidance relevant to: {question}",
        ]
    )

    return {"tasks": plan.tasks}