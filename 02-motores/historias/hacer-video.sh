#!/bin/bash
# Historias animadas con música: ./hacer-video.sh piezas/x.json salida/ [segundos]
set -e; cd "$(dirname "$0")"; SEG=${3:-7}; OUT=$2
python3 ../voz-musica/musica-pro.py $SEG /tmp/hmus.wav >/dev/null
ffmpeg -v error -y -i /tmp/hmus.wav -af "afade=t=in:d=0.3,afade=t=out:st=$(echo "$SEG-0.8"|bc):d=0.8,loudnorm=I=-16" -ar 48000 -ac 2 /tmp/hmus.m4a
node render-video.js "$1" "$OUT" $SEG
for f in "$OUT"/*_mudo.mp4; do ffmpeg -v error -y -i "$f" -i /tmp/hmus.m4a -c:v copy -c:a aac -shortest -movflags +faststart "${f%_mudo.mp4}.mp4" && rm "$f"; done
echo listo
