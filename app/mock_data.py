"""Mock business data the agent can pull into a document instead of hallucinating numbers.

In a real Fluid AI-style platform this module would be a tool that calls a live
CRM/ERP/finance system. Here it's a fixed dict so the assignment runs with zero
external dependencies, but the *shape* (a callable tool returning structured
data) is what matters for the architecture.
"""

MOCK_DATA = {
    "team": [
        {"name": "Ananya Rao", "role": "Project Lead", "allocation": "100%"},
        {"name": "Rohan Mehta", "role": "Backend Engineer", "allocation": "100%"},
        {"name": "Sara Iqbal", "role": "Cloud/DevOps Engineer", "allocation": "75%"},
        {"name": "Vikram Desai", "role": "QA Engineer", "allocation": "50%"},
        {"name": "Priya Nair", "role": "Business Analyst", "allocation": "50%"},
    ],
    "budget": [
        {"item": "Cloud infrastructure & migration tooling", "cost_usd": 18000},
        {"item": "Engineering effort (contract)", "cost_usd": 22000},
        {"item": "Third-party migration/security audit", "cost_usd": 6000},
        {"item": "Contingency (10%)", "cost_usd": 4600},
    ],
    "timeline": [
        {"milestone": "Discovery & environment audit", "start": "Week 1", "end": "Week 2"},
        {"milestone": "Migration plan & rollback design", "start": "Week 2", "end": "Week 3"},
        {"milestone": "Staging migration & validation", "start": "Week 4", "end": "Week 7"},
        {"milestone": "Production cutover", "start": "Week 8", "end": "Week 9"},
        {"milestone": "Post-migration monitoring & handover", "start": "Week 10", "end": "Week 12"},
    ],
    "risks": [
        {"risk": "Data loss during cutover", "likelihood": "Low", "impact": "High",
         "mitigation": "Full snapshot + verified rollback plan before cutover"},
        {"risk": "Extended downtime beyond maintenance window", "likelihood": "Medium", "impact": "Medium",
         "mitigation": "Staged cutover with feature-flagged rollback"},
        {"risk": "Third-party API incompatibility", "likelihood": "Medium", "impact": "Medium",
         "mitigation": "Early integration testing in staging"},
    ],
    "attendees": [
        {"name": "Ananya Rao", "role": "Project Lead"},
        {"name": "Rohan Mehta", "role": "Engineering"},
        {"name": "Client Stakeholder", "role": "Sponsor"},
    ],
    "action_items": [
        {"item": "Share updated timeline with client", "owner": "Ananya Rao", "due": "This Friday"},
        {"item": "Confirm budget sign-off", "owner": "Client Stakeholder", "due": "Next Monday"},
        {"item": "Kick off staging environment setup", "owner": "Sara Iqbal", "due": "Next week"},
    ],
    "kpis": [
        {"kpi": "Migration completion", "target": "100% within 12 weeks"},
        {"kpi": "Downtime during cutover", "target": "< 30 minutes"},
        {"kpi": "Post-migration incident rate", "target": "0 P1 incidents in first 30 days"},
    ],
}
