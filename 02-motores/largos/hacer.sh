#!/bin/bash
# Vídeo largo completo: voz -> render -> música propia -> efectos -> mezcla y subtítulos.
# Uso: hacer.sh guiones/x.json salida.mp4 [estilo_musica]   (REUSA=1 para no repetir voz ni render; TRABAJO=carpeta temporal)
set -e; cd "$(dirname "$0")"; G=$1; OUT=$2; EST=${3:-cine}; T=${TRABAJO:-/tmp/largo}; VM=../voz-musica
[ -n "$REUSA" ] || { python3 voz-larga.py "$G" "$T"; node render.js "$T" "$(nproc)"; }
S=$(python3 - "$T" <<'P'
import json,sys
d=json.load(open(sys.argv[1]+'/tiempos.json')); ev=[]
for i,e in enumerate(d['escenas']):
    if i: ev.append({'k':'whoosh','t':e['t0']})
    ev+=[{'k':s[0],'t':e['t0']+s[1],**({'d':s[2]} if len(s)>2 else {})} for s in e.get('sfx',[])]
json.dump({'tot':d['tot'],'ev':ev},open(sys.argv[1]+'/ev.json','w')); print(d['tot'])
P
)
python3 musica-partes.py "$T/tiempos.json" "$T/musica.wav" "$EST" & python3 $VM/sfx.py "$T/ev.json" "$T/sfx.wav" & wait
ffmpeg -y -v error -i "$T/mudo.mp4" -c:v libx264 -preset fast -crf 25 -maxrate 10M -bufsize 20M -pix_fmt yuv420p "$T/v.mp4"
bash $VM/mezclar-pro.sh "$T/v.mp4" "$T/voz.wav" "$T/musica.wav" "$T/sfx.wav" "$OUT"; cp "$T/subtitulos.srt" "${OUT%.mp4}.srt"
