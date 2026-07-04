# Autonomous Document Agent

A FastAPI service that turns a natural-language request into a polished Microsoft Word
(`.docx`) document — a proposal, project plan, meeting minutes, business report, technical
design, SOP, or product spec — with no per-document-type template hardcoded. The agent
decides the document type, title, structure, and content on its own.

## How it works

The pipeline has two stages, each backed by its own LLM call to Groq:

1. **Planning** (`app/planner.py`) — one call that takes the raw request and returns strict
   JSON: `doc_type`, `title`, `assumptions` (explicit, stated reasoning for anything
   ambiguous or missing in the request — never a silent guess), and an ordered `task_list`.
2. **Execution** (`app/executor.py`, `app/tools.py`) — a tool-calling loop. The LLM is given
   four functions and decides which to call and in what order:
   - `get_mock_data(category)` — pulls concrete facts (team, budget, timeline, risks,
     attendees, action items, KPIs) instead of inventing numbers
   - `write_section(heading, content)` — commits a prose section
   - `add_table(heading, columns, rows)` — commits a structured table
   - `finalize_document()` — signals the document is complete

   Every tool call is executed by Python against a live `python-docx` `Document` object —
   the LLM only ever decides *what* goes in the document; the code guarantees the `.docx`
   file itself is always well-formed. The loop is capped at a fixed number of iterations
   (`MAX_TOOL_ITERATIONS`); if the model never calls `finalize_document` within that budget,
   the code force-finalizes the document itself so the API never hangs or returns nothing.

## Engineering improvement: tool calling

Instead of asking the LLM to emit the entire document as free text — fragile to parse, easy
to get malformed — every piece of content must go through one of the four typed tool calls
above. The model plans and drafts; the code owns correctness of the output artifact.

## Project structure

```
app/
  config.py      # env vars: API key, model, output dir, iteration cap
  schemas.py     # Pydantic request/response models
  mock_data.py   # mock business data returned by get_mock_data
  llm.py         # single Groq client wrapper
  planner.py     # stage 1: request -> plan (JSON)
  tools.py       # tool schemas + DocumentState (python-docx wrapper) + tool executor
  executor.py    # stage 2: tool-calling loop that builds the document
main.py          # FastAPI app, POST /agent + GET /agent/download/{filename}
run_tests.py     # fires the two demo requests below against a running server
```

## Setup

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
cp .env.example .env
# edit .env and add a free API key from https://console.groq.com/keys
```

## Run

```bash
./venv/bin/uvicorn main:app --reload
```

Interactive docs (with a live request box): `http://127.0.0.1:8000/docs`

Or via curl:

```bash
curl -X POST http://127.0.0.1:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"request": "Create a project plan for migrating our customer database to a new cloud provider. 3 months, 5 people, $50,000 budget."}'
```

The response includes the generated plan, the task list, every tool call made, and a
`download_url` for the finished `.docx` file.

## Test cases

Run both demo requests end-to-end and save the resulting `.docx` files:

```bash
./venv/bin/python run_tests.py
```

- **Standard request** — clear scope, all details supplied (timeline, team size, budget).
- **Complex/ambiguous request** — vague, missing numbers, conflicting asks. The agent
  chooses its own document type and explicitly lists the assumptions it had to make rather
  than inventing facts silently.

## Tradeoff: autonomous planning vs. deterministic execution

The planner is fully autonomous — any document type, title, or number of steps, purely from
reasoning over the request. The executor is deliberately constrained — a fixed set of four
tools and a hard iteration cap. Full autonomy everywhere would be more flexible but risks
infinite loops or malformed output with no way to bound it; keeping execution bounded trades
some flexibility for reliability, which matters more once this kind of agent is expected to
run unattended.
