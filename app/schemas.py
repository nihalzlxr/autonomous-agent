from typing import List

from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    request: str = Field(..., min_length=3, description="Natural language description of the document to produce.")


class PlanStep(BaseModel):
    step: int
    action: str
    description: str


class AgentResponse(BaseModel):
    summary: str
    doc_type: str
    title: str
    assumptions: List[str]
    task_list: List[PlanStep]
    tool_calls_made: List[str]
    document_path: str
    download_url: str
