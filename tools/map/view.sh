#!/bin/bash
# view.sh карта имя x z полуразмер "ex ey ez tx ty tz [snow]": снимок места на карте в shots/v_имя.jpg без Studio. Высота глаза и цели считается от земли
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf-8; mkdir -p _out ../../shots
[ -n "$KEEP" ] || python region.py $1 $2 $3 $4 $5 2>&1 | tail -2
"${BLENDER:-../../../blender/blender-5.2.6-windows-x64/blender.exe}" -b --factory-startup -P view.py -- $2 ../../shots/v_$2.jpg $6 2>&1 | grep -E "Error|line "
