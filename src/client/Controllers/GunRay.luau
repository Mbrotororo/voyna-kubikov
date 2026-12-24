--!native
-- Лучи по данным мира друга: дома, кучи, деревья и земля на любом расстоянии. Точные стенки для лучей Roblox стоят только рядом с игроком,
-- поэтому пули, снаряды, прицелы и техника спрашивают здесь. Ответ похож на RaycastResult: Position, Normal, Distance, Material, id (0 земля, -1 дерево, больше нуля дом).
local RS = game:GetService("ReplicatedStorage")
local Vox = require(RS.Shared.Vox)
local Ground = require(RS.Shared.Ground)
local Grid = require(RS.Shared.MapGrid)
local Props = require(RS.Shared.MapProps)
local Map = require(RS.Shared.Map)
local View = require(script.Parent.VoxView) :: any
local Hall = require(RS.Shared.HallPlan) :: any
local Ray = { order = 7 } -- раньше земли карты (8): под залом надо успеть выровнять место
local V, floor, abs, sqrt, min, max = Vector3.new, math.floor, math.abs, math.sqrt, math.min, math.max
-- материал и цвет крошки для каждого вещества карты (имена из Vox.Mat и MapProps)
local MAT, TINT = {}, {}
for id, q in {
	glass = { "Glass", 190, 206, 214 }, metal = { "Metal", 120, 122, 126 }, roof = { "Slate", 118, 104, 96 }, wood = { "Wood", 134, 100, 70 },
	log = { "Wood", 122, 90, 62 }, door = { "Wood", 116, 84, 58 }, floor = { "WoodPlanks", 140, 106, 74 }, trim = { "Wood", 150, 140, 124 },
	brick = { "Brick", 150, 92, 74 }, brick2 = { "Brick", 166, 146, 120 }, concrete = { "Concrete", 150, 148, 142 }, plaster = { "Concrete", 196, 188, 172 },
	rubble = { "Rock", 132, 126, 118 }, stone = { "Rock", 134, 132, 128 }, rock = { "Rock", 134, 132, 128 }, clay = { "Sandstone", 186, 152, 110 },
	snow = { "Snow", 236, 240, 246 }, hay = { "Grass", 190, 164, 96 }, leaf = { "Grass", 86, 104, 58 }, cloth = { "Fabric", 170, 160, 140 },
	lampR = { "Glass", 220, 120, 110 }, lampY = { "Glass", 230, 210, 140 }, lampB = { "Glass", 130, 170, 220 }, ground = { "Ground", 112, 98, 78 },
} :: { [string]: any } do MAT[id] = (Enum.Material :: any)[q[1]] TINT[id] = Color3.fromRGB(q[2], q[3], q[4]) end

local grid = Grid.new()
local heaps: { [number]: boolean } = {}
-- постройки карты стоят на месте, кучи обломков появляются по ходу боя
local function refresh()
	for id, o in View.Objs do
		if id >= Map.FirstFree and not heaps[id] then heaps[id] = true grid:add(id, o.at.X, o.at.Z, o.at.X + o.size.X, o.at.Z + o.size.Z) end
	end
	for id in heaps do if not View.Objs[id] then heaps[id] = nil grid:remove(id) end end
end
function Ray.near(x0: number, z0: number, x1: number, z1: number): { any }
	local l = {}
	for _, id in grid:near(x0, z0, x1, z1) do local o = View.Objs[id] if o then table.insert(l, o) end end
	return l
end

-- земля под лучом: шаг тем крупнее, чем выше он идёт
-- ещё отдаёт участок пути, где до земли ближе 100 стадов: только там луч может встретить лес
local HIGH = 100
local function soil(from: Vector3, dir: Vector3, dist: number): (number?, number?, number?)
	local t, prev = 0, 0
	local first: number?, last: number? = nil, nil
	local H = Ground.height
	while true do
		local x, y, z = from.X + dir.X * t, from.Y + dir.Y * t, from.Z + dir.Z * t
		local gap = y - H(x, z)
		if gap <= HIGH then first, last = first or prev, nil elseif first and not last then last = t end
		if gap <= 0 then
			local free = -Ground.cave(x, y, z)
			if free > 0 then prev = t t += math.clamp(free * 0.8, 0.7, 10) if prev >= dist then return nil, first, dist end t = min(t, dist) continue end
			if t == 0 then return nil, 0, dist end -- начало уже под землёй: луч выпустили из неровности рельефа
			local a, b = prev, t
			for _ = 1, 12 do
				local m = (a + b) / 2
				local q = from + dir * m
				if q.Y > H(q.X, q.Z) or Ground.cave(q.X, q.Y, q.Z) < 0 then a = m else b = m end
			end
			return b, first, b
		end
		if t >= dist or gap > 700 and dir.Y >= 0 then return nil, first, last or dist end
		prev = t
		t = min(t + math.clamp(gap * 0.4, 1.5, 60), dist)
	end
end
Ray.soil = soil

-- в какую грань кубика вошёл луч
local function face(p: Vector3, dir: Vector3): Vector3
	local q = p + dir * 0.02
	local a, b, c = q.X - floor(q.X) - 0.5, q.Y - floor(q.Y) - 0.5, q.Z - floor(q.Z) - 0.5
	-- только те грани, что смотрят навстречу лучу
	local ka, kb, kc = a * dir.X < 0 and abs(a) or -1, b * dir.Y < 0 and abs(b) or -1, c * dir.Z < 0 and abs(c) or -1
	if ka >= kb and ka >= kc and ka > 0 then return V(dir.X > 0 and -1 or 1, 0, 0) end
	if kb >= kc and kb > 0 then return V(0, dir.Y > 0 and -1 or 1, 0) end
	if kc > 0 then return V(0, 0, dir.Z > 0 and -1 or 1) end
	return -dir
end

export type Hit = { Position: Vector3, Normal: Vector3, Distance: number, Material: Enum.Material, Color: Color3, id: number, mat: string, world: boolean }
local function pack(from: Vector3, dir: Vector3, d: number, n: Vector3, id: number, mat: string): Hit
	return { Position = from + dir * d, Normal = n, Distance = d, Material = MAT[mat] or Enum.Material.Concrete, Color = TINT[mat] or Color3.fromRGB(160, 152, 142), id = id, mat = mat, world = true }
end
-- from, dir (длина 1), dist. bare: без деревьев и камней, air: без земли
function Ray.cast(from: Vector3, dir: Vector3, dist: number, bare: boolean?, air: boolean?): Hit?
	if dist <= 0 or dir ~= dir then return nil end
	local best, id, mat, norm = dist, nil :: number?, "", dir
	local s, low, high = nil, 0, dist
	if not air then s, low, high = soil(from, dir, dist) end
	if s then best, id, mat = s, 0, "ground" end
	local seen = {}
	Grid.walk(from.X, from.Z, dir.X, dir.Z, best, Grid.CELL, function(ix, iz, out)
		local bin = grid.bins[(ix + 1024) * 2048 + iz + 1024]
		if bin then
			for oid in bin do
				if seen[oid] then continue end
				seen[oid] = true
				local o = View.Objs[oid]
				if not o then continue end
				local l = from - o.at
				local a, c = 0, best
				local S = o.size
				if abs(dir.X) < 1e-9 then if l.X < 0 or l.X > S.X then continue end else local u, w = -l.X / dir.X, (S.X - l.X) / dir.X a, c = max(a, min(u, w)), min(c, max(u, w)) end
				if abs(dir.Y) < 1e-9 then if l.Y < 0 or l.Y > S.Y then continue end else local u, w = -l.Y / dir.Y, (S.Y - l.Y) / dir.Y a, c = max(a, min(u, w)), min(c, max(u, w)) end
				if abs(dir.Z) < 1e-9 then if l.Z < 0 or l.Z > S.Z then continue end else local u, w = -l.Z / dir.Z, (S.Z - l.Z) / dir.Z a, c = max(a, min(u, w)), min(c, max(u, w)) end
				if a > c then continue end
				local d, m = Vox.ray(View.body(o), l.X, l.Y, l.Z, dir.X, dir.Y, dir.Z, best)
				if d and d < best then best, id, mat, norm = d, oid, Vox.Mat[m % 64].id, face(l + dir * d, dir) end
			end
		end
		return best < out
	end)
	local flat = sqrt(dir.X * dir.X + dir.Z * dir.Z)
	if not bare and flat > 1e-4 and low then
		local x0, z0 = from.X + dir.X * low, from.Z + dir.Z * low
		Grid.walk(x0, z0, dir.X, dir.Z, min(best, 2600, high :: number) - low, Props.CELL, function(ix, iz, out)
			out += low :: number
			local p = Props.at(ix, iz)
			if p then
				local k = Props.Kinds[p.kind]
				local rx, rz = p.x - from.X, p.z - from.Z
				local along = (rx * dir.X + rz * dir.Z) / (flat * flat)
				local off = abs(rx * dir.Z - rz * dir.X) / flat
				local rad = k.r * p.s
				if off < rad and along > 0 then
					local d = along - sqrt(rad * rad - off * off) / flat
					local y = from.Y + dir.Y * d
					if d > 0 and d < best and y > p.y and y < p.y + k.h * p.s then
						best, id, mat = d, -1, k.mat
						local at = from + dir * d
						norm = V(at.X - p.x, 0, at.Z - p.z).Unit
					end
				end
			end
			return best < out
		end)
	end
	if not id then return nil end
	if id == 0 then local p = from + dir * best norm = Ground.normal(p.X, p.Z) end
	return pack(from, dir, best, norm, id, mat)
end

-- сначала вещи Roblox (бойцы, стены баз, рельеф рядом), потом данные мира. Что ближе, то и ответ
local skips: { Instance } = {}
function Ray.skip(): { Instance } -- это считается по данным, лучам Roblox не нужно
	if #skips < 2 then skips = {} for _, n in { "Кубики", "Карта" } do local f = workspace:FindFirstChild(n) if f then table.insert(skips, f) end end end
	return skips
end
-- один список пропуска у многих пуль: параметры луча собираем раз, список после этого не меняют
local made: { [any]: RaycastParams } = setmetatable({}, { __mode = "k" }) :: any
local count = 0
function Ray.any(from: Vector3, way: Vector3, skip: { Instance }): any
	local own = Ray.skip()
	if #own ~= count then count = #own table.clear(made) end
	local rp = made[skip]
	if not rp then
		local l = table.clone(skip)
		for _, f in own do table.insert(l, f) end
		rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Exclude rp.FilterDescendantsInstances = l
		made[skip] = rp
	end
	local r = workspace:Raycast(from, way, rp)
	local len = way.Magnitude
	if len < 1e-6 then return r end
	return Ray.cast(from, way / len, r and r.Distance or len) or r
end

function Ray.hit(from: Vector3, way: Vector3, bare: boolean?, air: boolean?): Hit?
	local len = way.Magnitude
	return len > 1e-6 and Ray.cast(from, way / len, len, bare, air) or nil
end

-- ---------- для техники ----------
-- верх твёрдого под точкой не выше y: обломки, пол, мост. Ничего нет: nil
function Ray.top(x: number, z: number, y: number, deep: number): number?
	local best = nil
	for _, o in Ray.near(x, z, x, z) do
		local a, s = o.at, o.size
		if x < a.X or z < a.Z or x >= a.X + s.X or z >= a.Z + s.Z or y < a.Y or y - deep > a.Y + s.Y then continue end
		local b = View.body(o)
		local vx, vz = floor(x - a.X), floor(z - a.Z)
		local open = y >= a.Y + s.Y -- начали внутри стены: она не ступенька, ищем под ней
		for vy = min(floor(y - a.Y), s.Y - 1), max(floor(y - deep - a.Y), 0), -1 do
			if Vox.get(b, vx, vy, vz) == 0 then open = true
			elseif open then local h = a.Y + vy + 1 if not best or h > best then best = h end break end
		end
	end
	return best
end
-- упёрлась ли коробка в дом: первое занятое место, ближнее к середине, и номер дома
function Ray.box(cf: CFrame, size: Vector3): (Vector3?, any?)
	local r = size.Magnitude / 2
	local list = Ray.near(cf.X - r, cf.Z - r, cf.X + r, cf.Z + r)
	if #list == 0 then return nil, nil end
	local nx, ny, nz = max(1, math.ceil(size.X)), max(1, math.ceil(size.Y)), max(1, math.ceil(size.Z))
	local best, bd, who = nil, 1e9, nil
	for _, o in list do
		local a, s = o.at, o.size
		if cf.X + r < a.X or cf.X - r > a.X + s.X or cf.Z + r < a.Z or cf.Z - r > a.Z + s.Z or cf.Y + r < a.Y or cf.Y - r > a.Y + s.Y then continue end
		local b = View.body(o)
		for i = 0, nx - 1 do for j = 0, ny - 1 do for k = 0, nz - 1 do
			local l = V((i + 0.5) / nx - 0.5, (j + 0.5) / ny - 0.5, (k + 0.5) / nz - 0.5) * size
			local p = cf * l
			local q = p - a
			if q.X < 0 or q.Y < 0 or q.Z < 0 or q.X >= s.X or q.Y >= s.Y or q.Z >= s.Z then continue end
			if Vox.get(b, floor(q.X), floor(q.Y), floor(q.Z)) ~= 0 then
				local d = abs(l.X)
				if d < bd then best, bd, who = p, d, o end
			end
		end end end
	end
	return best, who
end
-- стволы и камни в коробке: ближайший { x, z, толщина, дерево ли }
function Ray.trunk(cf: CFrame, size: Vector3): any
	local r = max(size.X, size.Z) / 2 + 3
	local got = nil
	Props.each(cf.X - r, cf.Z - r, cf.X + r, cf.Z + r, function(p)
		local k = Props.Kinds[p.kind]
		local l = cf:PointToObjectSpace(V(p.x, cf.Y, p.z))
		local w = k.r * p.s
		if abs(l.X) > size.X / 2 + w or abs(l.Z) > size.Z / 2 + w or cf.Y - size.Y / 2 > p.y + k.h * p.s or cf.Y + size.Y / 2 < p.y then return end
		if not got or w * 2 > got.wide then got = { at = V(p.x, p.y, p.z), wide = w * 2, wood = k.mat == "wood" } end
	end)
	return got
end

function Ray.start()
	Map.ready()
	-- зал и ангар стоят за краем карты, горы там выше пола: иначе карта «спасала» бы людей из-под земли наверх
	Ground.pad(Hall.at.X, Hall.at.Z - 1500, 900, 2600, 250, 0)
	task.spawn(function()
		if Map.kind == "winter" then MAT.ground, TINT.ground = MAT.snow, TINT.snow elseif Map.kind == "desert" then MAT.ground, TINT.ground = Enum.Material.Sand, Color3.fromRGB(206, 176, 124) elseif Map.kind == "city" then MAT.ground, TINT.ground = Enum.Material.Concrete, Color3.fromRGB(120, 118, 114) end
		for _, it in Map.Items do grid:add(it.id, it.at.X, it.at.Z, it.at.X + it.size.X, it.at.Z + it.size.Z) end
		while true do refresh() task.wait(0.5) end
	end)
end
return Ray
