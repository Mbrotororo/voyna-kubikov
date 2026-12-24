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
local function he(pen: number, v: number, r: number, dmg: number) return { kind = "he", name = "Осколочно-фугасный", pen = pen, far = 1, v = v, dmg = dmg, r = r, hole = r * 1.5, pit = r >= 5 and 1.5 or nil } end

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
		guns = { { name = "30 мм", mg = true, big = true, air = true, rpm = 330, ammo = { 200, 100 }, kick = 0.16, back = 2, shells = { { kind = "ap", name = "Бронебойный", pen = 70, far = 0.6, v = 1100, dmg = 45, r = 0.9 }, { kind = "he", name = "Осколочный", pen = 12, far = 1, v = 960, dmg = 50, r = 1.7 } } }, { name = "7,62 мм", mg = true, rpm = 700, ammo = { 2000 }, shells = { { kind = "mg", name = "Пулемёт", pen = 9, far = 0.4, v = 820, dmg = 32, r = 0 } } } },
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
local LEND: { [string]: string } = {}
if game:GetService("RunService"):IsStudio() then for a, b in ((game:GetService("ReplicatedStorage"):GetAttribute("Lend") or "") :: string):gmatch("(%w+)=(%w+)") do LEND[a] = b end end
-- новая наземная техника лежит списком в Park: только та, к которой есть модель
for _, m in (require :: any)((script.Parent :: any).Park).make({ ap = ap, heat = heat, he = he, tank = tank }) do
	local file = (script.Parent :: any).Machines:FindFirstChild((m.data or m.id) .. ".data")
	m.lend = LEND[m.id] -- проба в Studio: модель взаймы у другой машины, пока своя не готова
	if not m.lend and not (Art and Art:FindFirstChild(m.id) and file) then continue end
	local g = (require :: any)((script.Parent :: any).ParkMods)[m.id] or {}
	m.file = m.id
	m.mods = g.mods or tank(0, 14, false) -- места экипажа, баков и снарядов сняты с модели
	m.tubes = g.tubes -- откуда выходят ракеты
	table.insert(C.List, m)
end
for _, m in C.List do C.By[m.id] = m end
-- дальность каждого орудия в метрах (sh.max): дальше снаряд не летит. У танка своя, если стоит c.max; больше 2 км ни у кого
for _, c in C.List do for _, w in c.guns do for _, sh in w.shells do
	if sh.max or w.hang or w.sam then continue end
	sh.max = not w.mg and (sh.kind == "atgm" and 2000 or c.max or 2000) or w.name:find("^30 мм") and 1200 or sh.pen >= 15 and 1000 or 800
end end end
C.ModName = { driver = "Механик", gunner = "Наводчик", commander = "Командир", loader = "Заряжающий", engine = "Двигатель", fuel = "Бак", ammo = "Боеукладка", rack = "Укладка в корпусе", breech = "Казённик", trackL = "Левая гусеница", trackR = "Правая гусеница", pilot = "Лётчик", engineL = "Левый двигатель", engineR = "Правый двигатель", wingL = "Левое крыло", wingR = "Правое крыло", tail = "Хвост", rotor = "Несущий винт", trotor = "Хвостовой винт" }

-- пробитие снаряда на расстоянии dist стадов
-- как называется место
function C.seat(c: any, i: number): string
	if c.air then return i == 1 and "Лётчик" or i == 2 and "Стрелок" or "Десант" end
	if i == 1 then return c.still and "Наводчик" or c.class and "Командир" or c.kind == "tank" and "Командир танка" or "Водитель" end
	return i == 2 and (c.second == "mg" and "Пулемётчик" or c.second == "main" and "Наводчик") or c.second == "" and "Экипаж" or "Десант"
end
-- радар: до скольки метров враги видны на круглом экране. У каждой машины свой радиус, пехота 300 (числа в PLAN.md)
C.EYE = {
	man = 300, tank = 1000, wheel = 900, heli = 1500, plane = 1800, -- если машины нет в списке
	kv2 = 500, maus = 500, tiger2 = 600, t62 = 700, amx13 = 700, strv103 = 800, m1 = 900, t72b3 = 900, pt91 = 900, t90m = 1000, oplot = 1000, cv90120 = 1000,
	m1a2 = 1100, leo2 = 1100, ch3 = 1100, m10 = 1100, bmpt = 1200, type10 = 1200, type100 = 1300, t14 = 1300, kf51 = 1300, abramsx = 1400,
	btr80 = 700, btr82 = 800, m1151 = 900, m1151t = 1000,
	zu23 = 800, ostwind = 800, strela1 = 1000, m163 = 1200, strela10 = 1200, avenger = 1300, gepard = 1500, otomatic = 1500, deriv = 1500, tunguska = 1700, tor = 1900, kub = 2000, patriot = 2000, dome = 2000,
	bm13 = 500, m109 = 800, type99 = 800, caesar = 800, msta = 800, tornado = 800, puls = 800, archer = 900, groza = 1000,
	mi2 = 1000, ah1 = 1000, uh60 = 1200, mi24 = 1300, ka50 = 1500, z10 = 1500, t129 = 1500, ah64 = 1700, oh58 = 1800,
	mig21 = 1500, mig27 = 1500, su17 = 1500, su25 = 1500, m3 = 1500, mig23 = 1600, f4 = 1600, su24 = 1700, mig29 = 1800, su27 = 1800, su33 = 1800,
	mig25 = 1900, su30 = 1900, su34 = 1900, tu160 = 1900, mig31 = 2000, mig35 = 2000, su35 = 2000, su57 = 2000, b2 = 2000, sr71 = 4000,
} :: { [string]: number }
function C.eye(c: any): number return c and (C.EYE[c.id] or C.EYE[c.kind] or 1000) or C.EYE.man end
-- места машин для рассылки: 32 байта на машину вместо таблицы, в один пакет входит 28
C.PACK = 28
local CELL, TAU = 32, math.pi / 32700
local function ang(b: buffer, at: number, a: number) buffer.writei16(b, at, math.clamp(math.round(((a + math.pi) % (2 * math.pi) - math.pi) / TAU), -32767, 32767)) end
function C.pack(list: { any }, i: number, j: number): buffer
	local b = buffer.create((j - i + 1) * CELL)
	for k = i, j do
		local m, o = list[k], (k - i) * CELL
		local x, y, z = m.cf:ToOrientation()
		buffer.writeu32(b, o, m.id)
		buffer.writef32(b, o + 4, m.cf.X) buffer.writef32(b, o + 8, m.cf.Y) buffer.writef32(b, o + 12, m.cf.Z)
		ang(b, o + 16, x) ang(b, o + 18, y) ang(b, o + 20, z)
		ang(b, o + 22, m.yaw) ang(b, o + 24, m.pitch) ang(b, o + 26, m.mpitch)
		buffer.writei16(b, o + 28, math.clamp(math.round(m.v * 16), -32767, 32767))
		ang(b, o + 30, m.myaw)
	end
	return b
end
-- отдаёт по машине: номер, место, башня, ствол, скорость, пулемёт
function C.unpack(b: buffer, fn: (number, CFrame, number, number, number, number, number) -> ())
	for o = 0, buffer.len(b) - CELL, CELL do
		local function a(at: number): number return buffer.readi16(b, o + at) * TAU end
		fn(buffer.readu32(b, o), CFrame.new(buffer.readf32(b, o + 4), buffer.readf32(b, o + 8), buffer.readf32(b, o + 12)) * CFrame.fromOrientation(a(16), a(18), a(20)),
			a(22), a(24), buffer.readi16(b, o + 28) / 16, a(30), a(26))
	end
end
-- угол башни с учётом упора
function C.yaw(c: any, want: number): number
	return c.arc and math.clamp(want, -math.rad(c.arc), math.rad(c.arc)) or want
end
function C.pen(s: any, dist: number): number
	return s.pen * s.far ^ math.max(0, (dist / M - 100) / 700)
end

-- ---------- полёт снаряда пушки ----------
-- До 1 км прямой выстрел: ствол сам поднимается на обычное падение снаряда. Дальше стрельба навесом: чем дальше цель, тем выше дуга и тем дольше снаряд летит.
C.LOB = 1000 -- метров, отсюда начинается навес
local G = 9.81 * M
-- s: снаряд, L: стадов до цели. Отдаёт подъём над целью в стадах, время полёта и тяготение для этого выстрела
function C.arc(s: any, L: number): (number, number, number)
	if L < 0 then -- отрицательная дальность: артиллерия стреляет круто вверх на любое расстояние
		L = math.max(-L, 20)
		local T, rise = 3 + L / M / 220, L * (s.steep or 0.85)
		return rise, T, 2 * rise / (T * T)
	end
	L = math.max(L, 20)
	local k = math.clamp((L / M - C.LOB) / 1000, 0, 1)
	local T0 = L / (s.v * M)
	local rise = G * T0 * T0 / 2 + L * 0.27 * k ^ 0.7
	local T = T0 / (1 - 0.5 * k)
	return rise, T, 2 * rise / (T * T)
end
-- скорость на вылете и тяготение: dir куда смотрит дуло, L на какую дальность взят прицел (nil: в небо)
function C.launch(s: any, dir: Vector3, L: number?): (Vector3, number, number)
	if not L then return dir * s.v * M, G, 3 end
	local up = L < 0
	L = math.clamp(math.abs(L), 20, (s.max or 2000) * M)
	local rise, T, g = C.arc(s, up and -L or L)
	return dir * ((rise * dir.Y + math.sqrt(math.max(rise * rise * dir.Y * dir.Y - rise * rise + L * L, 1))) / T), g, T
end

-- новые модели: kind -> файл Machines/<файл>.data. Работают, когда в ReplicatedStorage.MachineArt лежит собранная модель (tools/studio/machines.luau)
C.Data = { t90m = "t90", btr80 = "btr", btr82 = "btr", m1151t = "m1151" } :: { [string]: string }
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
-- стёкла, которых не хватило в модели: размер, место от начала машины в стадах
local PANE: { [string]: any } = {
	ah64 = { { V(1.9, 1.5, 1.25), CFrame.new(0, 9.9, -3.32) }, { V(1.86, 1.95, 2.5), CFrame.new(0, 7.96, -11.5), "wedge" } },
}
local function fresh(id: string): any
	if C.By[id] and C.By[id].lend then id = C.By[id].lend end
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
				put(w.g .. "_1", 200 + (w.axis == "x" and 1 or 0), CFrame.new(a[5], a[6], a[7]), { spin = { at = CFrame.new(V(w.at[1], w.at[2], w.at[3]) * s) * CFrame.Angles(0, 0, math.rad(w.cant or 0)), axis = w.axis, back = w.g == "rotor2" or nil } })
			end
		end
		if i == 1 and #(d.arms or {}) > 0 then -- ракеты, бомбы и баки под крыльями
			local A = (require :: any)((script.Parent :: any).Machines["arms.data"])
			spec.boxes = {}
			for j, a in d.arms do
				local q = A[a[1]]
				local z = q and (require :: any)((script.Parent :: any).MachineParts).arms.parts[q[1]]
				if z then spec.boxes[j] = { CFrame.new(a[2], a[3], a[4]) * CFrame.Angles(0, 0, math.rad(a[5])) * CFrame.new(q[2], q[3], q[4]), V(math.max(z[2] * 0.4, 0.5), math.max(z[3] * 0.4, 0.5), z[4] * 0.5) } end
				if q then put(q[1], 210 + j, CFrame.new(a[2], a[3], a[4]) * CFrame.Angles(0, 0, math.rad(a[5])) * CFrame.new(q[2], q[3], q[4]), { src = "arms", arm = j }) end
			end
		end
		local J = i == 1 and C.art("jet") and (require :: any)((script.Parent :: any).Machines["jet.data"])
		local e = J and J[id]
		if e then -- двигатели: канал от входа, вентилятор за лопатками, турбина в сопле
			put("duct" .. id .. "_1", 180, CFrame.new(e.duct[1], e.duct[2], e.duct[3]), { src = "jet" })
			local function eng(n: string, lab: number, q: any, back: CFrame, turns: boolean?)
				local g, r = J[n], q[4] / 1.785
				local at, o = CFrame.new(q[1], q[2], q[3]) * back, CFrame.new(V(g[2], g[3], g[4]) * r)
				put(g[1], lab, turns and o or at * o, { src = "jet", size = r, spin = turns and { at = at, axis = "z" } or nil })
			end
			for k, q in e.fans do
				for _, n in { "case", "fan", e.spin and "spin" or "igv" } do eng(n, 180 + k, q, CFrame.new(), n == "fan" or n == "spin") end
			end
			for k, q in e.turbs do
				local back = CFrame.Angles(-math.atan(q[5]), 0, 0)
				eng("turb", 186 + k, q, back)
				-- гильза вокруг турбины: закрывает изнутри всё, что проходит сквозь сопло
				local r, cs = q[4], J.case
				put(cs[1], 192 + k, CFrame.new(q[1], q[2], q[3]) * back * CFrame.new(0, 0, r * 0.62) * CFrame.Angles(0, math.pi, 0), { src = "jet", size = V(r * 1.13 / 1.785, r * 1.13 / 1.785, r * 1.9 / 1.3745) })
				local len = q[4] * 1.7 -- тёмное нутро за турбиной, чтобы не было видно насквозь
				table.insert(b.mesh, { k = "plug", n = "plug", lab = 192 + k, m = 0, x0 = 0, y0 = 0, z0 = 0, x1 = 0, y1 = 0, z1 = 0, src = "jet", size = V(len, q[4] * 2.24, q[4] * 2.24),
					o = CFrame.new(q[1], q[2], q[3]) * back * CFrame.new(0, 0, -len / 2 - 0.02) * CFrame.Angles(0, math.pi / 2, 0) })
			end
		end
		if i == 1 and #b.mesh > 0 then for k, q in PANE[id] or {} do table.insert(b.mesh, { k = "plug", n = "pane", lab = 200 + k, m = 0, x0 = 0, y0 = 0, z0 = 0, x1 = 0, y1 = 0, z1 = 0, glass = true, wedge = q[3] ~= nil, size = q[1], o = q[2] }) end end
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
