#!/bin/bash
# Reel PRO de principio a fin: voz -> vídeo -> música -> efectos -> mezcla.
# Uso: hacer.sh piezas/x.json salida.mp4 "SERIE EN LA ESQUINA"
set -e; cd "$(dirname "$0")"; J=$1; OUT=$2; SERIE=${3:-}
T=$(mktemp -d); VM=../voz-musica
python3 $VM/voz.py "$J" $T/esc em_alex 1.05
echo "{\"serie\":\"$SERIE\"}" > $T/meta.json
node render.js $T/esc.json $T/mudo.mp4 $T/meta.json
D=$(python3 -c "import json;print(json.load(open('$T/mudo.eventos.json'))['tot'])")
python3 $VM/musica-pro.py $D $T/mus.wav
python3 $VM/sfx.py $T/mudo.eventos.json $T/sfx.wav
bash $VM/mezclar-pro.sh $T/mudo.mp4 $T/esc_voz.wav $T/mus.wav $T/sfx.wav "$OUT"
rm -rf $T
