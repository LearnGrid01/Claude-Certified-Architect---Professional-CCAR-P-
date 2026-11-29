import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from fixtures import make_text
from common import llm

STABLE = make_text(3_000, "SYS") + "\n" + make_text(6_000, "POLICY")      # ~9,000 tokens, identical every request

def build_request(complaint_text):
    """Stable content first, one breakpoint ending the stable prefix, changing content last."""
    return dict(
        model=llm.model_name(), max_tokens=200,
        system=[{"type": "text", "text": STABLE, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": complaint_text}])

def mock_usage(call_no):
    stable = len(STABLE) // 4
    return {"input_tokens": 60, "cache_creation_input_tokens": stable if call_no == 1 else 0,
            "cache_read_input_tokens": 0 if call_no == 1 else stable, "output_tokens": 55}

def usage_of(resp):
    u = resp.usage
    return {k: getattr(u, k, 0) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}

if __name__ == "__main__":
    mock = llm.is_mock("--mock" in sys.argv); cl = None if mock else llm.client()
    if mock: print("MOCK MODE: simulated usage fields (real mode prints what the API returns)\n")
    print(f"{'call':<6}{'input':>8}{'cache_write':>13}{'cache_read':>12}{'output':>8}")
    for n in (1, 2, 3):
        u = mock_usage(n) if mock else usage_of(cl.messages.create(**build_request(f"Summarise complaint number {n}: charged twice for $85.")))
        print(f"{n:<6}{u['input_tokens']:>8}{u['cache_creation_input_tokens']:>13}{u['cache_read_input_tokens']:>12}{u['output_tokens']:>8}")
    print("\nExpected: call 1 writes the cache; calls 2 and 3 read it. If cache_read stays 0, check:")
    print("  - is the stable block above the minimum cacheable length for your model?")
    print("  - does anything before the breakpoint change between calls (timestamps, ids)?")
    print("  - are calls within the cache lifetime (5 minutes by default)?")
