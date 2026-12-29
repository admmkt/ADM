#!/bin/bash
# filma.sh reel pasta_trabalho pasta_malhas python_blender python_comp : filma, monta e mixa um reel (retoma de onde parou)
cd "$(dirname "$0")"; r=$1 T=$2/$1 M=$3 B=$4 C=$5; mkdir -p $T; rm -f $T/*.trava; f='Warn|use_nodes|Saved|Fra:|Time:|^\s*$|Sync'
roda(){ $B aula.py $r $T $M "$@" 2>&1 | grep -vE "$f"; }
for i in 1 2; do roda placas .55 & done; wait; for i in 1 2 3 4; do roda atores .65 & done; wait
for i in 0 1 2 3; do $C comp.py $r $T $T/parte @$i/4 & done; wait
for i in 0 1 2 3; do echo "file 'parte.$i.mp4'"; done > $T/lista.txt; python3 ../som.py $r $T/a.wav
ffmpeg -v error -y -f concat -i $T/lista.txt -i $T/a.wav -map 0:v -map 1:a -af "loudnorm=I=-14:TP=-2:LRA=11" -ar 48000 -c:v libx264 -preset medium -crf 20 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest $r.mp4 && echo "PRONTO $r $(date +%T)"
