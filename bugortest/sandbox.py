"""Execute an agent command inside the unshare sandbox (see sandbox.sh)."""

import os
import subprocess
from pathlib import Path

from .common import TASKENV

SANDBOX_SH = Path(__file__).resolve().parent / "sandbox.sh"


def base_python() -> Path:
    """Prefix of the interpreter the task venv was created from (bound read-only into the sandbox)."""
    cfg = TASKENV / "pyvenv.cfg"
    if not cfg.exists():
        raise SystemExit(f"task venv not found at {TASKENV} (create it, see README, or set BOT_TASKENV)")
    return Path(cfg.read_text().split("home = ")[1].split("\n")[0]).parent


def run(ws: Path, cmd: str, timeout: int = 60, pythonpath: str = ".") -> tuple:
    """Returns (exit_code, combined output). Exit code 124 on timeout. `pythonpath` is relative to the repo."""
    # -r maps us to root in a new user namespace; when already root (e.g. in a container) it is not needed
    userns = ["-r"] if os.geteuid() != 0 else []
    argv = [
        "unshare",
        *userns,
        "-m",
        "-n",
        "-i",
        "-u",
        "-p",
        "-f",
        "--mount-proc",
        "--kill-child",
        "/bin/bash",
        str(SANDBOX_SH),
        str(Path(ws).resolve()),
        str(TASKENV),
        str(base_python()),
        cmd,
        pythonpath,
    ]
    try:
        # LD_PRELOAD (e.g. set for CUDA libraries) would point into directories the sandbox hides
        env = {k: v for k, v in os.environ.items() if k != "LD_PRELOAD"}
        p = subprocess.run(argv, capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL, env=env)
        out = (p.stdout + p.stderr).decode(errors="replace")
        return p.returncode, out
    except subprocess.TimeoutExpired as e:
        out = ((e.stdout or b"") + (e.stderr or b"")).decode(errors="replace")
        return 124, out + f"\n[command timed out after {timeout}s]"
