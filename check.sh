#!/bin/sh
# Run with Lean 4.24.0, a C++17 compiler and Python 3.10 or newer.
set -eu
cd "$(dirname "$0")"
export LC_ALL=C LEAN_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
work=$(mktemp -d './.checks.XXXXXXXX')
trap 'rm -rf "$work"' EXIT
trap 'exit 1' INT TERM HUP
export TMPDIR="$PWD/$work" CLANG_MODULE_CACHE_PATH="$PWD/$work/modules"
mode="${1:-full}"
case "$mode" in
    quick|full) ;;
    *) echo "usage: sh check.sh [quick|full]" >&2; exit 2 ;;
esac
python3 -B - <<'PY'
from pathlib import Path
from hashlib import sha256
for line in Path('SHA256SUMS').read_text().splitlines():
    h,name = line.split('  ',1)
    if sha256(Path(name).read_bytes()).hexdigest()!=h:
        raise SystemExit('Checksum mismatch in '+name)
print('Checksums passed')
PY
if [ "$mode" = quick ]; then
    python3 -B checks/sparse.py
    python3 -B checks/seed.py
    python3 -B checks/selection.py
    python3 -B checks/loads.py
    exit 0
fi
lean --version | grep -F 'version 4.24.0,' >/dev/null || { echo 'Lean 4.24.0 required' >&2; exit 1; }
run_checks() {
    python3 -B checks/graphs.py
    python3 -B checks/triangles.py
    python3 -B checks/sparse.py
    python3 -B checks/seed.py
    python3 -B checks/selection.py
    python3 -B checks/loads.py
    lean -j1 checks/Window.lean
    lean -j1 checks/Bounds.lean
    c++ -std=c++17 -O3 -Wall -Wextra checks/overlap.cpp -o "$work/overlap"
    for n in 5 6 7 8 9 10 11 12 13 14 15 16 17 18; do
        "$work/overlap" "$n"
    done
}
run_checks > "$work/results"
cat "$work/results"
diff -u checks/expected.txt "$work/results"
echo "Replay matches the recorded transcript."
