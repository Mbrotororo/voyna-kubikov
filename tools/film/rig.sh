#!/bin/bash
# rig.sh [on|off] [карта]: положить съёмочные модули в открытое место (в файл игры и в репозиторий они не входят) или убрать
cd "$(dirname "$0")/../studio"; ./st.sh start_stop_play '{"is_start":false}' >/dev/null; sleep 0.5
python - "$1" "$2" <<'P'
import sys,json,subprocess,os
on=sys.argv[1]!="off";m=sys.argv[2] if len(sys.argv)>2 else ""
a=open("../film/FilmRig.luau",encoding="utf-8").read();b=open("../film/FilmHost.luau",encoding="utf-8").read()
code='''local C=game.StarterPlayer.StarterPlayerScripts.Controllers local S=game.ServerScriptService
for _,q in {C:FindFirstChild("FilmRig"),S:FindFirstChild("FilmHost")} do q:Destroy() end
'''
if on: code+='local r=Instance.new("ModuleScript") r.Name="FilmRig" r.Source=[=====['+a+']=====] r.Parent=C local h=Instance.new("Script") h.Name="FilmHost" h.Source=[=====['+b+']=====] h.Parent=S\n'
if m: code+='workspace:SetAttribute("map","%s") workspace:SetAttribute("weather","clear")\n'%m
code+='return "ok "..tostring(workspace:GetAttribute("map"))'
open("_rig.luau","w",encoding="utf-8").write(code)
P
./lua.sh _rig.luau Edit | tail -1
