import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from fixtures import components
from common import llm

def count_tokens(text, mock):
    if mock: return len(text) // 4                       # rough estimate: ~4 characters per token
    cl = llm.client()
    r = cl.messages.count_tokens(model=llm.model_name(), messages=[{"role": "user", "content": text}])
    return r.input_tokens

def show(label, history_tokens, mock):
    comps = components(history_tokens); total = 0
    print(f"\n{label}")
    for name, text in comps.items():
        t = count_tokens(text, mock); total += t
        print(f"  {name:<22}{t:>8,} tokens")
    print(f"  {'TOTAL input':<22}{total:>8,} tokens")
    return total

if __name__ == "__main__":
    mock = llm.is_mock("--mock" in sys.argv)
    if mock: print("MOCK MODE: token counts estimated at ~4 characters per token")
    a = show("Design A: all twelve months of history attached", 40_000, mock)
    b = show("Design B: only relevant history selected", 4_000, mock)
    print(f"\nDesign B sends {1 - b/a:.0%} fewer input tokens per request than Design A")
