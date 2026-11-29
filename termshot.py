"""Run real commands and render their captured output as a terminal-style PNG."""
import subprocess, os, textwrap, sys
OUT = os.environ.get("SHOT_DIR", "shots")
from PIL import Image, ImageDraw, ImageFont
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def run(cwd, cmd):
    if cmd.startswith("python "): cmd = f'"{sys.executable}" ' + cmd[len("python "):]      # use the current interpreter (works on Windows too)
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return (p.stdout + p.stderr).rstrip("\n").split("\n")

def shot(name, cwd, cmds, title, cols=104, size=15):
    lines = []
    for cmd in cmds:
        lines.append(("cmd", f"$ {cmd}"))
        for l in run(cwd, cmd):
            for w in (textwrap.wrap(l, cols, replace_whitespace=False, drop_whitespace=False) or [""]): lines.append(("out", w))
        lines.append(("out", ""))
    while lines and lines[-1][1] == "": lines.pop()
    f = ImageFont.truetype(FONT, size); fb = ImageFont.truetype(BOLD, size)
    cw = f.getbbox("M")[2]; lh = size + 6
    W = cw * (cols + 4); H = lh * len(lines) + 70
    im = Image.new("RGB", (W, H), "#1E1E2E"); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 34], fill="#2B2B40")
    for i, c in enumerate(["#FF5F56", "#FFBD2E", "#27C93F"]): d.ellipse([14 + i * 22, 11, 26 + i * 22, 23], fill=c)
    d.text((W // 2 - len(title) * cw // 2, 8), title, font=f, fill="#C0C0D0")
    y = 48
    for kind, t in lines:
        col = "#9ECE6A" if kind == "cmd" else ("#F7768E" if ("FAIL" in t or "Traceback" in t) else ("#7DCFFF" if t.startswith(("PASS", "GATE: PASS")) else "#D0D0E0"))
        d.text((16, y), t, font=fb if kind == "cmd" else f, fill=col); y += lh
    os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, f"{name}.png")); print("wrote", os.path.join(OUT, f"{name}.png"), im.size)

if __name__ == "__main__":
    shot("l1_a", "lab1_eval", ["python make_data.py", "python run_eval.py --prompt prompts/v1.txt --mock"], "lab1_eval - baseline v1 (mock mode)")
    shot("l1_b", "lab1_eval", ["python run_eval.py --prompt prompts/v2.txt --baseline prompts/v1.txt --mock"], "lab1_eval - candidate v2 vs baseline (mock mode)")
    shot("l1_d", "lab1_eval", ["python run_eval.py --prompt prompts/v2.txt --mock --show-failures 2"], "lab1_eval - inspecting failing cases (mock mode)")
    shot("l1_c", "lab1_eval", ["python run_eval.py --prompt prompts/v3.txt --baseline prompts/v1.txt --mock"], "lab1_eval - fixed prompt v3 vs baseline (mock mode)")
    shot("l2_a", "lab2_cost", ["python context_budget.py --mock"], "lab2_cost - token budget by component (mock estimate)")
    shot("l2_b", "lab2_cost", ["python cache_test.py --mock"], "lab2_cost - cache write and read (mock usage)")
    shot("l2_c", "lab2_cost", ["python cost_model.py"], "lab2_cost - cost model, stepwise savings")
    shot("l3_a", "lab3_agent", ["python test_agent.py"], "lab3_agent - unit tests")
    shot("l3_b", "lab3_agent", ["python agent.py --mock --auto-approve"], "lab3_agent - bounded routing agent run (mock mode)")
    shot("l4_a", "lab4_mcp", ["python test_tools.py"], "lab4_mcp - tool tests")
    shot("l5_a", "lab5_rag", ["python canary_test.py"], "lab5_rag - canary tests")
    shot("l5_b", "lab5_rag", ["python ask.py --mock 'who handles complaints about senior staff' | head -8", "python ask.py --mock --hr 'who handles complaints about senior staff' | head -8"], "lab5_rag - same question, two entitlements (mock mode)")
