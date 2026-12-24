--!strict
-- Что можно открыть в игре и сколько это стоит. Всё можно накопить боями (жетоны и звание) или взять сразу за робуксы, по одной вещи.
-- price: жетоны, rank: с какого звания, rb: робуксы. product: номер товара в Roblox. Пока игра не выложена, номеров нет (0): в Studio всё даётся бесплатно для проверки.
local Goods = {
	-- пропуск в Roblox: свой прицел
	sight = { name = "Свой прицел", price = 19, pass = 0 },
	By = {} :: { [string]: any },
}
export type Item = { id: string, kind: string, price: number, rank: number, rb: number, product: number, n: number?, once: boolean? } -- once: разовая вещь только за робуксы (price = -1)

-- звания: сколько опыта нужно
Goods.Ranks = {
	{ 0, "Рядовой" }, { 500, "Ефрейтор" }, { 1500, "Младший сержант" }, { 3500, "Сержант" }, { 7000, "Старший сержант" }, { 12000, "Старшина" }, { 20000, "Прапорщик" },
	{ 32000, "Лейтенант" }, { 50000, "Старший лейтенант" }, { 75000, "Капитан" }, { 110000, "Майор" }, { 160000, "Подполковник" }, { 230000, "Полковник" }, { 350000, "Генерал" },
} :: { any }
-- номер звания и доля до следующего
function Goods.rank(xp: number): (number, number)
	local n = 1
	for i, r in Goods.Ranks do if xp >= r[1] then n = i end end
	local a, b = Goods.Ranks[n], Goods.Ranks[n + 1]
	return n, b and (xp - a[1]) / (b[1] - a[1]) or 1
end
-- награды: жетоны и опыт
Goods.Pay = { man = { 100, 100 }, head = { 130, 130 }, machine = { 300, 300 }, module = { 40, 40 }, heal = { 25, 25 }, spot = { 50, 50 }, spotkill = { 150, 150 }, atom = { 1000, 1000 },
	base = { 20, 20 }, point = { 200, 200 }, flag = { 20, 20 }, fix = { 40, 40 }, cut = { 30, 30 }, win = { 1500, 1500 }, loss = { 500, 500 } }

local function add(kind: string, id: string, rank: number, price: number, rb: number, n: number?) Goods.By[id] = { id = id, kind = kind, rank = rank, price = price, rb = rb, product = 0, n = n } end
-- техника
add("machine", "m1151", 1, 0, 0) add("machine", "btr80", 1, 0, 0)
add("machine", "m1151t", 3, 15000, 99) add("machine", "btr82", 4, 28000, 149)
add("machine", "t90m", 8, 90000, 399) add("machine", "m1a2", 8, 95000, 399) add("machine", "leo2", 8, 95000, 399)
-- авиация: копить долго, самые дорогие Ту-160 и Б-2
for _, q in { { "mi2", 4, 30000, 149 }, { "ah1", 5, 50000, 249 }, { "oh58", 6, 60000, 249 }, { "t129", 8, 105000, 399 }, { "z10", 9, 125000, 449 }, { "ka50", 9, 140000, 449 },
	{ "uh60", 5, 45000, 199 }, { "mig21", 5, 40000, 199 }, { "mig23", 6, 55000, 249 }, { "su17", 6, 55000, 249 }, { "mig27", 6, 60000, 249 }, { "su25", 7, 75000, 299 }, { "f4", 7, 80000, 349 }, { "mi24", 7, 90000, 349 },
	{ "su24", 8, 95000, 349 }, { "mig25", 8, 100000, 399 }, { "ah64", 8, 110000, 399 }, { "mig29", 9, 130000, 449 }, { "mig31", 9, 140000, 449 }, { "su27", 10, 170000, 499 }, { "su33", 10, 180000, 499 }, { "su30", 11, 210000, 549 },
	{ "su34", 11, 215000, 549 }, { "mig35", 11, 220000, 549 }, { "su35", 12, 270000, 699 }, { "sr71", 12, 300000, 799 }, { "su57", 13, 350000, 899 }, { "tu160", 13, 380000, 999 }, { "b2", 14, 500000, 1499 } } do add("machine", q[1], q[2], q[3], q[4]) end
-- новая наземная техника: цены записаны рядом с числами в Park
for _, c in (require :: any)((script.Parent :: any).Park).make(setmetatable({}, { __index = function() return function() return {} end end })) do
	if c.cost then add("machine", c.id, c.cost[1], c.cost[2], c.cost[3]) end
end
-- 3М с ядерной бомбой: 299 робуксов за один вылет, за жетоны не продаётся
add("machine", "m3", 1, -1, 299) Goods.By.m3.once = true
-- оружие
for _, id in { "ak74m", "pm", "rpg7", "rgd5", "m18", "hammer", "wrench", "medkit", "bandage" } do add("gun", id, 1, 0, 0) end
add("gun", "m9", 1, 1500, 19) add("gun", "pp19", 2, 3000, 29) add("gun", "molotov", 2, 4000, 29) add("gun", "shotgun", 2, 5000, 39) add("gun", "m4", 2, 6000, 49)
add("gun", "tm62", 3, 6000, 39) add("gun", "saw", 3, 7000, 39) add("gun", "ak12", 3, 8000, 59) add("gun", "svd", 4, 14000, 79)
add("gun", "m249", 5, 18000, 99) add("gun", "pkm", 5, 20000, 99) add("gun", "igla", 6, 22000, 99) add("gun", "stinger", 6, 22000, 99)
add("gun", "javelin", 7, 45000, 149) add("gun", "m82", 7, 50000, 179)
-- 19 видов, выбор 1DEX1 от 23.12.2026, цены из CENY.md
for _, q in { { "mpl50", 1, 1000, 19 }, { "glock", 1, 1500, 19 }, { "m9knife", 1, 2000, 19 }, { "uzi", 2, 3000, 29 }, { "obrez", 2, 3500, 29 }, { "ppsh", 2, 4000, 39 }, { "rpg26", 2, 4000, 29 }, { "deagle", 3, 7000, 49 }, { "mp7", 3, 7000, 49 }, { "famas", 3, 8000, 59 }, { "p90", 3, 9000, 59 }, { "mosin", 3, 10000, 59 }, { "rpk74", 4, 14000, 79 }, { "scar", 4, 15000, 79 }, { "m16", 2, 6500, 49 }, { "pkp", 6, 25000, 129 }, { "flame", 6, 28000, 129 }, { "gustaf", 6, 30000, 129 }, { "awm", 7, 42000, 149 } } do add("gun", q[1], q[2], q[3], q[4]) end
-- форма
add("suit", "suit_army", 1, 0, 0) add("suit", "suit_sniper", 4, 18000, 99) add("suit", "suit_marine", 5, 26000, 129)
add("suit", "suit_ohota", 8, 90000, 249) add("suit", "suit_jugg", 9, 140000, 349) add("suit", "suit_power", 10, 220000, 499) add("suit", "suit_titan", 11, 260000, 599)
-- припасы: копятся в запасе сверх бесплатных, что даются на бой
add("supply", "bandage5", 1, 400, 0, 5) add("supply", "medkit2", 1, 700, 0, 2)
Goods.Supply = { bandage5 = "bandage", medkit2 = "medkit" } :: { [string]: string }
-- жетоны за робуксы (цены утвердил 1DEX1 23.12.2026). Звания не дают. price = -1: за жетоны не купить
Goods.Coins = { "coins1", "coins2", "coins3", "coins4", "coins5" }
for i, q in { { 10000, 79 }, { 30000, 199 }, { 75000, 449 }, { 200000, 999 }, { 450000, 1999 } } do add("coin", Goods.Coins[i], 1, -1, q[2], q[1]) end
-- ступень прокачки сразу: робуксы -> номер товара в Roblox (0, пока игра не выложена)
Goods.Boost = { [9] = 0, [19] = 0, [39] = 0, [79] = 0, [149] = 0 } :: { [number]: number }
Goods.CARRY = { bandage = 8, medkit = 3 } :: { [string]: number } -- больше в карман не влезет
function Goods.free(id: string): boolean local g = Goods.By[id] return g ~= nil and g.price == 0 end
-- 12500 -> "12 500"
function Goods.num(n: number): string
	local s = tostring(math.floor(n))
	local r = s:reverse():gsub("(%d%d%d)", "%1 "):reverse()
	return (r:gsub("^ ", ""))
end
return Goods
