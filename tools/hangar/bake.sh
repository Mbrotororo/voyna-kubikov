#!/bin/bash
# bake.sh [кусок …]  запечь все куски (или названные) в три Blender с низким приоритетом
cd "$(dirname "$0")/../.."; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"
if [ $# -gt 0 ]; then "$B" -b art/hangar/room.blend -P tools/hangar/bake.py -- 5 "$@" | grep -E "BAKED|rror"; exit; fi
r() { "$B" -b art/hangar/room.blend -P tools/hangar/bake.py -- 4 $1 > shots/bake_$2.log 2>&1; }
r "floor00 floor01 floor02 floor10 wallL0 roof0 gateL rack0 shel arms eng disc" 1 & r "floor11 floor12 wallL1 roof1 gateR gal0 cartA boxes stand fuel tools" 2 & r "wallR0 wallR1 rack1 gal1 cartB tarps wire ammo ring crane out sky flat flood" 3 &
sleep 2; powershell -NoProfile -c "Get-Process blender -ErrorAction SilentlyContinue | ForEach-Object { \$_.PriorityClass = 'BelowNormal' }"; wait; cat shots/bake_[123].log | grep -E "BAKED|rror" | wc -l; grep -h rror shots/bake_[123].log | head -3
