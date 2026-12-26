#!/usr/bin/env bash
# النسخة القصيرة. يحتاج مخرجات work/ من build.sh
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p out/short
export FATENA_WORK=work FATENA_FONTS=models FATENA_FPS=60 FATENA_BEATS=beats_short.json FATENA_TL=timeline_short FATENA_SONG=src/song.mp4
python3 prep/edit_short.py; python3 timeline_short.py; python3 prep/edit_short.py
seq 0 15 | xargs -P4 -I{} sh -c 'python3 render.py chunk $(({}*360)) $(({}*360+360)) out/short/c$(printf %02d {}).mp4'
for i in $(seq -w 0 15); do echo "file 'c$i.mp4'"; done > out/short/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/short/list.txt -i work/short.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/fatena_short.mp4
