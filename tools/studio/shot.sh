#!/bin/bash
# shot.sh out.jpg ox oy oz tx ty tz [Edit|Client] — кадр с заданной точки
cd "$(dirname "$0")"
[ "$(powershell -ExecutionPolicy Bypass -File back.ps1)" ] && sleep 0.3 # свёрнутая Studio мир не рисует
f=$(T=20 ./st.sh screen_capture "{\"datamodel_type\":\"${8:-Edit}\",\"capture_id\":\"c$RANDOM$RANDOM\",\"camera_position\":[$2,$3,$4],\"look_at_position\":[$5,$6,$7]}" | grep -o 'C:.*\.jpg'); cp "$f" "$1" && echo ok
