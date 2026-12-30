#!/usr/bin/env bash
# Rehace el ejemplo de 12 s. Uso: montar.sh /tmp/hf mezcla.wav salida.mp4
set -euo pipefail
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
A=$(cd "$(dirname "$0")" && pwd); M=$A/../..; HF=$(realpath "$1"); MIX=$(realpath "$2"); OUT=$(realpath -m "$3")
P=$HF/ejemplo-12s; mkdir -p "$P/assets/fonts"; cp "$A/index.html" "$A/hyperframes.json" "$P/"
for c in pensando sonrie2; do
  ffmpeg -y -v error -framerate 30 -i "$M/reels-pro/clips/an-$c/%05d.jpg" -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -g 15 -pix_fmt yuv420p -crf 18 "$P/assets/$c.mp4"
done
cp "$M"/reels-pro/capturas/{curso-d1.jpg,curso-r2-full.jpg} "$M/../01-marca/lobo-real/lobo-real.png" "$HF/cli/node_modules/gsap/dist/gsap.min.js" "$P/assets/"
cp "$M/reels-pro/Montserrat.woff2" "$P/assets/fonts/"; cp "$MIX" "$P/assets/mezcla.wav"
cd "$P" && "$HF/cli/node_modules/.bin/hyperframes" render -o "$OUT"
