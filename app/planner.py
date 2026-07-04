import json

from .llm import chat

PLANNER_SYSTEM_PROMPT = """You are the planning module of an autonomous document-writing agent.
Given a natural language request for a business document, you must:
1. Decide the best document type: one of proposal, meeting_minutes, project_plan, business_report,
   technical_design, sop, product_spec, or another close business-document type if none of these fit.
2. Invent a clear, professional title.
3. If the request is ambiguous, incomplete, or has conflicting requirements, make explicit reasonable
   assumptions and list every one of them plainly. Never silently guess - always surface the assumption.
4. Produce an ordered task_list of the concrete steps needed to build this document
   (e.g. gather team/budget/timeline data, draft executive summary, draft risks, finalize document).

Respond with ONLY strict JSON in exactly this shape, no prose, no markdown fences:
{
  "doc_type": "string",
  "title": "string",
  "assumptions": ["string", ...],
  "task_list": [{"step": 1, "action": "short_snake_case_action", "description": "one sentence"}, ...]
}
"""


def create_plan(user_request: str) -> dict:
    messages = [
        {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
        {"role": "user", "content": user_request},
    ]
    resp = chat(messages, json_mode=True)
    raw = resp.choices[0].message.content
    return json.loads(raw)
