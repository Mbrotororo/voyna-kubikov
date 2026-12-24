#!/bin/bash
# bake_all.sh [оружие…]: запечь и вывезти всё, по одному: компьютер от четырёх сразу выключался
cd "$(dirname "$0")/../.."; export B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"
L=${@:-ak74m ak12 m4 pkm m249 svd m82 pp19 shotgun pm m9 rpg7 igla stinger javelin rgd5 m18 molotov tm62 hammer saw wrench medkit}
one(){ "$B" -b --factory-startup -P tools/guns/build.py -- bake export $1 2>&1 | grep -E "^GUN|^OK|rror|File .*py" | cut -c1-200; }; export -f one
printf '%s\n' $L | xargs -P 1 -I{} bash -c 'one {}'
