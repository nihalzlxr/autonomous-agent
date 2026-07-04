import os
import re
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.config import OUTPUT_DIR
from app.executor import run_executor
from app.planner import create_plan
from app.schemas import AgentRequest, AgentResponse

app = FastAPI(title="Autonomous Document Agent", version="1.0")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def slugify(text: str, max_len: int = 60) -> str:
    text = re.sub(r"[^a-zA-Z0-9\s-]", "", text).strip().lower()
    text = re.sub(r"[\s_-]+", "_", text)
    return text[:max_len].strip("_") or "document"


@app.post("/agent", response_model=AgentResponse)
def run_agent(payload: AgentRequest):
    if not payload.request.strip():
        raise HTTPException(status_code=400, detail="'request' must be a non-empty string.")

    try:
        plan = create_plan(payload.request)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Planning step failed: {e}")

    required_keys = {"doc_type", "title", "assumptions", "task_list"}
    if not required_keys.issubset(plan.keys()):
        raise HTTPException(status_code=502, detail=f"Planner returned malformed plan: {plan}")

    try:
        state, tool_calls_made = run_executor(payload.request, plan)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Execution step failed: {e}")

    filename = f"{slugify(plan['title'])}_{uuid.uuid4().hex[:6]}.docx"
    path = os.path.join(OUTPUT_DIR, filename)
    state.save(path)

    return AgentResponse(
        summary=(
            f"Generated a {plan['doc_type'].replace('_', ' ')} titled '{plan['title']}' "
            f"with {len(state.sections_written)} sections/tables."
        ),
        doc_type=plan["doc_type"],
        title=plan["title"],
        assumptions=plan.get("assumptions", []),
        task_list=plan.get("task_list", []),
        tool_calls_made=tool_calls_made,
        document_path=path,
        download_url=f"/agent/download/{filename}",
    )


@app.get("/agent/download/{filename}")
def download(filename: str):
    safe_name = os.path.basename(filename)
    path = os.path.join(OUTPUT_DIR, safe_name)
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=safe_name,
    )


@app.get("/health")
def health():
    return {"status": "ok"}
