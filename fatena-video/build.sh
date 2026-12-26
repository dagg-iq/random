#!/usr/bin/env bash
# بناء الفيديو كاملاً. ضع الصور src/p1.jpg..p9.jpg والأغنية src/song.mp4 والنماذج والخطوط في models/
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p work out
export FATENA_WORK=work FATENA_FONTS=models
ffmpeg -v error -y -i src/song.mp4 -vn -ac 1 work/a.wav
python3 prep/beats.py; python3 prep/crop.py
python3 prep/prep.py matte 123456789; python3 prep/prep.py depth 123456789; python3 prep/prep.py color 123456789
python3 prep/inpaint.py 123456789; python3 prep/plates.py d; python3 prep/plates.py c; python3 prep/sign.py
seq 0 11 | xargs -P4 -I{} sh -c 'python3 render.py chunk $(({}*735)) $(({}*735+735)) out/c$(printf %02d {}).mp4'
for i in $(seq -w 0 11); do echo "file 'c$i.mp4'"; done > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i src/song.mp4 -map 0:v -map 1:a -c:v copy -af "afade=t=out:st=291.5:d=2.5" -c:a aac -b:a 192k -t 294 -movflags +faststart out/fatena_final.mp4
