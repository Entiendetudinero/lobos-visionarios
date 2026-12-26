#!/bin/bash
# «Lobo, ¿qué hiciste?»: ./hacer.sh dialogo.json salida.mp4   (voces con voces.py: L = Alex/Kokoro, A = voz clonada de Anderson/Chatterbox)
set -e; cd "$(dirname "$0")"; W=/tmp/lqh; mkdir -p $W/voz $W/b $W/av
AV=/mnt/project-files/lobos-visionarios/01-marca/avatar-anderson/logo-camiseta
for n in hablar movil; do [ -d $W/av/$n ] || { mkdir -p $W/av/$n; ffmpeg -v error -c:v libvpx-vp9 -i $AV/anderson-$n-transparente.webm -vf fps=15 $W/av/$n/%03d.png; }; done
python3 build.py "$1" $W/voz $W/b
node render.js $W/b/data.json $W/av $W/mudo.mp4
T=$(python3 -c "import json;print(json.load(open('$W/b/data.json'))['tot']+1)")
python3 ../../voz-musica/musica-estilos.py $T $W/mus.wav lofi 3 >/dev/null
python3 ../../voz-musica/sfx.py $W/b/eventos.json $W/sfx.wav >/dev/null
bash ../../voz-musica/mezclar-pro.sh $W/mudo.mp4 $W/b/voz.wav $W/mus.wav $W/sfx.wav "$2"
