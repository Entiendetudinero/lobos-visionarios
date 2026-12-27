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
    for s in e.get('sfx',[]):  # ["pop", 1.2] = segundo de la escena; ["pop", "f2", 0.1] = 0.1 s tras empezar la frase 2; "f2+" = desde que acaba; al final, duración opcional
        s=list(s)
        if isinstance(s[1],str): q=e['frases'][int(s[1][1:].rstrip('+'))]; t=q['t']+(q['d'] if s[1][-1]=='+' else 0)+s.pop(2)
        else: t=e['t0']+s[1]
        ev.append({'k':s[0],'t':max(0,t),**({'d':s[2]} if len(s)>2 else {})})
json.dump({'tot':d['tot'],'ev':ev},open(sys.argv[1]+'/ev.json','w')); print(d['tot'])
P
)
python3 musica-partes.py "$T/tiempos.json" "$T/musica.wav" "$EST" & python3 $VM/sfx.py "$T/ev.json" "$T/sfx.wav" & wait
ffmpeg -y -v error -i "$T/mudo.mp4" -c:v libx264 -preset fast -crf 25 -maxrate 10M -bufsize 20M -pix_fmt yuv420p "$T/v.mp4"
bash $VM/${MEZCLA:-mezclar-viva}.sh "$T/v.mp4" "$T/voz.wav" "$T/musica.wav" "$T/sfx.wav" "$OUT"; cp "$T/subtitulos.srt" "${OUT%.mp4}.srt"
