"""Synthetic prompt components with controllable token sizes (about 4 characters per token)."""
WORDS = ("account payment transfer statement branch customer complaint refund policy review charge card "
         "online banking balance dispute resolution agent handler escalation approval notice fee limit").split()
def make_text(tokens, tag=""):
    target = tokens * 4                         # ~4 characters per token
    out, i = (tag + " " if tag else ""), 0
    while len(out) < target:
        out += WORDS[i % len(WORDS)] + " "; i += 1
    return out[:target]
def components(history_tokens):
    return {"system_and_examples": make_text(3_000, "SYS"), "policy_extracts": make_text(6_000, "POLICY"),
            "customer_history": make_text(history_tokens, "HISTORY"), "current_complaint": make_text(1_500, "COMPLAINT")}
