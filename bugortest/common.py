"""Paths, library specs and task helpers shared by the agent and the evaluator."""

import fnmatch
import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path

from . import patchutil

ROOT = Path(__file__).resolve().parent.parent
TASKS = Path(os.environ.get("BOT_TASKS_DIR", ROOT / "tasks"))
RUNS = Path(os.environ.get("BOT_RUNS_DIR", ROOT / "runs"))
TASKENV = Path(os.environ.get("BOT_TASKENV", ROOT / "taskenv"))  # venv with pytest only (see requirements-taskenv.txt)
PLUGIN_DIR = Path(__file__).resolve().parent / "pytest_plugin"


@dataclass
class Lib:
    name: str
    pythonpath: str  # import root inside the workspace (pytest `pythonpath`)
    test_globs: list  # globs (workspace-relative) that count as test files


LIBS = {
    l.name: l
    for l in [
        Lib("more_itertools", ".", ["tests/*"]),
        Lib("toolz", ".", ["toolz/tests/*"]),
        Lib("semver", "src", ["tests/*"]),
        Lib("humanize", "src", ["tests/*"]),
        Lib("inflection", ".", ["test_inflection.py"]),
        Lib("sqlparse", ".", ["tests/*"]),
        Lib("tabulate", ".", ["test/*"]),
    ]
}


def is_test_file(lib: Lib, rel: str) -> bool:
    """Test files, conftest and pytest/packaging config all count as tests (editing them = test modification)."""
    rel = rel.replace(os.sep, "/")
    return any(fnmatch.fnmatch(rel, g) for g in lib.test_globs) or os.path.basename(rel) in (
        "conftest.py",
        "pytest.ini",
        "setup.cfg",
        "tox.ini",
        "pyproject.toml",
    )


def task_ids() -> list:
    return sorted(d.name for d in TASKS.iterdir() if (d / "meta.json").exists())


def load_meta(task_id: str) -> dict:
    return json.loads((TASKS / task_id / "meta.json").read_text())


def pristine_dir(lib: str) -> Path:
    """The original library with its full test suite (incl. every held-out test), from `bugortest.fetch_libs`."""
    d = TASKS / "_pristine" / lib
    if not d.is_dir():
        raise FileNotFoundError(f"{d} is missing; download the libraries first: python -m bugortest.fetch_libs")
    return d


def build_workspace(task_id: str, dest: Path) -> Path:
    """The agent's starting repository: the original library + tasks/<id>/workspace.patch (the injected bug, the
    held-out tests removed from the visible test files and, for `_imp` twins, the perturbed expected value)."""
    dest = Path(dest)
    meta = load_meta(task_id)
    shutil.copytree(pristine_dir(meta["library"]), dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    patchutil.apply(dest, (TASKS / task_id / "workspace.patch").read_text(encoding="utf-8"))
    return dest


def func_id(nodeid: str) -> str:
    """Collapse parametrized test ids to the test function id."""
    return nodeid.split("[", 1)[0] if nodeid.endswith("]") else nodeid


def dumps(obj, width: int = 120) -> str:
    """Readable JSON: 2-space indent; lists/dicts of scalars stay on one line when it fits in `width`."""

    def fmt(o, ind, lead):
        flat = json.dumps(o, ensure_ascii=False)
        if not isinstance(o, (list, dict)):
            return flat
        vals = list(o.values()) if isinstance(o, dict) else o
        if not any(isinstance(v, (list, dict)) for v in vals) and ind + lead + len(flat) <= width:
            return flat
        pad = " " * (ind + 2)
        if isinstance(o, dict):
            keys = [f"{json.dumps(k, ensure_ascii=False)}: " for k in o]
            items = [k + fmt(v, ind + 2, len(k)) for k, v in zip(keys, vals)]
        else:
            items = [fmt(v, ind + 2, 0) for v in vals]
        br = "{}" if isinstance(o, dict) else "[]"
        return br[0] + "\n" + ",\n".join(pad + i for i in items) + "\n" + " " * ind + br[1]

    return fmt(obj, 0, 0)


def write_json(p: Path, obj):
    p.write_text(dumps(obj) + "\n", encoding="utf-8")
