--!native
-- Земля и растительность у игрока. Рядом настоящий рельеф Roblox с пещерами, дальше вся карта до края гладкими сетками,
-- тем крупнее, чем дальше. Деревья рядом настоящие модели, вдали их снимки на карточках.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Ground = require(RS.Shared.Ground)
local Map = require(RS.Shared.Map)
local Props = require(RS.Shared.MapProps)
local Vox = require(RS.Shared.Vox)
local MH = require(RS.Shared.MapHomes)
local View = require(script.Parent:WaitForChild("VoxView")) :: any
local Mesh = require(script.Parent:WaitForChild("MapMesh")) :: any
local CG = require(RS.Shared.CityGrid)
local Land = { order = 8 }
local town = false -- карта city: улицы и дворы рисует CityStreets, здесь земля под ними
-- точка внутри города, где сверху лежит плитка улицы или двора
local function paved(x: number, z: number): boolean return town and math.abs(x) < CG.EDGE and math.abs(z) < CG.EDGE and not CG.inBase(x, z) end

local V, V2, C, floor, sqrt = Vector3.new, Vector2.new, Color3.fromRGB, math.floor, math.sqrt
local TOP, LOW = 2048, 256 -- самый крупный и самый мелкий квадрат земли
local FINE = View.Phone and 260 or 420 -- ближе этого настоящий рельеф
local SPLIT = View.Phone and 0.8 or 1.2 -- во сколько сторон квадрата он делится
local home: Folder
local trees: { [number]: Instance } = {}
export type Tile = { key: string, x: number, z: number, s: number, fine: boolean, ready: boolean, parts: { Part }, meshes: { MeshPart }, plants: { [Instance]: number }, lo: number, hi: number, folder: Folder? }
local tiles: { [string]: Tile } = {}

-- ---------- запас плит ----------
local pool: { Part } = {}
local function take(): Part
	local p = table.remove(pool)
	if p then return p end
	p = Instance.new("Part")
	p.Anchored = true p.CanCollide = false p.CanTouch = false p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
	return p
end
local function give(p: Part)
	if #pool < 3000 then p.Parent = nil p.Transparency = 0 p.Reflectance = 0 table.insert(pool, p) else p:Destroy() end
end

local t0 = 0
local BUDGET = View.Phone and 0.003 or 0.005
local function breathe() if os.clock() - t0 > BUDGET then Run.Heartbeat:Wait() t0 = os.clock() end end

-- ---------- растительность ----------
local function plant(p, near: boolean): Model
	local k = Props.Kinds[p.kind]
	local m = Instance.new("Model")
	local cf = CFrame.new(p.x, p.y, p.z) * CFrame.Angles(0, p.rot, 0)
	local out: { BasePart } = {}
	Mesh.put(Mesh.whole(MH.name(p.kind, p.var, Map.white), false, breathe, true), cf * CFrame.new(-k.c * p.s, 0, -k.c * p.s), p.s, m, out, near)
	if near then -- ствол или камень, в который упираешься
		local w = Instance.new("Part")
		w.Anchored = true w.CanTouch = false w.Transparency = 1 w.CastShadow = false
		if k.mat == "wood" then w.Shape = Enum.PartType.Cylinder w.Size = V(k.h * p.s * 0.8, k.r * p.s * 2, k.r * p.s * 2) w.CFrame = cf * CFrame.new(0, k.h * p.s * 0.4, 0) * CFrame.Angles(0, 0, math.pi / 2)
		else w.Size = V(k.r * 2.3, k.h * 0.8, k.r * 1.8) * p.s w.CFrame = cf * CFrame.new(0, k.h * 0.36 * p.s, 0) end
		w.Parent = m
	end
	return m
end
function Land.fell(key: number)
	local m = trees[key]
	if m then trees[key] = nil m:Destroy() end
end

-- дальний лес: две скрещенные карточки со снимком дерева. Карточек всего несколько десятков, по карте стоят их копии.
-- Ближе по дереву на карточку, дальше куртинами 2 на 2 клетки, у горизонта 4 на 4
local FAR = { fir = 0, snowfir = 1, pine = 2, birch = 3, oak = 4, palm = 5, cactus = 6, dead = 7, lipa = 4, klen = 4, topol = 3 }
local UP, PLAIN = V(0, 1, 0), Color3.new(1, 1, 1)
type Card = { p: MeshPart, at: Vector3 }
local cards: { [string]: Card | false } = {}
-- list: { вид, x, z, размер, поворот }
local function card(key: string, list: { { any } }): Card?
	if cards[key] ~= nil then return cards[key] or nil end
	local P, N, Q, U, T = {}, {}, {}, {}, {}
	local sum = 0
	for i, e in list do
		local pic, size = FAR[e[1]], MH.Size[e[1]]
		local w, h = size.X * e[4] / 2, size.Y * e[4]
		sum += e[6]
		local u0, u1 = pic / 8 + 0.002, (pic + 1) / 8 - 0.002
		for q = 0, 1 do
			local a = e[5] + q * math.pi / 2
			local dx, dz = math.cos(a) * w, math.sin(a) * w
			local n = #P
			P[n + 1], P[n + 2], P[n + 3], P[n + 4] = V(e[2] - dx, 0, e[3] - dz), V(e[2] + dx, 0, e[3] + dz), V(e[2] + dx, h, e[3] + dz), V(e[2] - dx, h, e[3] - dz)
			for j = 1, 4 do N[n + j] = UP Q[n + j] = PLAIN end
			U[n + 1], U[n + 2], U[n + 3], U[n + 4] = V2(u0, 0.998), V2(u1, 0.998), V2(u1, 0.002), V2(u0, 0.002)
			local t = #T
			T[t + 1], T[t + 2], T[t + 3], T[t + 4], T[t + 5], T[t + 6] = n + 1, n + 2, n + 3, n + 1, n + 3, n + 4
		end
	end
	local m = Mesh.solid(P, N, Q, U, T, breathe)
	if not m then return nil end
	Mesh.foil(m, "far", sum / #list, breathe)
	m.CastShadow = false
	local c = { p = m, at = m.Position }
	cards[key] = c
	return c
end
local function stand(c: Card, x: number, y: number, z: number, rot: number, s: number, f: Instance): MeshPart
	local p = c.p:Clone()
	if s ~= 1 then p.Size *= s end
	p.CFrame = CFrame.new(x, y, z) * CFrame.Angles(0, rot, 0) * CFrame.new(c.at * s)
	p.Parent = f
	return p
end
-- куртина k на k клеток из деревьев одного леса
local function copse(mix: string, k: number, var: number): Card?
	local key = mix .. k .. var
	if cards[key] ~= nil then return cards[key] or nil end
	local list = {}
	local n = k == 2 and 5 or 13
	local R = k * Props.CELL * 0.52
	for i = 1, n do
		local a, r = i * 2.4 + var, R * sqrt((i - 0.5) / n)
		local h = Vox.hash(i, var, k, 5)
		local kinds = Props.Mix[mix]
		table.insert(list, { kinds[1 + floor(h * 0.999 * #kinds)], math.cos(a) * r, math.sin(a) * r, (k == 2 and 0.85 or 1.05) + 0.45 * Vox.hash(i, var, k, 6), h * 6.28, 0.74 + 0.36 * Vox.hash(i, var, k, 7) })
	end
	return card(key, list)
end
-- выжженные ядерной бомбой круги: дальних рощ там больше нет
local burnt: { { number } } = {}
local function bald(x: number, z: number): boolean
	for _, b in burnt do if (x - b[1]) ^ 2 + (z - b[2]) ^ 2 < b[3] ^ 2 then return true end end
	return false
end
local function woods(t: Tile, f: Instance)
	local x0, z0, s = t.x, t.z, t.s
	local cell = Props.CELL
	local city = paved(x0 + s / 2, z0 + s / 2)
	if s <= 512 or city and s <= 1024 then
		Props.each(x0, z0, x0 + s, z0 + s, function(p)
			breathe()
			local m: Instance
			if city and s > LOW and not FAR[p.kind] and (s > 512 or p.kind ~= "fonar" and p.kind ~= "fonarb") then return end -- скамейки и знаки издалека не видны
			if FAR[p.kind] then
				local v = p.key % 3
				local c = card(p.kind .. v, { { p.kind, 0, 0, 1, 0, 0.78 + 0.14 * v } })
				if not c then return end
				m = stand(c, p.x, p.y, p.z, p.rot, p.s, f)
			else
				m = plant(p, false)
				m.Parent = f
			end
			t.plants[m] = p.key
		end)
		return
	end
	local k = s <= 1024 and 2 or 4
	local step = cell * k
	for ix = floor(x0 / step), math.ceil((x0 + s) / step) - 1 do
		for iz = floor(z0 / step), math.ceil((z0 + s) / step) - 1 do
			local x, z = (ix + 0.5) * step, (iz + 0.5) * step
			breathe()
			if x < x0 or z < z0 or x >= x0 + s or z >= z0 + s then continue end
			local h1, h2 = Vox.hash(ix, 31, iz, 7), Vox.hash(ix, 32, iz, 7)
			if h1 > Props.density(x, z) * 1.25 or bald(x, z) or not Ground.free(x, z, step * 0.42) then continue end
			local mix = Props.mix(x, z)
			if not mix then continue end
			local y = Ground.height(x, z)
			local drop = math.max(math.abs(Ground.height(x + step * 0.4, z) - y), math.abs(Ground.height(x, z + step * 0.4) - y))
			if drop > step * 0.42 or (Ground.kind ~= "desert" and y < Ground.LEVEL + 3) then continue end
			local c = copse(mix, k, floor(h2 * 2.999))
			if c then stand(c, x, y - drop * 0.55 - 0.5, z, h1 * 40, 0.92 + 0.2 * h2, f) end
		end
	end
end

-- ---------- настоящий рельеф: квадрат 256 на 256, полосами ----------
local STEP = 4
local function voxels(x0: number, z0: number, nx: number, nz: number, over: number?): (number, number)
	local hs, mats = table.create(nx * nz), table.create(nx * nz)
	local lo, hi = math.huge, -math.huge
	local paint = Ground.Paint[Ground.kind]
	for i = 0, nx - 1 do
		local x = x0 + i * STEP + 2
		local before = Ground.height(x, z0 - 2)
		for j = 0, nz - 1 do
			local z = z0 + j * STEP + 2
			local h = Ground.height(x, z)
			local under = paved(x, z)
			if under then h -= 0.35 end -- плитка улицы лежит сверху
			local side = j > 0 and i > 0 and hs[(i - 1) * nz + j + 1] or h
			local slope = math.max(math.abs(h - before), math.abs(h - side)) / STEP
			before = h
			hs[i * nz + j + 1] = h
			local cover = Ground.cover(x, z, h, slope)
			if cover == "road" and not under then cover = "yard" end -- сам асфальт лежит полосой сверху, здесь обочина
			mats[i * nz + j + 1] = paint[cover][1]
			lo, hi = math.min(lo, h), math.max(hi, h)
		end
	end
	-- под этим куском пещера: столбики глубже, до её пола
	local dug: { any }? = nil
	for _, q in { { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } } do
		for _, c in Ground.cavesAt(x0 + q[1] * (nx * STEP - 1), z0 + q[2] * (nz * STEP - 1)) or {} do
			dug = dug or {}
			lo = math.min(lo, c.ay - 6, c.ay + c.dy - 6)
		end
	end
	lo, hi = floor((lo - 14) / STEP) * STEP, math.ceil((hi + 18 + (over or 0)) / STEP) * STEP -- over: на сколько выше была земля до большой воронки
	local wall = Ground.kind == "desert" and Enum.Material.Sandstone or Enum.Material.Rock
	local bed = Ground.kind == "desert" and Enum.Material.Ground or Ground.kind == "winter" and Enum.Material.Slate or Enum.Material.Mud
	local ny = (hi - lo) / STEP
	local M, O = table.create(nx), table.create(nx)
	local air = Enum.Material.Air
	for i = 1, nx do
		local mx, ox = table.create(ny), table.create(ny)
		for y = 1, ny do
			local my, oy = table.create(nz), table.create(nz)
			local b = lo + (y - 1) * STEP
			for j = 1, nz do
				local n = (i - 1) * nz + j
				local o = (hs[n] - 2 - b) / STEP -- Roblox рисует поверхность на полклетки выше заполнения
				if dug and o > 0.004 then
					local x, z = x0 + (i - 0.5) * STEP, z0 + (j - 0.5) * STEP
					local d = Ground.cave(x, b + 2, z)
					if d < 9 then
						o = math.min(o, d / STEP)
						if o > 0.004 then my[j] = (hs[n] - b > 7 or d < 1) and (Ground.cave(x, b + 5, z) < 0 and bed or wall) or mats[n] oy[j] = o > 1 and 1 or o else my[j] = air oy[j] = 0 end
						continue
					end
				end
				if o > 0.004 then my[j] = mats[n] oy[j] = o > 1 and 1 or o else my[j] = air oy[j] = 0 end
			end
			mx[y], ox[y] = my, oy
		end
		M[i], O[i] = mx, ox
		if dug then breathe() end
	end
	workspace.Terrain:WriteVoxels(Region3.new(V(x0, lo, z0), V(x0 + nx * STEP, hi, z0 + nz * STEP)), STEP, M, O)
	return lo, hi
end

-- ---------- плиты ----------
local function slab(p: Part, x: number, z: number, wx: number, wz: number, h: number, gx: number, gz: number, thick: number)
	local up = V(-gx, 1, -gz).Unit
	local right = V(1, gx, 0).Unit
	p.Size = V(wx * sqrt(1 + gx * gx), thick, wz * sqrt(1 + gz * gz))
	p.CFrame = CFrame.fromMatrix(V(x, h, z) - up * (thick / 2), right, up, right:Cross(up))
end

local function alive(t: Tile): boolean return tiles[t.key] == t end

local rough = true -- первая загрузка: вся карта крупными квадратами, без леса
-- краска квадрата земли, COAT на COAT точек. Проплешины, осыпи и песчаная рябь видны с самолёта чётко, а не пятнами на полсотни метров.
-- Границы пятен размыты на соседние точки: издалека земля переходит из одной в другую плавно
local COAT = 96
local WHITE = Color3.new(1, 1, 1)
local MILD = { bare = 0.45, gravel = 0.4, rock = 0.18, yard = 0.25, second = 0 } -- насколько пятно ближе к цвету основной земли
local function tint(t: Tile, hs: { number }, N: number, W: number, c: number): buffer
	local paint = Ground.Far[Ground.kind]
	local noise = math.noise
	local rgb: { [string]: { number } } = {}
	local base = paint.main[2]
	for k, q in paint do local w = q[2]:Lerp(base, MILD[k] or 0) rgb[k] = { w.R * 255, w.G * 255, w.B * 255 } end
	rgb.road = rgb.yard
	local dunes = Ground.kind == "desert" and t.s <= 256
	local s = t.s
	local px = s / (COAT - 1) -- стадов в точке
	local w = COAT + 2 -- по точке за краем, чтобы размытие на стыке квадратов совпало
	local R, G, B = table.create(w * w), table.create(w * w), table.create(w * w)
	local gx, gz, dent = {}, {}, {}
	for j = 0, N do for i = 0, N do
		local k = (j + 1) * W + i + 2
		gx[k], gz[k] = (hs[k + 1] - hs[k - 1]) / 2 / c, (hs[k + W] - hs[k - W]) / 2 / c
		dent[k] = math.clamp((hs[k] - (hs[k + 1] + hs[k - 1] + hs[k + W] + hs[k - W]) / 4) / c * 1.5, -0.24, 0.12)
	end end
	for y = 0, w - 1 do
		local fz = (y - 1) / (COAT - 1) * N
		local j = math.clamp(floor(fz), 0, N - 1)
		local v = fz - j
		local z = t.z + (y - 1) * px
		for x_ = 0, w - 1 do
			local fx = (x_ - 1) / (COAT - 1) * N
			local i = math.clamp(floor(fx), 0, N - 1)
			local u = fx - i
			local x = t.x + (x_ - 1) * px
			local k = (j + 1) * W + i + 2
			local a, d, e, f = (1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v
			local h = hs[k] * a + hs[k + 1] * d + hs[k + W] * e + hs[k + W + 1] * f
			local sx = gx[k] * a + gx[k + 1] * d + gx[k + W] * e + gx[k + W + 1] * f
			local sz = gz[k] * a + gz[k + 1] * d + gz[k + W] * e + gz[k + W + 1] * f
			local cover = Ground.cover(x, z, h, sqrt(sx * sx + sz * sz))
			if cover == "road" and s > 512 then cover = "main" end
			local l = 0.96 + dent[k] * a + dent[k + 1] * d + dent[k + W] * e + dent[k + W + 1] * f + 0.09 * noise(x / 83, z / 83, 4.4) + 0.08 * noise(x / (px * 3.1), z / (px * 3.1), 2.2) + 0.07 * noise(x / (px * 1.4), z / (px * 1.4), 7.7)
			if dunes and (cover == "main" or cover == "second") then l += 0.03 * math.sin((x * 0.8 + z * 0.6 + 42 * noise(x / 130, z / 130, 3.1)) / 3.4) end -- рябь на песке
			local q = rgb[cover]
			local n = y * w + x_ + 1
			R[n], G[n], B[n] = q[1] * l, q[2] * l, q[3] * l
		end
		breathe()
	end
	local b = buffer.create(COAT * COAT * 4)
	local function soft(q: { number }, n: number): number
		return math.clamp((q[n] * 4 + (q[n - 1] + q[n + 1] + q[n - w] + q[n + w]) * 2 + q[n - w - 1] + q[n - w + 1] + q[n + w - 1] + q[n + w + 1]) / 16, 0, 255) // 1
	end
	for y = 0, COAT - 1 do
		for x_ = 0, COAT - 1 do
			local n = (y + 1) * w + x_ + 2
			buffer.writeu32(b, (y * COAT + x_) * 4, soft(R, n) + soft(G, n) * 256 + soft(B, n) * 65536 + 4278190080)
		end
		if y % 4 == 3 then breathe() end
	end
	return b
end
-- гладкая земля одной сеткой с цветом в вершинах. Под ней невидимые плиты: в них попадают лучи прицела и дальномера
local function sheet(t: Tile, f: Folder): number
	local paint = Ground.Far[Ground.kind]
	local s = t.s
	local N = not Mesh.Free and (s == TOP and 6 or 8) or rough and 8 or s == TOP and 16 or 12 -- клеток по стороне
	local c = s / N
	local W = N + 3 -- по ряду за краем, чтобы свет на стыках совпадал
	local hs = table.create(W * W)
	for j = -1, N + 1 do for i = -1, N + 1 do hs[(j + 1) * W + i + 2] = Ground.height(t.x + i * c, t.z + j * c) end breathe() end
	if town then -- под городом сетка ниже улиц, у реки ниже её дна
		for j = -1, N + 1 do for i = -1, N + 1 do
			local x, z = t.x + i * c, t.z + j * c
			if not paved(x, z) then continue end
			local h = hs[(j + 1) * W + i + 2]
			for a = -1, 1 do for b = -1, 1 do h = math.min(h, Ground.height(x + a * c * 0.7, z + b * c * 0.7)) end end
			hs[(j + 1) * W + i + 2] = h - 3
		end end
	end
	local P, Nr, Q, U, T = {}, {}, {}, {}, {}
	local lo = math.huge
	local hidden = town and paved(t.x, t.z) and paved(t.x + s, t.z) and paved(t.x, t.z + s) and paved(t.x + s, t.z + s) and paved(t.x + s / 2, t.z + s / 2) -- целиком под плитками
	local coat = not rough and not hidden and not View.Phone and tint(t, hs, N, W, c) or nil
	local e0, e1 = 0.5 / COAT, (COAT - 1) / COAT / N -- края картинки ложатся ровно на края квадрата
	for j = 0, N do
		for i = 0, N do
			local k = (j + 1) * W + i + 2
			local h = hs[k]
			lo = math.min(lo, h)
			local gx, gz = (hs[k + 1] - hs[k - 1]) / 2 / c, (hs[k + W] - hs[k - W]) / 2 / c
			local x, z = t.x + i * c, t.z + j * c
			local cover = Ground.cover(x, z, h, sqrt(gx * gx + gz * gz))
			if cover == "road" then cover = s > 512 and "main" or "yard" end
			local col = paint[cover][2]
			-- ложбины темнее, гребни светлее: так рельеф читается издалека
			local dent = (h - (hs[k + 1] + hs[k - 1] + hs[k + W] + hs[k - W]) / 4) / c
			local v = 1 + math.clamp(dent * 1.5, -0.24, 0.12) + 0.09 * math.noise(x / 83, z / 83, 4.4)
			local sink = Ground.roadGap(x, z) < c * 0.8 and 1.2 + c * 0.05 or 0.6 -- не закрывать дорогу
			local n = #P + 1
			P[n], Nr[n] = V(x, h - sink, z), V(-gx, 1, -gz).Unit
			Q[n] = Color3.new(math.clamp(col.R * v, 0, 1), math.clamp(col.G * v, 0, 1), math.clamp(col.B * v, 0, 1))
			U[n] = V2(i * c / 22, j * c / 22)
			if coat then Q[n], U[n] = WHITE, V2(e0 + i * e1, e0 + j * e1) end
			if i < N and j < N then
				local a, b, d, e, q = n, n + 1, n + N + 1, n + N + 2, #T
				T[q + 1], T[q + 2], T[q + 3], T[q + 4], T[q + 5], T[q + 6] = a, d, b, b, d, e
			end
		end
		breathe()
	end
	-- юбка по краю закрывает щели между крупными и мелкими квадратами
	local deep = 6 + c * 0.5
	local function hem(first: number, step: number, flip: boolean)
		for i = 0, N do
			local g = first + i * step
			local n = #P + 1
			P[n], Nr[n], Q[n], U[n] = P[g] - V(0, deep, 0), Nr[g], Q[g], U[g]
			if i % 2 == 0 and i < N then -- низ юбки вдвое реже верха
				local a, m, b, d, e = g, g + step, g + step * 2, n, n + 2
				local q = #T
				for k, w in flip and { m, a, d, b, m, e, e, m, d } or { a, m, d, m, b, e, m, e, d } do T[q + k] = w end
			end
		end
	end
	hem(1, 1, false) hem(N * (N + 1) + 1, 1, true) hem(1, N + 1, true) hem(N + 1, N + 1, false)
	local m = Mesh.solid(P, Nr, Q, U, T, breathe)
	if m then
		m.Material = paint.main[1]
		m.CastShadow = false
		if coat and not Mesh.coat(m, COAT, COAT, coat) then m.Color = paint.main[2] end
		m.Parent = f
		table.insert(t.meshes, m)
	end
	if not rough or not m then -- нет памяти под сетку: земля из видимых плит
		local n = N // 2
		local g = 2
		c = s / n
		for j = 0, n - 1 do
			for i = 0, n - 1 do
				local k = (j * g + 1) * W + i * g + 2
				local h00, h10, h01, h11 = hs[k], hs[k + g], hs[k + g * W], hs[k + g * W + g]
				local p = take()
				slab(p, t.x + (i + 0.5) * c, t.z + (j + 0.5) * c, c * 1.03, c * 1.03, (h00 + h10 + h01 + h11) / 4 - 0.6, (h10 + h11 - h00 - h01) / 2 / c, (h01 + h11 - h00 - h10) / 2 / c, 12)
				p.Transparency = m and 1 or 0 p.CanQuery = true
				if not m then
					local cx, cz = t.x + (i + 0.5) * c, t.z + (j + 0.5) * c
					local q = paint[Ground.cover(cx, cz, Ground.height(cx, cz), 0)] or paint.main
					p.Material, p.Color = q[1], q[2]
				end
				p.Parent = f
				table.insert(t.parts, p)
			end
		end
	end
	return lo
end

local function grow(t: Tile)
	local s = t.s
	local f = Instance.new("Folder") f.Name = t.key
	t.folder = f
	local lo = math.huge
	if t.fine then
		local a, b = math.huge, -math.huge
		for i = 0, 7 do
			for j = 0, 3 do
				local l, h = voxels(t.x + i * 32, t.z + j * 64, 8, 16)
				a, b = math.min(a, l), math.max(b, h)
				t.lo, t.hi = a, b
				breathe()
				if not alive(t) then return end
			end
		end
		lo = a + 14
	else
		lo = sheet(t, f)
	end
	-- вода в лесу: мелкая, видна только там, где земля ниже
	if (Ground.kind == "forest" or town) and lo < Ground.LEVEL then
		local p = take()
		p.Size = V(s, 0.4, s) p.CFrame = CFrame.new(t.x + s / 2, Ground.LEVEL, t.z + s / 2)
		p.Material = Enum.Material.Glass p.Color = Color3.fromRGB(64, 118, 130) p.Transparency = 0.3 p.Reflectance = 0.12 p.CanQuery = false
		p.Parent = f
		table.insert(t.parts, p)
	end
	if rough then return end
	if t.fine then
		Props.each(t.x, t.z, t.x + s, t.z + s, function(p)
			local m = plant(p, true)
			m.Parent = f
			t.plants[m] = p.key
			breathe()
		end)
	else
		woods(t, f)
	end
end

-- убранное ломаем понемногу: каждый кадр не дольше полутора миллисекунд
local trash: { Instance } = {}
local function sweep()
	local at = os.clock()
	while #trash > 0 and os.clock() - at < 0.0015 do
		local f = trash[#trash]
		local list = f:GetChildren()
		if #list <= 8 then trash[#trash] = nil f:Destroy() continue end
		for i = 1, 8 do list[i]:Destroy() end
	end
end
local function clear(t: Tile)
	for _, p in t.parts do give(p) end
	t.parts = {}
	for _, m in t.meshes do Mesh.free(m) end
	t.meshes = {}
	if t.folder then
		for m, key in t.plants do if trees[key] == m then trees[key] = nil end end
		table.insert(trash, t.folder)
		t.folder = nil
	end
	if t.fine and t.hi > t.lo then
		workspace.Terrain:FillRegion(Region3.new(V(t.x, t.lo, t.z), V(t.x + t.s, t.hi, t.z + t.s)), STEP, Enum.Material.Air)
	end
end

-- в полёте подробный рельеф и настоящие деревья под собой не нужны: с высоты хватает сетки и карточек.
-- Два порога, чтобы на границе высоты квадраты не строились туда и обратно
local aloft = false
-- какие квадраты нужны вокруг глаза
local function choose(eye: Vector3, out: { [string]: any })
	if rough then
		for i = -5, 4 do for j = -5, 4 do
			local x, z = i * TOP, j * TOP
			out[x .. "," .. z .. ",rough"] = { x, z, TOP, false, V(x + TOP / 2 - eye.X, 0, z + TOP / 2 - eye.Z).Magnitude }
		end end
		return
	end
	local high = eye.Y - Ground.height(eye.X, eye.Z)
	aloft = high > (aloft and 95 or 140)
	local function go(x: number, z: number, s: number)
		local dx, dz = math.max(x - eye.X, 0, eye.X - x - s), math.max(z - eye.Z, 0, eye.Z - z - s)
		local dy = math.max(high - 160, 0) -- с самолёта мелкие квадраты не нужны
		local d = sqrt(dx * dx + dz * dz + dy * dy)
		local split = d < s * SPLIT
		if not split and s > LOW and d < 6000 then -- ядерную воронку видно издалека: там квадраты мельче
			for _, a in Ground.Ash do
				local r = a[3] * (s > 512 and Ground.ASH or 1.8)
				if x < a[1] + r and a[1] - r < x + s and z < a[2] + r and a[2] - r < z + s then split = true break end
			end
		end
		if s > LOW and split then
			local h = s / 2
			go(x, z, h) go(x + h, z, h) go(x, z + h, h) go(x + h, z + h, h)
			return
		end
		local fine = s == LOW and d < FINE and not aloft
		out[x .. "," .. z .. "," .. s .. (fine and "f" or "")] = { x, z, s, fine, d }
	end
	for i = -5, 4 do for j = -5, 4 do go(i * TOP, j * TOP, TOP) end end
end

-- артиллерист смотрит на землю издалека: подробную землю строим там, куда он целится (Land.look ставит MachineAimHud)
local function eyeAt(): Vector3 return Land.look or workspace.CurrentCamera.CFrame.Position end

local again = false -- построить квадраты заново, даже если игрок стоит на месте
local function hits(a: Tile, x: number, z: number, s: number): boolean
	return a.x < x + s and x < a.x + a.s and a.z < z + s and z < a.z + a.s
end

local function show(t: Tile)
	t.ready = true
	local f = t.folder
	if not f then return end
	for m, key in t.plants do if Props.Broken[key] then m:Destroy() else trees[key] = m end end
	-- сотни деревьев за один кадр дают рывок: сначала земля, потом лес порциями
	local list = f:GetChildren()
	if #list < 40 then f.Parent = home return end
	local wait_ = {}
	for _, m in list do if t.plants[m] or m:IsA("MeshPart") and not table.find(t.meshes, m) then m.Parent = nil table.insert(wait_, m) end end
	f.Parent = home
	for i, m in wait_ do
		if t.folder ~= f or t.plants[m] and trees[t.plants[m]] ~= m then m:Destroy() continue end -- пока ставили, квадрат убрали или дерево свалили
		m.Parent = f
		if i % 12 == 0 then breathe() end
	end
end

-- полосы дорог поверх плит, видны с любого расстояния. Сначала простые, потом их сменяет полотно с колеями и рваной обочиной
local strips: { any } = {}
local plain: { any } = {}
local function lay()
	local paint = Ground.Paint[Ground.kind].road
	for _, r in Ground.Roads do
		local len = sqrt(r.l2)
		local n = math.max(1, math.ceil(len / 24))
		local ux, uz = r.dx / len, r.dz / len
		local c = len / n
		for i = 0, n - 1 do
			local ax, az = r.ax + ux * c * i, r.az + uz * c * i
			local bx, bz = ax + ux * c, az + uz * c
			local mx, mz = (ax + bx) / 2, (az + bz) / 2
			if math.abs(mx - Ground.river(mz)) < 130 and Ground.height(mx, mz) < Ground.LEVEL + 20 then continue end -- там мост
			local ha, hb = Ground.height(ax, az), Ground.height(bx, bz)
			local h = math.max((ha + hb) / 2, Ground.height(mx, mz))
			local p = Instance.new("Part")
			p.Anchored = true p.CanCollide = false p.CanTouch = false p.CanQuery = false p.CastShadow = false
			p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
			p.Material, p.Color = paint[1], paint[2]
			local along = V(bx - ax, hb - ha, bz - az)
			p.Size = V(r.half * 2, 1, along.Magnitude + 2)
			p.CFrame = CFrame.lookAt(V(mx, h - 0.3, mz), V(mx, h - 0.3, mz) + along)
			p.Parent = home
			local s = { p, mx, mz }
			table.insert(strips, s)
			if r.look ~= "runway" then table.insert(plain, { s, i }) end
			if r.look == "runway" and i % 4 == 0 then
				local d = p:Clone() d.Size = V(3, 0.2, 23) d.CFrame = p.CFrame * CFrame.new(0, 0.55, 0)
				d.Material = Enum.Material.SmoothPlastic d.Color = Color3.fromRGB(240, 240, 236) d.Parent = home
				table.insert(strips, { d, mx, mz })
			end
		end
	end
end

local function pave()
	local two = {}
	for k = 0, 1 do -- картинка на 48 стадов вдоль, поэтому куски через один берут разные половины
		local P, N, Q, U = {}, {}, {}, {}
		for i, q in { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } } do
			P[i], N[i], Q[i], U[i] = V(q[1] * 10, 0, q[2] * 10), UP, PLAIN, Vector2.new((q[1] + 1) / 2, (k + (1 - q[2]) / 2) / 2)
		end
		local m = Mesh.solid(P, N, Q, U, { 1, 3, 2, 1, 4, 3 }, breathe)
		if not m then return end
		Mesh.foil(m, "road_" .. (town and "forest" or Ground.kind), 1, breathe)
		if not m:FindFirstChildOfClass("SurfaceAppearance") then m:Destroy() return end -- нет памяти: остаётся простая полоса
		m.Anchored = true m.CanCollide = false m.CanTouch = false m.CanQuery = false m.CastShadow = false m.DoubleSided = false
		two[k] = m
	end
	for _, q in plain do
		local s, i = q[1], q[2]
		local old = s[1] :: Part
		if not old.Parent then continue end
		local p = two[i % 2]:Clone()
		p.Size = V(old.Size.X * 1.26, 0.05, old.Size.Z - 1)
		p.CFrame = old.CFrame * CFrame.new(0, 0.56 + i % 2 * 0.04, 0)
		p.Parent = home
		s[1] = p
		old:Destroy()
		breathe()
	end
	table.clear(plain)
end

local function update()
	local eye = eyeAt()
	local ch = me.Character
	local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root and (root.Position - eye).Magnitude < 60 then eye = root.Position end
	t0 = os.clock()
	local need = {}
	choose(eye, need)
	breathe()
	local todo = {}
	for key, q in need do if not tiles[key] then table.insert(todo, { key, q }) end end
	table.sort(todo, function(a, b) return a[2][5] < b[2][5] end)
	local at = eye
	for _, it in todo do
		local q = it[2]
		local t: Tile = { key = it[1], x = q[1], z = q[2], s = q[3], fine = q[4], ready = false, parts = {}, meshes = {}, plants = {}, lo = 0, hi = 0 }
		tiles[t.key] = t
		local good, e = pcall(grow, t)
		if not good then
			tiles[t.key] = nil
			clear(t)
			error(e)
		end
		breathe()
		show(t)
		breathe()
		-- убрать старые квадраты, вместо которых всё уже построено
		for key, o in table.clone(tiles) do
			if tiles[key] ~= o or need[key] or not hits(o, t.x, t.z, t.s) then continue end
			local ok = true
			for k2, n in need do
				if hits(o, n[1], n[2], n[3]) and not (tiles[k2] and tiles[k2].ready) then ok = false break end
			end
			if ok then
				tiles[key] = nil
				clear(o)
				breathe()
			end
		end
		breathe()
		-- ушли далеко, пока строили: выбрать квадраты заново
		if (eyeAt() - at).Magnitude > 260 then return end
	end
	-- лишнее, что осталось от прошлого выбора
	for key, o in table.clone(tiles) do if not need[key] and tiles[key] == o then tiles[key] = nil clear(o) breathe() end end
end

-- ---------- трава, папоротник, кусты, пни рядом с игроком ----------
local PATCH, SIGHT = 64, View.Phone and 70 or 200
local patches: { [string]: { f: Folder } } = {}
local TALL = { city = { 1, 2, 0 }, forest = { 1, 2, 0, 1, 4, 2 }, winter = { 3, 3, 3 }, desert = { 3, 3, 2 } } -- какие куртины травы растут
local frost: { [any]: boolean } = setmetatable({}, { __mode = "k" }) :: any -- какие модели травы уже покрыты инеем
local function lush_(x: number, z: number): number return math.noise(x / 74, z / 74, 8.8) end
local function patch(px: number, pz: number)
	local kind = Ground.kind
	local f = Instance.new("Folder")
	local tall = TALL[kind]
	-- вещь стоит по наклону земли
	local function thing(name: string, x: number, y: number, z: number, s: number, a: number, up: Vector3?, v: number?, shadow: boolean?): CFrame
		local c = Props.Kinds[name]
		local var = v or floor(Vox.hash(floor(x), 21, floor(z), 3) * 0.999 * c.n)
		local cf = CFrame.new(x, y - 0.3, z) * CFrame.Angles(0, a, 0)
		if up then
			local right = up:Cross(V(math.sin(a), 0, math.cos(a))).Unit
			cf = CFrame.fromMatrix(V(x, y, z), right, up, right:Cross(up))
		end
		local list = Mesh.whole(MH.name(name, var, Map.white), false, breathe, true)
		if kind == "winter" and name == "grass" and list and not frost[list] then -- сухая трава под снегом: серая от инея, а не жёлтая
			frost[list] = true
			for _, b in list do
				local skin = b.p:FindFirstChildOfClass("SurfaceAppearance")
				if skin then local t = skin.Color skin.Color = Color3.new(t.R * 0.7, t.G * 0.72, t.B * 0.84) end
			end
		end
		Mesh.put(list, cf * CFrame.new(-c.c * s, 0, -c.c * s), s, f, {}, shadow == true)
		return cf
	end
	local function solid(cf: CFrame, size: Vector3, round: boolean)
		local w = Instance.new("Part")
		w.Anchored = true w.CanTouch = false w.Transparency = 1 w.CastShadow = false
		if round then w.Shape = Enum.PartType.Cylinder end
		w.Size = size w.CFrame = cf w.Parent = f
	end
	local n = View.Phone and 4 or 6
	local C8 = PATCH / n
	for i = 0, n - 1 do
		for j = 0, n - 1 do
			local gx, gz = px * n + i, pz * n + j
			local x, z = (gx + 0.1 + 0.8 * Vox.hash(gx, 11, gz, 3)) * C8, (gz + 0.1 + 0.8 * Vox.hash(gx, 12, gz, 3)) * C8
			local q, a, e = Vox.hash(gx, 13, gz, 3), Vox.hash(gx, 14, gz, 3) * 6.28, Vox.hash(gx, 15, gz, 3)
			breathe()
			if not Ground.free(x, z, 2) then continue end
			local y = Ground.height(x, z)
			local dx, dz = (Ground.height(x + 4, z) - y) / 4, (Ground.height(x, z + 4) - y) / 4
			local slope = sqrt(dx * dx + dz * dz)
			if y < Ground.LEVEL + 2 or slope > 1.1 then continue end
			local up = V(-dx, 1, -dz).Unit
			local cover = Ground.cover(x, z, y, slope)
			if cover == "ash" then if q < 0.16 then thing(kind == "desert" and "redrock" or "rock", x, y, z, 0.08 + e * 0.14, a) end continue end -- на гари только камни
			if town and paved(x, z) then -- газон подстрижен: редкие низкие пучки, на пустыре камни
				if cover == "main" and q < 0.4 + lush_(x, z) * 0.4 then thing("grass", x, y, z, 0.3 + e * 0.25, a, up, tall[1 + floor(e * 2.99)])
				elseif cover == "bare" and q < 0.3 then thing(e < 0.4 and "rock" or "grass", x, y, z, e < 0.4 and 0.08 + e * 0.2 or 0.6, a, up) end
				continue
			end
			local bald = cover == "bare" or cover == "gravel" or cover == "rock" or cover == "burn"
			local lush = math.noise(x / 74, z / 74, 8.8)
			if bald then -- проплешина: камни, хворост, редкие сухие кустики
				if q < 0.34 then thing(kind == "desert" and "redrock" or "rock", x, y, z, 0.1 + e * 0.17, a, nil, nil, e > 0.6)
				elseif q < 0.55 then thing("grass", x, y, z, 0.55 + e * 0.3, a, up, 3) end
			elseif kind == "forest" then
				if q < 0.6 + lush * 0.5 then
					thing("grass", x, y, z, 0.85 + e * 0.5, a, up, tall[1 + floor(e * 5.99)])
					if e > 0.8 then thing("fern", x + 3, y, z - 3, 0.6 + q * 0.4, a, up) end
				elseif q < 0.78 then thing("fern", x, y, z, 0.7 + e * 0.5, a, up)
				elseif q < 0.86 then thing("bush", x, y, z, 0.7 + e * 0.6, a, nil, nil, true)
				elseif q < 0.9 then thing("fir", x, y, z, 0.14 + e * 0.16, a, nil, nil, true) -- молодые ёлки
				elseif q < 0.93 then thing("rock", x, y, z, 0.16 + e * 0.16, a, nil, nil, true)
				elseif q < 0.945 then solid(thing("stump", x, y, z, 1, a, nil, nil, true) * CFrame.new(0, 1.2, 0) * CFrame.Angles(0, 0, math.pi / 2), V(2.6, 3.4, 3.4), true)
				elseif q < 0.96 then solid(thing("fallen", x, y, z, 1, a, nil, nil, true) * CFrame.new(0, 1.6, 0) * CFrame.Angles(0, -0.124, 0), V(32, 3.4, 3.4), true)
				else thing("grass", x, y, z, 1 + e * 0.3, a, up, 5) end
				if Props.density(x, z) > 0.5 and e < 0.3 then thing("grass", x - 4, y + 0.1, z + 3, 1.1, a, up, 5) end -- опавший лист под деревьями
			elseif q < (kind == "winter" and 0.13 or 0.24) + lush * 0.3 then thing("grass", x, y, z, 0.5 + e * 0.5, a, up, tall[1 + floor(e * 2.99)])
			elseif q < 0.32 then thing(kind == "desert" and "redrock" or "rock", x, y, z, 0.12 + e * 0.2, a, nil, nil, true)
			elseif kind == "winter" then
				if q < 0.38 then thing("snowfir", x, y, z, 0.14 + e * 0.2, a, nil, nil, true)
				elseif q < 0.4 then solid(thing("stump", x, y, z, 1, a, nil, nil, true) * CFrame.new(0, 1.2, 0) * CFrame.Angles(0, 0, math.pi / 2), V(2.6, 3.4, 3.4), true)
				elseif q < 0.415 then solid(thing("fallen", x, y, z, 1, a, nil, nil, true) * CFrame.new(0, 1.6, 0) * CFrame.Angles(0, -0.124, 0), V(32, 3.4, 3.4), true) end
			elseif q < 0.345 then thing("dead", x, y, z, 0.1 + e * 0.12, a, nil, nil, true) end -- колючки
		end
	end
	f.Parent = home
	return { f = f }
end
local function sow(eye: Vector3)
	local want = {}
	local n = math.ceil(SIGHT / PATCH)
	local cx, cz = floor(eye.X / PATCH), floor(eye.Z / PATCH)
	local high = eye.Y - Ground.height(eye.X, eye.Z) > 160 -- с воздуха траву не видно
	if not high then
		for i = -n, n do for j = -n, n do
			local d = sqrt(((cx + i + 0.5) * PATCH - eye.X) ^ 2 + ((cz + j + 0.5) * PATCH - eye.Z) ^ 2)
			if d < SIGHT then want[(cx + i) .. "," .. (cz + j)] = { cx + i, cz + j, d } end
		end end
	end
	for k, p in patches do
		if not want[k] then
			patches[k] = nil
			table.insert(trash, p.f)
		end
	end
	local best, bk = nil, ""
	for k, q in want do if not patches[k] and (not best or q[3] < best[3]) then best, bk = q, k end end
	if best then
		t0 = os.clock()
		patches[bk] = patch(best[1], best[2])
		return true
	end
	return false
end
-- взрыв сметает траву
local function mow(x: number, z: number, r: number)
	for i = floor((x - r) / PATCH), floor((x + r) / PATCH) do
		for j = floor((z - r) / PATCH), floor((z + r) / PATCH) do
			local k = i .. "," .. j
			local p = patches[k]
			if p then patches[k] = nil p.f:Destroy() end
		end
	end
end

-- земля изменилась (воронка): поправить рельеф и снять полосу дороги
-- ядерная волна: дальние рощи в круге пропадают сразу
function Land.burn(x: number, z: number, r: number)
	table.insert(burnt, { x, z, r })
	for _, t in tiles do
		if t.s <= 512 or not t.folder or not hits(t, x - r, z - r, r * 2) then continue end
		for _, m in t.folder:GetChildren() do
			if m:IsA("MeshPart") and not table.find(t.meshes, m) and (m.Position.X - x) ^ 2 + (m.Position.Z - z) ^ 2 < r * r then m:Destroy() end
		end
	end
end
-- большая воронка: рельеф рядом переписывается полосами, дальние квадраты строятся заново
local function pit(x: number, z: number, r: number)
	for key, t in table.clone(tiles) do
		if not hits(t, x - r, z - r, r * 2) then continue end
		if not t.fine or not t.ready then
			if t.ready and tiles[key] == t then tiles[key] = nil tiles[key .. "*" .. os.clock()] = t end -- старый квадрат стоит, пока не готов новый
			continue
		end
		local x0, z0 = math.max(t.x, floor((x - r) / STEP) * STEP), math.max(t.z, floor((z - r) / STEP) * STEP)
		local x1, z1 = math.min(t.x + t.s, math.ceil((x + r) / STEP) * STEP), math.min(t.z + t.s, math.ceil((z + r) / STEP) * STEP)
		for a = x0, x1 - STEP, STEP * 8 do
			for b = z0, z1 - STEP, STEP * 16 do
				if tiles[key] ~= t then break end
				local lo, hi = voxels(a, b, math.min(8, (x1 - a) / STEP), math.min(16, (z1 - b) / STEP), 60)
				t.lo, t.hi = math.min(t.lo, lo), math.max(t.hi, hi)
				breathe()
			end
		end
	end
	again = true
end
local buried: { any } = {} -- дороги, пропавшие в большой воронке: вернутся, когда её засыплют
function Land.dug(x: number, z: number, r: number, filled: boolean?)
	mow(x, z, r)
	for i = #strips, 1, -1 do
		local s = strips[i]
		if not filled and math.abs(s[2] - x) < r + 20 and math.abs(s[3] - z) < r + 20 then
			s[1].Parent = nil table.insert(buried, { s, x, z })
			table.remove(strips, i)
		end
	end
	if filled then
		for i = #buried, 1, -1 do
			local q = buried[i]
			if q[2] == x and q[3] == z then q[1][1].Parent = home table.insert(strips, q[1]) table.remove(buried, i) end
		end
	end
	if r > 90 then mow(x, z, r * 2) task.spawn(pit, x, z, r / 1.5 * Ground.ASH) return end -- вместе с гарью вокруг
	for _, t in tiles do
		if not t.fine or not t.ready or not hits(t, x - r, z - r, r * 2) then continue end
		local x0 = math.max(t.x, floor((x - r) / STEP) * STEP)
		local z0 = math.max(t.z, floor((z - r) / STEP) * STEP)
		local x1 = math.min(t.x + t.s, math.ceil((x + r) / STEP) * STEP)
		local z1 = math.min(t.z + t.s, math.ceil((z + r) / STEP) * STEP)
		if x1 > x0 and z1 > z0 then
			local lo, hi = voxels(x0, z0, (x1 - x0) / STEP, (z1 - z0) / STEP)
			t.lo, t.hi = math.min(t.lo, lo), math.max(t.hi, hi)
		end
	end
end

-- новый бой: воронок, гари и поваленного леса больше нет, вся земля строится заново
local wipe = false
function Land.reset() wipe = true end
local function reset()
	wipe = false
	table.clear(burnt)
	for _, q in buried do q[1][1].Parent = home table.insert(strips, q[1]) end
	table.clear(buried)
	for key, t in table.clone(tiles) do if tiles[key] == t then tiles[key] = nil clear(t) breathe() end end
	for k, p in table.clone(patches) do patches[k] = nil table.insert(trash, p.f) end
end

-- ---------- под землёй: крепь, лестницы, лампы, вещи ----------
local LAMP = { frame = V(8, 8.9, 2), portal = V(4.4, 9.4, 1.6), cellar = V(16, 4.8, 14) }
local shown: { [number]: Instance } = {}
local function furnish(eye: Vector3): boolean
	local best, bd = 0, View.Phone and 130 or 240
	for i, q in Map.Decor do
		local d = (q.cf.Position - eye).Magnitude
		if shown[i] then if d > 300 then shown[i]:Destroy() shown[i] = nil end
		elseif d < bd then best, bd = i, d end
	end
	if best == 0 then return false end
	local q = Map.Decor[best]
	local size = MH.Size[q.kind]
	local cf = q.cf * CFrame.new(-size.X / 2, 0, -size.Z / 2)
	local m = Instance.new("Model") m.Name = q.kind
	t0 = os.clock()
	Mesh.put(Mesh.whole(MH.name(q.kind, q.var, false), false, breathe, true), cf, 1, m, {}, true)
	if q.kind == "stairs" then
		local w = Instance.new("Part")
		w.Anchored = true w.Transparency = 1 w.CastShadow = false
		w.Size = V(33, 0.6, 7.6)
		w.CFrame = cf * CFrame.new(13, 11.7, 5) * CFrame.Angles(0, 0, -math.atan2(19, 26))
		w.Parent = m
	elseif q.kind ~= "frame" then
		local b = MH.make(q.kind, q.var, 0, false)
		local tmp = {}
		for cy = 0, (b.ny - 1) // 16 do for cz = 0, (b.nz - 1) // 16 do for cx = 0, (b.nx - 1) // 16 do
			for i = 1, Vox.mesh(b, cx, cy, cz, tmp), 7 do
				local w = Instance.new("Part")
				w.Anchored = true w.Transparency = 1 w.CastShadow = false w.CanTouch = false
				local s = V(tmp[i + 3], tmp[i + 4], tmp[i + 5])
				w.Size = s
				w.CFrame = cf * CFrame.new(V(tmp[i], tmp[i + 1], tmp[i + 2]) + s / 2)
				w.Parent = m
			end
		end end end
	end
	local at = LAMP[q.kind]
	if q.lamp and at then
		local p = Instance.new("Part")
		p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Transparency = 1
		p.Size = V(1, 1, 1) p.CFrame = cf * CFrame.new(at)
		local l = Instance.new("PointLight")
		l.Color = C(255, 196, 120) l.Range = q.kind == "cellar" and 46 or 34 l.Brightness = 1.7 l.Shadows = false
		l.Parent = p
		p.Parent = m
	end
	m.Parent = home
	shown[best] = m
	return true
end

function Land.start()
	Map.ready()
	town = Map.kind == "city"
	home = Instance.new("Folder") home.Name = "Карта" home.Parent = workspace
	Run.Heartbeat:Connect(sweep)
	for _, k in Ground.Paint[Ground.kind] do pcall(function() workspace.Terrain:SetMaterialColor(k[1], k[2]) end) end
	lay()
	task.spawn(function()
		local last = V(1e9, 0, 0)
		-- пока игрок только зашёл, строим быстрее: сначала грубо всю карту, потом подробно
		local calm = BUDGET
		BUDGET = calm * 2.6
		local ok, e = pcall(update)
		if not ok then warn("[MapLand] " .. tostring(e)) end
		rough = false
		workspace:SetAttribute("landRough", true)
		task.spawn(function()
			while not workspace:GetAttribute("landReady") do task.wait(0.1) end
			local good, why = pcall(pave)
			if not good then warn("[MapLand] дороги: " .. tostring(why)) end
		end)
		while true do
			local p = eyeAt()
			if wipe then
				local ok, e = pcall(reset)
				if not ok then warn("[MapLand] " .. tostring(e)) end
				again = true
			end
			if again or (p - last).Magnitude > 24 then
				again = false
				if (p - last).Magnitude > 600 then BUDGET = calm * 2.6 end -- игрока перенесли (вход в бой, возрождение): земля нужна сразу
				last = p
				local ok, e = pcall(update)
				if not ok then warn("[MapLand] " .. tostring(e)) end
				if BUDGET ~= calm then
					BUDGET = calm
					workspace:SetAttribute("landReady", true) -- карта готова: по этому атрибуту можно убирать заставку
				end
			end
			task.wait(0.25)
		end
	end)
	task.spawn(function()
		while not workspace:GetAttribute("landReady") do task.wait(0.2) end
		while true do
			local eye = eyeAt()
			local ok, more = pcall(function()
				local a = furnish(eye)
				return sow(eye) or a
			end)
			if not ok then warn("[MapLand] " .. tostring(more)) task.wait(1) end
			if more then Run.Heartbeat:Wait() else task.wait(0.3) end
		end
	end)
	-- провалился под землю раньше, чем она достроилась: вернуть наверх
	Run.Heartbeat:Connect(function()
		local ch = me.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or root.Anchored then return end
		local p = root.Position
		local h = Ground.under(p.X, p.Y, p.Z) -- в пещере это её пол
		-- стена хода неровная: прижавшись к ней, боец чуть выходит за расчётную границу, это не провал
		if p.Y < h - 5 and Ground.cave(p.X, p.Y, p.Z) > 5 then
			root.AssemblyLinearVelocity = Vector3.zero
			ch:PivotTo(CFrame.new(p.X, h + 4, p.Z) * root.CFrame.Rotation)
		end
	end)
end

return Land
