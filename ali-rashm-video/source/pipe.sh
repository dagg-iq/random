#!/bin/sh
# composite every shot as soon as its render lands, then encode
O=../r/fin; mkdir -p $O; N="nice -n 5 python3 comp.py $O"
w(){ while [ $(ls ../r/$1/*.json 2>/dev/null | wc -l) -lt $2 ]; do sleep 10; done; sleep 15; }
$N 602:696; $N 238:328; $N 167:238; $N 87:167
w s5 140; $N 328:454
w s7 154; ($N 454:528 & $N 528:602 & wait)
w s1b 87; ($N 0:44 & $N 44:87 & wait)
echo FRAMES $(ls $O | wc -l)
