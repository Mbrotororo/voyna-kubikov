-- Client: список блоков машины для съёмки иконок в Blender. Атрибуты DumpId (имя) и DumpAt (с какого блока)
local MW
local T = game.ReplicatedStorage.MachineTest
local q = T:Invoke("dump", game.ReplicatedStorage:GetAttribute("DumpId"))
if not q then return "нет" end
local o = {}
local from = game.ReplicatedStorage:GetAttribute("DumpAt") or 1
for i = from, math.min(#q, from + 449) do table.insert(o, q[i]) end
return #q .. "\n" .. table.concat(o, "\n")
