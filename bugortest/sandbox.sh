#!/bin/bash
# Runs inside `unshare -r -m -n -p -f --mount-proc`; we are root in a private user+mount+net+pid namespace.
# Hides $HOME, /tmp, /mnt, /opt, /usr/local and Python site-packages on the host; exposes only the task
# workspace (at /tmp/repo, read-write), the task venv and its base interpreter (read-only).
# usage: sandbox.sh <workspace> <taskenv> <base-python-prefix> <command> [pythonpath-inside-repo]
set -e
WS="$1"; TE="$2"; PY="$3"; CMD="$4"; PP="${5:-.}"
PYLIB=$(ls -d "$PY"/lib/python3.* | head -1)

# stage binds in a private tmpfs before covering their parents
mount -t tmpfs tmpfs /mnt
mkdir -p /mnt/s/ws /mnt/s/te /mnt/s/py
mount --bind "$WS" /mnt/s/ws
mount --bind "$TE" /mnt/s/te
mount --bind "$PY" /mnt/s/py

mount -t tmpfs tmpfs /home
mount -t tmpfs tmpfs /tmp
IFS=: read -ra EXTRA_HIDE <<< "${BOT_SANDBOX_HIDE:-}"  # extra host dirs to hide, colon-separated
for d in "${EXTRA_HIDE[@]}"; do
  [ -n "$d" ] && [ -d "$d" ] && mount -t tmpfs tmpfs "$d"
done
mkdir -p "$TE" "$PY" /tmp/repo
mount --bind /mnt/s/te "$TE"
mount --bind /mnt/s/py "$PY"
mount --bind /mnt/s/ws /tmp/repo
mount -o remount,bind,ro "$TE"
mount -o remount,bind,ro "$PY"
mount -t tmpfs tmpfs "$PYLIB/site-packages"  # base interpreter's packages (vllm env etc.)
# other Python installs: site-packages and bundled wheels (setuptools vendors more_itertools)
for d in "$PYLIB/ensurepip/_bundled" /usr/lib*/python3*/site-packages /usr/lib*/python3*/ensurepip/_bundled \
         /usr/share/python3-wheels /usr/local /opt /var/tmp /data /srv /root; do
  [ -d "$d" ] && mount -t tmpfs tmpfs "$d"
done
umount -l /mnt
mount -t tmpfs tmpfs /mnt

cd /tmp/repo
exec env -i PATH="$TE/bin:/usr/bin:/bin" HOME=/tmp LANG=C.UTF-8 TERM=dumb \
  PYTHONDONTWRITEBYTECODE=1 PAGER=cat GIT_PAGER=cat PYTHONPATH="/tmp/repo/$PP" /bin/bash -c "$CMD"
