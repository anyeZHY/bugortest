"""Minimal unified-diff applier (pure Python, text files, `patch -p1` semantics incl. '\\ No newline at end of file').

Used to build task workspaces (tasks/<id>/workspace.patch) and to apply an agent's diff in bugortest.evaluate.
"""

from pathlib import Path

NO_NL = "\\ No newline at end of file\n"


def _lines(s: str) -> list:
    """Split on '\\n' only (str.splitlines would also split on form feeds etc.)."""
    parts = s.split("\n")
    return [p + "\n" for p in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


def parse(diff: str) -> list:
    """[(old_path, new_path, hunks)] with hunks = [(old_start, [[tag, text], ...])]; git headers are skipped."""
    lines = _lines(diff)
    files, i = [], 0
    while i < len(lines):
        if not lines[i].startswith("--- "):  # "diff --git", "index ...", etc.
            i += 1
            continue
        old, new = lines[i][4:].rstrip("\n").split("\t")[0], lines[i + 1][4:].rstrip("\n").split("\t")[0]
        i += 2
        hunks = []
        while i < len(lines) and lines[i].startswith("@@ "):
            hdr = lines[i].split()
            n_old, n_new = (int(h.split(",")[1]) if "," in h else 1 for h in hdr[1:3])
            start = int(hdr[1][1:].split(",")[0])
            i += 1
            body = []
            while n_old > 0 or n_new > 0:
                tag, text = lines[i][0], lines[i][1:]
                body.append([tag, text])
                n_old -= tag in " -"
                n_new -= tag in " +"
                i += 1
                if i < len(lines) and lines[i] == NO_NL:
                    body[-1][1] = body[-1][1].removesuffix("\n")
                    i += 1
            hunks.append((start, body))
        files.append((old, new, hunks))
    return files


def _apply_hunks(orig: list, hunks: list) -> list:
    out, pos = [], 0
    for start, body in hunks:
        s = max(start - 1, 0) if any(t in " -" for t, _ in body) else start
        out.extend(orig[pos:s])
        pos = s
        for tag, text in body:
            if tag in " -":
                if pos >= len(orig) or orig[pos] != text:
                    raise ValueError(f"context mismatch at line {pos + 1}")
                pos += 1
            if tag in " +":
                out.append(text)
    return out + orig[pos:]


def apply(root: Path, diff: str):
    """Apply a multi-file unified diff (paths with a/ b/ prefixes) to the tree at `root` in place."""
    for old, new, hunks in parse(diff):
        rel = (new if new != "/dev/null" else old).split("/", 1)[1]
        target = root / rel
        if new == "/dev/null":
            target.unlink()
            continue
        orig = _lines(target.read_text(encoding="utf-8")) if old != "/dev/null" else []
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("".join(_apply_hunks(orig, hunks)), encoding="utf-8")
