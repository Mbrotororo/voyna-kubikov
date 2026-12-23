#!/bin/bash
# art.sh вид выстрелов метров ждать [секунда файл]...: сесть в артиллерию и ударить по карте
cd "$(dirname "$0")"
echo "workspace:SetAttribute('tk','$1') workspace:SetAttribute('tn',$2) workspace:SetAttribute('td',$3) workspace:SetAttribute('tw',$4) return 1" > _q2.luau; ./lua.sh _q2.luau Client >/dev/null
shift 4; while [ -n "$1" ]; do (sleep $1; ./cap.sh "$2" >/dev/null) & shift 2; done
./lua.sh t_art.luau Client; wait
