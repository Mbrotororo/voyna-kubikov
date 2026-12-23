--!strict
-- Правило ракеты «Гроза»: ближе 150 метров к любой базе бить нельзя. Одинаково на сервере и на экране наводки.
local RS = game:GetService("ReplicatedStorage")
local Map = require(RS.Shared.Map) :: any
local M = 3.57
local Groza = { FAR = 150 * M, X = 405, Z = 430 } -- X, Z: половина базы от её середины
-- точка удара слишком близко к базе?
function Groza.near(at: Vector3): boolean
	for _, b in Map.Bases or {} do
		local dx = math.max(math.abs(at.X - b.at.X) - Groza.X, 0)
		local dz = math.max(math.abs(at.Z - b.at.Z) - Groza.Z, 0)
		if dx * dx + dz * dz < Groza.FAR * Groza.FAR then return true end
	end
	return false
end
return Groza
