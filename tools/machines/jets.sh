#!/bin/bash
# каналы и вентиляторы всех самолётов (три Blender сразу): jets.sh [look] [самолёты…]
cd "$(dirname "$0")/../.."; mkdir -p art/jets; look=""; [ "$1" = look ] && { look=look; shift; }
L="$*"; [ -z "$L" ] && L="f4 mig21 mig23 mig25 mig27 mig29 mig31 mig35 su17 su24 su25 su27 su30 su33 su34 su35 su57 tu160 m3 b2 sr71"
echo $L | tr ' ' '\n' | xargs -P 3 -I{} sh -c '"/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup -P tools/machines/build.py -- {} jets '"$look"' > art/jets/{}.log 2>&1; grep -h "КАНАЛ\|вырезано\|сдвинулось\|Error" art/jets/{}.log'
