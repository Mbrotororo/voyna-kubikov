--!strict
-- Кто с кем сталкивается: глыбы не толкают игроков, мелкие кубики не толкают никого.
local Phys = game:GetService("PhysicsService")
local Bodies = { order = 1 }

function Bodies.start()
	for _, g in { "Chip", "Chunk", "Body" } do Phys:RegisterCollisionGroup(g) end
	Phys:CollisionGroupSetCollidable("Chip", "Chip", false)
	Phys:CollisionGroupSetCollidable("Chip", "Chunk", false)
	Phys:CollisionGroupSetCollidable("Chip", "Body", false)
	Phys:CollisionGroupSetCollidable("Chunk", "Body", false)

	local function dress(ch: Model)
		for _, d in ch:GetDescendants() do if d:IsA("BasePart") then d.CollisionGroup = "Body" end end
		ch.DescendantAdded:Connect(function(d) if d:IsA("BasePart") then d.CollisionGroup = "Body" end end)
	end
	game.Players.PlayerAdded:Connect(function(p) p.CharacterAdded:Connect(dress) end)
	for _, p in game.Players:GetPlayers() do
		p.CharacterAdded:Connect(dress)
		if p.Character then dress(p.Character) end
	end
end

return Bodies
