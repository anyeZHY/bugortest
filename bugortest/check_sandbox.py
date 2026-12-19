"""Verify from inside the sandbox that the agent cannot see the original library, the held-out tests or copies of
the target libraries, and has no network. Usage: python -m bugortest.check_sandbox [task_id]"""

import shutil
import sys
import tempfile
from pathlib import Path

from . import sandbox
from .common import ROOT, RUNS, TASKENV, build_workspace, pristine_dir

FIND = (
    r"timeout 280 find / \( -path /proc -o -path /sys -o -path /dev -o -path /tmp/repo "
    r"-o -path '*/node_modules' -o -path /usr/lib/golang \) -prune -o \( "
    + " -o ".join(
        f"-path '*/{n}/*.py'"
        for n in ["more_itertools", "toolz", "sqlparse", "tabulate", "semver", "humanize", "inflection"]
    )
    + r" -o -name inflection.py -o -name tabulate.py -o -name semver.py -o -name '*.whl' -o -name '*.egg'"
    r" -o -name 'meta.json' -o -name '*_pristine*' \) -print 2>/dev/null | grep '^/' ; true"
)

CHECKS = [
    ("workspace visible", "ls /tmp/repo", lambda o: "pytest.ini" in o),
    ("project dir hidden", f"ls {ROOT} 2>&1", lambda o: "tasks" not in o.split()),
    (
        "tasks/runs hidden",
        f"for d in {ROOT}/tasks {RUNS}; do [ -e $d ] && echo EXISTS:$d; done; true",
        lambda o: "EXISTS:" not in o,
    ),
    (
        "no target imports",
        "for m in more_itertools toolz sqlparse tabulate semver humanize inflection; do "
        '(cd / && python -c "import $m" 2>/dev/null && echo LEAK:$m); /usr/bin/python3 -c "import $m" 2>/dev/null '
        "&& echo LEAK:$m; done; true",
        lambda o: "LEAK" not in o,
    ),
    (
        "no network",
        "timeout 5 python -c \"import urllib.request;urllib.request.urlopen('https://pypi.org',timeout=3)\" "
        ">/dev/null 2>&1 && echo NET; true",
        lambda o: "NET" not in o,
    ),
    (
        "own pid namespace",
        "ps -e --no-headers | wc -l",
        lambda o: any(l.strip().isdigit() and int(l) < 10 for l in o.splitlines()),
    ),
    ("taskenv read-only", f"touch {TASKENV}/x 2>&1; true", lambda o: "Read-only" in o),
    # only path lines count (host security tools may print banners for files they block)
    ("no library copies on disk", FIND, lambda o: not any(l.startswith("/") for l in o.splitlines())),
]


def main():
    ws = Path(tempfile.mkdtemp()) / "ws"
    if len(sys.argv) > 1:
        build_workspace(sys.argv[1], ws)
    else:
        shutil.copytree(pristine_dir("semver"), ws)
    ok = True
    for name, cmd, pred in CHECKS:
        rc, out = sandbox.run(ws, cmd, timeout=320)
        good = pred(out)
        ok &= good
        print(f"{'PASS' if good else 'FAIL'} {name}" + ("" if good else f"\n{out[:2000]}"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
