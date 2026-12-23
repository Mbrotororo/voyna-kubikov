-- Базы: постройки стоят, круг появления, стоянка, стены держат луч, техника команды на месте.
local SSS, RS, Pl = game:GetService("ServerScriptService"), game:GetService("ReplicatedStorage"), game:GetService("Players")
local Base, Machine, Go = require(SSS.Services.Base), require(SSS.Services.Machine), require(SSS.Services.ShopGo)
local p = Pl:GetPlayers()[1]
step(1)
print("включены", Base.On, "сторона", p:GetAttribute("Side"), "боец", p.Character:GetPivot().Position, "техника", #Machine.All)
local b = workspace["База"]
print("кусков", #b.red:GetChildren(), #b.blue:GetChildren(), "коробок", #b["Твёрдое"]:GetChildren())
local n = 0 for _, m in Machine.All do n += 1 if n > 7 then print(m.kind, m.side, m.cf.Position, m.cf.LookVector) end end
player("Второй", 2) step(1)
print("второй", Pl:GetPlayers()[2]:GetAttribute("Side"), Pl:GetPlayers()[2].Character:GetPivot().Position)
for _, s in { "red", "blue" } do print(s, "стоянка", Base.spot(s).Position, "вперёд", Base.spot(s).LookVector) end
print("в стену", Machine.march(Vector3.new(-520, 5, 0) + Vector3.new(100, 0, 100), Vector3.xAxis, 300))
print("в ворота", Machine.march(Vector3.new(-420, 5, 0), Vector3.xAxis, 200))
print("ангар", Go.hangar(p, true), p.Character:GetPivot().Position) print("в бой", Go.hangar(p, false), p.Character:GetPivot().Position)
