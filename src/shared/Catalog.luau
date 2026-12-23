--!strict
-- Числа всей наземной техники: скорость, башня, снаряды, броня, начинка. Модели лежат в Machines.
-- Скорость в км/ч (1 км/ч почти равен 1 стаду в секунду), броня и пробитие в миллиметрах, места начинки в кубиках от середины машины.
-- arc: насколько градусов башня поворачивается в каждую сторону (нет числа = крутится кругом). seats: сколько мест.
-- second: что делает второй игрок: mg пулемёт на крыше, main забирает башню и пушку у водителя. Остальные едут под бронёй.
-- pen: пробитие на 100 метрах, far: во сколько раз слабеет каждые 700 метров (1 = не слабеет, так у ракет и кумулятивных).
local V = Vector3.new
local M = 3.57
local C = { M = M }

-- снаряды: kind ap бронебойный (пробивает больше всех, дыра в стене узкая), heat обычный (всё средне), he осколочно-фугасный (огромная дыра в стене, танку почти ничего, пробитый БТР уничтожен; hole радиус дыры), atgm ракета по проводу, mg пулемёт
local function ap(pen: number, v: number, dmg: number) return { kind = "ap", name = "Бронебойный", pen = pen, far = 0.6, v = v, dmg = dmg, r = 2 } end
local function heat(pen: number, v: number, dmg: number) return { kind = "heat", name = "Обычный", pen = pen, far = 1, v = v, dmg = dmg, r = 4.5 } end
local function he(pen: number, v: number, r: number, dmg: number) return { kind = "he", name = "Осколочно-фугасный", pen = pen, far = 1, v = v, dmg = dmg, r = r, hole = r * 1.5 } end

-- начинка: id, часть, место, размер, прочность. crew = член экипажа
type Mod = { id: string, part: string, at: Vector3, r: number, hp: number, crew: boolean? }
-- load: есть заряжающий и боеукладка в корме башни, rack: ещё одна укладка в корпусе рядом с механиком
local function tank(tz: number, back: number, load: boolean, rack: boolean?): { Mod }
	local t: { Mod } = {
		{ id = "driver", part = "hull", at = V(0, 9, -21), r = 4, hp = 60, crew = true },
		{ id = "gunner", part = "turret", at = V(-6, 15, tz - 2), r = 4, hp = 60, crew = true },
		{ id = "commander", part = "turret", at = V(6, 16, tz + 4), r = 4, hp = 60, crew = true },
		{ id = "engine", part = "hull", at = V(0, 8, 25), r = 9, hp = 160 },
		{ id = "fuel", part = "hull", at = V(-10, 8, -15), r = 4.5, hp = 70 },
		{ id = "ammo", part = load and "turret" or "hull", at = load and V(0, 17, tz + back) or V(0, 5, tz), r = load and 5 or 7, hp = 60 },
		{ id = "breech", part = "turret", at = V(0, 17, tz - 9), r = 3.5, hp = 90 },
	}
	if rack then table.insert(t, { id = "rack", part = "hull", at = V(-9, 8, -20), r = 4, hp = 60 }) end
	if load then table.insert(t, { id = "loader", part = "turret", at = V(-6, 15, tz + 6), r = 4, hp = 60, crew = true }) end
	return t
end
local function btr(tz: number): { Mod }
	return {
		{ id = "driver", part = "hull", at = V(-6, 13, -28), r = 4, hp = 50, crew = true },
		{ id = "commander", part = "hull", at = V(6, 13, -28), r = 4, hp = 50, crew = true },
		{ id = "gunner", part = "hull", at = V(0, 14, tz), r = 5, hp = 50, crew = true },
		{ id = "engine", part = "hull", at = V(0, 11, 27), r = 8, hp = 110 },
		{ id = "fuel", part = "hull", at = V(8, 9, 14), r = 4.5, hp = 60 },
		{ id = "ammo", part = "turret", at = V(0, 21, tz + 2), r = 4, hp = 60 },
	}
end
local jeep: { Mod } = {
	{ id = "driver", part = "hull", at = V(-6, 13, -2), r = 4, hp = 40, crew = true },
	{ id = "gunner", part = "turret", at = V(0, 21, 4), r = 4, hp = 40, crew = true },
	{ id = "engine", part = "hull", at = V(0, 10, -19), r = 6, hp = 70 },
	{ id = "fuel", part = "hull", at = V(5, 8, 18), r = 4, hp = 50 },
}

C.List = {
	{ id = "t90m", file = "T90M", name = "Т-90М", kind = "tank", seats = 4, second = "mg", mass = 48, vmax = 60, vback = 12, acc = 13, turn = 38, tur = 40, elev = 20, lo = -6, hi = 14,
		hull = { front = 230, side = 80, rear = 45, top = 35, low = 20 }, turret = { front = 480, side = 220, rear = 60, top = 40, low = 30 }, era = true,
		guns = { { name = "125 мм", reload = 7, kick = 1, back = 9, shells = { ap(620, 1700, 100), heat(560, 905, 120), he(45, 850, 7, 170), { kind = "atgm", name = "Ракета", pen = 850, far = 1, v = 350, dmg = 150, r = 5 } }, ammo = { 20, 8, 10, 4 } }, { name = "7,62 мм", mg = true, rpm = 700, ammo = { 1250 }, shells = { { kind = "mg", name = "Пулемёт", pen = 9, far = 0.4, v = 820, dmg = 32, r = 0 } } }, { name = "12,7 мм", mg = true, big = true, roof = true, rpm = 600, ammo = { 300 }, shells = { { kind = "mg", name = "12,7 мм", pen = 22, far = 0.5, v = 860, dmg = 48, r = 0 } } } },
		mods = tank(-4, 0, false), cam = 34 },
	{ id = "m1a2", file = "M1A2", name = "М1А2 Абрамс", kind = "tank", seats = 4, second = "mg", mass = 66, vmax = 67, vback = 38, acc = 14, turn = 36, tur = 42, elev = 22, lo = -10, hi = 20,
		hull = { front = 220, side = 65, rear = 35, top = 32, low = 20 }, turret = { front = 520, side = 240, rear = 50, top = 35, low = 30 }, era = false,
		guns = { { name = "120 мм", reload = 6.5, kick = 1, back = 9, shells = { ap(680, 1650, 100), heat(500, 1140, 130), he(50, 1000, 6.5, 160) }, ammo = { 20, 12, 8 } }, { name = "7,62 мм", mg = true, rpm = 750, ammo = { 2400 }, shells = { { kind = "mg", name = "Пулемёт", pen = 9, far = 0.4, v = 850, dmg = 32, r = 0 } } }, { name = "12,7 мм", mg = true, big = true, roof = true, rpm = 600, ammo = { 300 }, shells = { { kind = "mg", name = "12,7 мм", pen = 22, far = 0.5, v = 860, dmg = 48, r = 0 } } } },
		mods = tank(1, 20, true), vent = true, arc = 90, cam = 36 },
	{ id = "leo2", file = "Leo2", name = "Леопард 2А7", kind = "tank", seats = 4, second = "mg", mass = 64, vmax = 68, vback = 31, acc = 15, turn = 38, tur = 42, elev = 22, lo = -9, hi = 20,
		hull = { front = 225, side = 70, rear = 35, top = 32, low = 20 }, turret = { front = 540, side = 210, rear = 45, top = 35, low = 30 }, era = false,
		guns = { { name = "120 мм", reload = 6.5, kick = 1, back = 9, shells = { ap(690, 1750, 100), heat(500, 1140, 130), he(50, 1000, 6.5, 160) }, ammo = { 20, 12, 8 } }, { name = "7,62 мм", mg = true, rpm = 1100, ammo = { 2400 }, shells = { { kind = "mg", name = "Пулемёт", pen = 9, far = 0.4, v = 820, dmg = 30, r = 0 } } }, { name = "12,7 мм", mg = true, big = true, roof = true, rpm = 600, ammo = { 300 }, shells = { { kind = "mg", name = "12,7 мм", pen = 22, far = 0.5, v = 860, dmg = 48, r = 0 } } } },
		mods = tank(1, 18, true, true), vent = true, arc = 90, cam = 36 },
	{ id = "btr80", file = "BTR80", name = "БТР-80", kind = "wheel", seats = 13, second = "main", mass = 14, vmax = 80, vback = 16, acc = 15, turn = 46, tur = 50, elev = 40, lo = -4, hi = 60, free = true,
		hull = { front = 10, side = 8, rear = 7, top = 6, low = 6 }, turret = { front = 9, side = 8, rear = 7, top = 6, low = 6 }, era = false,
		guns = { { name = "14,5 мм", mg = true, big = true, rpm = 600, ammo = { 500 }, kick = 0.08, back = 1.4, shells = { { kind = "mg", name = "14,5 мм", pen = 40, far = 0.5, v = 1000, dmg = 60, r = 0 } } }, { name = "7,62 мм", mg = true, rpm = 700, ammo = { 2000 }, shells = { { kind = "mg", name = "Пулемёт", pen = 9, far = 0.4, v = 820, dmg = 32, r = 0 } } } },
		mods = btr(-13), cam = 32 },
	{ id = "btr82", file = "BTR82", name = "БТР-82А", kind = "wheel", seats = 13, second = "main", mass = 15, vmax = 80, vback = 16, acc = 16, turn = 46, tur = 60, elev = 50, lo = -5, hi = 70,
		hull = { front = 14, side = 10, rear = 8, top = 7, low = 7 }, turret = { front = 12, side = 9, rear = 8, top = 7, low = 7 }, era = false,
		guns = { { name = "30 мм", mg = true, big = true, rpm = 330, ammo = { 200, 100 }, kick = 0.16, back = 2, shells = { { kind = "ap", name = "Бронебойный", pen = 70, far = 0.6, v = 1100, dmg = 45, r = 0.9 }, { kind = "he", name = "Осколочный", pen = 12, far = 1, v = 960, dmg = 50, r = 1.7 } } }, { name = "7,62 мм", mg = true, rpm = 700, ammo = { 2000 }, shells = { { kind = "mg", name = "Пулемёт", pen = 9, far = 0.4, v = 820, dmg = 32, r = 0 } } } },
		mods = btr(-13), cam = 32 },
	{ id = "m1151", file = "M1151", name = "М1151 с пулемётом", kind = "wheel", seats = 4, second = "main", mass = 5, vmax = 113, vback = 26, acc = 24, turn = 62, tur = 110, elev = 80, lo = -15, hi = 60, free = true,
		hull = { front = 9, side = 8, rear = 6, top = 5, low = 6 }, turret = { front = 8, side = 8, rear = 0, top = 0, low = 3 }, era = false,
		guns = { { name = "12,7 мм", mg = true, big = true, rpm = 550, ammo = { 600 }, kick = 0.05, back = 0.8, shells = { { kind = "mg", name = "12,7 мм", pen = 22, far = 0.5, v = 890, dmg = 48, r = 0 } } } },
		mods = jeep, cam = 26 },
	{ id = "m1151t", file = "M1151T", name = "М1151 с ракетой", kind = "wheel", seats = 4, second = "main", mass = 5.4, vmax = 105, vback = 26, acc = 22, turn = 60, tur = 70, elev = 50, lo = -10, hi = 25,
		hull = { front = 9, side = 8, rear = 6, top = 5, low = 6 }, turret = { front = 8, side = 8, rear = 0, top = 0, low = 3 }, era = false,
		guns = { { name = "Ракета", reload = 9, kick = 0.1, back = 0, shells = { { kind = "atgm", name = "Ракета", pen = 900, far = 1, v = 280, dmg = 160, r = 6 } }, ammo = { 8 } } },
		mods = jeep, cam = 26 },
} :: { any }
C.By = {} :: { [string]: any }
-- авиация есть только в новых моделях: без ReplicatedStorage.MachineArt её нет
local Air = (require :: any)((script.Parent :: any).Air)
C.KMH = Air.KMH
local Art = game:GetService("ReplicatedStorage"):FindFirstChild("MachineArt")
for _, m in Air.List do
	local file = (script.Parent :: any).Machines:FindFirstChild(m.id .. ".data")
	if Art and Art:FindFirstChild(m.id) and file then Air.load(m, (require :: any)(file)[m.id].arms) table.insert(C.List, m) end
end
for _, m in C.List do C.By[m.id] = m end
C.ModName = { driver = "Механик", gunner = "Наводчик", commander = "Командир", loader = "Заряжающий", engine = "Двигатель", fuel = "Бак", ammo = "Боеукладка", rack = "Укладка в корпусе", breech = "Казённик", trackL = "Левая гусеница", trackR = "Правая гусеница", pilot = "Лётчик", engineL = "Левый двигатель", engineR = "Правый двигатель", wingL = "Левое крыло", wingR = "Правое крыло", tail = "Хвост", rotor = "Несущий винт", trotor = "Хвостовой винт" }

-- пробитие снаряда на расстоянии dist стадов
-- как называется место
function C.seat(c: any, i: number): string
	if c.air then return i == 1 and "Лётчик" or i == 2 and "Стрелок" or "Десант" end
	return i == 1 and (c.kind == "tank" and "Командир танка" or "Водитель") or i == 2 and (c.second == "mg" and "Пулемётчик" or "Наводчик") or "Десант"
end
-- угол башни с учётом упора
function C.yaw(c: any, want: number): number
	return c.arc and math.clamp(want, -math.rad(c.arc), math.rad(c.arc)) or want
end
function C.pen(s: any, dist: number): number
	return s.pen * s.far ^ math.max(0, (dist / M - 100) / 700)
end

-- новые модели: kind -> файл Machines/<файл>.data. Работают, когда в ReplicatedStorage.MachineArt лежит собранная модель (tools/studio/machines.luau)
C.Data = { t90m = "t90", btr80 = "btr", btr82 = "btr" } :: { [string]: string }
local RUN: { [string]: number } = {} -- запись кубиков: буква = номер, число = сколько подряд
for i = 1, 67 do RUN[("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,-./:;"):sub(i, i)] = i - 1 end
local function unrun(s: string, n: number): buffer
	local b, at = buffer.create(n), 0
	for c, k in s:gmatch("(%D)(%d*)") do
		local q = tonumber(k) or 1
		buffer.fill(b, at, RUN[c], q)
		at += q
	end
	return b
end
-- какой файл у вида и есть ли к нему модель
function C.art(id: string): Instance?
	local f = game:GetService("ReplicatedStorage"):FindFirstChild("MachineArt")
	return f and f:FindFirstChild(id)
end
local function fresh(id: string): any
	local mod = C.art(id) and (script.Parent :: any).Machines:FindFirstChild((C.Data[id] or id) .. ".data")
	if not mod then return nil end
	local d = (require :: any)(mod)[id]
	if not d then return nil end
	local Kit = (require :: any)((script.Parent :: any).Kit)
	local info = (require :: any)((script.Parent :: any).MachineParts)[id].parts
	local s = d.cell or 0.357
	local c = {} for i, q in d.cam do c[i] = Color3.fromRGB(q[1], q[2], q[3]) end
	local spec = { id = id, cell = s, pal = Kit.pal(c[1], c[2], c[3]), art = id, parts = {}, muzzle = V(d.muzzle[1], d.muzzle[2], d.muzzle[3]), arms = d.arms }
	for i, p in d.parts do
		local n = p.nx * p.ny * p.nz
		local at, pivot = V(p.at[1], p.at[2], p.at[3]), V(p.pivot[1], p.pivot[2], p.pivot[3])
		local b = { nx = p.nx, ny = p.ny, nz = p.nz, v = unrun(p.v, n), lab = unrun(p.l, n), rounds = {}, mesh = {}, box = {} :: any }
		local k = 0 -- где лежит каждый кусок
		for y = 0, p.ny - 1 do for z = 0, p.nz - 1 do for x = 0, p.nx - 1 do
			if buffer.readu8(b.v, k) ~= 0 then
				local l = buffer.readu8(b.lab, k)
				local q = b.box[l]
				if not q then b.box[l] = { x, y, z, x + 1, y + 1, z + 1 }
				else q[1], q[2], q[3], q[4], q[5], q[6] = math.min(q[1], x), math.min(q[2], y), math.min(q[3], z), math.max(q[4], x + 1), math.max(q[5], y + 1), math.max(q[6], z + 1) end
			end
			k += 1
		end end end
		local function put(name: string, lab: number, o: CFrame, more: any?)
			local q = b.box[lab] or { 0, 0, 0, 0, 0, 0 }
			local it = { k = "mesh", n = name, lab = lab, m = 0, o = o, x0 = q[1], y0 = q[2], z0 = q[3], x1 = q[4], y1 = q[5], z1 = q[6] }
			for a, w in more or {} do it[a] = w end
			table.insert(b.mesh, it)
		end
		for _, q in p.m do put(q[1], q[2], CFrame.new(V(q[3], q[4], q[5]) - pivot * s)) end
		if i == 1 then
			-- катки и колёса: ось стоит на месте, модель крутится вокруг неё
			for _, w in d.wheels do
				local a = info[w.g .. "_1"]
				put(w.g .. "_1", w.ch, CFrame.new(a[5], a[6], a[7]), { spin = { at = CFrame.new(V(w.at[1], w.at[2], w.at[3]) * s), side = w.side, steer = w.steer, r = w.r * s, z = w.at[3] } })
			end
			for _, w in d.rotors or {} do
				local a = info[w.g .. "_1"]
				put(w.g .. "_1", 200 + (w.axis == "x" and 1 or 0), CFrame.new(a[5], a[6], a[7]), { spin = { at = CFrame.new(V(w.at[1], w.at[2], w.at[3]) * s) * CFrame.Angles(0, 0, math.rad(w.cant or 0)), axis = w.axis } })
			end
		end
		if i == 1 and #(d.arms or {}) > 0 then -- ракеты, бомбы и баки под крыльями
			local A = (require :: any)((script.Parent :: any).Machines["arms.data"])
			for j, a in d.arms do
				local q = A[a[1]]
				if q then put(q[1], 210 + j, CFrame.new(a[2], a[3], a[4]) * CFrame.Angles(0, 0, math.rad(a[5])) * CFrame.new(q[2], q[3], q[4]), { src = "arms", arm = j }) end
			end
		end
		spec.parts[i] = { name = p.name, at = at, pivot = pivot, parent = p.parent, b = b }
	end
	return spec
end

local specs: { [string]: any } = {}
-- чертёж из кубиков, один на вид машины
function C.spec(id: string): any
	if not specs[id] then specs[id] = fresh(id) or (require :: any)((script.Parent :: any).Machines[C.By[id].file])() end
	return specs[id]
end
return C
