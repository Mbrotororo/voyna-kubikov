#!/bin/bash
# cap.sh out.jpg — то, что видит игрок (игровая камера, с интерфейсом)
cd "$(dirname "$0")"
[ "$(powershell -ExecutionPolicy Bypass -File back.ps1)" ] && sleep 0.3 # свёрнутая Studio мир не рисует
f=$(./st.sh screen_capture "{\"datamodel_type\":\"Client\",\"capture_id\":\"c$RANDOM$RANDOM\"}" | grep -o 'C:.*\.jpg'); cp "$f" "$1" && echo ok
