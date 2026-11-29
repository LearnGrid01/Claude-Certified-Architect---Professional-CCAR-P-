"""Generate terminal-style screenshots from REAL-mode runs (needs ANTHROPIC_API_KEY and `pip install anthropic`).
Usage:   python capture_real.py            # real mode, writes PNGs to shots_real/
         python capture_real.py --dry-run  # tests the pipeline in mock mode, writes to shots_dryrun/
Review every image before publishing and blur anything sensitive (keys, names, internal data)."""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
dry = "--dry-run" in sys.argv
if not dry and not os.environ.get("ANTHROPIC_API_KEY"):
    sys.exit("ANTHROPIC_API_KEY is not set. Set it (and install the SDK) for real captures, or use --dry-run to test the pipeline.")
os.environ["SHOT_DIR"] = "shots_dryrun" if dry else "shots_real"
from termshot import shot
flag = " --mock" if dry else ""
tag = "mock dry run" if dry else "real mode"
shot("G9_cache_usage", "lab2_cost", [f"python cache_test.py{flag}"], f"lab2_cost - cache usage fields ({tag})")
shot("G17_cited_answer", "lab5_rag", [f"python ask.py{flag} 'How quickly must a complaint be acknowledged?'"], f"lab5_rag - cited answer ({tag})")
shot("G17_not_found", "lab5_rag", [f"python ask.py{flag} 'What is the cafeteria menu on Friday?'"], f"lab5_rag - question the corpus cannot answer ({tag})")
shot("L1_real_baseline", "lab1_eval", [f"python run_eval.py --prompt prompts/v1.txt --trials 1{flag}"], f"lab1_eval - baseline prompt v1 ({tag})")
print("\nDone. Insert the PNGs where the appendix shows a dashed placeholder.")
