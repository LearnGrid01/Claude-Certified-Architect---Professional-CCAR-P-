import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, HERE)
from common import llm
from retrieve import retrieve

def to_search_results(passages):
    """Search result content blocks so Claude can cite internal documents (check current schema in the docs)."""
    return [{"type": "search_result", "source": f"policy://{p['id']}", "title": p["title"],
             "content": [{"type": "text", "text": p["text"]}], "citations": {"enabled": True}} for p in passages]

if __name__ == "__main__":
    mock = llm.is_mock("--mock" in sys.argv)
    groups = ["all-staff", "hr-restricted"] if "--hr" in sys.argv else ["all-staff"]
    question = next((a for a in sys.argv[1:] if not a.startswith("--")), "How quickly must a complaint be acknowledged?")
    passages = retrieve(question, groups, top_k=3)
    print(f"user groups: {groups}\nquestion: {question}\nretrieved (after permission pre-filter):")
    for p in passages: print(f"  [{p['id']}] {p['title']}")
    blocks = to_search_results(passages)
    if mock:
        print("\nMOCK MODE: showing the request content that would be sent; no API call is made")
        print(json.dumps(blocks[0], indent=1)[:420] + "\n  ...")
        print("answer (mock): <Claude would answer from the sources above, citing policy:// ids>")
    else:
        cl = llm.client()
        r = cl.messages.create(model=llm.model_name(), max_tokens=400,
            system="Answer only from the supplied sources. If they do not contain the answer, say so. Cite sources.",
            messages=[{"role": "user", "content": blocks + [{"type": "text", "text": question}]}])
        for b in r.content:
            if b.type == "text":
                print("\nANSWER:", b.text)
                for c in (getattr(b, "citations", None) or []): print("  cites:", getattr(c, "source", None), "-", getattr(c, "title", None))
