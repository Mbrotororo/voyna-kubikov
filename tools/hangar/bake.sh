#!/bin/bash
# bake.sh  запечь все куски ангара на видеокарте, двумя Blender с низким приоритетом. Итог: число готовых листов
cd "$(dirname "$0")/../.."
"/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b art/hangar/room.blend -P tools/hangar/bake.py -- 4 floor00 floor01 floor02 floor10 floor11 floor12 wallL0 wallL1 wallR0 wallR1 roof0 roof1 gateL gateR gal0 gal1 out flat > shots/bake_1.log 2>&1 &
"/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b art/hangar/room.blend -P tools/hangar/bake.py -- 4 rack0 rack1 shel arms eng disc ring cartA cartB boxes stand fuel tools tarps wire ammo crane flood > shots/bake_2.log 2>&1 &
wait
grep -hE "BAKED|rror" shots/bake_1.log shots/bake_2.log | wc -l
