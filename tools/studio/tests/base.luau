-- Базы на карте друга: разметка, появление, стоянка, полоса, техника команды на месте.
local SSS, RS, Pl = game:GetService("ServerScriptService"), game:GetService("ReplicatedStorage"), game:GetService("Players")
local Base, Machine, Go = require(SSS.Services.Base), require(SSS.Services.Machine), require(SSS.Services.ShopGo)
local p = Pl:GetPlayers()[1]
step(1)
print("включены", Base.On, "сторона", p:GetAttribute("Side"), "боец", p.Character:GetPivot().Position, "техника", #Machine.All)
local b = workspace["База"]
print("разметки", #b.red:GetChildren(), #b.blue:GetChildren())
local n = 0 for _, m in Machine.All do n += 1 if n > 7 then print(m.kind, m.side, m.cf.Position, m.cf.LookVector) end end
player("Второй", 2) step(1)
print("второй", Pl:GetPlayers()[2]:GetAttribute("Side"), Pl:GetPlayers()[2].Character:GetPivot().Position)
for _, s in { "red", "blue" } do for _, k in { "tank", "plane", "heli" } do local q = Base.spot(s, k) print(s, k, q.Position, "вперёд", q.LookVector) end print(s, "большой", Base.spot(s, "plane", true).Position) end
-- лучи по домам проверяются только в Studio: чертежи домов распаковывает EncodingService
print("ангар", Go.hangar(p, true), p.Character:GetPivot().Position) print("в бой", Go.hangar(p, false), p.Character:GetPivot().Position)
