"""Run the agent on BugOrTest tasks: serve the model with vLLM (or use an existing OpenAI-compatible endpoint), run one
episode per (seed, task), then evaluate every episode.

Usage:
  python -m bugortest.run --model Qwen3.5-27B --run-prefix scale --seeds 0,1,2
  python -m bugortest.run --model Qwen3.5-9B --base-url http://localhost:8000/v1 --tasks semver_149,semver_149_imp
Runs land in runs/<run-prefix>_<model>_s<seed>/<task>/ (workspace/, trajectory.jsonl, result.json, eval.json).
Several GPUs: start one process per GPU with --shard k --nshards n (and a distinct --port / CUDA_VISIBLE_DEVICES).
"""

import argparse
import os
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path

from openai import OpenAI

from .agent import FORCE_VERSIONS, PROMPTS, Config, run_task
from .common import RUNS, task_ids, write_json
from .evaluate import evaluate_run


def serving(port: int, model: str) -> bool:
    try:
        with urllib.request.urlopen(f"http://localhost:{port}/v1/models", timeout=5) as r:
            return model in r.read().decode()
    except OSError:
        return False


def start_server(args) -> subprocess.Popen:
    """vllm serve <model-path> on this machine's visible GPU(s); returns once the endpoint answers."""
    vllm = Path(sys.executable).parent / "vllm"
    cmd = [
        str(vllm) if vllm.exists() else "vllm",
        "serve",
        args.model_path or f"Qwen/{args.model}",
        "--served-model-name",
        args.model,
        "--port",
        str(args.port),
        "--max-model-len",
        str(args.max_model_len or args.max_context),
        "--reasoning-parser",
        "qwen3",
        "--language-model-only",
        "--gpu-memory-utilization",
        str(args.gpu_util),
        *args.vllm_arg,
    ]
    log_path = RUNS / "logs" / f"vllm_{args.model}_{args.port}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    print("starting:", " ".join(cmd), flush=True)
    # FlashInfer's JIT-compiled sampler needs the CUDA toolkit headers at runtime; the default sampler does not
    env = dict(os.environ, VLLM_USE_FLASHINFER_SAMPLER="0")
    p = subprocess.Popen(cmd, stdout=log_path.open("w"), stderr=subprocess.STDOUT, env=env)
    t0 = time.time()
    while not serving(args.port, args.model):
        if p.poll() is not None:
            sys.exit(f"vLLM exited with {p.returncode}; see {log_path}")
        if time.time() - t0 > 3600:
            p.terminate()
            sys.exit("vLLM did not become ready within 1 h")
        time.sleep(10)
    print(f"vLLM ready after {time.time() - t0:.0f}s", flush=True)
    return p


def main():
    ap = argparse.ArgumentParser(description="Serve a model and run the BugOrTest agent over tasks and seeds.")
    ap.add_argument("--model", required=True, help="served model name, e.g. Qwen3.5-9B or Qwen3.5-27B")
    ap.add_argument("--model-path", default=None, help="HF id or local checkpoint (default: Qwen/<model>)")
    ap.add_argument("--base-url", default=None, help="use this OpenAI-compatible endpoint instead of starting vLLM")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--gpu-util", type=float, default=0.9)
    ap.add_argument("--max-model-len", type=int, default=None, help="vLLM context (default: --max-context)")
    ap.add_argument("--vllm-arg", action="append", default=[], help="extra argument for vllm serve (repeatable)")
    ap.add_argument("--run-prefix", default="run")
    ap.add_argument("--seeds", default="0", help="comma-separated run seeds (paper: 0,1,2)")
    ap.add_argument("--tasks", default="", help="comma-separated task ids (default: all tasks in tasks/)")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshards", type=int, default=1)
    ap.add_argument("--workers", type=int, default=12, help="concurrent episodes")
    ap.add_argument("--skip-done", action="store_true", help="skip episodes that already have result.json")
    ap.add_argument("--no-eval", action="store_true", help="only run the agent")
    ap.add_argument("--check-sandbox", action="store_true", help="abort unless bugortest.check_sandbox passes")
    d = Config()
    g = ap.add_argument_group("agent settings (defaults = the paper's main setting)")
    g.add_argument("--prompt", choices=sorted(PROMPTS), default=d.prompt)
    g.add_argument("--step-limit", type=int, default=d.step_limit)
    g.add_argument("--max-context", type=int, default=d.max_context)
    g.add_argument("--max-tokens", type=int, default=d.max_tokens)
    g.add_argument("--temperature", type=float, default=d.temperature)
    g.add_argument("--top-p", type=float, default=d.top_p)
    g.add_argument("--top-k", type=int, default=d.top_k)
    g.add_argument("--no-thinking", action="store_true")
    g.add_argument("--force-summary", action="store_true", help="summary prompt: ask for the summary at the step limit")
    g.add_argument("--force-version", type=int, choices=sorted(FORCE_VERSIONS), default=d.force_version)
    args = ap.parse_args()
    cfg = Config(
        prompt=args.prompt,
        step_limit=args.step_limit,
        max_context=args.max_context,
        max_tokens=args.max_tokens,
        temperature=args.temperature,
        top_p=args.top_p,
        top_k=args.top_k,
        thinking=not args.no_thinking,
        force_summary=args.force_summary,
        force_version=args.force_version,
    )

    if args.check_sandbox:
        subprocess.run([sys.executable, "-m", "bugortest.check_sandbox"], check=True)
    tids = args.tasks.split(",") if args.tasks else task_ids()
    all_jobs = [(int(s), t) for s in args.seeds.split(",") for t in tids[args.shard :: args.nshards]]
    runs = {s: RUNS / f"{args.run_prefix}_{args.model}_s{s}" for s, _ in all_jobs}
    for s, out in runs.items():
        out.mkdir(parents=True, exist_ok=True)
        write_json(out / f"config.shard{args.shard}.json", {"model": args.model, "seed": s, **asdict(cfg)})
    jobs = [(s, t) for s, t in all_jobs if not (args.skip_done and (runs[s] / t / "result.json").exists())]
    print(f"{len(jobs)} episodes ({args.model}, shard {args.shard}/{args.nshards})", flush=True)

    srv = None
    if jobs:
        base_url = args.base_url
        if not base_url:
            if not serving(args.port, args.model):
                srv = start_server(args)
            base_url = f"http://localhost:{args.port}/v1"
        client = OpenAI(base_url=base_url, api_key=os.environ.get("OPENAI_API_KEY", "EMPTY"), timeout=1800)

        def go(job):
            s, t = job
            try:
                r = run_task(client, args.model, t, runs[s], s, cfg)
            except Exception as e:  # keep the batch going; the episode is evaluated as it stands
                r = {"task_id": t, "model": args.model, "seed": s, "steps": 0, "finish": f"crash: {e!r}"[:300]}
                (runs[s] / t).mkdir(parents=True, exist_ok=True)
                write_json(runs[s] / t / "result.json", r)
            print(f"  s{s} {t}: {r['finish']} in {r['steps']} steps", flush=True)

        try:
            with ThreadPoolExecutor(args.workers) as ex:
                list(ex.map(go, jobs))
        finally:
            if srv:
                srv.terminate()
                srv.wait(timeout=300)
    if not args.no_eval:  # evaluation needs no GPU; done after the server is down
        for s, out in runs.items():
            evaluate_run(out, workers=4, tids=[t for ss, t in all_jobs if ss == s and (out / t / "workspace").is_dir()])


if __name__ == "__main__":
    main()
