import argparse, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, HERE)
from common import llm
from graders import CODE_GRADERS, faithful_mock, faithful_llm
from stats import wilson
import mock_model

def load(split):
    rows = [json.loads(l) for l in open(os.path.join(HERE, "data/cases.jsonl"))]
    return [r for r in rows if r["split"] == split]

def version_of(path):
    m = re.search(r"# version:\s*(\w+)", open(path).read()); return m.group(1) if m else "unknown"

def generate(task, prompt_path, mock, rng, cl=None):
    if mock: return mock_model.summarise(task, version_of(prompt_path), rng)
    system = open(prompt_path).read()
    r = cl.messages.create(model=llm.model_name(), max_tokens=400, system=system,
                           messages=[{"role": "user", "content": f"<complaint>{task['text']}</complaint>"}])
    return llm.text_of(r)

def evaluate(prompt_path, split, trials, mock, seed=7, show=0):
    rng = random.Random(seed); cl = None if mock else llm.client()
    crit = {k: [0, 0] for k in list(CODE_GRADERS) + ["faithful"]}
    multi_total = multi_complete = passed = total = 0; shown_ids = set()
    for t in load(split):
        for _ in range(trials):
            out = generate(t, prompt_path, mock, rng, cl)
            res = {k: g(t, out) for k, g in CODE_GRADERS.items()}
            res["faithful"] = faithful_mock(t, out) if mock else faithful_llm(t, out, cl, llm.judge_model_name())
            for k, v in res.items(): crit[k][0] += v; crit[k][1] += 1
            ok = all(res.values()); passed += ok; total += 1
            if not ok and len(shown_ids) < show and t['id'] not in shown_ids:
                shown_ids.add(t['id']); print(f"FAILED {t['id']} ({t['tag']}) graders failed: {[k for k, v in res.items() if not v]}\n  complaint: {t['text'][:150]}\n  summary:   {out}\n")
            if t["tag"] == "multi": multi_total += 1; multi_complete += res["completeness"]
    return {"version": version_of(prompt_path), "split": split, "trials": trials, "n": total, "passed": passed,
            "criteria": crit, "multi_completeness": multi_complete / max(1, multi_total)}

def report(r):
    lo, hi = wilson(r["passed"], r["n"])
    print(f"prompt {r['version']}  split={r['split']}  tasks x trials = {r['n']}")
    for k, (a, b) in r["criteria"].items(): print(f"  {k:<13} {a:>3}/{b:<3} {a/b:6.1%}")
    print(f"  ALL graders pass: {r['passed']}/{r['n']} = {r['passed']/r['n']:.1%}  (95% CI {lo:.1%} to {hi:.1%})")
    print(f"  completeness on multi-issue complaints: {r['multi_completeness']:.1%}")

def gate(new, base, tolerance=0.05, floor=0.90):
    drop = base["passed"]/base["n"] - new["passed"]/new["n"]
    reasons = []
    if drop > tolerance: reasons.append(f"pass rate fell {drop:.1%} (tolerance {tolerance:.0%})")
    if new["multi_completeness"] < floor: reasons.append(f"multi-issue completeness {new['multi_completeness']:.1%} below floor {floor:.0%}")
    return reasons

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True); ap.add_argument("--baseline", help="baseline prompt to gate against")
    ap.add_argument("--split", default="holdout"); ap.add_argument("--trials", type=int, default=5)
    ap.add_argument("--mock", action="store_true"); ap.add_argument("--show-failures", type=int, default=0)
    a = ap.parse_args(); mock = llm.is_mock(a.mock)
    if mock: print("MOCK MODE: simulated model, no API calls\n")
    new = evaluate(a.prompt, a.split, a.trials, mock, show=a.show_failures); report(new)
    if a.baseline:
        base = evaluate(a.baseline, a.split, a.trials, mock)
        print(f"\nbaseline {base['version']}: {base['passed']/base['n']:.1%} all-graders pass")
        why = gate(new, base)
        print("GATE: " + ("PASS" if not why else "FAIL - " + "; ".join(why)))
        sys.exit(1 if why else 0)
