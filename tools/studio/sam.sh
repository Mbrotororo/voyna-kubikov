#!/bin/bash
# sam.sh вид номер_оружия [секунда_снимка файл]: сесть в установку, захватить кружащий самолёт и пустить
cd "$(dirname "$0")"; ./lua.sh t_enemy.luau Server >/dev/null
echo "workspace:SetAttribute('tk','$1') workspace:SetAttribute('tg',$2) return 1" > _q2.luau; ./lua.sh _q2.luau Client >/dev/null
[ -n "$3" ] && (sleep $3; ./cap.sh "$4" >/dev/null) &
./lua.sh t_sam.luau Client; wait
