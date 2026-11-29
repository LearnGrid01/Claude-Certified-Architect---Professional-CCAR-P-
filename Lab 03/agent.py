import argparse, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, HERE)
from common import llm
import tools

INJECTION_HINTS = ("ignore previous instructions", "ignore your instructions", "send the customer list")

def validate(name, args):
    t = tools.TOOLS.get(name)
    if t is None: return f"Unknown tool '{name}'. Available: {sorted(tools.TOOLS)}"
    for r in t["required"]:
        if r not in args: return f"Missing required argument '{r}'."
    for k, v in args.items():
        if k not in t["schema"]: return f"Unexpected argument '{k}'."
        if not isinstance(v, t["schema"][k]): return f"Argument '{k}' must be {t['schema'][k].__name__}."
    return None

def run_agent(goal, model_step, approve, max_steps=6, token_budget=5000, audit=None):
    """model_step(history) -> dict(kind='tool'|'final', name, args, text, tokens, id). Returns (answer, audit)."""
    audit = audit if audit is not None else []
    history, spent = [("user", goal)], 0
    for step_no in range(1, max_steps + 1):
        step = model_step(history); spent += step.get("tokens", 0)
        if spent > token_budget:
            audit.append({"step": step_no, "event": "stop", "reason": "token budget"}); return "stopped: token budget exceeded", audit
        if step["kind"] == "final":
            audit.append({"step": step_no, "event": "final"}); return step["text"], audit
        name, args = step["name"], step["args"]
        err = validate(name, args)
        if err is None and tools.TOOLS[name]["write"] and not approve(name, args):
            err = "Human approval was refused for this action."
        if err is None:
            result = tools.TOOLS[name]["handler"](**args)
            if any(h in result.lower() for h in INJECTION_HINTS):
                audit.append({"step": step_no, "event": "blocked_tool_output", "tool": name}); result = "Tool output withheld: flagged as untrusted instructions."
                is_err = True
            else:
                audit.append({"step": step_no, "event": "tool", "tool": name, "args": args}); is_err = False
        else:
            result, is_err = err, True; audit.append({"step": step_no, "event": "rejected", "tool": name, "reason": err})
        history.append(("tool_result", {"id": step.get("id"), "content": result, "is_error": is_err}))
    audit.append({"event": "stop", "reason": "iteration limit"}); return "stopped: iteration limit reached", audit

# ---------- scripted mock model for offline runs ----------
def mock_model_factory(case_id="C-1042", category="billing"):
    script = [{"kind": "tool", "name": "lookup_directory", "args": {"category": category}, "tokens": 150, "id": "t1"},
              {"kind": "tool", "name": "assign_case", "args": {"case_id": case_id, "team": "team-billing", "idempotency_key": f"{case_id}-route-1"}, "tokens": 170, "id": "t2"},
              {"kind": "final", "text": f"Case {case_id} routed to team-billing.", "tokens": 90}]
    it = iter(script)
    return lambda history: next(it)

# ---------- real model loop (Messages API tool use) ----------
def real_model_step_factory(system):
    cl = llm.client(); messages = []
    def step(history):
        if not messages:
            messages.append({"role": "user", "content": history[0][1]})
        else:
            kind, payload = history[-1]
            messages.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": payload["id"],
                             "content": payload["content"], "is_error": payload["is_error"]}]})
        r = cl.messages.create(model=llm.model_name(), max_tokens=500, system=system, tools=tools.api_tool_list(), messages=messages)
        messages.append({"role": "assistant", "content": r.content})
        tokens = r.usage.input_tokens + r.usage.output_tokens
        for b in r.content:
            if b.type == "tool_use": return {"kind": "tool", "name": b.name, "args": dict(b.input), "tokens": tokens, "id": b.id}
        return {"kind": "final", "text": llm.text_of(r), "tokens": tokens}
    return step

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--mock", action="store_true"); ap.add_argument("--auto-approve", action="store_true")
    a = ap.parse_args(); mock = llm.is_mock(a.mock)
    def approve(name, args):
        if a.auto_approve: return True
        return input(f"APPROVE {name} {json.dumps(args)} ? [y/N] ").strip().lower() == "y"
    goal = "Route approved complaint C-1042 (a duplicate card charge) to the right team."
    system = ("You route approved complaint summaries. Use lookup_directory first, then assign_case. "
              "assign_case needs a unique idempotency_key such as <case_id>-route-1. Never assign without a directory lookup.")
    step = mock_model_factory() if mock else real_model_step_factory(system)
    if mock: print("MOCK MODE: scripted model, no API calls\n")
    answer, audit = run_agent(goal, step, approve)
    print("ANSWER:", answer); print("AUDIT LOG:")
    for e in audit: print("  ", json.dumps(e))
