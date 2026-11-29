import json
DIRECTORY = {"billing": "team-billing", "fraud": "team-fraud", "service": "team-service"}
ASSIGNMENTS = {}                                      # idempotency_key -> assignment record (in-memory for the lab)

def lookup_directory(category):
    return json.dumps({"team": DIRECTORY[category]}) if category in DIRECTORY else json.dumps({"error": f"unknown category '{category}'. Valid: {sorted(DIRECTORY)}"})

def assign_case(case_id, team, idempotency_key):
    if idempotency_key in ASSIGNMENTS:                # a retry returns the original result, no duplicate effect
        return json.dumps({**ASSIGNMENTS[idempotency_key], "duplicate_ignored": True})
    ASSIGNMENTS[idempotency_key] = {"case_id": case_id, "team": team}
    return json.dumps(ASSIGNMENTS[idempotency_key])

TOOLS = {
  "lookup_directory": {"description": "Look up the owning team for a complaint category (billing, fraud, service).",
                        "schema": {"category": str}, "required": ["category"], "handler": lookup_directory, "write": False,
                        "input_schema": {"type": "object", "properties": {"category": {"type": "string"}}, "required": ["category"]}},
  "assign_case":      {"description": "Assign a case to a team. WRITE operation: requires human approval. Pass a unique idempotency_key.",
                        "schema": {"case_id": str, "team": str, "idempotency_key": str}, "required": ["case_id", "team", "idempotency_key"],
                        "handler": assign_case, "write": True,
                        "input_schema": {"type": "object", "properties": {"case_id": {"type": "string"}, "team": {"type": "string"},
                                          "idempotency_key": {"type": "string"}}, "required": ["case_id", "team", "idempotency_key"]}},
}
def api_tool_list():
    return [{"name": n, "description": t["description"], "input_schema": t["input_schema"]} for n, t in TOOLS.items()]
