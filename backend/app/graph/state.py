from operator import add
from typing import Annotated, TypedDict

class ResearchState(TypedDict, total=False):
    question: str

    tasks: list[str]

    findings: Annotated[list[str], add]

    report: str

    review_feedback: str

    approved: bool

    revision_count: int