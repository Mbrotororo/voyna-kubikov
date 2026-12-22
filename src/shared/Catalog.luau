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
for _, m in C.List do C.By[m.id] = m end
C.ModName = { driver = "Механик", gunner = "Наводчик", commander = "Командир", loader = "Заряжающий", engine = "Двигатель", fuel = "Бак", ammo = "Боеукладка", rack = "Укладка в корпусе", breech = "Казённик", trackL = "Левая гусеница", trackR = "Правая гусеница" }

-- пробитие снаряда на расстоянии dist стадов
-- как называется место
function C.seat(c: any, i: number): string
	return i == 1 and (c.kind == "tank" and "Командир танка" or "Водитель") or i == 2 and (c.second == "mg" and "Пулемётчик" or "Наводчик") or "Десант"
end
-- угол башни с учётом упора
function C.yaw(c: any, want: number): number
	return c.arc and math.clamp(want, -math.rad(c.arc), math.rad(c.arc)) or want
end
function C.pen(s: any, dist: number): number
	return s.pen * s.far ^ math.max(0, (dist / M - 100) / 700)
end

local specs: { [string]: any } = {}
-- чертёж из кубиков, один на вид машины
function C.spec(id: string): any
	if not specs[id] then specs[id] = (require :: any)((script.Parent :: any).Machines[C.By[id].file])() end
	return specs[id]
end
return C
