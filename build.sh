#!/bin/sh
# build.sh movie.txt out.d81 [packer options, e.g. --width 80 --height 24 --loop]
# TITLE="..." before the command: name for the start screen and the disk
set -e
cd "$(dirname "$0")"; mkdir -p build
in=$1; out=$2; shift 2
64tass -q -a --cbm-prg -L build/player.lst -l build/player.lbl -o build/player.prg src/player.asm
python3 tools/asciipack.py "$in" "${out%.d81}.amv" "$@"
python3 tools/mkd81.py "$out" build/player.prg "${out%.d81}.amv" "${TITLE:-}"
