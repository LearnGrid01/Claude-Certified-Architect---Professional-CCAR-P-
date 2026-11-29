"""Deterministic stand-in for the generator model. Behaviour depends on the prompt version."""
PHRASE = {"duplicate_charge": "a duplicate card charge", "missing_transfer": "a transfer that never arrived",
          "unexplained_fee": "an unexplained fee", "locked_account": "a locked online banking account",
          "cancelled_debit": "a direct debit taken after cancellation"}
def summarise(task, version, rng):
    issues = task["issues"]
    if version == "v2" and len(issues) > 1 and rng.random() < 0.9:
        issues = issues[:1]                                   # the regression: secondary issues dropped
    elif version == "v1" and len(issues) > 1 and rng.random() < 0.06:
        issues = issues[:-1]
    elif version == "v3" and len(issues) > 1 and rng.random() < 0.05:
        issues = issues[:-1]
    s1 = "The customer reports " + " and ".join(PHRASE[i] for i in issues) + "."
    s2 = "The amounts and details involved were " + ", ".join(task["facts"]) + "."
    s3 = "The customer wants the matter resolved quickly."
    return f"{s1} {s2} {s3}"
