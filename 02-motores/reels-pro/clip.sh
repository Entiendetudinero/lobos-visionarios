#!/bin/bash
# Prepara un clip de stock (Pixabay/Pexels) como fondo: recorta a 1080x1920, 30 fps, en fotogramas JPG.
# Uso: clip.sh video.mp4 clips/nombre [inicio_s] [duracion_s]   -> imprime el número de fotogramas (clipN)
set -e; IN=$1; D=$2; SS=${3:-0}; DU=${4:-6}
rm -rf "$D"; mkdir -p "$D"
ffmpeg -v error -ss $SS -t $DU -i "$IN" -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" -q:v 4 "$D/%05d.jpg"
ls "$D" | wc -l
