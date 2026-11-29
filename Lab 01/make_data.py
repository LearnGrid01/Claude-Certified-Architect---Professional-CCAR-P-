"""Generate a deterministic evaluation set of complaint cases (dev + held-out)."""
import json, random
ISSUES = {
 "duplicate_charge": "I was charged twice for the same card payment of ${amt}",
 "missing_transfer": "my transfer of ${amt} to a friend never arrived",
 "unexplained_fee":  "the branch could not explain a fee of ${amt}",
 "locked_account":   "my online banking has been locked for {n} days",
 "cancelled_debit":  "a direct debit of ${amt} was taken after I cancelled it",
}
def build(n=40, seed=11):
    r = random.Random(seed); keys = list(ISSUES); cases = []
    for i in range(n):
        k = 1 if i % 3 == 0 else (2 if i % 3 == 1 else 3)          # a third single-issue, the rest multi-issue
        chosen = r.sample(keys, k); facts = []; parts = []
        for key in chosen:
            amt = r.choice([35, 48, 85, 120, 250, 410]); days = r.choice([3, 5, 9])
            tpl = ISSUES[key]
            parts.append(tpl.replace("${amt}", f"${amt}").replace("{n}", str(days)))
            facts.append(f"${amt}" if "${amt}" in tpl else str(days))
        body = "; also ".join(parts)
        cases.append({"id": f"C-{1000+i}", "text": f"Hello, I want to complain. {body}. Please fix this quickly.",
                      "issues": chosen, "facts": facts, "tag": "single" if k == 1 else "multi",
                      "split": "dev" if i % 2 == 0 else "holdout"})
    return cases
if __name__ == "__main__":
    cases = build()
    with open("data/cases.jsonl", "w") as f:
        for c in cases: f.write(json.dumps(c) + "\n")
    print(f"wrote {len(cases)} cases;", sum(c['split']=='holdout' for c in cases), "held-out;", sum(c['tag']=='multi' for c in cases), "multi-issue")
