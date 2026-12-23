#!/bin/bash
# st.sh <команда> [json]: вызвать команду Studio в окне этой игры. Studio открыта заново: python -I find_studio.py --new
# Игра и Blender вместе выключают компьютер (24.12 1:50), поэтому запуск игры ждёт, пока Blender закончит, и держит общий замок tools/machines/bl.sh.
cd "$(dirname "$0")"; S=/tmp/voyna_blender; L=$S/1
[ -f studio.id ] || python -I find_studio.py >/dev/null || exit 1
if [ "$1" = start_stop_play ] && [[ "$2" == *true* ]]; then
  mkdir -p $S; touch $S/want
  until [ "$(cat $L/pid 2>/dev/null)" = game ] || mkdir $L 2>/dev/null; do
    p=$(cat $L/pid 2>/dev/null); [ -n "$p" ] && [ "$p" != game ] && ! kill -0 "$p" 2>/dev/null && { rm -f $L/pid; rmdir $L 2>/dev/null; }
    touch $S/want; sleep 1
  done
  echo game > $L/pid; rm -f $S/want
elif [ "$(cat $L/pid 2>/dev/null)" = game ]; then touch $L/pid; fi
STUDIO=${STUDIO:-$(cat studio.id)} PYTHONIOENCODING=utf-8 timeout ${T:-240} python -I mcp.py call "$@" 2>&1
if [ "$1" = start_stop_play ] && [[ "$2" == *false* ]] && [ "$(cat $L/pid 2>/dev/null)" = game ]; then rm -f $L/pid; rmdir $L 2>/dev/null; fi
true
