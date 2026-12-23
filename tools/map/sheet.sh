#!/bin/bash
# sheet.sh общий.jpg "модели одного кадра" "модели другого" ...: кадры рисуются одновременно
cd "$(dirname "$0")"; o=$1; shift; i=0; l=""
for a in "$@"; do i=$((i+1)); ./try.sh _p$i.jpg $a > _p$i.txt & l="$l _p$i.jpg"; done; wait
for j in $(seq $i); do cat _p$j.txt; rm _p$j.txt; done; cd ../../shots; python ../tools/studio/sheet.py $o $l; rm -f $l
