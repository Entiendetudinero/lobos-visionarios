#!/bin/bash
# «Lobo, ¿qué hiciste?» v2 3D: ./hacer3d.sh dialogo.json carpeta_voces salida.mp4
# Voces antes con voces.py. Necesita: /tmp/lobo3d/node_modules (three), lobo-rig.glb (Tripo, rig Mixamo) y anderson-captura.glb.
set -e; cd "$(dirname "$0")"; W=/tmp/lq3; mkdir -p $W/www; G=${GLB:-/tmp/lobo3d}
cp -n ../Montserrat.woff2 ../lobo-real.png $W/www/ 2>/dev/null || true; ln -sf $PWD/escena3d.html $PWD/mundo3d.js $W/www/
python3 build.py "$1" "$2" $W
HF_HUB_OFFLINE=1 ${PYCB:-/tmp/cb/bin/python} vis.py $W/data.json "$2" $W/vis.json
(cd $W/www && python3 -m http.server 8766 >/dev/null 2>&1 & echo $! > $W/srv.pid); sleep 1
F=$(python3 -c "import json,math;print(math.ceil(json.load(open('$W/data.json'))['tot']*30))"); rm -rf $W/fr
for k in 0 1 2; do node render3d.js $W/data.json $W/vis.json $W/fr $((F*k/3)) $((F*(k+1)/3)) & done; wait; kill $(cat $W/srv.pid)
ffmpeg -y -v error -framerate 30 -i $W/fr/%05d.jpg -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p $W/mudo.mp4
T=$(python3 -c "import json;print(json.load(open('$W/data.json'))['tot']+1)")
python3 ../../voz-musica/musica-estilos.py $T $W/mus.wav lofi 3 >/dev/null
python3 ../../voz-musica/sfx.py $W/eventos.json $W/sfx.wav >/dev/null
bash ../../voz-musica/mezclar-pro.sh $W/mudo.mp4 $W/voz.wav $W/mus.wav $W/sfx.wav "$3"
