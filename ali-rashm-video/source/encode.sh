#!/bin/sh
# frames + sound -> master
ffmpeg -y -hide_banner -loglevel error -framerate 24 -i ../r/fin/%04d.png -i ../aud/final.wav \
 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 17 -maxrate 13M -bufsize 20M -tune grain -profile:v high -level 4.2 \
 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -ar 48000 -t 29 -movflags +faststart "$1"
