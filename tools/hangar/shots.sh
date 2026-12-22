#!/bin/bash
# shots.sh a b …  пробные кадры сцены, каждый отдельным Blender
cd "$(dirname "$0")/../.."; for k in "$@"; do "/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup -P tools/hangar/room.py -- shot $k > shots/room_$k.log 2>&1 & done; wait
for k in "$@"; do grep -E "ANGAR|rror|line [0-9]+, in|OK" shots/room_$k.log | cut -c1-900 | head -6; done
