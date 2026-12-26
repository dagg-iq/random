#!/usr/bin/env bash
# النسخة البطيئة بخط ثمانية. يحتاج مخرجات work/ من build.sh وملفات الخط otf في models/thm/
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p out/slow
export FATENA_WORK="${FATENA_WORK:-work}" FATENA_FONTS="${FATENA_FONTS:-models}" FATENA_FPS=60 FATENA_TL=slow FATENA_SONG="${FATENA_SONG:-src/song.mp4}"
python3 prep/edit_slow.py
seq 0 15 | xargs -P4 -I{} sh -c 'python3 render.py chunk $(({}*360)) $(({}*360+360)) out/slow/c$(printf %02d {}).mp4'
for i in $(seq -w 0 15); do echo "file 'c$i.mp4'"; done > out/slow/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/slow/list.txt -i "$FATENA_WORK/slow.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/fatena_slow.mp4
