--!strict
-- Запуск у игрока. Этот файл не правим: каждый модуль из Controllers с функцией start запускается сам, по порядку order.
-- Ошибка в одном модуле не останавливает остальные.
local list = {}
local ctl = script.Parent:WaitForChild("Controllers")
game:GetService("ReplicatedStorage"):WaitForChild("Shared")
for _, m in ctl:GetChildren() do
	if not m:IsA("ModuleScript") then continue end
	local ok, r = xpcall(require, function(e) warn("[" .. m.Name .. "] не загрузился: " .. tostring(e)) end, m)
	if ok and type(r) == "table" and type(r.start) == "function" then table.insert(list, { name = m.Name, m = r, order = r.order or 100 }) end
end
table.sort(list, function(a, b) return a.order == b.order and a.name < b.name or a.order < b.order end)
for _, it in list do
	xpcall(it.m.start, function(e) warn("[" .. it.name .. "] " .. tostring(e) .. "\n" .. debug.traceback()) end)
end
workspace:SetAttribute("ready", true)
