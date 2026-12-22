#!/bin/bash
# show.sh T90M [out.jpg]: собрать машину в Edit и снять с четырёх сторон. Код берётся из src после sync
cd "$(dirname "$0")"; python sync.py | grep -v "^synced 0"
cat > _show.luau <<L
local S = game.ReplicatedStorage.Shared:Clone() S.Name = "tmp" S.Parent = game.ServerStorage
local V = game.StarterPlayer.StarterPlayerScripts.Controllers.MachineView:Clone() V.Parent = S
game.StarterPlayer.StarterPlayerScripts.Controllers.MachineSkin:Clone().Parent = S
local t0 = os.clock()
local ok, r = pcall(function()
	local f = workspace:FindFirstChild("Показ") or Instance.new("Folder") f.Name = "Показ" f.Parent = workspace f:ClearAllChildren()
	local spec = require(S:FindFirstChild("$1", true))()
	local t1 = os.clock()
	local View = require(V)
	local m = View.build(spec)
	m.model.Parent = workspace View.place(m, CFrame.new(0, 200.02, 0)) m.model.Parent = f
	local t2 = os.clock()
	$HIT
	local t3 = os.clock()
	local g = Instance.new("Part") g.Anchored = true g.Size = Vector3.new(160, 1, 160) g.Position = Vector3.new(0, 199.5, 0) g.Color = Color3.fromRGB(150, 146, 138) g.Material = Enum.Material.Concrete g.Parent = f
	local n = 0 for _, p in spec.parts do n += p.b.n end
	return "кубиков " .. n .. ", блоков " .. m.count .. ", чертёж " .. math.floor((t1 - t0) * 1000) .. " мс, сборка " .. math.floor((t2 - t1) * 1000) .. " мс, пробоины " .. math.floor((t3 - t2) * 1000) .. " мс"
end)
S:Destroy()
return tostring(r)
L
T=20 ./lua.sh _show.luau Edit | tail -3; sleep 0.8
d=${D:-31}; a=$(python -c "d=$d;print(d*0.72,204.5+d*0.12,-d*0.85)"); b=$(python -c "d=$d;print(-d*0.8,206+d*0.2,d*0.8)")
./shot.sh ../../shots/m1.jpg $a 0 203.4 -1 >/dev/null; ./shot.sh ../../shots/m2.jpg $b 0 203 0 >/dev/null
./shot.sh ../../shots/m3.jpg -$d 204 0 0 203.6 0 >/dev/null; ./shot.sh ../../shots/m4.jpg 0.1 $(python -c "print(200+$d*1.25)") -1 0 200 0 >/dev/null
python sheet.py ${2:-../../shots/m.jpg} ../../shots/m{1,2,3,4}.jpg
