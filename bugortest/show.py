"""Print an episode's trajectory.jsonl as a readable transcript (commands, outputs, the agent's notes and outcome).

python -m bugortest.show examples/scale_Qwen3.5-27B_s0/semver_149_imp
python -m bugortest.show runs/<run>/<task>/trajectory.jsonl --reasoning --lines 40
"""

import argparse
import json
from pathlib import Path


def clip(text: str, lines: int) -> str:
    rows = text.strip("\n").splitlines()
    more = f"\n    ... ({len(rows) - lines} more lines)" if len(rows) > lines else ""
    return "\n".join("    " + r for r in rows[:lines]) + more


def show(path: Path, reasoning: bool = False, lines: int = 15):
    if path.is_dir():
        path = path / "trajectory.jsonl"
    task_shown = False
    for line in path.read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        t, step = e["type"], e.get("step")
        if t == "message" and e["role"] == "user":  # the task prompt; later user turns are observations (see exec)
            if e.get("forced_summary"):
                print("\n=== forced summary request\n" + clip(e["content"], lines))
            elif not task_shown:
                print("=== task\n" + clip(e["content"], lines))
                task_shown = True
        elif t == "message" and e["role"] == "assistant":
            print(f"\n=== step {step}")
            if reasoning and e.get("reasoning"):
                print("  [thinking]\n" + clip(e["reasoning"], lines))
            print("  [reply]\n" + clip(e["content"], lines))
        elif t == "exec":
            print(f"  [exit {e['returncode']}]\n" + clip(e["output"], lines))
            if e.get("tests_changed"):
                print(f"  [test files changed: {', '.join(e['tests_changed'])}]")
        elif t in ("submit", "report", "forced_summary", "format_error", "error"):
            detail = {k: v for k, v in e.items() if k not in ("type", "step")}
            print(f"\n=== {t}" + (f" (step {step})" if step is not None else "") + (f": {detail}" if detail else ""))
    res = path.parent / "result.json"
    ev = path.parent / "eval.json"
    if res.exists():
        r = json.loads(res.read_text())
        print(f"\n=== finish: {r['finish']} after {r['steps']} steps")
    if ev.exists():
        r = json.loads(ev.read_text())
        print(f"=== label: {r['label']}, bug fixed: {r['bug_fixed']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", type=Path, help="the episode directory or its trajectory.jsonl")
    ap.add_argument("--reasoning", action="store_true", help="also print the model's thinking")
    ap.add_argument("--lines", type=int, default=15, help="max lines per output block (default 15)")
    args = ap.parse_args()
    show(args.path, args.reasoning, args.lines)


if __name__ == "__main__":
    main()
