import json

from .config import MAX_TOOL_ITERATIONS
from .llm import chat
from .tools import TOOL_SCHEMAS, DocumentState, execute_tool_call

EXECUTOR_SYSTEM_PROMPT = """You are the execution module of an autonomous document-writing agent.
A plan has already been produced; your job is to carry it out using the tools available to you.

Rules:
- Use get_mock_data whenever a section needs concrete numbers/facts (budget, timeline, team, risks,
  attendees, action items, KPIs) rather than inventing figures yourself.
- Use write_section for prose sections and add_table for structured/tabular data.
- Write in a polished, professional business tone appropriate for the document type.
- Cover every step in the task list before finishing.
- Call finalize_document exactly once, as your last action, when the document is complete.

Original user request: {user_request}
Document type: {doc_type}
Title: {title}
Assumptions made: {assumptions}
Task list: {task_list}
"""


def run_executor(user_request: str, plan: dict):
    state = DocumentState(title=plan["title"], doc_type=plan["doc_type"])

    system_prompt = EXECUTOR_SYSTEM_PROMPT.format(
        user_request=user_request,
        doc_type=plan["doc_type"],
        title=plan["title"],
        assumptions=json.dumps(plan.get("assumptions", [])),
        task_list=json.dumps(plan.get("task_list", [])),
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "Begin executing the plan now."},
    ]

    tool_calls_made = []

    for _ in range(MAX_TOOL_ITERATIONS):
        resp = chat(messages, tools=TOOL_SCHEMAS, tool_choice="auto")
        msg = resp.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))

        if not msg.tool_calls:
            # Model went quiet without finalizing - nudge it once instead of giving up.
            messages.append({
                "role": "user",
                "content": (
                    "Continue using tools (write_section / add_table) until every task-list "
                    "step is covered, then call finalize_document."
                ),
            })
            continue

        for tool_call in msg.tool_calls:
            name = tool_call.function.name
            try:
                arguments = json.loads(tool_call.function.arguments or "{}")
            except json.JSONDecodeError:
                arguments = {}
            result = execute_tool_call(name, arguments, state)
            tool_calls_made.append(f"{name}({', '.join(arguments.keys())})")
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
            })

        if state.finalized:
            break

    if not state.finalized:
        # Retry/fallback safety net: never return a half-built document.
        state.write_section(
            "Note",
            "This document was auto-finalized after reaching the maximum number of "
            "planning iterations. Content above reflects everything generated so far.",
        )
        state.finalized = True

    return state, tool_calls_made
