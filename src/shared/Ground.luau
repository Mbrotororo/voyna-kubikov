--!strict
-- Высота земли в точке. Пока ровно: формулу карты пишет тот, кто делает карты.
-- На это опираются танки, самолёты и пули, поэтому имена функций не менять.
local Ground = {}

function Ground.height(x: number, z: number): number
	return 0
end

function Ground.normal(x: number, z: number): Vector3
	local e = 2
	local dx = Ground.height(x + e, z) - Ground.height(x - e, z)
	local dz = Ground.height(x, z + e) - Ground.height(x, z - e)
	return Vector3.new(-dx, 2 * e, -dz).Unit
end

return Ground
