#!/bin/bash
# Иконки всей техники из tools/machines: по две съёмки сразу. bash tools/icons/machines.sh [файл:вид …]
cd "$(dirname "$0")/../.."; B="/c/Program Files/Blender Foundation/Blender 4.5/blender.exe"; mkdir -p shots/ico
L="$*"; [ -z "$L" ] && L="t90:t90m m1a2 leo2 m1151:m1151 m1151:m1151t btr:btr80 btr:btr82 ah64 b2 f4 mi24 mig21 mig23 mig25 mig27 mig29 mig31 mig35 m3 sr71 su17 su24 su25 su27 su30 su33 su34 su35 su57 tu160 uh60"
one() { f=${1%%:*}; k=${1##*:}; "$B" -b --factory-startup -P tools/machines/build.py -- $f icon $k > shots/ico/$k.log 2>&1; grep -q "ИКОНКИ" shots/ico/$k.log && echo "ок $k" || echo "НЕТ $k"; }
n=0; for q in $L; do one $q & n=$((n+1)); [ $((n%2)) = 0 ] && wait; done; wait; echo "съёмка закончена"
