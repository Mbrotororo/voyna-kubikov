#!/bin/bash
# takes.sh список: снять дубли подряд. Строка: сцена секунд ждать [ПЕРЕМЕННАЯ=…]
cd "$(dirname "$0")"; export PYTHONUTF8=1
while read -r s t w x; do [ -z "$s" ] && continue; [ "$s" = new ] && { ../studio/_solo.sh 2>&1 | grep готово; continue; }; echo "== $s $x: $(timeout 90 python shoot.py $s rec $t P $w $x 2>&1 | tail -1)"; done < "$1"; date +%H:%M:%S; echo КОНЕЦ
