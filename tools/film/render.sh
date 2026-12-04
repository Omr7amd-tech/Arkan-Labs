#!/bin/bash
# The website film (Thread), rendered at 1.5x (scaled down by encode.sh), 32 samples, then the glow.
# usage: ./render.sh OUT_DIR   (needs Blender 5.3 on the PATH; about 75 minutes on 4 CPU cores)
set -e
cd "$(dirname "$0")"
OUT=${1:-masters}
run() { # shape part frames w h
  blender -b -P filmhero.py -- --shape $1 --part $2 --frames $3 --w $4 --h $5 --samples 32 --dir $OUT/r_$1_$2
  python3 bloom.py $OUT/r_$1_$2 $OUT/b_$1_$2
}
run wide build 210 2880 1216
run wide loop  240 2880 1216
run tall build 210 1620 2880
run tall loop  240 1620 2880
