#!/bin/sh
# Gera doze-camadas.mp4. Antes: (cd 3d && npm i). Uso: sh 3d/montar3d.sh <pasta de quadros>  (continua de onde parou)
set -e; cd "$(dirname "$0")/.."; F=$1
[ -n "$SO_MONTAR" ] || W=${W:-1080} P=${P:-3} node 3d/render3d.js "$F"; python3 som.py doze-camadas "$F.wav"
ffmpeg -v error -y -framerate 30 -i "$F/%05d.jpg" -i "$F.wav" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -af "loudnorm=I=-14:TP=-2:LRA=11" -ar 48000 -c:v libx264 -preset medium -crf 23 -maxrate 7M -bufsize 14M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest doze-camadas.mp4
