--!native
-- Деревья, камни и кактусы. Каждая клетка карты по формуле знает, что на ней растёт, поэтому лес ничего не весит.
-- Хранятся только сломанные: Props.Broken[ключ] = true.
local Ground = require(script.Parent.Ground)
local Vox = require(script.Parent.Vox)
local MH = require(script.Parent.MapHomes)
local Props = {}

local CELL = 36
Props.CELL = CELL
Props.Broken = {} :: { [number]: boolean }
local hash, noise, abs, floor = Vox.hash, math.noise, math.abs, math.floor

-- r, h: ствол для пуль и машин, hp: сколько держит, mat: что отвечает World.ray, n: вариантов модели, c: где в модели корень
export type Kind = { r: number, h: number, hp: number, mat: string, n: number, c: number, leaf: Color3, wood: Color3 }
local C = Color3.fromRGB
-- чем рассыпается: листва и ствол
local DUST = {
	fir = { C(48, 86, 54), C(92, 70, 52) }, snowfir = { C(206, 220, 228), C(70, 100, 78) }, pine = { C(62, 96, 56), C(150, 98, 64) },
	birch = { C(128, 158, 66), C(214, 210, 200) }, oak = { C(86, 116, 48), C(92, 70, 52) }, palm = { C(112, 140, 66), C(148, 118, 84) },
	cactus = { C(90, 100, 70), C(100, 110, 78) }, dead = { C(92, 70, 52), C(112, 96, 80) }, rock = { C(132, 130, 126), C(112, 112, 110) }, redrock = { C(190, 128, 88), C(170, 110, 74) },
}
Props.Kinds = {} :: { [string]: Kind }
function Props.learn() -- ещё раз, когда к картам присоединился город (MapHomes.join)
	for k, q in MH.Nat do
		if Props.Kinds[k] then continue end
		local d = DUST[k] or q.mat == "wood" and DUST.oak or { C(150, 152, 154), C(92, 95, 98) }
		Props.Kinds[k] = { r = q.r, h = q.h, hp = q.hp, mat = q.mat, n = q.n, c = q.c, leaf = d[1], wood = d[2] }
	end
end
Props.learn()
Props.city = nil :: any -- на карте city: (ix, iz) -> что стоит в клетке, от City.luau

-- насколько густо растёт в точке, 0..1
function Props.density(x: number, z: number): number
	local n = noise(x / 900, z / 900, 77.7)
	local k = Ground.kind
	if k == "city" then return Ground.free(x, z, 60) and 0.3 + 0.4 * n or 0 end -- рощи на холмах за городом
	if k == "forest" then
		if noise(x / 260, z / 260, 31.3) > 0.3 then return 0.1 end -- поляны
		return n > -0.24 and 0.78 + 0.5 * noise(x / 130, z / 130, 57.1) or 0.12 -- то чаща, то просветы
	end
	if k == "winter" then return n > 0 and 0.62 + 0.5 * noise(x / 130, z / 130, 57.1) or 0.05 end
	return abs(x - Ground.river(z)) < 300 and 0.24 or 0.07
end
-- из каких деревьев лес вокруг точки: для куртин вдали
Props.Mix = {
	snow = { "snowfir", "snowfir", "snowfir", "snowfir", "dead" }, birch = { "birch", "birch", "fir" }, pine = { "pine", "pine", "fir" },
	mixed = { "fir", "oak", "fir", "birch", "pine", "oak" }, palm = { "palm", "palm", "palm", "dead" }, dry = { "cactus", "dead", "cactus" },
} :: { [string]: { string } }
function Props.mix(x: number, z: number): string?
	if Ground.kind == "winter" then return "snow" end
	if Ground.kind == "forest" or Ground.kind == "city" then
		local w = noise(x / 520, z / 520, 12.9)
		return w > 0.18 and "birch" or w < -0.18 and "pine" or "mixed"
	end
	return abs(x - Ground.river(z)) < 300 and "palm" or "dry"
end

function Props.key(ix: number, iz: number): number return (ix + 512) * 1024 + iz + 512 end

export type Prop = { key: number, kind: string, var: number, x: number, y: number, z: number, s: number, rot: number }
function Props.at(ix: number, iz: number): Prop?
	local key = (ix + 512) * 1024 + iz + 512
	if Props.Broken[key] then return nil end
	if Props.city then return Props.city(ix, iz, key) end
	local x = (ix + 0.15 + 0.7 * hash(ix, 1, iz, 7)) * CELL
	local z = (iz + 0.15 + 0.7 * hash(ix, 2, iz, 7)) * CELL
	if hash(ix, 3, iz, 7) > Props.density(x, z) or not Ground.free(x, z, 14) then return nil end
	local y = Ground.height(x, z)
	if Ground.kind ~= "desert" and y < Ground.LEVEL + 1.5 then return nil end
	-- на обрыве не растёт
	if abs(Ground.height(x + 6, z) - y) > 7 or abs(Ground.height(x, z + 6) - y) > 7 then return nil end
	local q = hash(ix, 4, iz, 7)
	local kind
	if Ground.kind == "winter" then kind = q < 0.84 and "snowfir" or q < 0.92 and "dead" or "rock"
	elseif Ground.kind == "forest" then
		local w = noise(x / 520, z / 520, 12.9) -- берёзовая роща, сосновый бор или смешанный лес
		if q > 0.93 then kind = "rock" elseif q > 0.9 then kind = "dead"
		elseif w > 0.18 then kind = q < 0.62 and "birch" or "fir"
		elseif w < -0.18 then kind = q < 0.7 and "pine" or "fir"
		else kind = q < 0.44 and "fir" or q < 0.72 and "oak" or q < 0.82 and "birch" or "pine" end
	elseif abs(x - Ground.river(z)) < 300 then kind = q < 0.6 and "palm" or q < 0.8 and "redrock" or "cactus"
	else kind = q < 0.42 and "cactus" or q < 0.56 and "dead" or "redrock" end
	return { key = key, kind = kind, var = floor(hash(ix, 8, iz, 7) * 0.999 * Props.Kinds[kind].n), x = x, y = y - 0.4, z = z, s = 0.78 + 0.5 * hash(ix, 5, iz, 7), rot = hash(ix, 6, iz, 7) * 6.283 }
end

function Props.fromKey(key: number): Prop?
	return Props.at(key // 1024 - 512, key % 1024 - 512)
end

-- всё, что растёт в прямоугольнике
function Props.each(x0: number, z0: number, x1: number, z1: number, f: (Prop) -> ())
	for ix = math.floor(x0 / CELL), math.ceil(x1 / CELL) - 1 do
		for iz = math.floor(z0 / CELL), math.ceil(z1 / CELL) - 1 do
			local p = Props.at(ix, iz)
			if p and p.x >= x0 and p.x < x1 and p.z >= z0 and p.z < z1 then f(p) end
		end
	end
end

return Props
