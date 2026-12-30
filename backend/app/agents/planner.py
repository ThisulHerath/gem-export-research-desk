from typing import Literal

from pydantic import BaseModel, Field

from ..graph.state import ResearchState
from ..llm_client import get_llm_client, get_deployment_name


Topic = Literal["industry", "licensing", "export", "compliance"]


class ResearchPlan(BaseModel):
    tasks: list[Topic] = Field(min_length=1, max_length=4)


TASK_LABELS = {
    "industry": "Research industry background",
    "licensing": "Research licensing requirements",
    "export": "Research export procedures",
    "compliance": "Research compliance guidance",
}

PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "tasks": {
            "type": "array",
            "items": {
                "type": "string",
                "enum": ["industry", "licensing", "export", "compliance"],
            },
        },
    },
    "required": ["tasks"],
    "additionalProperties": False,
}


def planner_agent(state: ResearchState) -> dict:
    question = state.get("question", "").strip()

    if not question:
        raise ValueError("A research question is required.")

    response = get_llm_client().responses.create(
        model=get_deployment_name(),
        instructions=(
            "Plan research for Sri Lankan gems and jewellery. "
            "Select only the relevant topics from industry, licensing, "
            "export and compliance. Return at least one topic. "
            "Use compliance for questions about regulatory obligations "
            "and licensing for questions about dealer licences."
        ),
        input=question,
        text={
            "format": {
                "type": "json_schema",
                "name": "research_plan",
                "strict": True,
                "schema": PLAN_SCHEMA,
            }
        },
        max_output_tokens=300,
        store=False,
    )

    if response.status != "completed" or not response.output_text:
        raise RuntimeError("The model did not return a complete research plan.")

    plan = ResearchPlan.model_validate_json(response.output_text)
    topics = list(dict.fromkeys(plan.tasks))

    return {
        "tasks": [
            f"{TASK_LABELS[topic]} relevant to: {question}"
            for topic in topics
        ]
    }