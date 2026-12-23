#!/bin/bash
# Blender по очереди: строго один за раз и на четырёх потоках. 23.12 в 23:33 от двух сразу компьютер внезапно выключился. bl.sh <скрипт.py> <доводы…>
cd "$(dirname "$0")/../.."; S=/tmp/voyna_blender; mkdir -p $S; me=""
free() { [ -n "$me" ] && rm -f "$me/pid" && rmdir "$me" 2>/dev/null; }
trap free EXIT INT TERM
while [ -z "$me" ]; do
  for i in 1; do
    if mkdir "$S/$i" 2>/dev/null; then echo $$ > "$S/$i/pid"; me="$S/$i"; break; fi
    p=$(cat "$S/$i/pid" 2>/dev/null); if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -f "$S/$i/pid"; rmdir "$S/$i" 2>/dev/null; fi
  done
  [ -z "$me" ] && sleep 1.5
done
s=$1; shift
timeout 2400 nice -n 10 "/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup -t 4 -P "tools/machines/$s" -- "$@" 2>&1 | grep -v "^Fra:\|^Saved\|^ Time\|^Info\|^Blender \|^$\|^Read\|OptiX\|Warning: .*denois" | tail -45
