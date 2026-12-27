#!/bin/sh
# Gera o MP4 final. Uso: sh montar.sh
cd "$(dirname "$0")" && T=$(mktemp -d) && node render.js quadros $T/f && python3 audio.py $T/a.wav &&
ffmpeg -v error -y -framerate 30 -i $T/f/%05d.jpg -i $T/a.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:v libx264 -preset slow -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest reel-05-kuleshov.mp4
