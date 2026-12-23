-- Экран загрузки доходит до конца и убирается
local g = game:GetService("Players").LocalPlayer.PlayerGui
print("загрузка убрана", g:FindFirstChild("Загрузка") == nil, "готово", workspace:GetAttribute("loaded"))
for _, q in g:GetChildren() do print(q.Name, #q:GetDescendants()) end
