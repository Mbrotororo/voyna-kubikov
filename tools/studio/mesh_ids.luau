-- Edit: номера только что ввезённых моделей: имя|номер|размер. Дальше tools/machines/parts.py
local o = {}
for _, d in workspace:GetDescendants() do local nm = d:IsA("MeshPart") and (d.Parent.Name:match("^%w+_%w+_%d+$") or d.Name:match("^%w+_%w+_%d+$")) if nm then table.insert(o, string.format("%s|%s|%.4f|%.4f|%.4f", nm, d.MeshId, d.Size.X, d.Size.Y, d.Size.Z)) end end
return table.concat(o, "\n")
