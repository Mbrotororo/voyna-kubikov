#!/bin/bash
# blast.sh r burn "x,y,z x,y,z ..." [пауза] — удары через сервер
cd "$(dirname "$0")"
pts=$(for p in $3; do echo -n "{$p},"; done)
echo "local out={} for _,p in {$pts} do local n,ms=game.ServerStorage.DevCmd:Invoke('blast',Vector3.new(p[1],p[2],p[3]),$1,$2) table.insert(out,n..' за '..math.floor(ms*10)/10 ..'мс') task.wait(${4:-0.15}) end return table.concat(out,', ')" > _b.luau
T=20 ./lua.sh _b.luau Server | tail -1
