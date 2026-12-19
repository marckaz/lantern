#!/usr/bin/env sh
# Lantern launcher for Linux and macOS:  sh start.sh
cd "$(dirname "$0")" || exit 1
PY=$(command -v python3 || command -v python)
[ -z "$PY" ] && { echo "Python 3 is required."; exit 1; }
ls modules/*.lkm >/dev/null 2>&1 || "$PY" build_module.py --all
exec "$PY" server.py "$@"
