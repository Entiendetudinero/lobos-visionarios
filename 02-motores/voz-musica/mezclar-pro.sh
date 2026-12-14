#!/bin/bash
# Mezcla vídeo + voz + música (con ducking bajo la voz) + efectos de sonido. Sale a -14 LUFS para Instagram.
# Uso: mezclar-pro.sh video_mudo.mp4 voz.wav musica.wav sfx.wav salida.mp4
set -e
V=$1; VOZ=$2; MUS=$3; SFX=$4; OUT=$5
ffmpeg -y -loglevel error -i "$V" -i "$VOZ" -i "$MUS" -i "$SFX" -filter_complex "\
[1:a]aresample=48000,highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,equalizer=f=3000:t=q:w=1:g=2,volume=1.6,asplit=2[voz][sc];\
[2:a]aresample=48000,volume=0.5[mus];\
[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[musd];\
[3:a]aresample=48000,volume=0.55[fx];\
[voz][musd][fx]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
echo "$OUT listo"
