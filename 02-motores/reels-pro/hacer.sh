#!/bin/bash
# Reel PRO de principio a fin: voz -> vídeo -> música -> efectos -> mezcla.
# Uso: [ESTILO=lofi|house|cine|dembow|epico|trap] hacer.sh piezas/x.json salida.mp4 "SERIE EN LA ESQUINA"
set -e; cd "$(dirname "$0")"; J=$1; OUT=$2; SERIE=${3:-}
T=$(mktemp -d); VM=../voz-musica
python3 $VM/voz.py "$J" $T/esc em_alex 1.05
echo "{\"serie\":\"$SERIE\"}" > $T/meta.json
node render.js $T/esc.json $T/mudo.mp4 $T/meta.json
D=$(python3 -c "import json;print(json.load(open('$T/mudo.eventos.json'))['tot'])")
# Con "sonido" en el guion: arranque, ambientes, silencios y música que cambia (ver voz-musica/sonido-cine.py)
if python3 -c "import json,sys;sys.exit(not any('sonido' in e for e in json.load(open('$J'))))"; then
  python3 $VM/sonido-cine.py $T/esc.json $T/esc_voz.wav $T/mudo.eventos.json $T/mezcla.wav
  ffmpeg -y -v error -i $T/mudo.mp4 -i $T/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
  rm -rf $T; echo "$OUT listo"; exit
fi
# Estilo de música: "musica" en la 1ª escena, o variable ESTILO, o uno fijo según el nombre del guion (variedad automática)
EST=${ESTILO:-$(python3 -c "import json,hashlib,sys;d=json.load(open('$J'));e=d[0].get('musica');l=['trap','lofi','house','cine','dembow'];print(e or l[int(hashlib.md5('$J'.encode()).hexdigest(),16)%len(l)])")}
echo "música: $EST"
python3 $VM/musica-estilos.py $D $T/mus.wav $EST
python3 $VM/sfx.py $T/mudo.eventos.json $T/sfx.wav
bash $VM/mezclar-pro.sh $T/mudo.mp4 $T/esc_voz.wav $T/mus.wav $T/sfx.wav "$OUT"
rm -rf $T
