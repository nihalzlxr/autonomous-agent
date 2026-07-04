"""Fires the two required demo requests at the running API and saves both .docx files.

Run `uvicorn main:app --reload` in one terminal, then `python run_tests.py` in another.
"""
import json

import requests

BASE_URL = "http://127.0.0.1:8000"

TEST_CASES = {
    # 1. Standard business request: clear, unambiguous, all details supplied.
    "standard_project_plan": (
        "Create a project plan for migrating our customer database to a new cloud "
        "provider. The migration should take 3 months, involve a team of 5 people, "
        "and has a budget of $50,000. Include timeline, budget breakdown, team roles, "
        "and risks."
    ),
    # 2. Complex/ambiguous request: missing details, vague scope, agent must assume.
    "complex_client_proposal": (
        "We need a document for our client about the new system we're building. "
        "Make it sound good, include costs, and mention it'll be ready soon. Add "
        "whatever else makes sense for something like this."
    ),
}


def run_case(name: str, request_text: str):
    print(f"\n=== {name} ===")
    print(f"Request: {request_text}")
    resp = requests.post(f"{BASE_URL}/agent", json={"request": request_text}, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    print(json.dumps({k: v for k, v in data.items() if k != "document_path"}, indent=2))

    doc_resp = requests.get(f"{BASE_URL}{data['download_url']}", timeout=60)
    out_path = f"{name}.docx"
    with open(out_path, "wb") as f:
        f.write(doc_resp.content)
    print(f"Saved -> {out_path}")


if __name__ == "__main__":
    for case_name, text in TEST_CASES.items():
        run_case(case_name, text)
