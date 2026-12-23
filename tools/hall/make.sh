#!/bin/bash
# Начальная комната целиком: модель, запекание двумя Blender, готовые листы art/hall/up. Дальше загрузка листов и ввоз art/hall/room.glb
cd "$(dirname "$0")/../.."; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; export ZAL=hall; mkdir -p shots
"$B" -b --factory-startup -P tools/hall/hall.py -- export > shots/hall_0.log 2>&1; grep "Error\|ZAL" shots/hall_0.log | cut -c1-120
"$B" -b art/hall/room.blend -P tools/hangar/bake.py -- 4 floor00 floor01 floor10 floor11 rings rings2 frontL frontR frontM plat > shots/hall_1.log 2>&1 &
"$B" -b art/hall/room.blend -P tools/hangar/bake.py -- 4 left arm arm2 back table tarps roof0 roof1 sideL sideR > shots/hall_2.log 2>&1 &
wait; grep -hc "BAKED" shots/hall_1.log shots/hall_2.log; grep -h rror shots/hall_1.log shots/hall_2.log; python tools/hangar/compose.py 1.0
