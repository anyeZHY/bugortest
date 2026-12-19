"""Download the 7 target libraries from PyPI and lay them out as tasks/_pristine/<lib>/.

Every task is a patch against these unmodified copies (source + full test suite + a generated pytest.ini). The sdists
are pinned by version and sha256, so the result is byte-identical to the copies used in the paper.

python -m bugortest.fetch_libs                # idempotent; skips libraries that are already present
"""

import argparse
import hashlib
import io
import shutil
import tarfile
import tempfile
import urllib.request
from pathlib import Path

from .common import TASKS

PYPI = "https://files.pythonhosted.org/packages"

# lib: (sdist path under PYPI, sha256, paths copied from the sdist root, pytest pythonpath, pytest testpaths)
SDISTS = {
    "more_itertools": (
        "51/78/65922308c4248e0eb08ebcbe67c95d48615cc6f27854b6f2e57143e9178f/more-itertools-10.5.0.tar.gz",
        "5482bfef7849c25dc3c6dd53a6173ae4795da2a41a80faea6700d9f5846c5da6",
        ["more_itertools", "tests"],
        ".",
        "tests",
    ),
    "toolz": (
        "8a/0b/d80dfa675bf592f636d1ea0b835eab4ec8df6e9415d8cfd766df54456123/toolz-1.0.0.tar.gz",
        "2c86e3d9a04798ac556793bced838816296a2f085017664e4995cb40a1047a02",
        ["toolz", "tlz"],
        ".",
        "toolz/tests",
    ),
    "semver": (
        "72/d1/d3159231aec234a59dd7d601e9dd9fe96f3afff15efd33c1070019b26132/semver-3.0.4.tar.gz",
        "afc7d8c584a5ed0a11033af086e8af226a9c0b206f313e0301f8dd7b6b589602",
        ["src", "tests"],
        "src",
        "tests",
    ),
    "humanize": (
        "22/d1/bbc4d251187a43f69844f7fd8941426549bbe4723e8ff0a7441796b0789f/humanize-4.12.3.tar.gz",
        "8430be3a615106fdfceb0b2c1b41c4c98c6b0fc5cc59663a5539b111dd325fb0",
        ["src", "tests"],
        "src",
        "tests",
    ),
    "inflection": (
        "e1/7e/691d061b7329bc8d54edbf0ec22fbfb2afe61facb681f9aaa9bff7a27d04/inflection-0.5.1.tar.gz",
        "1a29730d366e996aaacffb2f1f1cb9593dc38e2ddd30c91250c6dde09ea9b417",
        ["inflection", "test_inflection.py"],
        ".",
        "test_inflection.py",
    ),
    "sqlparse": (
        "e5/40/edede8dd6977b0d3da179a342c198ed100dd2aba4be081861ee5911e4da4/sqlparse-0.5.3.tar.gz",
        "09f67787f56a0b16ecdbde1bfc7f5d9c3371ca683cfeaa8e6ff60b4807ec9272",
        ["sqlparse", "tests"],
        ".",
        "tests",
    ),
    "tabulate": (
        "ec/fe/802052aecb21e3797b8f7902564ab6ea0d60ff8ca23952079064155d1ae1/tabulate-0.9.0.tar.gz",
        "0095b12bf5966de529c0feb1fa08671671b3368eec77d7ef7ab114be2c068b3c",
        ["tabulate", "test"],
        ".",
        "test",
    ),
}

PYTEST_INI = """[pytest]
pythonpath = {pythonpath}
testpaths = {testpaths}
addopts = -p no:cacheprovider
"""


def fetch(lib: str, dest_root: Path) -> Path:
    path, sha, copy, pythonpath, testpaths = SDISTS[lib]
    dest = dest_root / lib
    with urllib.request.urlopen(f"{PYPI}/{path}", timeout=60) as f:
        data = f.read()
    got = hashlib.sha256(data).hexdigest()
    if got != sha:
        raise RuntimeError(f"{lib}: sha256 mismatch ({got} != {sha})")
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
            tf.extractall(tmp, filter="data")
        (root,) = Path(tmp).iterdir()  # sdists have a single top-level directory
        dest.mkdir(parents=True)
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info", ".git")
        for item in copy:
            src = root / item
            if src.is_dir():
                shutil.copytree(src, dest / item, ignore=ignore)
            else:
                shutil.copy2(src, dest / item)
    (dest / "pytest.ini").write_text(PYTEST_INI.format(pythonpath=pythonpath, testpaths=testpaths))
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "--dest", type=Path, default=TASKS / "_pristine", help="output directory (default: tasks/_pristine)"
    )
    args = ap.parse_args()
    for lib in SDISTS:
        if (args.dest / lib).is_dir():
            print(f"{lib}: present")
            continue
        fetch(lib, args.dest)
        print(f"{lib}: fetched")


if __name__ == "__main__":
    main()
