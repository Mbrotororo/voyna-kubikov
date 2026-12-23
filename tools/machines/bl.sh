#!/bin/bash
# Blender по очереди: строго один за раз, на четырёх потоках и только когда игра в Studio не запущена.
# 23.12 в 23:33 и 24.12 в 1:50 компьютер внезапно выключился, когда Blender и игра работали вместе. bl.sh <скрипт.py> <доводы…>
# Замок общий с tools/studio/st.sh: в pid лежит номер процесса Blender или слово game (идёт игра). want: игра просится следующей.
cd "$(dirname "$0")/../.."; S=/tmp/voyna_blender; mkdir -p $S; L=$S/1; me=""
free() { [ -n "$me" ] && rm -f "$L/pid" && rmdir "$L" 2>/dev/null; }
old() { [ -n "$(find "$1" -mmin +$2 2>/dev/null)" ]; }
trap free EXIT INT TERM
while [ -z "$me" ]; do
  if [ -f $S/want ] && ! old $S/want 20; then sleep 2; continue; fi
  if mkdir "$L" 2>/dev/null; then echo $$ > "$L/pid"; me=1; break; fi
  p=$(cat "$L/pid" 2>/dev/null)
  if [ "$p" = game ]; then
    if old "$L/pid" 12; then tools/studio/st.sh start_stop_play '{"is_start":false}' >/dev/null 2>&1; rm -f "$L/pid"; rmdir "$L" 2>/dev/null; fi   # игру забыли остановить
  elif [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -f "$L/pid"; rmdir "$L" 2>/dev/null; fi
  sleep 1.5
done
s=$1; shift
timeout 2400 nice -n 10 "/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup -t 4 -P "tools/machines/$s" -- "$@" 2>&1 | grep -v "^Fra:\|^Saved\|^ Time\|^Info\|^Blender \|^$\|^Read\|OptiX\|Warning: .*denois" | tail -45
