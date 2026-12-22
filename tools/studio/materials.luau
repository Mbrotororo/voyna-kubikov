-- Материалы «собрано из кубиков» (art/tex, рисует tools/gen/cubes_tex.py). Запускать в Edit, хранятся в месте.
-- Cube10: кубик 10 см (техника и оружие крупное), Cube1: кубик 1 стад (дома), Cube3: 3 см (оружие в руках)
local MS = game:GetService("MaterialService")
for _, d in MS:GetChildren() do if d.Name:sub(1, 4) == "Cube" then d:Destroy() end end
for name, cell in { Cube10 = 0.357, Cube1 = 1, Cube3 = 0.107 } do
	local v = Instance.new("MaterialVariant")
	v.Name = name v.BaseMaterial = Enum.Material.SmoothPlastic v.MaterialPattern = Enum.MaterialPattern.Regular
	v.StudsPerTile = cell * 8
	v.ColorMap = "rbxassetid://92430572832231" v.NormalMap = "rbxassetid://100944815565843" v.RoughnessMap = "rbxassetid://111340740289289"
	v.Parent = MS
end
local t = workspace:FindFirstChild("тест") if t then t:Destroy() end
return "ok"
