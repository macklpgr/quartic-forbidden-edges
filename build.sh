#!/bin/sh
# Build both papers in empty directories. No shell escape or external files.
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d './.paper.XXXXXXXX')
trap 'rm -rf "$work"' EXIT
trap 'exit 1' INT TERM HUP
export TMPDIR="$PWD/$work" TEXMFVAR="$PWD/$work/texmf-var" TEXMFCONFIG="$PWD/$work/texmf-config"
export OMP_NUM_THREADS=1
for name in main load; do
    if [ "$name" = main ]; then src=.; else src=load; fi
    mkdir "$work/$name"
    cp "$src/main.tex" "$work/$name/"
    (
        cd "$work/$name"
        for pass in 1 2 3; do
            pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex > build.log ||
                { tail -35 build.log; exit 1; }
        done
        if grep -E 'Warning:|Overfull|Underfull|Missing character' main.log |
            grep -vF 'Package epstopdf Warning: Shell escape feature is not enabled.'; then exit 1; fi
        grep 'Output written' build.log
    )
done
cp "$work/main/main.pdf" main.pdf
cp "$work/load/main.pdf" load/main.pdf
