--!strict
-- Прокачка: у каждой машины и каждого ствола свои улучшения по четыре ступени. Опыт копится отдельно на каждой вещи и только в бою на ней.
-- Копить долго, как в War Thunder. Быстрее: открыть ступень сразу за робуксы (Goods.Boost).
-- Ступени хранятся строкой цифр в порядке списка: "2100" значит первое улучшение на второй ступени, второе на первой.
local RS = game:GetService("ReplicatedStorage")
local Cat = require(RS.Shared.Catalog) :: any
local Guns = require(RS.Shared.Guns) :: any
local Goods = require(RS.Shared.Goods) :: any
local Ups = { MAX = 4 }
export type Up = { id: string, name: string, text: string, k: number }

-- k: прибавка за ступень в процентах (минус: меньше)
local MACHINE: { Up } = {
	{ id = "engine", name = "Двигатель", text = "скорость и разгон", k = 5 },
	{ id = "drive", name = "Привод башни", text = "башня крутится быстрее", k = 12 },
	{ id = "load", name = "Заряжание", text = "перезарядка короче", k = -6 },
	{ id = "shell", name = "Снаряды", text = "пробитие", k = 4 },
	{ id = "armor", name = "Бронелисты", text = "толщина брони", k = 3 },
	{ id = "fix", name = "Ремкомплект", text = "ремонт быстрее", k = 15 },
}
local AIR: { Up } = {
	{ id = "engine", name = "Двигатель", text = "скорость и разгон", k = 3 },
	{ id = "drive", name = "Рули", text = "повороты резче", k = 4 },
	{ id = "load", name = "Подвеска", text = "пуски чаще", k = -7 },
	{ id = "shell", name = "Снаряды", text = "пробитие", k = 4 },
	{ id = "armor", name = "Обшивка", text = "крепче корпус", k = 4 },
	{ id = "fix", name = "Ловушки", text = "больше ловушек", k = 15 },
}
local GUN: { Up } = {
	{ id = "barrel", name = "Ствол", text = "разброс меньше", k = -9 },
	{ id = "stock", name = "Приклад", text = "отдача меньше", k = -8 },
	{ id = "mag", name = "Магазин", text = "перезарядка короче", k = -7 },
	{ id = "ammo", name = "Патроны", text = "урон и пробитие", k = 4 },
}
local LAUNCH: { Up } = {
	{ id = "mag", name = "Перезарядка", text = "перезарядка короче", k = -7 },
	{ id = "ammo", name = "Боевая часть", text = "пробитие", k = 5 },
	{ id = "boom", name = "Взрыв", text = "радиус взрыва", k = 5 },
}
local THROW: { Up } = {
	{ id = "boom", name = "Начинка", text = "радиус взрыва", k = 6 },
	{ id = "ammo", name = "Осколки", text = "урон", k = 5 },
}
local TOOL: { Up } = { { id = "quick", name = "Сноровка", text = "работает быстрее", k = -6 } }

function Ups.list(id: string): { Up }
	if Cat.By[id] and Cat.By[id].once then return {} end
	if Cat.By[id] then return Cat.By[id].air and AIR or MACHINE end
	local g = Guns.By[id]
	if not g then return {} end
	return g.kind == "gun" and GUN or g.kind == "launch" and LAUNCH or g.r and (g.dmg or 0) > 0 and THROW or TOOL
end
function Ups.level(s: string?, i: number): number return s and tonumber(s:sub(i, i)) or 0 end
-- цена следующей ступени: опыт этой вещи, жетоны, робуксы
local XP = { 700, 2200, 6000, 14000 }
local RB_M, RB_G = { 19, 39, 79, 149 }, { 9, 19, 39, 79 }
function Ups.cost(id: string, lv: number): (number, number, number)
	local g = Goods.By[id]
	local m = Cat.By[id] ~= nil
	local k = m and 1 + g.rank * 0.25 or 0.5 + g.rank * 0.12
	local xp = math.floor(XP[lv] * k / 50 + 0.5) * 50
	return xp, math.floor(xp * 0.6 / 50 + 0.5) * 50, (m and RB_M or RB_G)[lv]
end
-- сколько всего открыто, доля от полной прокачки
function Ups.done(id: string, s: string?): number
	local l, n = Ups.list(id), 0
	for i in l do n += Ups.level(s, i) end
	return #l > 0 and n / (#l * Ups.MAX) or 1
end

local cache: { [string]: any } = {}
local function mul(k: number, lv: number): number return 1 + k / 100 * lv end
-- числа вещи с учётом прокачки; без прокачки отдаёт обычные
function Ups.machine(id: string, s: string?): any
	local c = Cat.By[id]
	if not s or s:find("[1-9]") == nil then return c end
	local key = id .. s
	if cache[key] then return cache[key] end
	local L = {} for i, u in Ups.list(id) do L[u.id] = mul(u.k, Ups.level(s, i)) end
	local n = table.clone(c)
	n.vmax, n.vback, n.acc, n.turn = c.vmax * L.engine, c.vback * L.engine, c.acc * L.engine, c.turn * (1 + (L.engine - 1) / 2)
	if c.air then n.turn, n.flares = c.turn * L.drive, math.floor(c.flares * L.fix) n.mods = table.clone(c.mods) for a, q in n.mods do n.mods[a] = table.clone(q) n.mods[a].hp = q.hp * L.armor end end
	n.tur, n.elev, n.fixK = c.tur * L.drive, c.elev * L.drive, L.fix
	for _, z in { "hull", "turret" } do n[z] = table.clone(c[z]) for a, v in n[z] do n[z][a] = v * L.armor end end
	n.guns = {}
	for i, g in c.guns do
		local q = table.clone(g)
		if q.reload then q.reload *= L.load end
		if q.rpm then q.rpm /= 1 - (1 - L.load) / 2 end
		q.shells = {} for j, sh in g.shells do q.shells[j] = table.clone(sh) q.shells[j].pen = sh.pen * L.shell end
		n.guns[i] = q
	end
	cache[key] = n
	return n
end
function Ups.gun(id: string, s: string?): any
	local g = Guns.By[id]
	if not g or not s or s:find("[1-9]") == nil then return g end
	local key = id .. s
	if cache[key] then return cache[key] end
	local n = table.clone(g)
	for i, u in Ups.list(id) do
		local k = mul(u.k, Ups.level(s, i))
		if u.id == "barrel" then n.hip, n.sharp = g.hip and g.hip * k, g.sharp and g.sharp * k
		elseif u.id == "stock" then n.kick, n.calm = g.kick and g.kick * k, g.calm and g.calm / k
		elseif u.id == "mag" then n.reload = g.reload and g.reload * k
		elseif u.id == "ammo" then n.dmg, n.pen = g.kind == "launch" and g.dmg or g.dmg and g.dmg * k, g.pen and g.pen * k
		elseif u.id == "boom" then n.r = g.r and g.r * k
		elseif u.id == "quick" then n.use = g.use and g.use * k end
	end
	cache[key] = n
	return n
end
-- вещь игрока: ступени лежат в его признаке up_<вещь>
function Ups.of(p: Player?, id: string): string? return p and p:GetAttribute("up_" .. id) :: any or nil end
return Ups
