-- Накладки листвы, дальнего леса и дорог: в игре SurfaceAppearance из залитой картинки не создать, поэтому заготовки лежат в месте.
-- Карту шершавости не ставить: с ней листва против солнца белеет (проверено дважды).
-- Запустить один раз в режиме правки после смены картинок (src/shared/MapArt.luau): ReplicatedStorage.MapSkins
local RS = game:GetService("ReplicatedStorage")
local A = require(RS.Shared.MapArt:Clone())
local old = RS:FindFirstChild("MapSkins") if old then old:Destroy() end
local f = Instance.new("Folder") f.Name = "MapSkins"
local n = 0
for _, name in { "leaves", "far", "road_desert", "road_winter", "road_forest" } do
	local s = Instance.new("SurfaceAppearance") s.Name = name
	s.ColorMap = A[name]
	s.AlphaMode = Enum.AlphaMode.Transparency
	s.Parent = f
	n += 1
end
f.Parent = RS
return "готово: накладок " .. n
