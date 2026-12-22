local S = game.ReplicatedStorage.Shared:Clone() S.Parent = game.ServerStorage
local Vox, Homes = require(S.Vox), require(S.Homes)
local b = Homes.house(1)
local out, d = {}, b.nz - 6
-- лестница первого этажа: x от 4+3, z у задней стены, y 2..14. Рубим вдоль стены и концы.
local big, n = 0, 0
for i = 0, 12 do
	n += 1
	local h = Vox.blast(b, 7 + i + 0.5, 2 + i + 0.2, b.nz - 5.6, 1.35, n)
	if h then for _, p in Vox.collapse(b, h.y0, h.y1) do big += p.body.n table.insert(out, n .. ": упало " .. p.body.n) end end
end
for _, q in { { 7.5, 2.5 }, { 19.5, 14.5 } } do for z = 0, 4 do
	n += 1
	local h = Vox.blast(b, q[1], q[2], b.nz - 9 + z, 1.35, n)
	if h then for _, p in Vox.collapse(b, h.y0, h.y1) do big += p.body.n table.insert(out, n .. ": упало " .. p.body.n) end end
end end
S:Destroy()
return "ударов " .. n .. ", всего упало кубиков лестницы " .. big .. " | " .. table.concat(out, ", ")