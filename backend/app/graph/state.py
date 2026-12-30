from operator import add
from typing import Annotated, Literal, TypedDict


class ResearchState(TypedDict, total=False):
    question: str
    tasks: list[str]

    findings: Annotated[list[str], add]

    report: str

    review_feedback: str
    review_action: Literal["approve", "revise", "insufficient_evidence"]
    missing_report_findings: list[str]

    approved: bool
    revision_count: int