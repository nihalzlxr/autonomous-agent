import json

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

from .mock_data import MOCK_DATA

# JSON-schema tool definitions handed to the LLM. The model chooses which of
# these to call and with what arguments; our Python code is what actually
# executes them. This is the "tool calling" improvement: instead of asking the
# LLM to emit the whole .docx content as free text (fragile to parse, easy to
# get malformed), every piece of content the agent wants in the document must
# go through one of these structured functions, which we execute deterministically.
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_mock_data",
            "description": (
                "Fetch structured mock business data to ground a section in concrete facts "
                "instead of inventing numbers. Categories: team, budget, timeline, risks, "
                "attendees, action_items, kpis."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "enum": list(MOCK_DATA.keys())}
                },
                "required": ["category"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_section",
            "description": (
                "Commit one finished prose section (heading + paragraph content) to the "
                "output document. Call once per section after deciding what it should say."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "heading": {"type": "string"},
                    "content": {
                        "type": "string",
                        "description": "Full paragraph text, written in a polished, professional business tone.",
                    },
                },
                "required": ["heading", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_table",
            "description": (
                "Add a structured table under a heading (e.g. budget, timeline, team, risks). "
                "Use after fetching mock data for that category."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "heading": {"type": "string"},
                    "columns": {"type": "array", "items": {"type": "string"}},
                    "rows": {
                        "type": "array",
                        "items": {"type": "array", "items": {"type": "string"}},
                    },
                },
                "required": ["heading", "columns", "rows"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "finalize_document",
            "description": (
                "Call exactly once, as the last action, after all sections/tables are written, "
                "to signal the document is complete and ready to save."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "closing_note": {"type": "string", "description": "One-sentence wrap-up of what was produced."}
                },
                "required": [],
            },
        },
    },
]


class DocumentState:
    """Wraps a live python-docx Document. Tool calls mutate this object directly,
    so the final .docx is always well-formed regardless of what the LLM says."""

    def __init__(self, title: str, doc_type: str):
        self.title = title
        self.doc_type = doc_type
        self.doc = Document()
        self.sections_written = []
        self.finalized = False
        self._build_title_page()

    def _build_title_page(self):
        title_p = self.doc.add_heading(self.title, level=0)
        title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle = self.doc.add_paragraph(self.doc_type.replace("_", " ").title())
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if subtitle.runs:
            subtitle.runs[0].italic = True
        self.doc.add_paragraph()

    def write_section(self, heading: str, content: str) -> str:
        self.doc.add_heading(heading, level=1)
        self.doc.add_paragraph(content)
        self.sections_written.append(heading)
        return f"Section '{heading}' written ({len(content)} chars)."

    def add_table(self, heading: str, columns: list, rows: list) -> str:
        self.doc.add_heading(heading, level=1)
        table = self.doc.add_table(rows=1, cols=len(columns))
        table.style = "Light Grid Accent 1"
        hdr_cells = table.rows[0].cells
        for i, col in enumerate(columns):
            hdr_cells[i].text = str(col)
        for row in rows:
            cells = table.add_row().cells
            for i, val in enumerate(row):
                if i < len(cells):
                    cells[i].text = str(val)
        self.doc.add_paragraph()
        self.sections_written.append(heading)
        return f"Table '{heading}' added ({len(rows)} rows)."

    def save(self, path: str):
        self.doc.save(path)


def execute_tool_call(name: str, arguments: dict, state: DocumentState) -> str:
    if name == "get_mock_data":
        return json.dumps(MOCK_DATA.get(arguments.get("category", ""), {"error": "unknown category"}))
    if name == "write_section":
        return state.write_section(arguments["heading"], arguments["content"])
    if name == "add_table":
        return state.add_table(arguments["heading"], arguments["columns"], arguments["rows"])
    if name == "finalize_document":
        state.finalized = True
        return arguments.get("closing_note", "Document finalized.")
    return f"Unknown tool: {name}"
