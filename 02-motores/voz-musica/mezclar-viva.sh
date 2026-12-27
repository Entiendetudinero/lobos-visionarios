#!/bin/bash
# Como mezclar-pro.sh, pero conserva los cambios de volumen de la voz: mide primero y sube todo por igual a -14 LUFS (sin aplastar susurros ni golpes).
# Uso: mezclar-viva.sh video_mudo.mp4 voz.wav musica.wav sfx.wav salida.mp4
set -e
V=$1; VOZ=$2; MUS=$3; SFX=$4; OUT=$5; T=$(mktemp -d)
ffmpeg -y -loglevel error -i "$VOZ" -i "$MUS" -i "$SFX" -filter_complex "\
[0:a]aresample=48000,highpass=f=75,acompressor=threshold=-14dB:ratio=1.8:attack=12:release=160,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1:g=2.5,volume=1.7,apad,asplit=2[voz][sc];\
[1:a]aresample=48000,volume=0.5[mus];[mus][sc]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=420[musd];\
[2:a]aresample=48000,volume=0.8[fx];\
[voz][musd][fx]amix=inputs=3:duration=shortest:normalize=0[a]" -map "[a]" -c:a pcm_f32le "$T/m.wav"
I=$(ffmpeg -hide_banner -i "$T/m.wav" -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}')
ffmpeg -y -loglevel error -i "$V" -i "$T/m.wav" -filter_complex "[1:a]volume=$(python3 -c "print(-14-($I))")dB,alimiter=limit=0.84:attack=4:release=90:level=0[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
rm -r "$T"; echo "$OUT listo"
