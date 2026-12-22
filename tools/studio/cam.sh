#!/bin/bash
# cam.sh ox oy oz tx ty tz — камера для кадров; cam.sh off — вернуть
cd "$(dirname "$0")"
if [ "$1" = off ]; then echo 'workspace:SetAttribute("devPos",nil) return "cam off"' > _cam.luau
else echo "workspace:SetAttribute('devPos',Vector3.new($1,$2,$3)) workspace:SetAttribute('devLook',Vector3.new($4,$5,$6)) return 'cam'" > _cam.luau; fi
T=8 ./lua.sh _cam.luau Client | tail -1
