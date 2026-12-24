-- Четыре карты 5 на 5 км: winter (горы и деревня под Новый год), desert (город с ангарами, каньоны), forest (глухой лес с хижинами), city (современный мегаполис, план в City.luau).
-- Map.load(kind, seed) вызывается один раз на сервере и у игрока и у обоих даёт одно и то же.
-- Map.Items: постройки, которые можно сломать. Map.Decor: крепь туннелей, лестницы, вещи в пещерах (не ломается).
local Ground = require(script.Parent.Ground)
local Homes = require(script.Parent.MapHomes)
local Props = require(script.Parent.MapProps)
local City = require(script.Parent.City)
local Map = {}

-- var: какой из вариантов модели
export type Item = { id: number, kind: string, seed: number, var: number, rot: number, at: Vector3, size: Vector3 }
Map.Items = {} :: { Item }
Map.Decor = {} :: { { kind: string, var: number, cf: CFrame, lamp: boolean? } }
Map.FirstFree = 100000 -- отсюда идут номера куч обломков
Map.Spawn = Vector3.new(0, 104, 0)
Map.Points = {} :: { [string]: Vector3 } -- A, B, C и center: места под захват
Map.Base = {} :: { [string]: CFrame } -- red, blue: ровное пустое место 400 на 300 под базу с кругом появления, перед смотрит в -Z
Map.Bases = {} :: { [string]: any } -- red, blue: at, runway { from, to }, park, spawns (25 мест пехоты), stalls (10 стоянок техники)
Map.Hangars = {} :: { CFrame } -- места под самолёты в городских ангарах: середина пола, нос смотрит в ворота
Map.Nests = {} :: { Vector3 } -- укрытия и места засад в лесу (пригодятся ботам)
Map.Mouths = {} :: { Vector3 } -- входы в пещеры
Map.kind = nil :: string?
Map.Kinds = { "winter", "desert", "forest", "city" }
Map.Ready = { "winter", "desert", "forest" } -- из них карта выпадает сама. Город ещё строится, его открывает только атрибут map
Map.white = false

local V = Vector3.new
local floor = math.floor

-- погреб хижины: дыра в полу в координатах постройки (x от и до, z середина) и какой это вариант модели
local CELLAR = { cabin = { 24, 38, 12.5, 3 }, clay = { 13, 27, 12, 4 } }

local function add(kind: string, seed: number, x: number, z: number, rot: number?, y: number?, var: number?): Item
	local r = (rot or 0) % 4
	local s = Homes.Size[kind]
	local w, d = s.X, s.Z
	if r % 2 == 1 then w, d = d, w end
	local at = V(floor(x - w / 2), y or floor(Ground.height(x, z)), floor(z - d / 2))
	local trap = CELLAR[kind] -- вариант с люком в погреб ставится только там, где есть ход
	local it: Item = { id = #Map.Items + 1, kind = kind, seed = seed, var = var or seed % (trap and trap[4] or Homes.Count[kind]), rot = r, at = at, size = V(w, s.Y, d) }
	table.insert(Map.Items, it)
	return it
end
-- точка постройки (в её собственных координатах от угла) на карте
local function spot(it: Item, x: number, y: number, z: number): Vector3
	local s = Homes.Size[it.kind]
	local W, D = s.X, s.Z
	if it.rot == 1 then x, z = D - z, x elseif it.rot == 2 then x, z = W - x, D - z elseif it.rot == 3 then x, z = z, W - x end
	return it.at + V(x, y, z)
end
Map.spot = spot

local function decor(kind: string, var: number, cf: CFrame, lamp: boolean?) table.insert(Map.Decor, { kind = kind, var = var, cf = cf, lamp = lamp }) end

-- дорога плавной дугой из точки в точку, с пологими подъёмами
local function path(ax: number, az: number, bx: number, bz: number, bend: number)
	local len = math.sqrt((bx - ax) ^ 2 + (bz - az) ^ 2)
	local n = math.max(1, math.ceil(len / 150))
	local ox, oz = -(bz - az) / len, (bx - ax) / len
	local P, Y = {}, {}
	for i = 0, n do
		local t = i / n
		local s = math.sin(t * math.pi) * bend + math.sin(t * math.pi * 3) * bend * 0.3
		local x, z = ax + (bx - ax) * t + ox * s, az + (bz - az) * t + oz * s
		P[i], Y[i] = { x, z }, math.max(Ground.height(x, z), Ground.LEVEL + 3)
	end
	for _ = 1, 14 do
		local q = table.clone(Y)
		for i = 1, n - 1 do q[i] = Y[i] * 0.4 + (Y[i - 1] + Y[i + 1]) * 0.3 end
		Y = q
	end
	for i = 1, n do Ground.addRoad(P[i - 1][1], P[i - 1][2], P[i][1], P[i][2], 18, nil, Y[i - 1], Y[i]) end
end

-- что строим на каждой карте
local SET = {
	winter = { homes = { "izba", "cabin", "izba", "house" }, fence = "fence", A = { "izba", "house" }, extra = "logs", hut = "cabin" },
	desert = { homes = { "clay" }, fence = "wall", A = { "clay" }, extra = "stall", hut = "clay" },
	forest = { homes = { "izba", "cabin", "barn" }, fence = "fence", A = { "cabin", "barn" }, extra = "logs", hut = "cabin" },
	city = {} :: any, -- мегаполис строит City.luau
}

-- ---------- под землёй ----------
local rng = Random.new(1)
-- ход по точкам: разбит на куски, слегка петляет. wood: с деревянной крепью
local function dig(list: { Vector3 }, r: number, h: number, rough: number, wood: boolean, lamps: number)
	local step, since = 0, lamps * 0.5
	for i = 2, #list do
		local a, b = list[i - 1], list[i]
		Ground.tunnel(a, b, r, h, rough)
		local len = (b - a).Magnitude
		local dir = (b - a).Unit
		while step < len do
			local p = a + dir * step
			since += 24
			local lamp = since >= lamps
			if lamp then since = 0 end
			local flat = V(dir.X, 0, dir.Z).Unit
			if wood or lamp then decor("frame", lamp and 1 or 0, CFrame.lookAt(p, p + flat), lamp) end
			step += 24
		end
		step -= len
	end
end
-- точки хода из a в b с изгибами, пол не выше крыши земли
local function wind(a: Vector3, b: Vector3, sway: number, cover: number): { Vector3 }
	local len = (b - a).Magnitude
	local n = math.max(2, math.ceil(len / 34))
	local side = V(-(b.Z - a.Z), 0, b.X - a.X).Unit
	local k = rng:NextNumber(0, 6.28)
	local P = {}
	for i = 0, n do
		local t = i / n
		local p = a:Lerp(b, t) + side * math.sin(t * math.pi) * sway * math.sin(k + t * 7)
		local top = Ground.height(p.X, p.Z) - cover
		local y = p.Y
		if i > 0 and i < n and y > top then y = math.max(top, Ground.LEVEL + 4) end
		P[i + 1] = V(p.X, y, p.Z)
	end
	for _ = 1, 3 do -- без резких ступеней
		for i = 2, n do P[i] = V(P[i].X, math.min(P[i].Y, (P[i - 1].Y + P[i + 1].Y) / 2 + 2), P[i].Z) end
	end
	return P
end
-- лестница из погреба. Отдаёт точку внизу
local function cellar(it: Item): Vector3
	local c = CELLAR[it.kind]
	local top, low = spot(it, c[1] - 1, 1, c[3]), spot(it, c[2] + 11, -18, c[3])
	Ground.tunnel(top, low, 5.2, 11.5, 0)
	local mid = spot(it, c[1] + 12, 0, c[3])
	decor("stairs", 0, CFrame.new(mid.X, it.at.Y - 20, mid.Z) * CFrame.Angles(0, -it.rot * math.pi / 2, 0))
	return low
end
-- откуда начинать ход из погреба к точке to: площадка перед ступенями и поворот вбок,
-- иначе ход к хижине, стоящей позади, упёрся бы в лестницу со спины
local function landing(it: Item, to: Vector3): { Vector3 }
	local c = CELLAR[it.kind]
	local x = c[2] + 19
	local l, r = spot(it, x, -18, c[3] - 17), spot(it, x, -18, c[3] + 17)
	local side = (l - to).Magnitude < (r - to).Magnitude and l or r
	return { spot(it, c[2] + 11, -18, c[3]), spot(it, x, -18, c[3]), side }
end
-- ход из погреба a: повороты у лестницы, потом извилисто до точки q
local function from(a: Item, q: Vector3, bend: number, step: number): { Vector3 }
	local L = landing(a, q)
	for i, p in wind(L[3], q, bend, step) do if i > 1 then table.insert(L, p) end end
	return L
end

-- катакомбы: залы под холмом, ходы между ними, несколько выходов на склоны и один в хижину
local function catacombs(cx: number, cz: number, n: number, hut: Item?)
	local rooms = {}
	local base = math.huge
	for i = 0, n - 1 do
		local a = i * 2.4 + rng:NextNumber(-0.3, 0.3)
		local d = i == 0 and 0 or 70 + 62 * math.sqrt(i)
		local x, z = cx + math.cos(a) * d, cz + math.sin(a) * d
		base = math.min(base, Ground.height(x, z))
		table.insert(rooms, { x = x, z = z, r = i == 0 and 34 or rng:NextInteger(17, 27), a = a, d = d })
	end
	base = math.max(base - 46, Ground.LEVEL + 5)
	for i, q in rooms do
		q.y = math.max(Ground.LEVEL + 5, base + rng:NextInteger(-7, 7))
		local p = V(q.x, q.y, q.z)
		q.p = p
		Ground.tunnel(p, p, q.r, i == 1 and 26 or rng:NextInteger(15, 20), 2.2)
		decor("cellar", i % Homes.Count.cellar, CFrame.new(p) * CFrame.Angles(0, rng:NextInteger(0, 3) * math.pi / 2, 0), true)
	end
	local used = {}
	local function join(i, j)
		local k = math.min(i, j) * 100 + math.max(i, j)
		if i == j or used[k] then return end
		used[k] = true
		dig(wind(rooms[i].p, rooms[j].p, 26, 18), 6.6, 11.5, 1.3, false, 58)
	end
	for i = 2, n do -- к ближайшему из прежних, плюс несколько колец
		local best, bd = 1, 1e9
		for j = 1, i - 1 do local d = (rooms[i].p - rooms[j].p).Magnitude if d < bd then best, bd = j, d end end
		join(i, best)
		if i % 3 == 0 then join(i, (i + 3) % n + 1) end
	end
	-- выходы: идём от крайнего зала наружу, пока ход не покажется на склоне
	local made = 0
	for i = n, 2, -1 do
		if made >= 4 then break end
		local q = rooms[i]
		for _, turn in { 0, 0.5, -0.5, 1, -1 } do
			local dir = V(math.cos(q.a + turn), 0, math.sin(q.a + turn))
			local s, out = q.r * 0.6, nil
			while s < 460 do
				local x, z = q.x + dir.X * s, q.z + dir.Z * s
				local y = q.y + math.max(0, s - 40) * 0.24
				if y > Ground.height(x, z) - 1 then out = V(x, y, z) break end
				s += 6
			end
			local bad = not out
			if out then
				if not Ground.free(out.X, out.Z, 30) then bad = true end
				for _, m in Map.Mouths do if (m - out).Magnitude < 190 then bad = true end end
			end
			if not bad and out then
				local from = q.p + dir * q.r * 0.6
				dig({ from, q.p + dir * 40, out, out + dir * 16 + V(0, 3, 0) }, 6.8, 12.5, 1.2, false, 70)
				-- крепь ставим там, где над сводом появляется небо
				local t = s
				while t > 40 and Ground.height(q.x + dir.X * t, q.z + dir.Z * t) - (q.y + math.max(0, t - 40) * 0.24) < 13 do t -= 2 end
				local g = V(q.x + dir.X * t, q.y + math.max(0, t - 40) * 0.24, q.z + dir.Z * t)
				decor("portal", made % 2, CFrame.lookAt(g, g + dir), true)
				table.insert(Ground.Quiet, { (g.X + out.X) / 2, (g.Z + out.Z) / 2, 34 })
				table.insert(Map.Mouths, out)
				made += 1
				break
			end
		end
	end
	if hut then
		local low = cellar(hut)
		local best, bd = 1, 1e9
		for j, q in rooms do local d = (q.p - low).Magnitude if d < bd then best, bd = j, d end end
		dig(from(hut, rooms[best].p, 20, 18), 5.6, 11, 0, true, 48)
	end
end

-- туннель между двумя хижинами
local function link(a: Item, b: Item)
	local p = cellar(a)
	cellar(b)
	local B = landing(b, p)
	local L = from(a, B[3], 40, 20)
	table.insert(L, B[2]) table.insert(L, B[1])
	dig(L, 5.6, 11, 0, true, 48)
end

-- ---------- базы с аэродромом ----------
local function bases()
	for _, sx in { -1, 1 } do
		local X = sx * 7400
		local lane = X + sx * 180
		Ground.addRoad(lane, -1310, lane, 1310, 65, "runway")
		Ground.addRoad(X - sx * 430, 0, lane, 0, 20)
		for _, z in { -620, -480, -340, 340, 480, 620 } do add("hangar", 0, X - sx * 10, z, sx > 0 and 1 or 3) end
		local side = sx < 0 and 0 or 1
		add("hq", side, X - sx * 230, 120, 2) add("hq", side + 2, X - sx * 230, -120)
		for i = 0, 3 do add("tank", i, X - sx * 250, 260 + i * 46) end
		for i = 0, 3 do add("supply", i, X - sx * (170 + i % 2 * 34), -230 - i // 2 * 30, i) end
		for _, z in { -420, 420 } do add("tower", 7, X - sx * 370, z) end
		for i = 0, 8 do for _, s in { -1, 1 } do add("wall", i, X - sx * 405, s * (58 + i * 41), 1) end end
		for _, s in { -1, 1 } do add("bags", 1, X - sx * 380, s * 52, sx > 0 and 3 or 1) end
		local y = Ground.height(X, 0)
		local spawns, stalls = {}, {}
		for i = 0, 4 do
			for j = 0, 4 do table.insert(spawns, V(X - sx * (210 + i * 9), y + 4, 26 + j * 9)) end
			for _, s in { -1, 1 } do table.insert(stalls, V(X - sx * 320, y, s * (90 + i * 40))) end
		end
		Map.Base[sx < 0 and "red" or "blue"] = CFrame.lookAlong(V(X - sx * 200, y, 1010), V(-sx, 0, 0))
		Map.Bases[sx < 0 and "red" or "blue"] = {
			at = V(X, y, 0), spawns = spawns, stalls = stalls, park = V(X - sx * 330, y, 0),
			runway = { from = V(lane, y, -1250), to = V(lane, y, 1250) },
		}
	end
end

function Map.load(kind: string, seed: number)
	if Map.kind then return end
	if not SET[kind] then kind = "winter" end
	Map.kind = kind
	Map.white = kind == "winter"
	table.clear(Map.Items) table.clear(Map.Decor)
	local own = table.find(Map.Kinds, kind) :: number -- у каждой карты свои горы и своя расстановка
	Ground.set(kind, seed + own * 23.7)
	rng = Random.new(seed * 31 + own)
	local S = SET[kind]
	if kind == "city" then
		Homes.join(script.Parent:WaitForChild("ArtCity"))
		Props.learn()
		Ground.City = City
		Props.city = function(ix, iz, key)
			local p = City.props(ix, iz, key, Props.Kinds)
			if p then p.y = Ground.height(p.x, p.z) - (p.kind == "oak" and 0.6 or 0) end
			return p
		end
		bases()
		for _, sx in { -1, 1 } do Ground.addRoad(sx * 6500, 0, sx * 6975, 0, 20) end
		City.plan(seed, add, Homes.Size, Homes.Count)
		for k, p in City.Point do local q = City.Blocks[p[1] * 64 + p[2]] Map.Points[k] = V(q.x + 184, Ground.height(q.x + 184, q.z + 184), q.z + 184) end
		Map.Points.center = V(0, Ground.height(0, 0), 0)
		Map.Spawn = V(42, Ground.height(42, 0) + 4, 0)
		return
	end

	-- ---------- ровные места ----------
	local function site(x, z, hx, hz, blend) return Ground.pad(x, z, hx, hz, blend) end
	local wild = kind == "forest" -- в лесу посреди карты не посёлок, а поляна лесника
	site(0, 0, wild and 130 or 330, wild and 120 or 330, 420)
	local P = { A = { -3300, -2500 }, B = { 3500, 2500 }, C = { -1300, 4000 } }
	for _, p in { P.A, P.B, P.C } do site(p[1], p[2], wild and 190 or 260, wild and 190 or 260, 380) end
	local hamlets = wild and { { 3500, -4700 }, { -4000, 5200 } } or { { -5200, 2700 }, { 5100, -2700 }, { 3500, -4700 }, { -4000, 5200 }, { -1500, -5600 } }
	for _, h in hamlets do site(h[1], h[2], 170, 130, 300) end
	for _, sx in { -1, 1 } do site(sx * 7400, 0, 430, 1430, 520) end
	local rx = floor(Ground.river(0))
	local deck = Ground.LEVEL - 5 + Homes.DECK
	for _, sx in { -1, 1 } do Ground.pad(rx + sx * 182, 0, 62, 26, 100, deck) end

	-- ---------- дороги ----------
	path(-6990, 0, -150, 0, 260)
	path(-150, 0, rx - 180, 0, 0)
	path(rx - 180, 0, rx + 300, 0, 0)
	path(rx + 300, 0, 6990, 0, -240)
	path(-330, 0, P.A[1], P.A[2], 180)
	path(-200, 0, P.C[1], P.C[2], -200)
	path(rx + 300, 0, P.B[1], P.B[2], 200)
	path(P.C[1], P.C[2], -4000, 5200, 120)
	path(rx + 300, 0, 3500, -4700, -220)
	if not wild then
		path(P.A[1], P.A[2], -1500, -5600, 200)
		path(-4900, 180, -5200, 2700, 160)
		path(3500, -4700, 5100, -2700, 120)
	end

	-- ---------- посёлок: пары рядов домов лицом к улице ----------
	local function town(cx, cz, cols, rows, kinds, keep: ((number, number) -> boolean)?)
		for r = 1, rows do
			for c = 1, cols do
				local x = cx + (c - (cols + 1) / 2) * 92 + rng:NextInteger(-7, 7)
				local z = cz + (r - (rows + 1) / 2) * 104 + rng:NextInteger(-5, 5)
				local k = kinds[rng:NextInteger(1, #kinds)]
				local s = rng:NextInteger(1, 9999)
				local skip = rng:NextNumber() < 0.1
				local back = r % 2 == 1 and -1 or 1
				if skip or (keep and not keep(x - cx, z - cz)) or Ground.roadGap(x, z) < 28 then continue end
				add(k, s, x, z, r % 2 == 1 and 0 or 2)
				if s % 3 ~= 0 and Ground.roadGap(x, z + back * 41) > 24 then add(S.fence, s, x, z + back * 41) end
				if s % 5 == 0 and Ground.roadGap(x + 44, z) > 14 then add(S.extra, s, x + 45, z, 1) end
			end
		end
	end
	local function plaza(hx, hz) return function(dx, dz) return math.abs(dx) > hx or math.abs(dz) > hz end end

	-- ---------- середина карты ----------
	if kind == "winter" then
		town(0, 0, 6, 6, S.homes, function(dx, dz) return not (math.abs(dx) < 150 and dz > 0 and dz < 190) end)
		add("nytree", 1, 0, 105)
		for i = 0, 7 do -- ярмарка вокруг ёлки
			local a = i / 8 * math.pi * 2 + 0.39
			add("stall", i, math.cos(a) * 78, 112 + math.sin(a) * 58, math.sin(a) > 0 and 0 or 2)
		end
		for i, p in { { -60, 66 }, { 60, 66 }, { -120, 100 }, { 120, 100 } } do add("snowman", i, p[1], p[2]) end
		for i, p in { { -20, 74 }, { 22, 72 }, { -36, 96 }, { 37, 98 }, { 8, 66 }, { -8, 140 }, { 24, 138 } } do add("gift", i, p[1], p[2]) end
		for i = -3, 3 do add("garland", i + 4, i * 84, 0, 1) end
		add("well", 1, -128, 150)
	elseif kind == "desert" then
		-- город: рынок на площади, вокруг кварталы, на восточной окраине ангары под самолёты
		town(-46, 0, 5, 6, S.homes, function(dx, dz) return not (math.abs(dx + 46) < 150 and dz > 0 and dz < 170) end)
		for i = 0, 3 do for j = 0, 2 do add("stall", i * 2 + j * 7 + 1, -84 + i * 46, 52 + j * 40, j % 2 * 2) end end -- рынок
		add("watertower", 1, 118, 150) add("well", 1, -112, 100)
		for i = 0, 3 do add("bags", i, -230 + i * 130, -40, 2) end
		for i = -2, 2 do
			if i == 0 then continue end
			local h = add("hangar", math.abs(i), 268, i * 104 + (i > 0 and -20 or 20), 1)
			local c = spot(h, 42, 1, 39)
			table.insert(Map.Hangars, CFrame.lookAt(c, spot(h, 42, 1, 0)))
		end
		for i = 0, 2 do add("tank", i, 306, -30 + i * 30) end
		add("tower", 1, 190, -300) add("tower", 1, 190, 300)
		for i = 0, 3 do add("ruin", i, -300 + (i % 2) * 12, -290 + i * 190) end
	else
		-- кордон лесника: пара изб, вышка, колодец, привал
		add("izba", 2, -62, -70, 0) add("cabin", 1, 58, -72, 0) add("barn", 1, -74, 78, 2) add("tower", 1, 66, 60)
		add("well", 1, 0, -66) add("camp", 0, 10, 72) add("logs", 0, 112, -40, 1) add("fence", 2, -20, -108) add("fence", 2, 24, -108)
	end

	-- ---------- точки захвата ----------
	local a, b, c = P.A, P.B, P.C
	if wild then
		town(a[1], a[2], 3, 3, S.A, plaza(40, 40)) add("tower", 3, a[1] - 150, a[2] - 150) add("well", 1, a[1], a[2]) add("camp", 1, a[1] + 140, a[2] + 130)
	else
		town(a[1], a[2], 5, 4, S.A, plaza(60, 60)) add("tower", 3, a[1] - 215, a[2] - 215) add("well", 1, a[1], a[2])
	end
	if kind == "winter" then -- завод с трубами и лесопилка
		add("hall", 1, b[1] - 90, b[2] - 110) add("hall", 2, b[1] + 90, b[2] - 110, 2) add("hall", 3, b[1] + 130, b[2] + 100, 1)
		for i = 0, 2 do add("stack", i, b[1] - 150 + i * 40, b[2] - 190) end
		for i = 0, 3 do add("tank", i, b[1] - 170 + i * 44, b[2] + 190) end
		add("saw", 1, c[1] - 120, c[2] - 90) add("saw", 2, c[1] + 100, c[2] + 110, 2)
		for i = 0, 7 do add("logs", i, c[1] - 170 + i % 4 * 40, c[2] + 60 + i // 4 * 30) end
		for i = 0, 2 do add("izba", 40 + i, c[1] + 60 + i * 70, c[2] - 170) end
	elseif kind == "desert" then -- нефтяные вышки и сторожевой посёлок
		for i = 0, 5 do add("derrick", i, b[1] - 170 + i % 3 * 90, b[2] - 180 + i // 3 * 100) end
		for i = 0, 7 do add("tank", i, b[1] - 170 + i % 4 * 46, b[2] + 90 + i // 4 * 50) end
		add("hall", 1, b[1] + 160, b[2] + 120, 1) add("watertower", 2, b[1] + 180, b[2] - 60)
		town(c[1], c[2], 4, 4, S.homes, plaza(60, 60))
		add("tower", 5, c[1] - 215, c[2] - 215) add("tower", 6, c[1] + 215, c[2] + 215)
	else -- лесопилка и ферма
		add("saw", 1, b[1] - 100, b[2] - 80) add("saw", 2, b[1] + 90, b[2] + 90, 2)
		for i = 0, 11 do add("logs", i, b[1] - 150 + i % 4 * 40, b[2] + 50 + i // 4 * 30) end
		add("cabin", 1, b[1] + 90, b[2] - 100)
		for i = 0, 1 do add("barn", i, c[1] - 90 + i * 130, c[2] - 100) end
		add("watertower", 1, c[1] + 140, c[2] + 20) town(c[1], c[2] + 100, 2, 1, { "izba" })
	end

	-- ---------- хутора ----------
	for _, h in hamlets do town(h[1], h[2], 3, 2, S.homes) end

	-- ---------- мост ----------
	add("bridge", 0, rx, 0, 0, Ground.LEVEL - 5)

	bases()

	-- ---------- укрепления: доты и ежи у точек захвата, у моста и на въездах, склады, столбы вдоль дорог ----------
	-- вещь на ровном месте лицом (стороной -Z) в сторону dx, dz
	local function fort(what: string, v: number, x: number, z: number, dx: number, dz: number, gap: number): boolean
		x, z = floor(x), floor(z)
		if not Ground.free(x, z, gap) or Ground.height(x, z) < Ground.LEVEL + 6 then return false end
		local rot = math.abs(dx) > math.abs(dz) and (dx > 0 and 1 or 3) or (dz > 0 and 2 or 0)
		local s = Homes.Size[what]
		Ground.pad(x, z, s.X / 2 + 3, s.X / 2 + 3, 22)
		add(what, v, x, z, rot)
		return true
	end
	local function store(v: number, x: number, z: number) -- склад прямо в посёлке: лишь бы ничего не задеть
		if Ground.roadGap(x, z) < 16 then return end
		for _, it in Map.Items do
			if x + 18 > it.at.X and x - 18 < it.at.X + it.size.X and z + 18 > it.at.Z and z - 18 < it.at.Z + it.size.Z then return end
		end
		add("supply", v, x, z, v)
	end
	for i, p in { { a[1], a[2] }, { b[1], b[2] }, { c[1], c[2] }, { 0, 0 } } do
		local R = (wild and 210 or 290) + (i == 4 and (wild and -50 or 70) or 0)
		local n = 0
		for q = 0, 15 do -- доты по кругу, амбразурами наружу
			local an = q * 2.4 + i
			local dx, dz = math.cos(an), math.sin(an)
			if n < 3 and fort("bunker", q + i, p[1] + dx * R, p[2] + dz * R, dx, dz, 30) then n += 1 end
		end
		n = 0
		for q = 0, 17 do
			local an = q * 0.7 + i * 2
			local dx, dz = math.cos(an), math.sin(an)
			if n < 6 and fort("hedge", q, p[1] + dx * (R + 62), p[2] + dz * (R + 62), dx, dz, 20) then n += 1 end
		end
		for q = 0, 6 do store(q + i, p[1] + math.cos(q * 0.9 + 0.6) * (R - 58), p[2] + math.sin(q * 0.9 + 0.6) * (R - 58)) end
	end
	for _, sx in { -1, 1 } do for _, sz in { -1, 1 } do fort("bunker", sx + sz + 2, rx + sx * 235, sz * 78, 0, -sz, 20) fort("hedge", sz + 1, rx + sx * 290, sz * 50, sx, 0, 8) end end
	for _, r in table.clone(Ground.Roads) do -- столбы: через кусок дороги, с одной стороны
		if r.look then continue end
		local len = math.sqrt(r.l2)
		if len < 100 then continue end
		local ux, uz = r.dx / len, r.dz / len
		local x, z = r.ax + r.dx / 2 - uz * (r.half + 11), r.az + r.dz / 2 + ux * (r.half + 11)
		if Ground.free(x, z, 6) and Ground.height(x, z) > Ground.LEVEL + 6 then add("pole", rng:NextInteger(1, 5) == 1 and 1 or 0, x, z, math.abs(ux) > math.abs(uz) and 1 or 0) end
	end

	-- ---------- хижины, засидки и привалы по всей глуши ----------
	local taken = { { 0, 0, 560 }, { a[1], a[2], 480 }, { b[1], b[2], 480 }, { c[1], c[2], 480 } }
	for _, h in hamlets do table.insert(taken, { h[1], h[2], 380 }) end
	local function place(gap: number, steep: number, lim: number): (number?, number)
		for _ = 1, 60 do
			local x, z = rng:NextInteger(-lim, lim), rng:NextInteger(-lim, lim)
			if math.abs(x) > 6600 or not Ground.free(x, z, 60) then continue end
			local ok = true
			for _, t in taken do if (t[1] - x) ^ 2 + (t[2] - z) ^ 2 < (t[3] + gap) ^ 2 then ok = false break end end
			if not ok then continue end
			local h = Ground.height(x, z)
			if h < Ground.LEVEL + 14 then continue end
			local e = 26
			local sl = math.max(math.abs(Ground.height(x + e, z) - Ground.height(x - e, z)), math.abs(Ground.height(x, z + e) - Ground.height(x, z - e))) / (e * 2)
			if sl > steep then continue end
			table.insert(taken, { x, z, gap })
			return x, z
		end
		return nil, 0
	end
	local hut = S.hut
	local function cabin(x: number, z: number, var: number?): Item
		local rot = rng:NextInteger(0, 3)
		Ground.pad(x, z, 25, 25, 34)
		local it = add(hut, rng:NextInteger(1, 9999), x, z, rot, nil, var)
		local k = rng:NextInteger(1, 4)
		local q = spot(it, k % 2 == 0 and -14 or 60, 0, 22)
		if Ground.free(q.X, q.Z, 4) == false or true then
			if kind ~= "desert" then add(k == 1 and "logs" or k == 2 and "well" or "fence", k, q.X, q.Z, rot + 1)
			else add(k < 3 and "wall" or "well", k, q.X, q.Z, rot + 1) end
		end
		return it
	end
	for _ = 1, wild and 46 or 24 do
		local x, z = place(150, 0.42, 7600)
		if x then cabin(x, z) end
	end
	-- места для засад: окоп с мешками, вышка, привал, развалины
	for i = 1, wild and 44 or 26 do
		local x, z = place(120, 0.5, 7800)
		if not x then continue end
		local h = Ground.height(x, z)
		table.insert(Map.Nests, V(x, h, z))
		local t = i % 4
		if t == 0 then
			if i % 8 == 0 then -- дот на склоне, амбразурами вниз
				local dx, dz = Ground.height(x - 30, z) - Ground.height(x + 30, z), Ground.height(x, z - 30) - Ground.height(x, z + 30)
				fort("bunker", i // 8, x, z, dx, dz, 24)
			else Ground.pad(x, z, 14, 14, 24) add("tower", i, x, z) add("bags", i, x + 26, z + 10, 1) end
		elseif t == 1 or t == 2 then
			local d = rng:NextNumber(0, 6.28)
			local ux, uz = math.cos(d), math.sin(d)
			Ground.trench(x - ux * 34, z - uz * 34, x, z, 3, 6)
			Ground.trench(x, z, x + ux * 30 - uz * 12, z + uz * 30 + ux * 12, 3, 6)
			add("bags", i, x - uz * 16 + ux * 10, z + ux * 16 + uz * 10, math.abs(uz) > 0.7 and 1 or 0)
		else
			Ground.pad(x, z, 22, 20, 26)
			add(kind == "desert" and "ruin" or "camp", i, x, z, i)
		end
	end

	-- ---------- туннели и катакомбы ----------
	local trap = CELLAR[hut][4]
	-- самый высокий пологий холм подальше от дорог
	local function hill(): (number, number)
		local bx, bz, bh = 2600, -1500, -1
		for _ = 1, 260 do
			local x, z = rng:NextInteger(-5200, 5200), rng:NextInteger(-5200, 5200)
			if x * x + z * z < 1100 ^ 2 or not Ground.free(x, z, 170) then continue end
			local lo, sum, ok = 1e9, 0, true
			for q = 0, 7 do
				local h = Ground.height(x + math.cos(q * 0.785) * 170, z + math.sin(q * 0.785) * 170)
				lo = math.min(lo, h) sum += h
			end
			for _, t in taken do if (t[1] - x) ^ 2 + (t[2] - z) ^ 2 < (t[3] + 260) ^ 2 then ok = false break end end
			local mid = Ground.height(x, z)
			local score = math.min(lo - Ground.LEVEL, 60) * 2 + math.min(mid - sum / 8, 80) - math.max(mid - 300, 0) * 0.3
			if ok and lo > Ground.LEVEL + 34 and score > bh then bx, bz, bh = x, z, score end
		end
		table.insert(taken, { bx, bz, 420 })
		return bx, bz
	end
	for i = 1, wild and 2 or 1 do
		local hx, hz = hill()
		local home = nil
		for q = 0, 11 do -- хижина над катакомбами
			local an = q * 0.9 + i
			local x, z = hx + math.cos(an) * 200, hz + math.sin(an) * 200
			if Ground.free(x, z, 40) and Ground.height(x, z) > Ground.LEVEL + 34 then home = cabin(x, z, trap) break end
		end
		catacombs(hx, hz, i == 1 and 9 or 6, home)
	end
	for _ = 1, wild and 3 or 2 do -- пары хижин с тайным ходом
		local x, z = place(420, 0.4, 5600)
		if not x then continue end
		local d = rng:NextNumber(0, 6.28)
		for q = 0, 15 do
			local x2, z2 = x + math.cos(d + q * 0.4) * (300 + q * 9), z + math.sin(d + q * 0.4) * (300 + q * 9)
			local low = 1e9
			for t = 0, 1, 0.1 do low = math.min(low, Ground.height(x + (x2 - x) * t, z + (z2 - z) * t)) end
			if Ground.free(x2, z2, 50) and low > Ground.LEVEL + 32 then link(cabin(x, z, trap), cabin(x2, z2, trap)) break end
		end
	end

	for k, p in { A = a, B = b, C = c, center = { 0, 0 } } do Map.Points[k] = V(p[1], Ground.height(p[1], p[2]), p[2]) end
	Map.Spawn = V(42, Ground.height(42, 0) + 4, 0) -- между гирляндами
end

-- у игрока: дождаться, какую карту выбрал сервер
function Map.ready()
	while not workspace:GetAttribute("map") do task.wait() end
	Map.load(workspace:GetAttribute("map") :: any, workspace:GetAttribute("mapSeed") :: any or 1)
end

return Map
