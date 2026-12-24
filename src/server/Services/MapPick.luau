-- Выбор карты и погоды на матч. Можно задать заранее атрибутами workspace: map, weather, mapSeed.
-- map: winter, desert, forest, city. weather: clear, night, fog, wet (зимой снегопад, в лесу дождь, в пустыне песчаная буря)
local Map = require(game:GetService("ReplicatedStorage").Shared.Map)
local Pick = { order = 5 }

function Pick.start()
	local rng = Random.new()
	if not workspace:GetAttribute("mapSeed") then workspace:SetAttribute("mapSeed", 1) end
	if not workspace:GetAttribute("weather") then
		local w = { "clear", "clear", "night", "fog", "wet" }
		workspace:SetAttribute("weather", w[rng:NextInteger(1, #w)])
	end
	local kind = workspace:GetAttribute("map")
	if not table.find(Map.Kinds, kind) then kind = Map.Ready[rng:NextInteger(1, #Map.Ready)] end
	Map.load(kind, workspace:GetAttribute("mapSeed") :: any)
	workspace:SetAttribute("map", kind) -- последним: игрок ждёт именно его

	for _, n in { "Земля", "Дорога" } do local o = workspace:FindFirstChild(n) if o then o:Destroy() end end
	-- ровная опора под местом появления, пока у игрока не достроилась земля
	local p = Instance.new("Part")
	p.Name = "Опора" p.Anchored = true p.Transparency = 1 p.CanQuery = false p.CanTouch = false
	p.Size = Vector3.new(60, 4, 60) p.Position = Map.Spawn - Vector3.new(0, 6.6, 0) p.Parent = workspace
	local s = workspace:FindFirstChild("Появление")
	if not s then
		s = Instance.new("SpawnLocation")
		s.Name = "Появление" s.Anchored = true s.Size = Vector3.new(8, 0.4, 8) s.Transparency = 1 s.CanCollide = false s.Duration = 0 s.Neutral = true
		s.Parent = workspace
	end
	(s :: any).Position = Map.Spawn - Vector3.new(0, 3.8, 0)
	for _, plr in game.Players:GetPlayers() do if plr.Character then plr.Character:PivotTo(CFrame.new(Map.Spawn)) end end
end

return Pick
