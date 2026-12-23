-- Шесть ячеек бойца: что лежит под клавишами с 1 по 6. Раскладку игрок собирает сам в магазине (просьба 1DEX1), она хранится в признаке игрока slots: "ak74m,pm,rpg7,rgd5,hammer,medkit".
-- Поле slot в Guns это вид оружия (как его держат), а не ячейка.
local Guns = require(script.Parent.Guns)
local Goods = require(script.Parent.Goods) :: any
local Belt = { N = 6, DEF = { "ak74m", "pm", "rpg7", "rgd5", "hammer", "medkit" } }
local PAIR: { [string]: string } = { medkit = "bandage", bandage = "medkit" } -- бинты всегда едут с аптечкой: вторая кнопка той же ячейки
local function own(p: Player, id: string): boolean return Goods.free(id) or p:GetAttribute("own_" .. id) == true end

-- шесть разных вещей игрока; чего нет или не куплено, меняется на бесплатное
function Belt.of(p: Player): { string }
	local s = p:GetAttribute("slots")
	local want = string.split(type(s) == "string" and s or "", ",")
	local l: { string }, seen = {}, {}
	for n = 1, Belt.N do
		local id = want[n]
		if not (id and Guns.By[id] and own(p, id)) or seen[id] then l[n] = "" else l[n] = id seen[id] = true end
	end
	for n = 1, Belt.N do
		if l[n] ~= "" then continue end
		local id = Belt.DEF[n]
		if seen[id] then for _, q in Belt.DEF do if not seen[q] then id = q break end end end
		l[n] = id seen[id] = true
	end
	return l
end
-- вторая вещь той же ячейки, если для неё нет своей
function Belt.pair(l: { string }, id: string): string?
	local q = PAIR[id]
	return q and not table.find(l, q) and q or nil
end
-- в какой ячейке вещь
function Belt.at(l: { string }, id: string): number?
	return table.find(l, id) or PAIR[id] and table.find(l, PAIR[id]) or nil
end
-- положить вещь в ячейку n; если она уже лежала в другой, они меняются местами
function Belt.put(l: { string }, n: number, id: string): { string }
	local r = table.clone(l)
	local was = table.find(r, id)
	if was then r[was] = r[n] end
	r[n] = id
	return r
end
-- куда вещь просится сама: туда, где лежит оружие того же вида
function Belt.home(l: { string }, id: string): number
	local k = Guns.By[id].slot
	for n, q in l do if Guns.By[q].slot == k then return n end end
	return math.min(k, Belt.N)
end
return Belt
