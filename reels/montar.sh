#!/bin/sh
# Gera o MP4 final de um reel. Uso: sh montar.sh dolly-zoom   (requer node + playwright, python3 + numpy e ffmpeg)
set -e; cd "$(dirname "$0")"; r=$1; T=$(mktemp -d)
python3 som.py $r $T/a.wav; node render.js $r $T/f
ffmpeg -v error -y -framerate 30 -i $T/f/%05d.jpg -i $T/a.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -af "loudnorm=I=-14:TP=-2:LRA=11" -ar 48000 -c:v libx264 -threads 2 -preset medium -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest $r.mp4
rm -r "$T"
