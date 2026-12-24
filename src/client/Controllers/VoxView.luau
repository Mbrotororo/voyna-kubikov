--!native
-- Рисует постройки. Целая постройка: модель из Blender. Пробитая: из задетых кусков 16 на 16 на 16 вырезана дыра,
-- по её краю видны кубики, остальное остаётся моделью. Кучи обломков целиком из кубиков. Стены, в которые упираются люди и пули, невидимые и берутся из кубиков.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local Vox = require(RS.Shared.Vox)
local MH = require(RS.Shared.MapHomes)
local Mesh = require(script.Parent:WaitForChild("MapMesh")) :: any
local Grid = require(RS.Shared.MapGrid)
local View = { order = 9 }

local M = Enum.Material
local min, max = math.min, math.max
local C = Color3.fromRGB
export type Look = { c: Color3, m: Enum.Material, t: number?, v: string? }
-- как выглядит кубик каждого материала: первый подходящий материал моделей
local BASE: { Look } = {}
-- рисунок обломков: та же стена, но со швами кубиков (tools/map/cubes.py, материалы ставит tools/studio/materials.luau). Нет материала: ровный цвет, как раньше
local SKIN = {
	log = "log", ["end"] = "log", plank = "planks", old = "planks", board = "log", floor = "planks", white = "painted", blue = "painted", green = "painted", shingle = "shingle", tile = "tile", sheet = "sheet", rust = "sheet",
	stone = "masonry", cobble = "masonry", concrete = "concrete", brick = "brick", plaster = "plaster", clay = "plaster", clay2 = "plaster", metal = "metal", dark = "metal", red = "metal", paint = "metal", rocks = "masonry", road = "concrete",
	hay = "log", cloth = "fabric", canvas = "fabric", sand = "fabric", bark = "log", birch = "painted", pine = "log", palmw = "log", redrock = "masonry",
}
local MS = game:GetService("MaterialService")
local function from(row): Look
	local v = row[10] or SKIN[row[6]] -- у материалов города рисунок обломков записан сразу
	if v and MS:FindFirstChild("Vox_" .. v) then return { c = C(min(row[2] / 0.85, 255), min(row[3] / 0.85, 255), min(row[4] / 0.85, 255)), m = M.Concrete, v = "Vox_" .. v } end
	return { c = C(row[2], row[3], row[4]), m = (M :: any)[row[1]], t = row[1] == "Glass" and 0.45 or nil }
end
for _, row in MH.Mat do if row[5] and not BASE[row[5]] then BASE[row[5]] = from(row) end end
for i, m in Vox.Mat do if not BASE[i] then BASE[i] = { c = C(134, 128, 120), m = M.Concrete } end end
local NEON = { [17] = C(255, 70, 62), [18] = C(255, 206, 96), [19] = C(84, 156, 255) }
for i, c in NEON do BASE[i] = { c = c, m = M.Neon } end

local ready: { [string]: { Look } } = {}
function View.look(name: string?): { Look }
	local key = name or ""
	local mats = name and Mesh.mats(name)
	local L = (not name or mats) and ready[key] or nil
	if L then return L end
	L = table.clone(BASE)
	if mats then for k, m in mats do if not NEON[k] then L[k] = from(MH.Mat[m]) end end end
	-- копоть у пробоины и куча обломков: там видна сетка кубиков
	if not BASE[12].v then L[12] = { c = BASE[12].c, m = M.SmoothPlastic, v = "Cube1" } end
	for i = 1, #BASE do
		local a = L[i]
		L[i + 64] = { c = a.c:Lerp(C(38, 33, 29), a.v and 0.55 or 0.45), m = (a.t or a.v) and a.m or M.SmoothPlastic, t = a.t, v = a.v or not a.t and "Cube1" or nil }
		L[i + 128] = (a.t or a.v) and a or { c = a.c, m = M.SmoothPlastic, v = "Cube1" } -- те же кубики на краю пробоины
		L[i + 192] = L[i + 64]
	end
	if not name or mats then ready[key] = L end
	return L
end

local pool: { Part } = {}
local function take(): Part
	local p = table.remove(pool)
	if p then return p end
	p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CanTouch = false
	return p
end
local function give(p: Part)
	if #pool < 6000 then p.Parent = nil table.insert(pool, p) else p:Destroy() end
end

function View.paint(p: Part, k: Look)
	p.Color = k.c
	p.Material = k.m
	p.MaterialVariant = k.v or ""
	p.Transparency = k.t or 0
end

type Chunks = { [number]: { Part } }
-- name: модель (у куч обломков нет). cf: угол модели. mesh: детали модели по кускам, ключ -1 если целиком. ch: видимые кубики.
-- col: невидимые стены, cl: их размер клетки (0 нет). hurt: какие куски пробиты, holed: у каких вырезана дыра (кубики там только по краю)
-- orig: каким дом был целым, ver: сколько раз кусок менялся
export type Obj = {
	id: number, b: Vox.Body?, make: () -> Vox.Body, at: Vector3, size: Vector3, look: { Look }, name: string?, rot: number, cf: CFrame, full: number,
	root: Folder, walls: Folder, mesh: { [number]: { BasePart } }, ch: Chunks, col: Chunks, cl: number, hurt: { [number]: boolean }, holed: { [number]: boolean }, orig: Vox.Body?, ver: { [number]: number }, lod: number, redo: boolean, busy: boolean, stale: boolean, changed: boolean,
}
View.Objs = {} :: { [number]: Obj }
-- кем занимаемся каждый кадр. На обычных картах это все тела, в городе только те, что рядом или сломаны (см. «город» ниже)
View.Live = View.Objs
View.Parts = 0
local home = Instance.new("Folder") home.Name = "Кубики" home.Parent = workspace
View.Home = home

local BUDGET = 0.005
local t0 = 0
local function breathe()
	if os.clock() - t0 > BUDGET then Run.Heartbeat:Wait() t0 = os.clock() end
end

-- рисует коробку клеток тела b; k: сколько стадов в клетке; wall: невидимая стена
local tmp: { number } = {}
local function draw(o: Obj, b: Vox.Body, k: number, ch: Chunks, root: Instance, key: number, x0: number, y0: number, z0: number, lx: number, ly: number, lz: number, wall: boolean?, tone: number?, shift: Vector3?)
	local old = ch[key] or {}
	local n = Vox.box(b, x0, y0, z0, lx, ly, lz, tmp)
	local list = table.create(n // 7)
	local at = shift and o.at + shift or o.at
	local add = tone or 0
	local c = 0
	for i = 1, n, 7 do
		c += 1
		local w, h, d = tmp[i + 3] * k, tmp[i + 4] * k, tmp[i + 5] * k
		local p = old[c]
		local isNew = not p
		if isNew then
			p = take()
			p.CanCollide = k == 1 p.CanQuery = true p.CastShadow = not wall and k <= 4
			if wall then p.Transparency = 1 end
		end
		p.Size = Vector3.new(w, h, d)
		p.Position = Vector3.new(at.X + tmp[i] * k + w / 2, at.Y + tmp[i + 1] * k + h / 2, at.Z + tmp[i + 2] * k + d / 2)
		if not wall then View.paint(p, o.look[tmp[i + 6] + add]) end
		if isNew then p.Parent = root end
		list[c] = p
	end
	for i = c + 1, #old do give(old[i]) end
	View.Parts += c - #old
	ch[key] = list
end
local function drop(ch: Chunks, key: number)
	local l = ch[key]
	if not l then return end
	ch[key] = nil
	View.Parts -= #l
	for _, p in l do give(p) end
end
local function release(ch: Chunks) for k in ch do drop(ch, k) end end
local function strip(mesh: { [number]: { BasePart } }) for k, l in mesh do mesh[k] = nil for _, p in l do Mesh.toss(p) end end end

function View.body(o: Obj): Vox.Body
	local b = o.b
	if not b then b = o.make() o.b = b o.full = (b :: any).n end
	return b :: any
end

-- кусок модели в клетках повёрнутого тела: угол и размеры
local function region(o: Obj, cx: number, cy: number, cz: number): (number, number, number, number, number, number)
	local s, r = o.size, o.rot
	local W, D = s.X, s.Z
	if r % 2 == 1 then W, D = D, W end
	local x0, z0 = cx * 16, cz * 16
	local x1, z1 = math.min(x0 + 16, W), math.min(z0 + 16, D)
	local ly = math.min(16, s.Y - cy * 16)
	if r == 1 then return D - z1, cy * 16, x0, z1 - z0, ly, x1 - x0
	elseif r == 2 then return W - x1, cy * 16, D - z1, x1 - x0, ly, z1 - z0
	elseif r == 3 then return z0, cy * 16, W - x1, z1 - z0, ly, x1 - x0 end
	return x0, cy * 16, z0, x1 - x0, ly, z1 - z0
end
-- f(ключ, x, y, z, lx, ly, lz) для каждого куска
local function each(o: Obj, f: (number, number, number, number, number, number, number) -> ())
	local s = o.size
	local W, D = s.X, s.Z
	if o.rot % 2 == 1 then W, D = D, W end
	for cy = 0, (s.Y - 1) // 16 do
		for cz = 0, (D - 1) // 16 do
			for cx = 0, (W - 1) // 16 do f(cx + 64 * (cz + 64 * cy), region(o, cx, cy, cz)) end
		end
	end
end

-- завести тело. Собирается и рисуется позже, когда дойдёт очередь
function View.add(id: number, make: () -> Vox.Body, at: Vector3, size: Vector3, name: string?, rot: number?): Obj
	local far = MH.City and name ~= nil -- дом города спит, пока к нему не подойдут: ни папок, ни подробной модели
	local f, w = nil :: any, nil :: any
	if not far then
		f = Instance.new("Folder") f.Name = tostring(id)
		f.Parent = home
		w = Instance.new("Folder") w.Name = "Стены" w.Parent = home -- живёт столько же, сколько тело
	end
	local r = rot or 0
	local W, D = size.X, size.Z
	if r % 2 == 1 then W, D = D, W end
	local cf = CFrame.new(at) * CFrame.new(r == 1 and D or r == 2 and W or 0, 0, r == 2 and D or r == 3 and W or 0) * CFrame.Angles(0, -r * math.pi / 2, 0)
	local o: Obj = {
		id = id, b = nil, make = make, at = at, size = size, look = not far and View.look(name) or nil :: any, name = name, rot = r, cf = cf, full = 0,
		root = f, walls = w, mesh = {}, ch = {}, col = {}, cl = 0, hurt = {}, holed = {}, orig = nil, ver = {}, lod = 0, redo = false, busy = false, stale = false, changed = false,
	}
	if MH.City and View.Live == View.Objs then View.Live = {} end
	View.Objs[id] = o
	if far then View.sleeper(o) else View.Live[id] = o end
	return o
end

-- ---------- пробоины ----------
local PAD = 2
-- что изменилось в куске по сравнению с целым домом: клетки, где выбито или обгорело, и все их соседи. nil: ничего
local function scar(o: Obj, b: Vox.Body, x: number, y: number, z: number, lx: number, ly: number, lz: number): buffer?
	local a = o.orig
	if not a then a = o.make() o.orig = a end
	local va, vb = (a :: any).v, b.v
	local NX, NY, NZ = lx + PAD * 2, ly + PAD * 2, lz + PAD * 2
	local out = buffer.create(NX * NY * NZ)
	local any = false
	for cy = max(0, y - PAD - 1), min(b.ny - 1, y + ly + PAD) do
		for cz = max(0, z - PAD - 1), min(b.nz - 1, z + lz + PAD) do
			local row = b.nx * (cz + b.nz * cy)
			for cx = max(0, x - PAD - 1), min(b.nx - 1, x + lx + PAD) do
				if buffer.readu8(va, row + cx) == buffer.readu8(vb, row + cx) then continue end
				local i0, i1 = max(cx - x + PAD - 1, 0), min(cx - x + PAD + 1, NX - 1)
				for j = max(cy - y + PAD - 1, 0), min(cy - y + PAD + 1, NY - 1) do
					for k = max(cz - z + PAD - 1, 0), min(cz - z + PAD + 1, NZ - 1) do buffer.fill(out, i0 + NX * (k + NZ * j), 1, i1 - i0 + 1) end
				end
				any = true
			end
		end
	end
	return any and out or nil
end
-- вырезать дыру в куске модели. Возвращает детали и кубики края; "clean": кусок цел; nil: нет памяти, рисуй всё кубиками
local function carve(o: Obj, b: Vox.Body, key: number, x: number, y: number, z: number, lx: number, ly: number, lz: number): (any, Vox.Body?)
	local near = scar(o, b, x, y, z, lx, ly, lz)
	if not near then return "clean", nil end
	local NX, NZ = lx + PAD * 2, lz + PAD * 2
	local s, r = o.size, o.rot
	local W, D = s.X, s.Z
	if r % 2 == 1 then W, D = D, W end
	-- клетка модели в клетку повёрнутого тела (как в region)
	local X0, Z0, X1, Z1 = x - PAD, z - PAD, x + lx + PAD - 1, z + lz + PAD - 1
	local h: any = { near = near, ky = NX * NZ, y0 = y - PAD, y1 = y + ly + PAD - 1 }
	local base = -NX * NZ * (y - PAD)
	if r == 1 then h.kx, h.kz, h.base, h.x0, h.x1, h.z0, h.z1 = NX, -1, base + D - 1 - X0 - NX * Z0, Z0, Z1, D - 1 - X1, D - 1 - X0
	elseif r == 2 then h.kx, h.kz, h.base, h.x0, h.x1, h.z0, h.z1 = -1, -NX, base + W - 1 - X0 + NX * (D - 1 - Z0), W - 1 - X1, W - 1 - X0, D - 1 - Z1, D - 1 - Z0
	elseif r == 3 then h.kx, h.kz, h.base, h.x0, h.x1, h.z0, h.z1 = -NX, 1, base - X0 + NX * (W - 1 - Z0), W - 1 - Z1, W - 1 - Z0, X0, X1
	else h.kx, h.kz, h.base, h.x0, h.x1, h.z0, h.z1 = 1, NX, base - X0 - NX * Z0, X0, X1, Z0, Z1 end
	local bits = Mesh.carve(o.name, key, h, breathe)
	if not bits then return nil, nil end
	local rim = Vox.new(lx, ly, lz)
	for j = 0, ly - 1 do
		for k = 0, lz - 1 do
			local from, to, n = x + b.nx * (z + k + b.nz * (y + j)), lx * (k + lz * j), PAD + NX * (k + PAD + NZ * (j + PAD))
			for i = 0, lx - 1 do
				if buffer.readu8(near, n + i) ~= 0 then buffer.writeu8(rim.v, to + i, buffer.readu8(b.v, from + i)) end
			end
		end
	end
	return bits, rim
end
local function edge(o: Obj, rim: Vox.Body, ch: Chunks, root: Instance, key: number, x: number, y: number, z: number)
	draw(o, rim, 1, ch, root, key, 0, 0, 0, rim.nx, rim.ny, rim.nz, false, 128, Vector3.new(x, y, z))
end
-- сколько кубиков куска ещё стоит, от 0 до 1
local function left(o: Obj, b: Vox.Body, x: number, y: number, z: number, lx: number, ly: number, lz: number): number
	local a = o.orig
	if not a then a = o.make() o.orig = a end
	local va, n, m = (a :: any).v, 0, 0
	for j = y, y + ly - 1 do
		for k = z, z + lz - 1 do
			local row = b.nx * (k + b.nz * j)
			for i = row + x, row + x + lx - 1 do
				if buffer.readu8(va, i) ~= 0 then n += 1 if buffer.readu8(b.v, i) ~= 0 then m += 1 end end
			end
		end
	end
	return n == 0 and 1 or m / n
end

local phone = UIS.TouchEnabled and not UIS.MouseEnabled
View.Phone = phone
if phone then BUDGET = 0.003 end
local NEAR = phone and 110 or 480 -- ближе этого подробная модель
local reach = 1 -- доля от NEAR: когда рядом много разных домов и память кончилась, дальние уступают место ближним
local CUBES = phone and 170 or 560 -- ближе этого пробитый дом из кубиков в натуральный размер

-- тело крупными кубиками по lod стадов
local function rough(o: Obj, lod: number, ch: Chunks, f: Instance)
	local b = Vox.coarse(View.body(o), lod)
	breathe()
	for cy = 0, (b.ny - 1) // 16 do
		for cz = 0, (b.nz - 1) // 16 do
			for cx = 0, (b.nx - 1) // 16 do
				draw(o, b, lod, ch, f, cx + 64 * (cz + 64 * cy), cx * 16, cy * 16, cz * 16, 16, 16, 16, false, 128)
				breathe()
			end
		end
	end
end
-- какие модели сейчас стоят на карте: остальные можно выгрузить
table.insert(Mesh.Users, function(set: { [string]: boolean })
	for _, o in View.Live do
		local name = o.name
		if not name or (not o.busy and (o.lod == 0 or o.lod == 9)) then continue end
		if MH.City then if o.busy or o.lod == 1 then set[name .. "@"] = true end continue end
		if o.busy then set[name .. "#"] = true set[name .. "~"] = true
		elseif next(o.hurt) or (o.lod == 1 and not o.mesh[-1]) then set[name .. "#"] = true
		else set[name .. "~"] = true end
	end
end)

local poor: { [Obj]: boolean } = {} -- дома, которым не хватило места даже под вид издалека: стоят крупными кубиками
local function build(o: Obj, lod: number)
	if o.busy then return end
	o.busy = true
	o.redo = false
	local f = Instance.new("Folder") f.Name = tostring(o.id)
	local mesh: { [number]: { BasePart } }, ch: Chunks, holed: { [number]: boolean } = {}, {}, {}
	local lack = false
	local good, e = pcall(function()
		local broken = next(o.hurt) ~= nil
		if MH.City and o.name and lod == 1 then
			if not View.section(o, f, mesh, ch, holed) then
				if broken then rough(o, 2, ch, f) else local l = {} mesh[-1] = l Mesh.put(Mesh.whole(o.name, true, breathe, true), o.cf, 1, f, l, true) end
			end
		elseif o.name and (not broken or lod == 3) then
			-- рядом дом стоит кусками 16 на 16 на 16: одна копия в памяти на все целые и пробитые
			local cut = lod == 1 and Mesh.cells(o.name, breathe) or nil
			if cut then
				o.look = View.look(o.name)
				for key, bits in cut do
					local l = {}
					mesh[key] = l
					Mesh.put(bits, o.cf, 1, f, l, true)
					breathe()
				end
			else
				local l = {}
				mesh[-1] = l
				if lod < 9 then -- нет памяти под подробную модель: вид издалека, нет и под него: крупные кубики
					local bits = Mesh.whole(o.name, true, breathe, MH.City)
					if bits then Mesh.put(bits, o.cf, 1, f, l, lod == 1 or o.size.Y > 20)
					else lack = true rough(o, 4, ch, f) end
				end
			end
		elseif lod == 1 then
			local b = View.body(o)
			local heap = not o.name and 128 or nil -- куча обломков: на каждой грани видны кубики
			-- от дома осталось мало: незачем резать модель, рисуем всё кубиками
			local cut = o.name and b.n > o.full * 0.35 and Mesh.cells(o.name, breathe) or nil
			each(o, function(key, x, y, z, lx, ly, lz)
				if cut and not o.hurt[key] then
					if cut[key] then local l = {} mesh[key] = l Mesh.put(cut[key], o.cf, 1, f, l, true) end
				else
					local bits, rim = nil, nil
					if cut then bits, rim = carve(o, b, key, x, y, z, lx, ly, lz) end
					if bits == "clean" then
						local l = {}
						mesh[key] = l
						if cut[key] then Mesh.put(cut[key], o.cf, 1, f, l, true) end
						holed[key] = true
					elseif bits then
						local l = {}
						mesh[key] = l
						Mesh.set(bits, o.cf, f, l)
						edge(o, rim :: any, ch, f, key, x, y, z)
						holed[key] = true
					else draw(o, b, 1, ch, f, key, x, y, z, lx, ly, lz, false, heap) end
				end
				breathe()
			end)
		elseif lod < 9 then rough(o, lod, ch, f) end
	end)
	o.busy = false
	if not good or o.redo or View.Objs[o.id] ~= o then -- за это время дом сломали: в следующий раз заново
		release(ch) strip(mesh) f:Destroy()
		if not good then o.redo = false o.lod = lod warn("[VoxView] " .. tostring(o.name) .. " " .. tostring(e)) end
		return
	end
	f.Parent = home
	poor[o] = lack or nil
	release(o.ch) strip(o.mesh)
	o.root:Destroy()
	o.root, o.ch, o.mesh, o.lod, o.holed = f, ch, mesh, lod, holed
	if lod ~= 1 then o.orig = nil end
	if next(o.hurt) and lod == 1 and not (MH.City and o.name) then
		for key in o.ch do if not holed[key] then drop(o.col, key) end end
		if o.cl == 1 then
			local b = View.body(o)
			each(o, function(key, x, y, z, lx, ly, lz) if holed[key] and not o.col[key] then draw(o, b, 1, o.col, o.walls, key, x, y, z, lx, ly, lz, true) end end)
		end
	end
end

-- дыры вырезает отдельный поток: взрыв не ждёт, а кадр не дёргается
local jobs: { any } = {}
local function mend()
	while true do
		local j = table.remove(jobs, 1)
		if not j then Run.Heartbeat:Wait() continue end
		if j.sect then View.fix(j.o, j.sect) continue end
		local o: Obj, key, ver = j.o, j.key, j.ver
		local function live(): boolean return View.Objs[o.id] == o and o.ver[key] == ver and o.lod == 1 and not o.busy and not o.mesh[-1] end
		if not live() then continue end
		local b = View.body(o)
		t0 = os.clock()
		local good, bits, rim = pcall(carve, o, b, key, j[1], j[2], j[3], j[4], j[5], j[6])
		if not good then warn("[VoxView] дыра: " .. tostring(bits)) bits = nil end
		if not live() then
			if bits and bits ~= "clean" then for _, q in bits do Mesh.toss(q.p) end end
			continue
		end
		local shared = bits == "clean" and Mesh.cells(o.name, breathe) or nil
		if bits == "clean" and not shared or not live() then continue end
		for _, p in o.mesh[key] or {} do Mesh.toss(p) end
		o.mesh[key] = nil
		if not bits then -- нет памяти
			o.holed[key] = nil
			draw(o, b, 1, o.ch, o.root, key, j[1], j[2], j[3], j[4], j[5], j[6])
			drop(o.col, key)
			continue
		end
		local l = {}
		o.mesh[key] = l
		o.holed[key] = true
		if shared then
			drop(o.ch, key)
			if shared[key] then Mesh.put(shared[key], o.cf, 1, o.root, l, true) end
		else
			Mesh.set(bits, o.cf, o.root, l)
			drop(o.ch, key)
			edge(o, rim :: any, o.ch, o.root, key, j[1], j[2], j[3])
		end
		if o.cl == 1 then draw(o, b, 1, o.col, o.walls, key, j[1], j[2], j[3], j[4], j[5], j[6], true) end
	end
end

local function flat(o: Obj, eye: Vector3): number
	local s = o.size
	local dx = math.max(o.at.X - eye.X, 0, eye.X - o.at.X - s.X)
	local dy = math.max(o.at.Y - eye.Y, 0, eye.Y - o.at.Y - s.Y)
	local dz = math.max(o.at.Z - eye.Z, 0, eye.Z - o.at.Z - s.Z)
	return math.sqrt(dx * dx + dy * dy + dz * dz)
end
-- дом рухнул, а его модель стоит целиком (далеко или ещё не разобрана на куски): сразу меняем её на крупные кубики,
-- иначе целый дом постоял бы ещё секунду рядом со своими обломками. Подробный вид придёт обычной очередью
local function quick(o: Obj)
	local k = max(o.size.X, o.size.Y, o.size.Z) > 90 and 4 or 2
	strip(o.mesh) release(o.ch)
	table.clear(o.holed)
	local b = Vox.coarse(View.body(o), k)
	for cy = 0, (b.ny - 1) // 16 do
		for cz = 0, (b.nz - 1) // 16 do
			for cx = 0, (b.nx - 1) // 16 do draw(o, b, k, o.ch, o.root, cx + 64 * (cz + 64 * cy), cx * 16, cy * 16, cz * 16, 16, 16, 16, false, 128) end
		end
	end
	o.lod = k
end

-- тело изменилось в этих клетках
function View.dirty(o: Obj, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number)
	if View.Objs[o.id] ~= o then return end
	if MH.City and o.name then View.crack(o, x0, y0, z0, x1, y1, z1) return end
	local b = View.body(o)
	local live = o.lod == 1 and not o.mesh[-1] and not o.busy
	local fine = live and o.name ~= nil and b.n > o.full * 0.35
	each(o, function(key, x, y, z, lx, ly, lz)
		if x > x1 or y > y1 or z > z1 or x + lx <= x0 or y + ly <= y0 or z + lz <= z0 then return end
		o.hurt[key] = true
		o.ver[key] = (o.ver[key] or 0) + 1
		if fine then
			table.insert(jobs, { x, y, z, lx, ly, lz, o = o, key = key, ver = o.ver[key] })
			-- выбито немного: старая стена постоит пару кадров за вспышкой, пока вырезается дыра
			if o.mesh[key] and left(o, b, x, y, z, lx, ly, lz) > 0.7 then
				if o.cl == 1 then draw(o, b, 1, o.col, o.walls, key, x, y, z, lx, ly, lz, true) end
				return
			end
		end
		if live then
			o.holed[key] = nil
			local l = o.mesh[key]
			if l then o.mesh[key] = nil for _, p in l do Mesh.toss(p) end end
			draw(o, b, 1, o.ch, o.root, key, x, y, z, lx, ly, lz)
			drop(o.col, key)
		elseif o.cl == 1 then draw(o, b, 1, o.col, o.walls, key, x, y, z, lx, ly, lz, true) end
	end)
	if o.cl > 1 then o.stale = true end
	if live then return end
	o.redo = true
	if o.name and o.lod > 0 and o.lod < 9 and next(o.mesh) and b.n < o.full * 0.85 then
		quick(o)
		if not o.busy and flat(o, workspace.CurrentCamera.CFrame.Position) < CUBES then task.spawn(build, o, 1) end
		return
	end
	if o.lod == 1 and not o.busy then task.spawn(build, o, 1) end -- рядом: вне очереди
end

function View.remove(id: number)
	local o = View.Objs[id]
	if not o then return end
	View.Objs[id], View.Live[id] = nil, nil
	poor[o] = nil
	release(o.ch) release(o.col) strip(o.mesh)
	if o.root then o.root.Parent, o.walls.Parent = nil, nil :: any end
end

-- ---------- дальность ----------
local function dist(o: Obj, eye: Vector3, dir: Vector3, zoom: number): number
	local d = flat(o, eye)
	-- в прицеле дом, на который смотришь, снова подробный
	if zoom < 0.75 and d > 60 then
		local to = o.at + o.size / 2 - eye
		if to.Unit:Dot(dir) > 0.985 then d *= zoom end
	end
	return d
end
local function want(o: Obj, d: number): number
	local now = o.lod
	local q = function(edge: number, best: number): boolean return d < edge * ((now ~= 0 and now <= best) and 1.12 or 1) end -- запас, чтобы на границе не мигало
	if MH.City and o.name then
		local big = max(o.size.X, o.size.Y, o.size.Z)
		if next(o.hurt) == nil then
			if q((big < 28 and 260 or big < 60 and 360 or NEAR) * reach, 1) then return 1 end
			return (big >= 47 or q(900, 2)) and 2 or 9
		end
		if q(big < 47 and 400 or 1300, 1) then return 1 end
		if big < 47 then return d < 1500 and 4 or 9 end
		return View.body(o).n > o.full * 0.9 and 3 or 4 -- 3: издалека дырочки не видно, стоит вид издалека
	end
	if o.name and next(o.hurt) == nil then
		if q(NEAR * reach, 1) then return 1 end
		local big = math.max(o.size.X, o.size.Y, o.size.Z)
		if q(big < 28 and 900 or big < 45 and 2600 or 1e6, 2) then return 2 end
		return 9 -- мелочь издалека не видна
	end
	if q(CUBES, 1) then return 1 end
	if q(CUBES * 3, 2) then return 2 end
	if q(CUBES * 9, 4) then return 4 end
	return 8
end

-- невидимые стены: рядом с игроком точные, дальше грубые, только чтобы в них попадали лучи прицела
local function wall(o: Obj, k: number)
	o.stale = false
	local col: Chunks = {}
	if k > 0 then
		local b = View.body(o)
		if k == 1 then
			each(o, function(key, x, y, z, lx, ly, lz)
				if not o.ch[key] or o.holed[key] or o.lod ~= 1 then draw(o, b, 1, col, o.walls, key, x, y, z, lx, ly, lz, true) end
				breathe()
			end)
		else
			local c = Vox.coarse(b, k)
			breathe()
			for cy = 0, (c.ny - 1) // 16 do
				for cz = 0, (c.nz - 1) // 16 do
					for cx = 0, (c.nx - 1) // 16 do draw(o, c, k, col, o.walls, cx + 64 * (cz + 64 * cy), cx * 16, cy * 16, cz * 16, 16, 16, 16, true) end
				end
			end
		end
	end
	if View.Objs[o.id] ~= o then release(col) return end
	release(o.col)
	o.col, o.cl = col, k
	if not o.changed and k ~= 1 then o.b = nil end -- целый дом не держим в памяти, его можно собрать снова
end
local function solid()
	local me = game:GetService("Players").LocalPlayer
	while not MH.City and next(View.Objs) == nil do task.wait() end
	if MH.City then View.Live2(me) return end
	while true do
		local eye = workspace.CurrentCamera.CFrame.Position
		local ch = me.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local p = root and root.Position + root.AssemblyLinearVelocity * 0.4 or eye
		local best, score, to = nil :: Obj?, math.huge, 0
		for _, o in View.Objs do
			local d = flat(o, p)
			local k = 0
			if d < (o.cl == 1 and 95 or 75) then k = 1 elseif d < (phone and 400 or 900) then k = 4 end
			if not o.name and o.lod >= 1 and o.lod <= 4 then k = 0 end -- куча сама себе стена
			if (k ~= o.cl or o.stale) and d < score then best, score, to = o, d, k end
		end
		if best then
			t0 = os.clock()
			local ok, e = pcall(wall, best, to)
			if not ok then best.cl = to best.stale = false warn("[VoxView] " .. tostring(e)) end
			if score > 100 then Run.Heartbeat:Wait() end
		else task.wait(0.15) end
	end
end

-- ---------- город ----------
-- Домов в мегаполисе тысячи. Издалека каждый стоит парой плоских коробок со снимками стен, подробный только тот, что рядом.
-- Подробный дом собран секциями по 64 стада, общими у всех таких домов. Пробили: в задетой секции пробитые куски вырезаются
-- отдельно (carve), остаток секции собирается заново.
local AWAKE, ASLEEP = 950, 1080
local beds = Grid.new() -- где стоят все постройки города
local faraway = Instance.new("Folder") faraway.Name = "Дома вдали" faraway.Parent = home
local queue: { Obj } = {} -- кому ещё не поставили вид издалека
View.Sect = {} :: { [Obj]: { [number]: { [number]: boolean } } } -- какие куски секций ждут, пока их вырежут
function View.sleeper(o: Obj)
	beds:add(o.id, o.at.X, o.at.Z, o.at.X + o.size.X, o.at.Z + o.size.Z)
	if max(o.size.X, o.size.Y, o.size.Z) >= 47 then table.insert(queue, o) else o.lod = 9 end
end
local function wake(o: Obj)
	if View.Live[o.id] == o then return end
	if not o.root then
		local f = Instance.new("Folder") f.Name = tostring(o.id) f.Parent = home
		local w = Instance.new("Folder") w.Name = "Стены" w.Parent = home
		o.root, o.walls = f, w
		o.look = View.look(o.name)
	end
	View.Live[o.id] = o
end
View.wake = wake
-- ключ секции в o.mesh: -2 и ниже (-1 занят видом издалека)
local function sectKey(s: number): number return -2 - s end
local function cellAt(key: number): (number, number, number) return key % 64, key // 4096, key // 64 % 64 end
-- подробный вид дома: целые секции общие, у пробитых куски вырезаны. false: нет памяти
function View.section(o: Obj, f: Instance, mesh: any, ch: Chunks, holed: { [number]: boolean }): boolean
	local all = Mesh.sects(o.name, breathe)
	if not all then return false end
	o.look = View.look(o.name)
	local b = next(o.hurt) and View.body(o) or nil
	if b and b.n < o.full * 0.35 then -- мало что осталось: одни кубики
		each(o, function(key, x, y, z, lx, ly, lz) draw(o, b, 1, ch, f, key, x, y, z, lx, ly, lz) breathe() end)
		return true
	end
	local skip: { [number]: { [number]: boolean } } = {}
	for key in table.clone(o.hurt) do
		local cx, cy, cz = cellAt(key)
		local x, y, z, lx, ly, lz = region(o, cx, cy, cz)
		local bits, rim = carve(o, b :: any, key, x, y, z, lx, ly, lz)
		breathe()
		if bits == "clean" then o.hurt[key] = nil continue end
		local s = Mesh.sect(cx, cy, cz)
		if not skip[s] then skip[s] = {} end
		skip[s][key] = true
		if bits then
			local l = {}
			mesh[key] = l
			Mesh.set(bits, o.cf, f, l)
			edge(o, rim :: any, ch, f, key, x, y, z)
			holed[key] = true
		else draw(o, b :: any, 1, ch, f, key, x, y, z, lx, ly, lz) end
		breathe()
	end
	for s, bits in all do
		local l = {}
		mesh[sectKey(s)] = l
		if not skip[s] then Mesh.put(bits, o.cf, 1, f, l, true)
		else
			local rest = Mesh.left(o.name, s, skip[s], breathe)
			if rest then Mesh.set(rest, o.cf, f, l) end
		end
		breathe()
	end
	return true
end
-- заново собрать задетую секцию
function View.fix(o: Obj, s: number)
	local set = View.Sect[o] and View.Sect[o][s]
	if not set then return end
	View.Sect[o][s] = nil
	local root = o.root
	local function live(): boolean return View.Objs[o.id] == o and o.lod == 1 and not o.busy and o.root == root and not o.mesh[-1] end
	if not live() then return end
	local b = View.body(o)
	t0 = os.clock()
	local new = {}
	for key in set do
		local cx, cy, cz = cellAt(key)
		local x, y, z, lx, ly, lz = region(o, cx, cy, cz)
		local ok, bits, rim = pcall(carve, o, b, key, x, y, z, lx, ly, lz)
		if not ok then warn("[VoxView] дыра: " .. tostring(bits)) bits = nil end
		new[key] = { bits, rim, x, y, z, lx, ly, lz }
		breathe()
	end
	local skip = {}
	for key in o.hurt do local cx, cy, cz = cellAt(key) if Mesh.sect(cx, cy, cz) == s and not (new[key] and new[key][1] == "clean") then skip[key] = true end end
	local rest = Mesh.left(o.name, s, skip, breathe)
	if not live() then
		for _, q in new do if q[1] and q[1] ~= "clean" then for _, e in q[1] do Mesh.toss(e.p) end end end
		for _, e in rest or {} do Mesh.toss(e.p) end
		return
	end
	local function clear(key: number) local l = o.mesh[key] if l then o.mesh[key] = nil for _, p in l do Mesh.toss(p) end end end
	clear(sectKey(s))
	if rest then local l = {} o.mesh[sectKey(s)] = l Mesh.set(rest, o.cf, root, l) end
	for key, q in new do
		clear(key)
		local bits, rim, x, y, z, lx, ly, lz = table.unpack(q, 1, 8)
		o.holed[key] = nil
		if bits == "clean" then o.hurt[key] = nil drop(o.ch, key) drop(o.col, key) continue end
		if bits then
			local l = {}
			o.mesh[key] = l
			o.holed[key] = true
			Mesh.set(bits, o.cf, root, l)
			drop(o.ch, key)
			edge(o, rim, o.ch, root, key, x, y, z)
			if o.col[key] then draw(o, b, 1, o.col, o.walls, key, x, y, z, lx, ly, lz, true) end
		else
			draw(o, b, 1, o.ch, root, key, x, y, z, lx, ly, lz)
			drop(o.col, key)
		end
	end
end
-- дом города изменился в этих клетках
function View.crack(o: Obj, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number)
	wake(o)
	local b = View.body(o)
	local live = o.lod == 1 and not o.mesh[-1] and not o.busy
	local fine = live and b.n > o.full * 0.35
	local sets = View.Sect[o]
	each(o, function(key, x, y, z, lx, ly, lz)
		if x > x1 or y > y1 or z > z1 or x + lx <= x0 or y + ly <= y0 or z + lz <= z0 then return end
		o.hurt[key] = true
		if o.col[key] then draw(o, b, 1, o.col, o.walls, key, x, y, z, lx, ly, lz, true) end
		if not fine then return end
		local cx, cy, cz = cellAt(key)
		local s = Mesh.sect(cx, cy, cz)
		if not sets then sets = {} View.Sect[o] = sets end
		if not sets[s] then sets[s] = {} table.insert(jobs, { o = o, sect = s }) end
		sets[s][key] = true
	end)
	if fine then return end
	o.redo = true
	if o.lod > 0 and o.lod < 9 and next(o.mesh) and b.n < o.full * 0.9 then quick(o) end
	if not o.busy and flat(o, workspace.CurrentCamera.CFrame.Position) < 700 then task.spawn(build, o, 1) end
end
-- стены вокруг игрока: только куски, до которых рукой подать, в небоскрёбе их тысячи
local SOLID = 52
local touched: { [Obj]: boolean } = {}
function View.Live2(me: Player)
	while true do
		local ch = me.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local p = root and root.Position + root.AssemblyLinearVelocity * 0.3 or workspace.CurrentCamera.CFrame.Position
		t0 = os.clock()
		for o in touched do
			local any = false
			for key in o.col do
				local cx, cy, cz = cellAt(key)
				local x, y, z, lx, ly, lz = region(o, cx, cy, cz)
				local l = p - o.at
				if View.Objs[o.id] ~= o or max(x - l.X, l.X - x - lx) > SOLID + 14 or max(y - l.Y, l.Y - y - ly) > SOLID + 14 or max(z - l.Z, l.Z - z - lz) > SOLID + 14 then drop(o.col, key) else any = true end
			end
			if not any then touched[o] = nil o.cl = 0 end
		end
		for _, id in beds:near(p.X - SOLID, p.Z - SOLID, p.X + SOLID, p.Z + SOLID) do
			local o = View.Objs[id]
			if not o or not o.name or flat(o, p) > SOLID then continue end
			wake(o)
			local l = p - o.at
			local s, r = o.size, o.rot
			local W, D = s.X, s.Z
			if r % 2 == 1 then W, D = D, W end
			local mx, mz = l.X, l.Z -- место игрока в клетках модели
			if r == 1 then mx, mz = l.Z, D - l.X elseif r == 2 then mx, mz = W - l.X, D - l.Z elseif r == 3 then mx, mz = W - l.Z, l.X end
			local b = View.body(o)
			for cy = max(0, (l.Y - SOLID) // 16), min((s.Y - 1) // 16, (l.Y + SOLID) // 16) do
				for cz = max(0, (mz - SOLID) // 16), min((D - 1) // 16, (mz + SOLID) // 16) do
					for cx = max(0, (mx - SOLID) // 16), min((W - 1) // 16, (mx + SOLID) // 16) do
						local key = cx + 64 * (cz + 64 * cy)
						if o.col[key] or (o.ch[key] and not o.holed[key] and o.lod == 1) then continue end
						local x, y, z, lx, ly, lz = region(o, cx, cy, cz)
						draw(o, b, 1, o.col, o.walls, key, x, y, z, lx, ly, lz, true)
						touched[o] = true o.cl = 1
						if os.clock() - t0 > 0.004 then Run.Heartbeat:Wait() t0 = os.clock() end
					end
				end
			end
		end
		task.wait(0.1)
	end
end
-- кто рядом, тот просыпается, кто остался далеко, засыпает
local function town()
	local n = 0
	while true do
		local cam = workspace.CurrentCamera
		local eye, dir = cam.CFrame.Position, cam.CFrame.LookVector
		for _, id in beds:near(eye.X - AWAKE, eye.Z - AWAKE, eye.X + AWAKE, eye.Z + AWAKE) do
			local o = View.Objs[id]
			if o and View.Live[id] ~= o and (o.lod ~= 0 or n > 8) and flat(o, eye) < AWAKE then wake(o) end
		end
		local zoom = math.tan(math.rad(cam.FieldOfView / 2)) / math.tan(math.rad(35))
		if zoom < 0.75 then -- прицел: ещё и те, на кого смотришь
			for t = AWAKE, min(3600, AWAKE / zoom), 150 do
				local q = eye + dir * t
				for _, id in beds:near(q.X - 90, q.Z - 90, q.X + 90, q.Z + 90) do local o = View.Objs[id] if o then wake(o) end end
			end
		end
		n += 1
		if n % 4 == 0 and zoom >= 0.75 then
			for id, o in View.Live do
				if o.name and not o.busy and not o.redo and next(o.hurt) == nil and next(o.col) == nil and (o.lod == 2 or o.lod == 9) and flat(o, eye) > ASLEEP then View.Live[id] = nil end
			end
		end
		task.wait(0.25)
	end
end
-- виды издалека всем домам: сначала ближним. Снимки фасадов общие, поэтому это дёшево
local function skyline()
	while true do
		if #queue == 0 then View.Skyline = true task.wait(0.3) continue end
		local list = queue
		queue = {}
		local eye = workspace.CurrentCamera.CFrame.Position
		table.sort(list, function(a, b) return (a.at - eye).Magnitude < (b.at - eye).Magnitude end)
		local t = os.clock()
		for _, o in list do
			if View.Objs[o.id] ~= o or o.lod ~= 0 or o.busy then continue end
			local bits = Mesh.whole(o.name, true, function() if os.clock() - t > 0.006 then Run.Heartbeat:Wait() t = os.clock() end end, true)
			if View.Objs[o.id] ~= o or o.lod ~= 0 or o.busy or not bits then continue end
			local l = {}
			Mesh.put(bits, o.cf, 1, faraway, l, o.size.Y > 20)
			o.mesh[-1] = l
			o.lod = 2
			if os.clock() - t > 0.006 then Run.Heartbeat:Wait() t = os.clock() end
		end
	end
end

function View.start()
	-- рисунки обломков нужны в первый же взрыв: греем их заранее крошечными кубиками под картой
	task.spawn(function()
		local f, l = Instance.new("Folder"), {}
		f.Name = "Рисунки обломков"
		for _, v in MS:GetChildren() do
			if v:IsA("MaterialVariant") and (v.Name:sub(1, 4) == "Vox_" or v.Name == "Cube1") then
				local p = Instance.new("Part")
				p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false
				p.Size = Vector3.one * 0.2 p.Position = Vector3.new(#l * 0.3, -60, 0)
				p.Material = v.BaseMaterial p.MaterialVariant = v.Name p.Parent = f
				table.insert(l, v) table.insert(l, p)
			end
		end
		f.Parent = home
		pcall(function() game:GetService("ContentProvider"):PreloadAsync(l) end)
	end)
	task.spawn(solid)
	task.spawn(mend)
	task.spawn(function()
		while next(View.Objs) == nil do task.wait() end
		if MH.City then task.spawn(town) skyline() end
	end)
	task.spawn(function()
		local seen, last = 0, 0
		while true do
			task.wait(1)
			if Mesh.Short ~= seen then
				seen, last = Mesh.Short, os.clock()
				reach = max(0.45, reach * 0.88)
			elseif Mesh.Used < Mesh.LIMIT - Mesh.spare() - 9000 then reach = min(1, reach * 1.02) end
			workspace:SetAttribute("reach", reach)
			if os.clock() - last > 4.5 then -- ближний дом, которому не хватило места, пробует ещё раз
				local eye = workspace.CurrentCamera.CFrame.Position
				local best, score = nil :: Obj?, NEAR * reach
				for _, o in View.Live do
					if poor[o] or (o.lod == 1 and o.name and o.mesh[-1]) then
						local d = poor[o] and -1 or flat(o, eye)
						if d < score and not o.busy then best, score = o, d end
					end
				end
				if best then
					for _, o in View.Live do -- вместе с ним все такие же: модель у них одна
						if o.name == best.name and not o.busy and (poor[o] or (o.lod == 1 and o.mesh[-1])) then o.redo = true end
					end
				end
			end
		end
	end)
	-- Кого ещё совсем не видно, тот сразу получает простой вид, не дожидаясь, пока соберутся подробные дома:
	-- прыгнул игрок в другое место или вышел на карту, пустых мест вокруг быть не должно
	local function unseen(o: Obj): boolean return (o.lod == 0 or o.lod == 9) and o.name ~= nil and next(o.hurt) == nil end
	task.spawn(function()
		while next(View.Objs) == nil do task.wait() end
		if MH.City then return end
		while true do
			local cam = workspace.CurrentCamera
			local eye, dir = cam.CFrame.Position, cam.CFrame.LookVector
			local zoom = math.tan(math.rad(cam.FieldOfView / 2)) / math.tan(math.rad(35))
			local list = {}
			for _, o in View.Live do
				if not unseen(o) or o.busy then continue end
				local d = dist(o, eye, dir, zoom)
				local w = want(o, d)
				if w ~= o.lod then table.insert(list, { o = o, d = d, w = w == 9 and 9 or 2 }) end
			end
			table.sort(list, function(a, b) return a.d < b.d end)
			local t = os.clock()
			local from = t
			for _, q in list do
				if unseen(q.o) and not q.o.busy then t0 = t build(q.o, q.w) end
				if os.clock() - t > 0.005 then
					Run.Heartbeat:Wait()
					t = os.clock()
					if t - from > 0.25 then break end -- игрок мог уйти: список заново
				end
			end
			task.wait(#list == 0 and 0.1 or 0)
		end
	end)
	task.spawn(function()
		while true do
			-- самый важный дом: ближний
			local cam = workspace.CurrentCamera
			local eye, dir = cam.CFrame.Position, cam.CFrame.LookVector
			local zoom = math.tan(math.rad(cam.FieldOfView / 2)) / math.tan(math.rad(35))
			local best, score, lod = nil :: Obj?, math.huge, 1
			local blank = false
			local warm, warmD = nil :: Obj?, phone and 0 or 130
			for _, o in View.Live do
				local d = dist(o, eye, dir, zoom)
				local w = want(o, d)
				if (w ~= o.lod or o.redo) and not o.busy then
					if not MH.City and unseen(o) then blank = true continue end -- их ставит соседний поток
					local s = d * (o.lod == 0 and 0.5 or 1)
					if s < score then best, score, lod = o, s, w end
				end
				if d < warmD and o.name and not MH.City and not Mesh.has(o.name) then warm, warmD = o, d end
			end
			t0 = os.clock()
			if best then
				build(best, lod)
				if lod < 9 then Run.Heartbeat:Wait() end
			elseif warm then -- всё нарисовано: заранее режем на куски ближние модели, чтобы пробоина появилась сразу
				local ok, e = pcall(Mesh.cells, warm.name, breathe)
				if not ok then warn("[VoxView] " .. tostring(e)) task.wait(1) end
			else
				if not blank then View.Idle = true end -- всё, что нужно, нарисовано
				task.wait(blank and 0.05 or 0.2)
			end
		end
	end)
end

return View
