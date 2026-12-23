#!/bin/bash
# build.sh: все модели из Blender в игру (src/shared/Art). Меньше минуты на 6 потоков
cd "$(dirname "$0")"; B="${BLENDER:-../../../blender/blender-5.2.6-windows-x64/blender.exe}"; N=${N:-6}
[ -n "$ONE" ] || rm -rf _out  # ONE=hangar,derrick ./build.sh собирает только эти
for i in 0 1 2 3; do [ tex$i.png -nt tex.py ] || { python tex.py; break; }; done
[ puff.png -nt puff.py ] || python puff.py
[ road_desert.png -nt road.py ] || python road.py
[ leaves.png -nt twigs.py ] || "$B" -b --factory-startup -P twigs.py | grep листва
for i in $(seq 0 $((N-1))); do "$B" -b --factory-startup -P export.py -- $i/$N 2>&1 | grep -E "^OK|Error|File|line " > _log$i.txt & done; wait
cat $(for i in $(seq 0 $((N-1))); do echo _log$i.txt; done) | sort -u | head -20
# ошибка хотя бы в одной модели: игру не трогаем, в ней остаётся прошлый полный набор
[ "$(cat $(for i in $(seq 0 $((N-1))); do echo _log$i.txt; done) | grep -c "^OK")" = "$N" ] || { echo "СБОРКА НЕ УДАЛАСЬ"; exit 1; }
[ -n "$ONE" ] || "$B" -b --factory-startup -P far.py 2>&1 | grep -E "Error|line "
"$B" -b --factory-startup -P pack.py 2>&1 | grep -vE "^Blender|^$|quit" > _pack.txt; tail -${T:-3} _pack.txt
# прочность: настоящий код игры проверяет, что целая постройка стоит сама
PY="$(dirname "$B")/5.2/python/bin/python.exe"; rm -f _out/hard_*; for i in 0 1 2 3 4 5; do "$PY" hard.py $i/6 & done; wait; "$PY" hard.py join
