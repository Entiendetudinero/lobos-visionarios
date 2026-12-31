#!/usr/bin/env bash
# Anuncio «Mi semana» en vídeo (12 s, 9:16). Uso: montar.sh /tmp/hf clip-calle-2.mp4 salida.mp4
set -euo pipefail
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
A=$(cd "$(dirname "$0")" && pwd); M=$A/../..; HF=$(realpath "$1"); CLIP=$(realpath "$2"); OUT=$(realpath -m "$3")
P=$HF/semana; mkdir -p "$P/assets/fonts"; cp "$A/index.html" "$A/hyperframes.json" "$P/"
ffmpeg -y -v error -ss 3 -t 3.2 -i "$CLIP" -vf "scale=-2:1340,crop=1080:1340:x=iw*0.40-540,fps=30,eq=contrast=1.06:saturation=1.12:brightness=-0.05" -an -g 15 -pix_fmt yuv420p -crf 17 "$P/assets/sale.mp4"
cp "$M/anuncios-imagen/fotos/hoja.jpg" "$M/../01-marca/lobo-real/lobo-real.png" "$HF/cli/node_modules/gsap/dist/gsap.min.js" "$P/assets/"
cp "$M/reels-pro/Montserrat.woff2" "$M/anuncios-imagen/Caveat.woff2" "$P/assets/fonts/"
python3 "$A/sonido.py" "$P/assets/mezcla.wav"
cd "$P" && "$HF/cli/node_modules/.bin/hyperframes" check --json > check.json || true
"$HF/cli/node_modules/.bin/hyperframes" render -o "$OUT"
