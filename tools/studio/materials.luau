-- Материалы «собрано из кубиков» (art/tex, рисует tools/gen/cubes_tex.py). Запускать в Edit, хранятся в месте.
-- Cube10: кубик 10 см (техника и оружие крупное), Cube1: кубик 1 стад (дома), Cube3: 3 см (оружие в руках)
local MS = game:GetService("MaterialService")
-- [номера картинок, собрано tools/map/cubes.py ids
local SKIN = {
	planks = "rbxassetid://98394808999456",
	painted = "rbxassetid://112947255856209",
	shingle = "rbxassetid://108519238176729",
	brick = "rbxassetid://125498900089224",
	plaster = "rbxassetid://90302638086565",
	concrete = "rbxassetid://86857436058844",
	masonry = "rbxassetid://92902693065117",
	sheet = "rbxassetid://102805977522051",
	tile = "rbxassetid://123145501090496",
	log = "rbxassetid://71159993729216",
	fabric = "rbxassetid://70877122868486",
	metal = "rbxassetid://94632075791601",
}
local SEAM, DULL = "rbxassetid://128578732709656", "rbxassetid://96148167633923"
-- конец номеров]
for _, d in MS:GetChildren() do if d.Name:sub(1, 4) == "Cube" or d.Name:sub(1, 4) == "Vox_" then d:Destroy() end end
for name, cell in { Cube10 = 0.357, Cube1 = 1, Cube3 = 0.107 } do
	local v = Instance.new("MaterialVariant")
	v.Name = name v.BaseMaterial = Enum.Material.SmoothPlastic v.MaterialPattern = Enum.MaterialPattern.Regular
	v.StudsPerTile = cell * 8
	v.ColorMap = "rbxassetid://92430572832231" v.NormalMap = "rbxassetid://100944815565843" v.RoughnessMap = "rbxassetid://111340740289289"
	v.Parent = MS
end
-- обломки домов: рисунок стены и швы кубиков
for name, id in SKIN do
	local v = Instance.new("MaterialVariant")
	v.Name = "Vox_" .. name v.BaseMaterial = Enum.Material.Concrete v.MaterialPattern = Enum.MaterialPattern.Regular
	v.StudsPerTile = 32
	v.ColorMap = id v.NormalMap = SEAM v.RoughnessMap = DULL
	v.Parent = MS
end
local t = workspace:FindFirstChild("тест") if t then t:Destroy() end
return "ok"
