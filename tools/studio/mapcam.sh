#!/bin/bash
# mapcam.sh ox up oz tx up tz: камера над землёй карты (up: высота над рельефом)
cd "$(dirname "$0")"
echo "local G=require(game.ReplicatedStorage.Shared.Ground) require(game.ReplicatedStorage.Shared.Map).ready() workspace:SetAttribute('devPos',Vector3.new($1,G.height($1,$3)+$2,$3)) workspace:SetAttribute('devLook',Vector3.new($4,G.height($4,$6)+$5,$6)) return G.height($1,$3)" > _mc.luau
T=12 ./lua.sh _mc.luau Client | tail -1
