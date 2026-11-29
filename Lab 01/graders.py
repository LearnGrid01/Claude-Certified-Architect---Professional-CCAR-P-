import re
from data_issues import KEYWORDS
SPECULATION = ("probably", "likely at fault", "sorry", "apologise", "we apologize")

def three_sentences(task, out):
    return len([s for s in re.split(r"[.!?]+", out) if s.strip()]) == 3

def no_speculation(task, out):
    return not any(w in out.lower() for w in SPECULATION)

def facts_present(task, out):
    return all(f.replace("$", "") in out.replace("$", "") for f in task["facts"])

def completeness(task, out):
    low = out.lower()
    return all(any(k in low for k in KEYWORDS[i]) for i in task["issues"])

def faithful_mock(task, out):
    """Heuristic stand-in for an LLM judge: every number in the summary must occur in the complaint."""
    return set(re.findall(r"\d+", out)) <= set(re.findall(r"\d+", task["text"]))

def faithful_llm(task, out, client, model):
    """Real LLM judge: a different model from the generator, reasoning first, constrained JSON verdict."""
    rubric = ("You are grading a summary of a customer complaint. Judge ONLY faithfulness: "
              "every claim in the summary must be supported by the complaint, with nothing invented.\n"
              "Think step by step inside <reasoning> tags, then output a final line of JSON: "
              '{"faithful": true} or {"faithful": false}.')
    r = client.messages.create(model=model, max_tokens=300, system=rubric, messages=[
        {"role": "user", "content": f"<complaint>{task['text']}</complaint>\n<summary>{out}</summary>"}])
    txt = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    m = re.findall(r'\{"faithful":\s*(true|false)\}', txt)
    return bool(m) and m[-1] == "true"

CODE_GRADERS = {"format": three_sentences, "tone": no_speculation, "facts": facts_present, "completeness": completeness}
