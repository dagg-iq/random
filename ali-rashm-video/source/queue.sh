#!/bin/sh
# sequential render queue; add lines to queue.txt: "script f0:f1 width spp outdir"
i=1
while :; do l=$(sed -n "${i}p" queue.txt); if [ -z "$l" ]; then sleep 5; continue; fi; [ "$l" = END ] && break
set -- $l; echo "START $l $(date +%T)"; nice -n 10 python3 $1 --f $2 --w $3 --spp $4 --out ../r/$5 2>&1 | grep --line-buffered -E "FRAME|rror:|Traceback"; i=$((i+1)); done; echo ALLDONE
