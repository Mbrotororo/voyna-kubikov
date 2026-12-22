#!/bin/bash
# снять все иконки: два Blender сразу
cd "$(dirname "$0")/../.."; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"
r(){ "$B" -b --factory-startup -P tools/icons/render.py -- "$@" 2>&1 | grep -E "ГОТОВО|rror|line [0-9]+" | cut -c1-200; }
(r plates; r shells; r mods) & (r machines t90m m1a2 leo2 btr80 btr82 m1151 m1151t; r guns ak12 ak74m m4 pkm m249 svd m82 pp19 shotgun pm m9 rpg7 igla stinger javelin rgd5 m18 molotov tm62 hammer saw wrench medkit bandage) & wait; echo КОНЕЦ
