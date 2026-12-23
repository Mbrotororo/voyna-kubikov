#!/bin/bash
# gunlock.sh оружие номер_цели секунд: взять переносную ракету и пустить по цели
cd "$(dirname "$0")"; echo "workspace:SetAttribute('gg','$1') workspace:SetAttribute('gt',$2) workspace:SetAttribute('gw',$3) return 1" > _q2.luau; ./lua.sh _q2.luau Client >/dev/null
[ -n "$4" ] && (sleep $4; ./cap.sh "$5" >/dev/null) &
./lua.sh t_lock.luau Client; wait
