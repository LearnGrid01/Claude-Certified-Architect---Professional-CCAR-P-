import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_impl as t

def test_search_returns_concise_and_caps_limit():
    r = json.loads(t.search_cases("billing", limit=500))
    assert r["returned"] <= t.MAX_LIMIT and all(set(x) == set(t.EXPOSED) for x in r["results"])

def test_search_truncation_note():
    r = json.loads(t.search_cases("customer", limit=3))
    assert r["returned"] == 3 and "narrow" in r["note"]

def test_internal_notes_never_exposed():
    assert "RESTRICTED" not in t.search_cases("customer", 10) and "RESTRICTED" not in t.get_case("C-1000", "full")

def test_get_case_detail_levels():
    concise = json.loads(t.get_case("C-1001")); full = json.loads(t.get_case("C-1001", "full"))
    assert "detail" not in concise and "detail" in full

def test_helpful_errors():
    assert "not found" in json.loads(t.get_case("C-9999"))["error"] and "search_cases" in json.loads(t.get_case("C-9999"))["error"]
    assert "must be" in json.loads(t.get_case("C-1000", "everything"))["error"]
    assert "non-empty" in json.loads(t.search_cases("  "))["error"]

if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in tests: fn(); print("PASS", fn.__name__)
    print(f"\n{len(tests)} tests passed")
    print("\nSample call: search_cases('duplicate', limit=2) ->")
    print(json.dumps(json.loads(t.search_cases("duplicate", 2)), indent=1)[:600])
