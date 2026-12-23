-- Edit: номера только что ввезённых моделей: имя|номер|размер. Дальше tools/machines/parts.py
local o = {}
for _, d in workspace:GetDescendants() do if d:IsA("MeshPart") and d.Name:match("^%w+_%w+_%d+$") then table.insert(o, string.format("%s|%s|%.4f|%.4f|%.4f", d.Name, d.MeshId, d.Size.X, d.Size.Y, d.Size.Z)) end end
return table.concat(o, "\n")
