--!strict
-- Числа авиации: самолёты, вертолёты и всё, что под ними висит. Catalog добавляет их к наземной технике.
-- Скорость в км/ч на экране; в игре 1 стад в секунду показывается как 4 км/ч (иначе карту пролетали бы за две секунды).
-- Здоровья нет: двигатели, крылья, хвост, баки, винты, лётчик. Нет крыла или хвоста: машина падает.
local V = Vector3.new
local D = 0.357 -- дециметр чертежа в стадах
local Air = { FAR = 2000, KMH = 4, List = {} :: { any } }

-- ---------- подвески ----------
-- seek: ir наводится на тепло (ловушки уводят почти всегда), rad по лучу радара (уводят реже), beam летит туда, куда смотрит прицел
-- turn: сколько градусов в секунду доворачивает, reach: с какого расстояния захватывает (в метрах, не дальше Air.FAR; у бомб в стадах), n: сколько в одной подвеске, gap: пауза между пусками
-- ракеты единые: любая ловит и самолёт, и танк, но у воздушных пробитие меньше
local function aam(name: string, seek: string, v: number, turn: number, reach: number, dmg: number, r: number) return { kind = "atgm", name = name, seek = seek, v = v * 0.62, turn = turn * 1.15, reach = math.min(reach, Air.FAR) * 3.57, dmg = dmg, r = r, pen = 180, far = 1, n = 1, gap = 0.7 } end
local function agm(name: string, seek: string, v: number, pen: number, dmg: number, r: number, reach: number) return { kind = "atgm", name = name, seek = seek, v = v * 0.55, turn = 60, reach = math.min(reach, Air.FAR) * 3.57, dmg = dmg, r = r, pen = pen, far = 1, n = 1, gap = 0.9 } end
local function pod(name: string, n: number, pen: number, dmg: number, r: number) return { kind = "he", name = name, rocket = true, v = 190, pen = pen, far = 1, dmg = dmg, r = r, hole = r * 1.2, n = n, gap = 0.11 } end
local function bomb(name: string, dmg: number, r: number, seek: string?) return { kind = "he", name = name, bomb = true, seek = seek, v = 1, turn = 30, reach = 2600, pen = 60, far = 1, dmg = dmg, r = r, hole = r * 1.4, n = 1, gap = 0.25 } end
Air.Hang = {
	r60 = aam("Р-60", "ir", 250, 75, 700, 90, 4), r73 = aam("Р-73", "ir", 280, 90, 1000, 120, 5), aim9 = aam("Сайдуиндер", "ir", 270, 80, 950, 110, 5),
	r23 = aam("Р-23", "rad", 320, 45, 1300, 140, 6), aim7 = aam("Спарроу", "rad", 330, 45, 1400, 150, 6), r27 = aam("Р-27", "rad", 340, 50, 1600, 160, 6),
	r40 = aam("Р-40", "rad", 350, 38, 1700, 180, 7), r33 = aam("Р-33", "rad", 360, 38, 2000, 180, 7), r77 = aam("Р-77", "rad", 360, 62, 1800, 160, 6),
	kh25 = agm("Х-25", "beam", 260, 420, 170, 6, 1500), kh29 = agm("Х-29", "rad", 240, 700, 260, 9, 1800),
	hellfire = agm("Хеллфайр", "rad", 230, 900, 170, 5, 2000), ataka = agm("Атака", "beam", 220, 850, 160, 5, 1800),
	kab500 = bomb("КАБ-500", 320, 12, "beam"), fab500 = bomb("ФАБ-500", 320, 12), mk82 = bomb("Мк-82", 220, 9),
	b8 = pod("С-8", 20, 260, 90, 3.6), b13 = pod("С-13", 5, 300, 150, 5.5), ub32 = pod("С-5", 32, 150, 60, 2.6), hydra = pod("Гидра 70", 19, 220, 90, 3.4),
} :: { [string]: any }
Air.Hang.hellfire.n = 4 Air.Hang.ataka.n = 4
-- оружие, вылепленное прямо на машине: like говорит, чьей моделью оно летит и чья у него иконка
for k, q in {
	vihr = { agm("Вихрь", "beam", 260, 950, 165, 5, 2000), "ataka" }, malyutka = { agm("Малютка", "beam", 130, 460, 120, 4.5, 1500), "ataka" },
	umtas = { agm("УМТАС", "rad", 225, 900, 170, 5, 2000), "hellfire" }, hj10 = { agm("HJ-10", "rad", 235, 950, 170, 5, 2000), "hellfire" },
	p90 = { pod("Ракеты 90 мм", 7, 260, 90, 3.6), "hydra" }, m129 = { pod("Гранаты 40 мм", 1, 50, 60, 2.4), nil },
} do local h = q[1] :: any h.like = q[2] Air.Hang[k] = h end
for k, w in { fab500 = 10, kab500 = 10, mk82 = 7, kh29 = 5, kh25 = 3.5, b13 = 2.5 } do Air.Hang[k].pit = w end -- ширина воронки в метрах (URON.md)
-- ядерная бомба: одна, падает на парашюте (Air.chute), взрыв считает сервер (MachineNuke). На базе не пополняется
Air.Hang.nuke = { kind = "he", name = "Ядерная", bomb = true, nuke = true, v = 1, turn = 0, reach = 2600, pen = 60, far = 1, dmg = 1, r = 5, n = 1, gap = 1 }
-- «Царь-бомба» платного 3М: та же ядерная, но своя модель, волна дальше и гриб больше
Air.Hang.tsar = table.clone(Air.Hang.nuke) Air.Hang.tsar.name, Air.Hang.tsar.tsar = "Царь-бомба", true
Air.DROP = 34 -- с каким ускорением падают бомбы
Air.LOW = 46 -- на какой высоте срабатывает ядерная
function Air.chute(vel: Vector3, dt: number): Vector3
	local k = math.exp(-0.75 * dt)
	return V(vel.X * k, vel.Y + (-46 - vel.Y) * math.min(1.3 * dt, 1), vel.Z * k)
end

-- ---------- пушки ----------
-- скорострельные считаем очередями: не больше 1200 пуль в минуту, зато каждая сильнее
local function gun(name: string, rpm: number, ammo: number, pen: number, dmg: number, r: number)
	local k = math.max(rpm / 1200, 1)
	rpm, ammo, dmg = rpm / k, math.floor(ammo / k + 0.5), dmg * math.sqrt(k)
	return { name = name, mg = true, big = true, rpm = rpm, ammo = { ammo }, kick = 0.05, back = 0, shells = { { kind = "ap", name = name, pen = pen, far = 0.7, v = 900, dmg = dmg, r = r } } }
end
local G301 = function() return gun("30 мм ГШ-301", 1200, 150, 60, 55, 0.9) end
local G23 = function(n: number?) return gun("23 мм ГШ-23", 1600, n or 250, 35, 38, 0.6) end

-- ---------- сборка записи ----------
-- jet: сопла { x, y, z, радиус } в дециметрах чертежа; Y: высота оси корпуса, zp: лётчик, wing: размах, zw: крыло, zt: хвост (дециметры), k: сколько дециметров в кубике
local function plane(o: any): any
	local k = o.k or 2
	local function at(x: number, y: number, z: number): Vector3 return V(x / k, y / k, z / k) end
	local soft = o.big and 2 or 1
	local mods: { any } = { { id = "pilot", part = "hull", at = at(0, o.Y + 5, o.zp), r = 6 / k + 0.6, hp = 40, crew = true } }
	local jets: { any } = {}
	for i, j in o.jet do
		for _, s in j[1] == 0 and { 1 } or { -1, 1 } do table.insert(jets, { V(s * j[1], j[2], j[3]) * D, j[4] * D }) end
		local len = 22 * (o.big and 1.5 or 1)
		if i == 1 then
			if j[1] == 0 then table.insert(mods, { id = "engine", part = "hull", at = at(0, j[2], j[3] - len), r = 9 / k, hp = 80 })
			else for _, s in { -1, 1 } do table.insert(mods, { id = s < 0 and "engineL" or "engineR", part = "hull", at = at(s * j[1], j[2], j[3] - len), r = (o.big and 16 or 8) / k, hp = 80 * soft }) end end
		end
	end
	table.insert(mods, { id = "fuel", part = "hull", at = at(0, o.Y, o.zf or 4), r = (o.big and 14 or 8) / k, hp = 60 * soft })
	for _, s in { -1, 1 } do table.insert(mods, { id = s < 0 and "wingL" or "wingR", part = "hull", at = at(s * o.wing * 0.29, o.Y + (o.yw or 0), o.zw), r = (o.big and 26 or 12) / k, hp = 70 * soft }) end
	table.insert(mods, { id = "tail", part = "hull", at = at(0, o.Y + 8, o.zt), r = (o.big and 18 or 11) / k, hp = 70 * soft })
	local skin = { front = o.tough and 14 or 3, side = o.tough and 10 or 2, rear = 2, top = 2, low = o.tough and 14 or 2 }
	return { id = o.id, name = o.name, kind = "plane", air = true, seats = 1, second = "", mass = o.mass, vmax = o.v, vback = 0, stall = o.stall or 250, acc = o.acc * 0.62, turn = o.turn, rollK = o.roll or 150, tur = 1, elev = 1, lo = -1, hi = 1,
		hull = skin, turret = skin, era = false, guns = { o.gun }, mods = mods, jets = jets, burner = o.burner ~= false, cobra = o.id:sub(1, 2) == "su", flame = (o.id == "su57" or o.id == "tu160" or o.id == "f4" or o.id == "su24" or o.id == "sr71") and "blue" or nil, smoky = o.id == "f4" or o.id == "mig29" or o.id == "m3" or o.id == "mig23", flares = o.flares or 40, cam = o.cam or 62, big = o.big, wing = o.wing * D, len = o.len * D, mid = o.Y * D, stealth = o.stealth, once = o.once, bay = o.bay, radar = o.radar }
end
local function heli(o: any): any
	local function at(x: number, y: number, z: number): Vector3 return V(x / 2, y / 2, z / 2) end
	local mods = {
		{ id = "pilot", part = "hull", at = at(o.xp or 0, o.yp or o.Y + 4, o.zp), r = 3.2, hp = 45, crew = true }, { id = "gunner", part = "hull", at = at(-(o.xp or 0), o.yg or o.Y, o.zg or 0), r = 3.2, hp = 45, crew = true },
		{ id = "engineL", part = "hull", at = at(-o.xe, o.ye, o.ze), r = 3.5, hp = 90 }, { id = "engineR", part = "hull", at = at(o.xe, o.ye, o.ze), r = 3.5, hp = 90 },
		{ id = "fuel", part = "hull", at = at(0, o.yf or o.Y - 2, o.zf or 6), r = 3.6, hp = 80 }, { id = "rotor", part = "hull", at = at(0, o.yr, 0), r = 3.2, hp = 80 }, { id = "trotor", part = "hull", at = at(o.xt or 0, o.yt or 0, o.zt or 0), r = 4, hp = 60 },
	}
	if not o.zt then table.remove(mods, 7) end -- два винта друг над другом, рулевого нет
	if not o.zg then table.remove(mods, 2) end -- лётчик один и стреляет сам
	local skin = { front = o.arm, side = o.arm, rear = o.arm * 0.6, top = 4, low = o.arm }
	return { id = o.id, name = o.name, kind = "heli", air = true, seats = o.seats, second = o.zg and "main" or "", mass = o.mass, vmax = o.v, vback = 90, acc = o.acc * 0.62, turn = o.turn, tur = 120, elev = 90, lo = o.lo or -60, hi = o.hi or 15, arc = o.arc,
		hull = skin, turret = skin, era = false, guns = { o.gun }, mods = mods, jets = {}, flares = o.flares, cam = o.cam or 68, wing = 60 * D, len = (o.len or 180) * D, mid = o.Y * D, bay = o.bay }
end

local add = function(c: any) table.insert(Air.List, c) end
add(plane({ id = "mig21", name = "МиГ-21", mass = 8, v = 1180, acc = 46, turn = 44, Y = 16.4, zp = -34, wing = 72, len = 148, zw = 14, zt = 44, jet = { { 0, 16.5, 56.4, 4.2 } }, gun = G23(200), flares = 24, cam = 50 }))
add(plane({ id = "mig23", name = "МиГ-23", mass = 11, v = 1250, acc = 50, turn = 42, Y = 20.6, zp = -44, wing = 118, len = 167, zw = 8, zt = 60, jet = { { 0, 21, 77.4, 5.4 } }, gun = G23(200), flares = 32, cam = 54 }))
add(plane({ id = "mig27", name = "МиГ-27", mass = 13, v = 1150, acc = 44, turn = 38, Y = 20.6, zp = -44, wing = 118, len = 171, zw = 8, zt = 60, jet = { { 0, 21, 77.4, 5.4 } }, gun = gun("30 мм ГШ-6-30", 2400, 300, 70, 60, 1), tough = true, flares = 40, cam = 54 }))
add(plane({ id = "mig25", name = "МиГ-25", mass = 24, v = 1480, acc = 56, turn = 28, Y = 20.5, zp = -66, wing = 141, len = 220, zw = 30, zt = 82, yw = 6, jet = { { 8.6, 21.9, 96, 7 } }, gun = gun("Без пушки", 60, 0, 1, 1, 0), flares = 32, cam = 66 }))
add(plane({ id = "mig31", name = "МиГ-31", mass = 26, v = 1460, acc = 56, turn = 32, Y = 20.5, zp = -66, wing = 134, len = 227, zw = 30, zt = 84, yw = 6, jet = { { 9, 21.3, 106, 7 } }, gun = gun("23 мм ГШ-6-23", 3000, 260, 35, 38, 0.6), flares = 48, cam = 66 }))
add(plane({ id = "mig29", name = "МиГ-29", mass = 15, v = 1300, acc = 62, turn = 56, Y = 17.5, zp = -44, wing = 114, len = 173, zw = 20, zt = 58, jet = { { 8.9, 15.8, 71.5, 4 } }, gun = G301(), flares = 60, cam = 54 }))
add(plane({ id = "mig35", name = "МиГ-35", mass = 17, v = 1320, acc = 66, turn = 60, Y = 17.5, zp = -44, wing = 120, len = 173, zw = 20, zt = 58, jet = { { 8.9, 15.8, 71.5, 4 } }, gun = G301(), flares = 80, cam = 54 }))
add(plane({ id = "su17", name = "Су-17", mass = 12, v = 1150, acc = 44, turn = 36, Y = 20.4, zp = -48, wing = 110, len = 190, zw = 10, zt = 66, jet = { { 0, 21.2, 83.8, 5.4 } }, gun = gun("30 мм НР-30", 900, 160, 50, 55, 0.9), tough = true, flares = 40, cam = 58 }))
add(plane({ id = "su24", name = "Су-24", mass = 24, v = 1220, acc = 44, turn = 32, Y = 22, zp = -56, wing = 150, len = 226, zw = 16, zt = 80, jet = { { 7.4, 22, 98.6, 5.2 } }, gun = gun("23 мм ГШ-6-23", 3000, 400, 35, 38, 0.6), flares = 48, cam = 64 }))
add(plane({ id = "su25", name = "Су-25", mass = 14, v = 920, stall = 210, acc = 36, turn = 40, Y = 18.6, zp = -34, wing = 144, len = 142, zw = 6, zt = 60, jet = { { 8.3, 18.3, 39.8, 2.7 } }, burner = false, gun = gun("30 мм ГШ-2-30", 1500, 250, 70, 60, 1), tough = true, flares = 90, cam = 54 }))
add(plane({ id = "su27", name = "Су-27", mass = 23, v = 1340, acc = 64, turn = 58, Y = 19.8, zp = -58, wing = 147, len = 216, zw = 22, zt = 70, jet = { { 11.2, 18.6, 95.5, 4.8 } }, gun = G301(), flares = 70, cam = 62 }))
add(plane({ id = "su30", name = "Су-30СМ", mass = 25, v = 1320, acc = 64, turn = 62, Y = 19.8, zp = -56, wing = 147, len = 216, zw = 22, zt = 70, jet = { { 11.2, 18.6, 95.5, 4.8 } }, gun = G301(), flares = 80, cam = 62 }))
add(plane({ id = "su33", name = "Су-33", mass = 24, v = 1300, acc = 60, turn = 60, Y = 19.8, zp = -58, wing = 147, len = 214, zw = 22, zt = 70, jet = { { 11.2, 18.6, 95.5, 4.8 } }, gun = G301(), flares = 70, cam = 62 }))
add(plane({ id = "su34", name = "Су-34", mass = 30, v = 1240, acc = 54, turn = 46, Y = 19.8, zp = -60, wing = 147, len = 228, zw = 22, zt = 70, jet = { { 11.2, 18.6, 95.5, 4.8 } }, gun = G301(), tough = true, flares = 90, cam = 64 }))
add(plane({ id = "su35", name = "Су-35С", mass = 25, v = 1380, acc = 70, turn = 68, Y = 19.8, zp = -58, wing = 152, len = 216, zw = 22, zt = 70, jet = { { 11.2, 18.6, 95.5, 5 } }, gun = G301(), flares = 90, cam = 62 }))
add(plane({ id = "su57", name = "Су-57", mass = 25, v = 1420, acc = 74, turn = 70, Y = 21, zp = -54, wing = 142, len = 198, zw = 22, zt = 66, jet = { { 14.6, 21.9, 87.6, 4.8 } }, gun = G301(), flares = 100, cam = 60, stealth = 0.5, bay = { { "r77", 4 }, { "r73", 2 } } }))
add(plane({ id = "f4", name = "Ф-4 Фантом", mass = 18, v = 1240, acc = 52, turn = 42, Y = 21.6, zp = -52, wing = 117, len = 186, zw = 14, zt = 62, jet = { { 6.6, 19, 54, 4.6 } }, gun = gun("20 мм Вулкан", 3600, 640, 28, 28, 0.5), flares = 60, cam = 58 }))
add(plane({ id = "tu160", name = "Ту-160", mass = 200, v = 1180, stall = 280, acc = 30, turn = 16, roll = 50, k = 4, Y = 40, zp = -196, wing = 500, len = 540, zw = 40, zt = 210, jet = { { 40.8, 34, 124, 7.6 }, { 59.4, 34, 124, 7.6 } }, gun = gun("Без пушки", 60, 0, 1, 1, 0), big = true, flares = 120, cam = 150, bay = { { "nuke", 1 }, { "fab500", 40 }, { "kab500", 12 } } }))
add(plane({ id = "b2", name = "Б-2", mass = 150, v = 980, stall = 240, acc = 26, turn = 18, roll = 50, k = 4, Y = 27, zp = -70, wing = 524, len = 210, zw = 40, zt = 70, jet = { { 38, 28, 62, 3 } }, burner = false, gun = gun("Без пушки", 60, 0, 1, 1, 0), big = true, flares = 120, cam = 130, stealth = 0.35, bay = { { "mk82", 60 }, { "kab500", 16 } } }))

-- разведчик: быстрее всех, оружия почти нет, зато сам находит вражескую авиацию и показывает её всей стороне (Services/MachineRadar)
add(plane({ id = "sr71", name = "SR-71 Чёрный дрозд", mass = 60, v = 3000, stall = 330, acc = 74, turn = 26, roll = 90, Y = 24, zp = -116, wing = 169, len = 327, zw = 78, zt = 120, zf = -20, jet = { { 46, 24, 137, 6.8 } }, gun = gun("Без пушки", 60, 0, 1, 1, 0), flares = 60, cam = 92, radar = 4000, bay = { { "aim7", 2 } } }))

-- 3М: 299 робуксов за один вылет, внутри одна ядерная и больше ничего. Ударная волна догоняет и его самого
add(plane({ id = "m3", name = "3М", mass = 120, v = 940, stall = 250, acc = 27, turn = 17, roll = 50, k = 4, Y = 38, zp = -188, wing = 512, len = 520, zw = 20, zt = 210, jet = { { 26.4, 38, 66, 5.6 }, { 44.6, 38, 66, 5.6 } }, burner = false, gun = gun("Без пушки", 60, 0, 1, 1, 0), big = true, once = true, flares = 60, cam = 150, bay = { { "tsar", 1 } } }))

add(heli({ id = "mi24", name = "Ми-24 Крокодил", seats = 10, mass = 11, v = 335, acc = 34, turn = 62, Y = 15, zp = -34, zg = -48, xe = 5, ye = 34, ze = -8, yr = 42, yt = 42, zt = 104, arm = 16, arc = 60, gun = gun("12,7 мм ЯкБ", 2000, 1470, 22, 30, 0), flares = 96 }))
add(heli({ id = "uh60", name = "Чёрный ястреб", seats = 14, mass = 9, v = 295, acc = 36, turn = 70, Y = 14, zp = -34, zg = -20, xe = 6, ye = 30, ze = 0, yr = 36, yt = 38, zt = 108, arm = 8, arc = 100, gun = gun("7,62 мм Миниган", 3000, 3000, 9, 24, 0), flares = 90 }))
add(heli({ id = "ah64", name = "Апач", seats = 2, mass = 8, v = 293, acc = 38, turn = 74, Y = 15, zp = -24, zg = -38, xe = 9, ye = 30, ze = 6, yr = 38, yt = 43, zt = 92, arm = 14, arc = 86, gun = gun("30 мм М230", 620, 1200, 55, 50, 1.2), flares = 90, cam = 62 }))
-- шесть новых (24.12.2026). В bay четвёртым стоят дула вылепленных труб и рельсов, в дециметрах
add(heli({ id = "mi2", name = "Ми-2", seats = 2, mass = 4, v = 200, acc = 32, turn = 66, Y = 14, xp = -3.6, yp = 13, yg = 13, zp = -20, zg = -20, xe = 3.6, ye = 23, ze = -12, yf = 8, zf = -1, yr = 31, xt = 1.5, yt = 31, zt = 88, arm = 3, arc = 8, lo = -6, hi = 6, len = 121, gun = gun("23 мм НС-23", 550, 240, 35, 38, 0.6), flares = 32, cam = 58,
	bay = { { "malyutka", 4, { { -14.5, 11, -4.6 }, { 14.5, 11, -4.6 }, { -11.7, 11, -4.6 }, { 11.7, 11, -4.6 } } } } }))
add(heli({ id = "ah1", name = "Кобра", seats = 2, mass = 4.3, v = 245, acc = 36, turn = 74, Y = 14, yp = 18.5, yg = 16, zp = -16, zg = -28, xe = 1.5, ye = 20, ze = 12, yf = 11, zf = 2, yr = 36.6, xt = 5.4, yt = 27.6, zt = 82.4, arm = 6, arc = 110, lo = -50, len = 138, gun = gun("7,62 мм Миниган", 3000, 4000, 9, 24, 0), flares = 40, cam = 58,
	bay = { { "m129", 120, { { -2.3, 5.6, -37.2 } } } } }))
add(heli({ id = "oh58", name = "Кайова", seats = 2, mass = 2.5, v = 237, acc = 40, turn = 90, Y = 11, xp = 3.2, yp = 10.5, yg = 10.5, zp = -10.5, zg = -10.5, xe = 1.6, ye = 19.6, ze = 12, yf = 9.5, zf = 3, yr = 27.2, xt = -3, yt = 15.5, zt = 66.5, arm = 3, arc = 8, lo = -6, hi = 6, len = 103, gun = gun("12,7 мм М3П", 1100, 500, 22, 48, 0), flares = 32, cam = 52,
	bay = { { "hellfire", 2, { { 10.15, 5.75, -6.6 }, { 13.05, 5.75, -6.6 } } } } }))
add(heli({ id = "t129", name = "Т129 Атак", seats = 2, mass = 5, v = 281, acc = 40, turn = 82, Y = 13, yp = 17.5, yg = 11.5, zp = -12.5, zg = -25.5, xe = 7, ye = 22, ze = 12, yf = 11, zf = 8, yr = 28.5, xt = 0.6, yt = 29.2, zt = 72.5, arm = 10, arc = 90, lo = -45, len = 135, gun = gun("20 мм М197", 730, 500, 28, 48, 0.5), flares = 64, cam = 58,
	bay = { { "umtas", 8, { { -16.8, 10.75, -8.85 }, { 16.8, 10.75, -8.85 }, { -13.2, 10.75, -8.85 }, { 13.2, 10.75, -8.85 }, { -16.8, 7.35, -8.85 }, { 16.8, 7.35, -8.85 }, { -13.2, 7.35, -8.85 }, { 13.2, 7.35, -8.85 } } } } }))
add(heli({ id = "z10", name = "Z-10", seats = 2, mass = 7, v = 290, acc = 38, turn = 78, Y = 18, yp = 25.5, yg = 20, zp = -13, zg = -30, xe = 7.4, ye = 25, ze = 9, yf = 12, zf = 6, yr = 38, xt = 6.9, yt = 35, zt = 82.6, arm = 12, arc = 110, lo = -50, hi = 25, len = 154, gun = gun("23 мм", 620, 600, 35, 40, 0.6), flares = 90, cam = 62,
	bay = { { "hj10", 8, { { -25.92, 11, -6 }, { 25.92, 11, -6 }, { -22.68, 11, -6 }, { 22.68, 11, -6 }, { -25.92, 7.7, -6 }, { 25.92, 7.7, -6 }, { -22.68, 7.7, -6 }, { 22.68, 7.7, -6 } } }, { "p90", 14, { { -16.7, 11.6, -6.6 }, { 16.7, 11.6, -6.6 }, { -17.81, 12.24, -6.6 }, { 17.81, 12.24, -6.6 }, { -16.7, 12.88, -6.6 }, { 16.7, 12.88, -6.6 }, { -15.59, 12.24, -6.6 }, { 15.59, 12.24, -6.6 }, { -15.59, 10.96, -6.6 }, { 15.59, 10.96, -6.6 }, { -16.7, 10.32, -6.6 }, { 16.7, 10.32, -6.6 }, { -17.81, 10.96, -6.6 }, { 17.81, 10.96, -6.6 } } } } }))
add(heli({ id = "ka50", name = "Ка-50 Чёрная акула", seats = 1, mass = 10, v = 315, acc = 42, turn = 86, Y = 16, yp = 16, zp = -21.5, xe = 9.6, ye = 22.5, ze = 2, yf = 14, zf = 9, yr = 30.5, arm = 18, arc = 12, lo = -37, hi = 6, len = 150, gun = gun("30 мм 2А42", 550, 460, 70, 50, 1.1), flares = 128, cam = 62,
	bay = { { "vihr", 12, { { -30.55, 10.5, -9.4 }, { 30.55, 10.5, -9.4 }, { -28.85, 10.5, -9.4 }, { 28.85, 10.5, -9.4 }, { -27.15, 10.5, -9.4 }, { 27.15, 10.5, -9.4 }, { -25.45, 10.5, -9.4 }, { 25.45, 10.5, -9.4 }, { -29.95, 12.6, -9.4 }, { 29.95, 12.6, -9.4 }, { -26.05, 12.6, -9.4 }, { 26.05, 12.6, -9.4 } } } } }))

-- подвески из модели (или из отсека) складываем в оружие: одинаковые вместе. arms: список { вид, x, y, z, наклон } из Machines/<вид>.data
function Air.load(c: any, arms: { any }?)
	if c.hung then return end
	c.hung = true
	local by: { [string]: any } = {}
	local function put(kind: string, n: number, i: number?, from: { any }?)
		local h = Air.Hang[kind]
		if not h then return end
		local g = by[kind]
		if not g then
			g = { name = h.name, hang = kind, reload = h.gap, ammo = { 0 }, shells = { h }, at = {}, from = from }
			by[kind] = g
			table.insert(c.guns, g)
		end
		g.ammo[1] += n
		if i then table.insert(g.at, i) end
	end
	for i, a in arms or {} do local h = Air.Hang[a[1]] if h then put(a[1], h.n, i) end end
	for _, q in c.bay or {} do put(q[1], q[2], nil, q[3]) end
end
-- висит ли подвеска j, сколько в ней осталось и чьё это оружие. ammo: запас машины, broken: взорванные подвески
function Air.hung(c: any, ammo: any, broken: any, j: number): (boolean, number, number?)
	if broken and broken[j] then return false, 0, nil end
	for i, g in c.guns do
		if not g.hang or #g.at == 0 then continue end
		local k, n = nil, 0
		for _, q in g.at do if not (broken and broken[q]) then n += 1 if q == j then k = n end end end
		if k then
			local per = g.ammo[1] / #g.at
			local gone = per * n - (ammo and ammo[i] and ammo[i][1] or 0)
			local left = math.clamp(per - math.floor((gone + n - k) / n), 0, per)
			return left > 0 or g.shells[1].rocket == true, left, i -- трубы блока остаются и пустыми
		end
	end
	return true, 1, nil -- бак
end
-- сколько стадов от точки до корпуса: садятся с любого бока и из-под крыла
function Air.near(c: any, cf: CFrame, pos: Vector3): number
	local l = cf:PointToObjectSpace(pos)
	if not c.air then return l.Magnitude end
	return V(math.max(math.abs(l.X) - 7, 0), math.max(math.abs(l.Y - 4) - 4, 0), math.max(math.abs(l.Z) - c.len * 0.45, 0)).Magnitude
end
return Air
