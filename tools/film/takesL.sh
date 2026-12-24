#!/bin/bash
# takesL.sh список: то же, что takes.sh, но кадр 16:9 → promo/raw/<имя>_L.mp4. Строка «map карта» меняет карту
cd "$(dirname "$0")"; export PYTHONUTF8=1
while read -r s t w x; do [ -z "$s" ] && continue
[ "$s" = map ] && { ./rig.sh on $t | tail -1; ../studio/_solo.sh 2>&1 | grep готово; continue; }
[ "$s" = new ] && { ../studio/_solo.sh 2>&1 | grep готово; continue; }
echo "== $s $x: $(timeout 90 python shoot.py $s rec $t L $w $x 2>&1 | tail -1)"; done < "$1"; date +%H:%M:%S; echo КОНЕЦ
