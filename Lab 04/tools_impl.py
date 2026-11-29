"""Pure-Python tool logic for the complaints MCP server (testable without any MCP library)."""
import json, os
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data/cases.json")
MAX_LIMIT = 10                                       # hard cap, whatever the model asks for
EXPOSED = ("id", "status", "category", "summary")     # concise view; internal notes are NEVER exposed

def _load():
    with open(DATA) as f: return json.load(f)

def search_cases(query: str, limit: int = 5) -> str:
    """Search complaint cases by keyword. Returns at most `limit` (max 10) concise results with id, status, category,
    and a one-line summary. Use get_case with an id for more detail."""
    if not isinstance(query, str) or not query.strip():
        return json.dumps({"error": "query must be a non-empty string, e.g. 'duplicate charge'."})
    limit = max(1, min(int(limit), MAX_LIMIT))
    q = query.lower()
    hits = [c for c in _load() if q in c["summary"].lower() or q in c["category"] or q in c["id"].lower()]
    out = [{k: c[k] for k in EXPOSED} for c in hits[:limit]]
    return json.dumps({"count": len(hits), "returned": len(out), "results": out,
                       "note": "Results truncated; narrow the query." if len(hits) > len(out) else ""})

def get_case(case_id: str, detail: str = "concise") -> str:
    """Get one case by id. detail='concise' returns the summary view; detail='full' adds the case detail text."""
    if detail not in ("concise", "full"):
        return json.dumps({"error": "detail must be 'concise' or 'full'."})
    for c in _load():
        if c["id"] == case_id:
            view = {k: c[k] for k in EXPOSED}
            if detail == "full": view["detail"] = c["detail"]
            return json.dumps(view)
    return json.dumps({"error": f"case '{case_id}' not found. Ids look like C-1000. Use search_cases to find one."})
