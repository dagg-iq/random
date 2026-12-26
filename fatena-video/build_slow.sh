#!/usr/bin/env bash
# النسخة البطيئة بخط ثمانية. يحتاج مخرجات work/ من build.sh وملفات الخط otf في models/thm/
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p out/sync
export FATENA_WORK="${FATENA_WORK:-work}" FATENA_FONTS="${FATENA_FONTS:-models}" FATENA_FPS=60 FATENA_TL=slow FATENA_SONG="${FATENA_SONG:-src/song.mp4}"
python3 prep/edit_slow.py
seq 0 31 | xargs -P4 -I{} sh -c 'python3 render.py chunk $(({}*180)) $(({}*180+180)) out/sync/c$(printf %02d {}).mp4'
for i in $(seq -w 0 31); do echo "file 'c$i.mp4'"; done > out/sync/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/sync/list.txt -i "$FATENA_WORK/slow.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/fatena_sync.mp4
