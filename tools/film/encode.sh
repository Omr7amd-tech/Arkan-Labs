#!/bin/bash
# The website film for every device, from the supersampled, glowed masters (render.sh):
#   wide 1920x810 (computers, tablets lying down: the moon in the middle, so the page slides it beside the words) and
#   tall 1080x1920 (anything upright: the moon across the top, the words under it). Full HD at most, as the guidance for
#   a full-screen looping video sets it.
#   Each part (build: plays once; loop: seamless, 8 s) in HEVC Main10 tagged hvc1 (Safari on iPhone, iPad, Mac; Chrome and
#   Edge where the hardware decodes it) and H.264 High within Level 4.1 and 3 Mbit/s (everything else, in hardware);
#   BT.709 tagged, no sound, the index at the front (fast start). No AV1: software decoding lags.
#   A light H.264 of the loop that Safari animates as an image when Low Power Mode refuses video.
#   The still: the finished crescent (the loop's first frame) as AVIF, WebP and JPEG, for reduced motion and Save-Data.
# usage: ./encode.sh MASTERS_DIR OUT_DIR      (MASTERS_DIR holds b_wide_build, b_wide_loop, b_tall_build, b_tall_loop)
set -e
IN=$1; OUT=${2:-../../public/film}
mkdir -p "$OUT"
FPS=30
enc() {   # frames dir, name, width, height
  local src=$1 name=$2 w=$3 h=$4
  local vf="scale=${w}:${h}:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv"
  local tags="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -an -movflags +faststart"
  ffmpeg -y -loglevel error -framerate $FPS -i "$src/f%04d.jpg" -vf "$vf,format=yuv420p10le" -c:v libx265 -preset slow -crf 24 -tag:v hvc1 \
    -x265-params "log-level=error:profile=main10:keyint=60:min-keyint=60:aq-mode=3:colorprim=bt709:transfer=bt709:colormatrix=bt709" $tags "$OUT/$name.hevc.mp4"
  ffmpeg -y -loglevel error -framerate $FPS -i "$src/f%04d.jpg" -vf "$vf,format=yuv420p" -c:v libx264 -preset slow -crf 21 -profile:v high -level:v 4.1 \
    -maxrate 3M -bufsize 6M -tune film -x264-params "keyint=60:min-keyint=60:aq-mode=3" $tags "$OUT/$name.h264.mp4"
  echo "encoded $name"
}
lite() {  # frames dir, name, width, height
  ffmpeg -y -loglevel error -framerate $FPS -i "$1/f%04d.jpg" -vf "scale=$3:$4:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -c:v libx264 -preset slow -crf 25 -profile:v main -tune film -x264-params "keyint=60:min-keyint=60:aq-mode=3" \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -an -movflags +faststart "$OUT/$2.mp4"
  echo "encoded $2"
}
still() { # frame, name, width, height
  python3 -I - "$1" "$OUT/$2" "$3" "$4" <<'PY'
import sys
from PIL import Image
src, out, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
im = Image.open(src).convert("RGB").resize((w, h), Image.LANCZOS)
im.save(out + ".avif", quality=64); im.save(out + ".webp", quality=84, method=6); im.save(out + ".jpg", quality=86, optimize=True, progressive=True)
PY
  echo "still $2"
}
enc  $IN/b_wide_build thread-wide-build 1920 810
enc  $IN/b_wide_loop  thread-wide-loop  1920 810
enc  $IN/b_tall_build thread-tall-build 1080 1920
enc  $IN/b_tall_loop  thread-tall-loop  1080 1920
lite $IN/b_wide_loop  thread-wide-lite  1280 540
lite $IN/b_tall_loop  thread-tall-lite  720 1280
still $IN/b_wide_loop/f0001.jpg thread-wide 1920 810
still $IN/b_tall_loop/f0001.jpg thread-tall 1080 1920
ls -la "$OUT"
