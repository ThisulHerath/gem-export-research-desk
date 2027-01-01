from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .graph.workflow import research_workflow

app = FastAPI(title="Gem Export Research Desk")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class ResearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/research")
def research(request: ResearchRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(status_code=422, detail="Enter a question.")

    try:
        result = research_workflow.invoke({
            "question": question,
            "findings": [],
            "revision_count": 0,
        })
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Research could not finish. Check the backend configuration.",
        ) from error

    return {
        "question": question,
        "report": result.get("report", ""),
        "approved": result.get("approved", False),
        "review_action": result.get("review_action"),
        "review_feedback": result.get("review_feedback", ""),
        "revisions": result.get("revision_count", 0),
    }