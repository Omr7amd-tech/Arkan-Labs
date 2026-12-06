#!/bin/bash
# The opening film for every device, as on Mihak's site, from the masters tools/film/intro.py draws:
#   MASTERS/wide-intro, wide-loop (2880x1216) and tall-intro, tall-loop (1440x2560), PNG frames from 0001.
# For each part (intro: plays once, 8 s; loop: seamless, 8 s, its first frame the intro's last):
#   wide-2880 and tall-1440: a screen with more than Full HD's pixels on its long side (a Retina Mac, a recent iPhone),
#     H.264 within High Level 5.1; wide-1920 and tall-1080: every other screen, H.264 within High Level 4.1 and 3 Mbit/s;
#   each in HEVC Main10 tagged hvc1 (Safari on iPhone, iPad and Mac; Chrome and Edge where the hardware decodes it) and
#   H.264 (everything else, always in hardware). No AV1: where the hardware has no AV1 decoder it is decoded in software
#   and lags. BT.709 tagged, no sound, the index at the front, a keyframe every 2 s.
# The light versions of the loop, which Safari plays as an animated image when Low Power Mode refuses video, and the
# still (the logo: the loop's first frame) for reduced motion and Save-Data, as AVIF, WebP and JPEG.
# usage: tools/film/encode-intro.sh MASTERS [OUT=public/film]
set -e
IN=$1; OUT=${2:-$(dirname "$0")/../../public/film}
mkdir -p "$OUT"
enc() {   # src dir, name, width, height, H.264 level, H.264 max rate
  local src=$1 name=$2 w=$3 h=$4 lv=$5 mr=$6
  local vf="scale=${w}:${h}:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv"
  local tags="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -an -movflags +faststart"
  ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i "$src/%04d.png" -vf "$vf,format=yuv420p10le" -c:v libx265 -preset slower -crf 22 -tag:v hvc1 \
    -x265-params "log-level=error:profile=main10:keyint=60:min-keyint=60:aq-mode=3:colorprim=bt709:transfer=bt709:colormatrix=bt709" $tags "$OUT/$name.hevc.mp4"
  ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i "$src/%04d.png" -vf "$vf,format=yuv420p" -c:v libx264 -preset slower -crf 19 -profile:v high -level:v $lv \
    -maxrate $mr -bufsize $(( ${mr%M} * 2 ))M -tune film -x264-params "keyint=60:min-keyint=60:aq-mode=3" $tags "$OUT/$name.h264.mp4"
  echo "encoded $name"
}
lite() {  # src dir, name, width, height
  ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i "$1/%04d.png" -vf "scale=$3:$4:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -c:v libx264 -preset slow -crf 24 -profile:v main -level:v 4.1 -tune film -x264-params "keyint=60:min-keyint=60:aq-mode=3" \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -an -movflags +faststart "$OUT/$2.mp4"
  echo "encoded $2"
}
still() { # frame, name
  python3 -I - "$1" "$OUT/$2" <<'PY'
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB"); out = sys.argv[2]
im.save(out + ".avif", quality=70); im.save(out + ".webp", quality=88, method=6); im.save(out + ".jpg", quality=90, optimize=True, progressive=True)
PY
  echo "still $2"
}
for p in intro loop; do
  enc $IN/wide-$p eclipse-wide-2880-$p 2880 1216 5.1 6M
  enc $IN/tall-$p eclipse-tall-1440-$p 1440 2560 5.1 6M
  enc $IN/wide-$p eclipse-wide-1920-$p 1920 810 4.1 3M
  enc $IN/tall-$p eclipse-tall-1080-$p 1080 1920 4.1 3M
done
# the light version is the intro and then the logo for 16 s (Safari loops an animated image: the eclipse comes back
# every 24 s, not every 8)
for s in wide tall; do
  L=$(mktemp -d); n=0
  for f in $IN/$s-intro/*.png $IN/$s-loop/*.png $IN/$s-loop/*.png; do n=$((n+1)); ln -s "$(realpath "$f")" "$L/$(printf %04d $n).png"; done
  if [ $s = wide ]; then lite $L eclipse-wide-lite 1920 810; else lite $L eclipse-tall-lite 1080 1920; fi
  rm -rf "$L"
done
still $IN/wide-loop/0001.png eclipse-wide
still $IN/tall-loop/0001.png eclipse-tall
ls -la "$OUT"
