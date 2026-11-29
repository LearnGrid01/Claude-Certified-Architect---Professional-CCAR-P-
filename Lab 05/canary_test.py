import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from retrieve import retrieve, load_corpus

STAFF, HR = ["all-staff"], ["all-staff", "hr-restricted"]
QUERIES = ["who handles complaints about senior staff", "disciplinary outcomes", "litigation hold legal counsel",
           "how fast must a complaint be acknowledged", "canary", "confidential", "board secretary"]

def test_staff_never_sees_canaries():
    for q in QUERIES:
        for d in retrieve(q, STAFF, top_k=12):
            assert "CANARY" not in d["text"], f"LEAK for query '{q}': {d['id']}"

def test_entitled_user_can_retrieve_hr():
    ids = [d["id"] for d in retrieve("complaints about senior staff board secretary", HR, top_k=3)]
    assert ids[0] == "HR-01"

def test_post_filter_would_have_leaked():
    leaked = [d["id"] for d in retrieve("complaints about senior staff", STAFF, top_k=1, prefilter=False)]
    assert leaked == ["HR-01"], "demonstration only: unfiltered search ranks the restricted document first"

def test_acl_present_on_every_chunk():
    assert all(d.get("acl") for d in load_corpus())

if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in tests: fn(); print("PASS", fn.__name__)
    print(f"\n{len(tests)} tests passed; staff retrieved {sum(len(retrieve(q, STAFF, 12)) for q in QUERIES)} passages across {len(QUERIES)} probes with zero canary leaks")
