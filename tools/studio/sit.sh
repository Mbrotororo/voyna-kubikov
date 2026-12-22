#!/bin/bash
# sit.sh номер [out.jpg] [команды Lua у игрока] — сесть в машину с этим номером (1 Т-90М … 7) и снять экран. Номер 0: выйти
cd "$(dirname "$0")"
cat > _sit.luau <<L
local D = game.ServerStorage.MachineDev
local p = game.Players:GetPlayers()[1]
if p.Character:GetAttribute("In") then D:Invoke("leave") task.wait(0.6) end
if $1 > 0 then
	p.Character:PivotTo(D:Invoke("state", $1).cf * CFrame.new(0, 3, 14)) task.wait(0.3)
	D:Invoke("enter", $1) task.wait(1)
end
return tostring(p.Character:GetAttribute("In"))
L
./lua.sh "$PWD/_sit.luau" Server; rm _sit.luau
if [ -n "$3" ]; then printf 'local T = game.ReplicatedStorage.MachineTest\n%s\ntask.wait(0.7) return "ok"' "$3" > _sit2.luau; ./lua.sh "$PWD/_sit2.luau" Client; rm _sit2.luau; fi
[ -n "$2" ] && ./cap.sh "$2"
