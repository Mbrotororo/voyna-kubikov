-- Client: список блоков дома для картинок в Blender. Атрибуты DumpId (номер тела) и DumpAt
local RS = game.ReplicatedStorage
local id, from = RS:GetAttribute("DumpId"), RS:GetAttribute("DumpAt") or 1
local at = nil
for _, q in require(RS.Shared.Map).Items do if tostring(q.id) == id then at = q.at end end
local l = {}
for _, p in workspace["Кубики"][id]:GetDescendants() do if p:IsA("BasePart") then table.insert(l, p) end end
local o = {}
for i = from, math.min(#l, from + 399) do
	local p = l[i]
	local sh = p:IsA("Part") and p.Shape.Name:sub(1, 2) or p.ClassName:sub(1, 2)
	local x, y, z, a, b, c, d, e, f, g, h, k = (p.CFrame - at):GetComponents()
	table.insert(o, string.format("%s %s %.4g %.4g %.4g %.5g %.5g %.5g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %s %s %g", "house", sh, p.Size.X, p.Size.Y, p.Size.Z, x, y, z, a, b, c, d, e, f, g, h, k, p.Color:ToHex(), p.Material.Name, p.Transparency))
end
return #l .. "\n" .. table.concat(o, "\n")
