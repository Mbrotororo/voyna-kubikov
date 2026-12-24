-- Ангар: дерево прокачки и магазин. Вещь стоит на круге и медленно поворачивается, её можно крутить мышью и приближать колесом.
-- Открывается из начальной комнаты и клавишей H. В бою открывается где угодно, боец стоит на месте (MenuYard): сменить оружие, докупить; машина выезжает только со своей базы. Зал строит MenuRoom, лётное поле для авиации MenuField, полки MenuSet, цены в Goods, покупки проверяет сервер (Shop, ShopGo).
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local MP = game:GetService("MarketplaceService")
local Run = game:GetService("RunService")
local CS = game:GetService("CollectionService")
local SG = game:GetService("StarterGui")
local CP = game:GetService("ContentProvider")
local me = game:GetService("Players").LocalPlayer
local Goods = require(RS.Shared.Goods) :: any
local Cat = require(RS.Shared.Catalog)
local Guns = require(RS.Shared.Guns)
local Suits = require(RS.Shared.Suits)
local Ups = require(RS.Shared.Ups)
local Belt = require(RS.Shared.Belt)
local Ui = require(script.Parent.Ui)
local Gun = require(script.Parent.Gun)
local Keys = require(script.Parent.UiKeys)
local MView = require(script.Parent.MachineView)
local Room = require(script.Parent.MenuRoom)
local Field = require(script.Parent.MenuField)
local Yard = require(script.Parent.MenuYard)
local Recoil = require(RS.Shared.Recoil)
local Plates = require(RS.Shared.Plates) :: any
local Set = require(script.Parent.MenuSet)
local Sight = require(script.Parent.MenuSight)
local Prof = require(script.Parent.MenuProfile)
local Menu = { order = 75, open = false, tab = "machine", id = "t90m" }
local V, CF, C3, C = Vector3.new, CFrame.new, Color3.fromRGB, Ui.C
local cam = workspace.CurrentCamera
local FOV = 38
local STUDIO = Run:IsStudio()
local TABS = { { "profile", "Профиль" }, { "machine", "Техника" }, { "gun", "Оружие" }, { "suit", "Форма" }, { "supply", "Припасы" }, { "coin", "Жетоны" } }
local TEXT = {
	t90m = "Тяжёлая броня, пушка 125 мм и ракеты через ствол. Башня крутится кругом", m1a2 = "Самая толстая башня, боеукладка за вышибными панелями: взрыв уходит наружу", leo2 = "Самая сильная пушка из трёх танков и быстрый ход",
	btr80 = "Везёт 13 человек. Пулемёт 14,5 мм против пехоты и лёгких машин", btr82 = "Везёт 13 человек. Автоматическая пушка 30 мм", m1151 = "Самая быстрая. Пулемёт 12,7 мм на крыше", m1151t = "Быстрая машина с ракетой: пробивает любой танк",
	rpg7 = "Гранатомёт против техники и стен. Граната летит дугой", javelin = "Ракета с наведением, пробивает танк сверху", igla = "Ракета по самолётам и вертолётам, ловит тепло двигателя", stinger = "Ракета по самолётам и вертолётам, ловит тепло двигателя",
	tm62 = "Кладётся на землю. Рвёт гусеницу и дно любой машины", rgd5 = "Осколочная граната: бросил и спрятался", m18 = "Дым закрывает обзор на полминуты", molotov = "Бутылка с огнём: поджигает землю и бойцов",
	ak12 = "Новый автомат. Ровная отдача, бьёт в цель и на бегу", ak74m = "Надёжный автомат для любого боя", m4 = "Автомат с мягкой отдачей, удобен на средней дистанции", pkm = "Пулемёт с лентой на 100 патронов: прижимает врага к земле", m249 = "Лёгкий пулемёт, бегать с ним легче, чем с ПКМ", svd = "Снайперская винтовка с прицелом: стреляет быстро, прицел показывает метры", m82 = "Самая мощная винтовка. Пробивает силовую броню и лёгкую технику", pp19 = "Маленький и быстрый: лучший в домах и подъездах", shotgun = "Вблизи валит с одного выстрела, издалека почти не бьёт", pm = "Запасной пистолет, есть у каждого", m9 = "Пистолет на 15 патронов",
	scar = "Автомат под винтовочный патрон: бьёт больно, магазин на 20", famas = "Самый скорострельный автомат. Магазин за рукоятью, поэтому он короткий", m16 = "Длинный ствол и ровная отдача: точнее М4, но поворачивается медленнее",
	mp7 = "Крошка на 40 патронов, пробивает лёгкую броню", p90 = "50 патронов в прозрачном магазине сверху", uzi = "Недорогой и послушный: для подъездов и лестниц", ppsh = "Диск на 71 патрон: можно долго не отпускать кнопку",
	pkp = "Пулемёт с толстым стволом: точнее ПКМ и меньше гуляет", rpk74 = "Ручной пулемёт на 45 патронов, с ним можно бегать", flame = "Струя огня до 40 метров. Поджигает дома, землю и бойцов",
	awm = "Бьёт до полутора километров. После выстрела надо передёрнуть затвор", mosin = "Старая винтовка с прицелом. Пять патронов, затвор вручную", obrez = "Два ствола разом: в упор страшнее всего, дальше 35 метров бесполезен",
	glock = "Лёгкий пистолет на 17 патронов", deagle = "Самый тяжёлый пистолет: два попадания валят бойца", rpg26 = "Одноразовая труба: лёгкая, но стреляет только на 250 метров", gustaf = "Гранатомёт с оптикой, достаёт до 700 метров",
	m9knife = "Тихий и быстрый удар вблизи", mpl50 = "Рубит врага и копает землю",
	hammer = "Кувалда двумя руками: ломает стены и головы", saw = "Пилит двери, доски и врагов вблизи", wrench = "Чинит технику: подойди и держи кнопку", medkit = "Возвращает 70 здоровья себе или товарищу", bandage = "Останавливает кровь: перевязывает руку, ногу или голову",
	coins1 = "Горсть жетонов на первую покупку", coins2 = "Полный мешочек: хватит на автомат и пулемёт", coins3 = "Патронный ящик доверху: лёгкая машина или вертолёт",
	coins4 = "Тяжёлый ящик: хватит на танк и истребитель", coins5 = "Целый сейф: самая дорогая техника сразу",
	bandage5 = "Пять бинтов в запас. В бою берутся после двух бесплатных", medkit2 = "Две аптечки в запас. В бою берутся после бесплатной",
}
local NAME = { bandage5 = "Бинты, 5 штук", medkit2 = "Аптечки, 2 штуки" }
for _, id in Goods.Coins do NAME[id] = Goods.num(Goods.By[id].n) .. " жетонов" end
local R = " " .. utf8.char(0xE002) -- знак робуксов
-- на сколько набор выгоднее самого маленького, в процентах
local function gain(g) local a = Goods.By.coins1 return math.floor((g.n / g.rb) / (a.n / a.rb) * 100 - 100 + 0.5) end

local function suit(id) return Suits.By[id:sub(6)] end
local function nameOf(id) return NAME[id] or Cat.By[id] and Cat.By[id].name or Guns.By[id] and Guns.By[id].name or suit(id) and suit(id).name or id end
local kindOf = {} -- костюм -> выбранная расцветка
local function kind(id) local s = suit(id) return kindOf[id] or s.kinds[1].id end
local function owned(id) return Goods.free(id) or me:GetAttribute("own_" .. id) == true end
local function rank() return (Goods.rank(me:GetAttribute("xp") or 0)) end
local function lists(tab)
	local l = {}
	if tab == "machine" then for _, c in Cat.List do if Goods.By[c.id] then table.insert(l, c.id) end end -- зенитка на базе не продаётся
	elseif tab == "gun" then for _, g in Guns.List do if RS.GunArt:FindFirstChild(g.id) then table.insert(l, g.id) end end -- модели ещё нет: не продаём
	elseif tab == "suit" then for _, s in Suits.List do table.insert(l, "suit_" .. s.id) end
	elseif tab == "coin" then return table.clone(Goods.Coins)
	else l = { "bandage5", "medkit2" } end
	local at = {} for i, id in l do at[id] = i end
	table.sort(l, function(a, b) local p, q = Goods.By[a], Goods.By[b] if p.rank ~= q.rank then return p.rank < q.rank end if p.price ~= q.price then return p.price < q.price end return at[a] < at[b] end)
	return l
end
-- полоски в карточке: название, доля, число
local function stats(id)
	if Goods.By[id].kind == "coin" then return {} end
	local c, g, s = Cat.By[id] and Ups.machine(id, Ups.of(me, id)), Ups.gun(id, Ups.of(me, id)), Goods.By[id].kind == "suit" and suit(id)
	if c and c.air then
		local n = 0 for _, q in c.guns do if q.hang then n += q.ammo[1] end end
		return { { "Скорость", c.vmax / 1480, math.floor(c.vmax + 0.5) .. " км/ч" }, { "Поворот", c.turn / 74, math.floor(c.turn + 0.5) .. " °/с" }, { "Ракеты", n / 40, n .. " шт" }, c.seats > 1 and { "Мест", c.seats / 14, tostring(c.seats) } or { "Ловушки", c.flares / 120, c.flares .. " шт" }, { "Радар", math.min(Cat.eye(c) / 2000, 1), Cat.eye(c) .. " м" } }
	elseif c then
		local arm, pen = math.max(c.hull.front, c.turret.front), 0
		for _, q in c.guns do for _, sh in q.shells do pen = math.max(pen, sh.pen) end end
		local p, deg = Plates[c.id], "" -- наклон того листа, что толще: лоб башни или верхний лист корпуса
		if p then deg = " " .. math.floor(p.tur and c.turret.front >= c.hull.front and math.deg(math.acos(math.cos(math.rad(p.tur[1])) * math.cos(math.rad(p.tur[2])))) or p.up[2]) .. "°" end
		return { { "Броня", arm / 610, math.floor(arm + 0.5) .. " мм" .. deg }, { "Пробитие", pen / 990, math.floor(pen + 0.5) .. " мм" }, { "Дальность", (c.guns[1].shells[1].max or 0) / 2000, (c.guns[1].shells[1].max or 0) .. " м" }, { "Скорость", c.vmax / 136, math.floor(c.vmax + 0.5) .. " км/ч" }, { "Мест", c.seats / 13, tostring(c.seats) }, { "Радар", Cat.eye(c) / 2000, Cat.eye(c) .. " м" } }
	elseif g then
		local r = {}
		if g.dmg then local d = g.dmg * (g.pellets or 1) table.insert(r, { "Урон", d / 220, g.pellets and math.floor(g.dmg + 0.5) .. " x " .. g.pellets or tostring(math.floor(d + 0.5)) }) end
		if g.pen then table.insert(r, { "Пробитие", math.sqrt(g.pen / 750), math.floor(g.pen + 0.5) .. " мм" }) end
		if g.reach then table.insert(r, { "Дальность", g.reach / 2000, g.reach .. " м" }) end
		if g.kind == "gun" then table.insert(r, { "Темп", g.rpm / 800, g.rpm .. " в мин" }) table.insert(r, { "Магазин", g.mag / 100, tostring(g.mag) }) local w, k = Recoil.word(g) table.insert(r, { "Отдача", k, w }) end
		if g.r and g.kind ~= "gun" then table.insert(r, { "Взрыв", g.r / 8, string.format("%.1f м", g.r / 3.57):gsub("%.", ",") }) end
		if g.count then table.insert(r, { "На бой", g.count / 3, g.count .. " шт" }) end
		if g.wall and g.kind == "melee" then table.insert(r, { "По стенам", g.wall / 900, "сильно" }) end
		return r
	elseif s then
		local hold = s.armor == "power" and 0.9 or s.armor == "heavy" and 0.7 or 0.15
		return { { "Защита", hold, s.armor == "power" and "высокая" or s.armor and "средняя" or "малая" }, { "Скорость", (s.speed or 1) / 1.14, math.floor((s.speed or 1) * 100 + 0.5) .. " %" } }
	end
	local n = me:GetAttribute("stock_" .. Goods.Supply[id]) or 0
	return { { "В запасе", n / 20, n .. " шт" } }
end

-- ---------- вещь на круге ----------
local stage -- { folder, place(угол), mid, size, tall }
local angle, spinAt, lift, zoom, dist, mid = 0, 0, 0.16, 1, 40, V(0, 5, 0)
local function ghost(p) p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false return p end
local function clear() if stage then stage.folder:Destroy() stage = nil end end
local Area = Room :: any -- где сейчас стоит вещь: в зале, на лётном поле или в бою на рулёжке своей базы (MenuYard)
local Here = Room :: any -- где строим следующую вещь
local function stageMachine(id, f, area)
	local m = MView.build(Cat.spec(id))
	m.model.Parent = f
	MView.place(m, CF(area.at + V(0, area.top, 0)))
	local _, e = m.model:GetBoundingBox()
	if area == Field then Field.fit(math.max(e.X, e.Z) / 2) end
	local top = CF(area.at + V(0, area.top, 0))
	local size = math.sqrt(e.X ^ 2 + e.Z ^ 2)
	return { mid = V(0, area.top + e.Y * 0.44, 0), size = size * (e.X > 30 and area ~= Room and 0.86 or 0.98), tall = e.Y, place = function(a) MView.place(m, top * CFrame.Angles(0, a, 0)) end }
end
local function post(f, h, r)
	if Here == Yard then return end -- в бою вещь висит перед глазами без подставки
	local list = {}
	local function add(rad_, hh, y, col, mat) local p = ghost(Instance.new("Part")) p.Shape = Enum.PartType.Cylinder p.Size = V(hh, rad_ * 2, rad_ * 2) p.Color, p.Material = col, mat p.CFrame = CF(Here.at + V(0, y, 0)) * CFrame.Angles(0, 0, math.pi / 2) p.Parent = f table.insert(list, p) end
	add(1.5, 0.3, Here.top + 0.15, C3(48, 51, 53), Enum.Material.Metal) add(0.34, h - 0.4, Here.top + h / 2, C3(86, 92, 92), Enum.Material.Metal) add(math.max(r, 0.5), 0.16, Here.top + h - 0.08, C3(58, 62, 62), Enum.Material.Metal) add(math.max(r, 0.5) + 0.05, 0.05, Here.top + h - 0.13, C3(150, 108, 24), Enum.Material.Metal)
end
local function stageGun(id, n, f, low) -- low: вещь стоит, а не висит на штыре
	local art = RS.GunArt:FindFirstChild(id)
	if not art then return nil end
	local lo, hi = V(1, 1, 1) * 1e3, V(1, 1, 1) * -1e3
	for _, p in art:GetChildren() do if p:IsA("BasePart") then local h = p.Size / 2 for _, s in { V(1, 1, 1), V(-1, 1, 1), V(1, -1, 1), V(1, 1, -1), V(-1, -1, 1), V(-1, 1, -1), V(1, -1, -1), V(-1, -1, -1) } do local q = p.CFrame * (h * s) lo = lo:Min(q) hi = hi:Max(q) end end end
	local e, c = hi - lo, (lo + hi) / 2
	local long = math.max(e.Z, e.X * n, 0.3)
	local H = 4.2
	local hung = e.Z > 1.2 and not low
	post(f, H, math.max(e.X * n, e.Z) * (hung and 0.24 or 0.62))
	local up = hung and 0.2 or 0.01
	if Here == Yard then hung = false end
	local list = {}
	for i = 1, n do
		local dx = (i - (n + 1) / 2) * e.X * 1.12
		for _, p in art:GetChildren() do if p:IsA("BasePart") then local q = ghost(p:Clone()) q.Parent = f table.insert(list, { q, CF(dx - c.X, up - lo.Y, -c.Z) * p.CFrame }) end end
	end
	if hung then local r = ghost(Instance.new("Part")) r.Size = V(0.05, up + e.Y * 0.5, 0.05) r.Color, r.Material = C3(40, 42, 43), Enum.Material.Metal r.Parent = f table.insert(list, { r, CF(0, (up + e.Y * 0.5) / 2, 0) }) end
	local base = CF(Here.at + V(0, Here.top + H, 0))
	return { mid = V(0, Here.top + H + up + e.Y / 2, 0), size = long, tall = e.Y, place = function(a) local t = base * CFrame.Angles(0, a + math.pi / 2, 0) for _, q in list do q[1].CFrame = t * q[2] end end }
end
local HELD = { suit_army = "ak74m", suit_sniper = "svd", suit_marine = "m4", suit_ohota = "ak12", suit_jugg = "m249", suit_power = "pkm", suit_titan = "m82" }
local function mine() local s = tostring(me:GetAttribute("suit") or "") return Suits.By[s:match("^[^:]+") or ""] and s or "army:les" end -- что надето на самом игроке
local function stageMan(id, f)
	local own = id == "me" and Prof.avatar() -- в профиле стоит сам игрок: его лицо и кожа, поверх форма
	local t = own or RS:WaitForChild("Body", 5)
	if not t then return nil end
	local m = t:Clone()
	m:SetAttribute("Suit", id == "me" and mine() or suit(id).id .. ":" .. kind(id)) m:SetAttribute("Gun", id == "me" and Prof.gun() or HELD[id] or "ak74m") m:SetAttribute("Side", nil)
	local root = m.HumanoidRootPart
	root.Anchored = true
	local at = CF(Here.at + V(0, Here.top + 3.2, 0))
	root.CFrame = at
	m.Parent = f
	CS:AddTag(m, "Man")
	return { man = m, mid = V(0, Here.top + 3, 0), size = 5.4, tall = 6.4, place = function(a) root.CFrame = at * CFrame.Angles(0, a + math.pi, 0) end }
end
local token = 0
local warm = {} -- уже скачано
function Menu.busy(_: boolean) end
local function put(id)
	token += 1
	local n = token
	local g = id == "me" and { kind = "me" } or Goods.By[id]
	Room.key(({ machine = 0.45, suit = 0.62, me = 0.62, gun = 0.6, supply = 0.4, coin = 0.6 })[g.kind])
	-- та же форма другого цвета: просто переодеть
	if stage and stage.id == id and stage.man and id ~= "me" then stage.man:SetAttribute("Suit", suit(id).id .. ":" .. kind(id)) return end
	-- краска и модель сначала докачиваются, белым никто ничего не увидит
	local src = (g.kind == "gun" or g.kind == "coin") and { RS.GunArt:FindFirstChild(id) } or g.kind == "supply" and { RS.GunArt:FindFirstChild(Goods.Supply[id]) } or id == "me" and { RS.SuitArt:FindFirstChild(mine():match("^[^:]+")), RS.GunArt:FindFirstChild(Prof.gun()) } or g.kind == "suit" and { RS.SuitArt:FindFirstChild(suit(id).id), RS.GunArt:FindFirstChild(HELD[id] or "ak74m") } or {}
	if #src > 0 and not warm[id] then
		local l = {}
		for _, m in src do for _, d in m:GetDescendants() do if d:IsA("MeshPart") or d:IsA("SurfaceAppearance") then table.insert(l, d) end end end
		local done = false
		task.spawn(function() pcall(CP.PreloadAsync, CP, l) done = true end)
		local t = os.clock()
		while not done and os.clock() - t < 8 do
			if os.clock() - t > 0.2 and n == token then clear() Menu.busy(true) end
			task.wait(0.05)
		end
		if n ~= token then return end
		warm[id] = true
	end
	Menu.busy(false)
	local area = Menu.fight and Yard or Cat.By[id] and Cat.By[id].air and Field or Room
	Here = area
	local f = Instance.new("Folder") f.Name = "Вещь"
	f.Parent = workspace
	local s = g.kind == "machine" and stageMachine(id, f, area) or g.kind == "gun" and stageGun(id, 1, f) or (g.kind == "suit" or id == "me") and stageMan(id, f) or g.kind == "supply" and stageGun(Goods.Supply[id], g.n, f) or g.kind == "coin" and stageGun(id, 1, f, true)
	if n ~= token or not s then f:Destroy() return end
	clear()
	if area ~= Area then if Menu.open then Area.light(false) area.light(true) end Area = area end
	s.folder, s.id = f, id stage = s
	zoom = 1 lift = area == Field and 0.06 or 0.16 angle = g.kind == "machine" and 0.7 or (g.kind == "suit" or id == "me") and -0.35 or 0.45
	s.dx = id == "me" and -97 or 75
	if area == Yard then if not s.man then s.place(0) end Yard.take(s) else s.place(angle) end
end

function Menu.start()
	local ev = RS:WaitForChild("Shop")
	local gui = Ui.gui("Ангар", 15) gui.Enabled = false
	-- прозрачный лист на весь экран: крутить вещь; Modal отпускает мышь
	local sheet = Ui.new("TextButton", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Modal = true })
	-- звание
	local rk = Ui.hang(gui, 0, 0, 14, 58, 330, 72) Ui.plate(rk, "feed", 0, 0, 330, 72)
	Ui.img(rk, "k_rank", 20, 16, 40, 40, { ZIndex = 2 })
	local rkName = Ui.text(rk, "", 70, 15, 240, 24, { max = 21, left = true, heavy = true, z = 2 })
	local _, rkBar = Ui.bar(rk, 70, 42, 150, 14, { ZIndex = 2 })
	local rkNum = Ui.text(rk, "", 226, 40, 84, 17, { max = 14, right = true, color = C.dim, z = 2 })
	-- жетоны
	local tk = Ui.hang(gui, 1, 0, -14, 14, 304, 57) Ui.plate(tk, "feed", 0, 0, 250, 57)
	Ui.button(tk, "+", 254, 4, 50, 49, function() Menu.pick("coin") end) -- пополнить за робуксы
	Ui.img(tk, "k_dog", 20, 12, 33, 33, { ZIndex = 2 })
	local coins = Ui.text(tk, "", 60, 13, 172, 31, { max = 27, right = true, heavy = true, color = C.amber, z = 2 })
	-- пока вещь везут со склада
	local wt = Ui.dock(gui, 0.5, 0.5, -60, 0, 300, 65) Ui.plate(wt, "feed", 0, 0, 300, 65) wt.Visible = false
	Ui.text(wt, "Везут со склада", 24, 15, 252, 34, { max = 24, z = 2 })
	function Menu.busy(v) wt.Visible = v end
	-- разделы
	local side = Ui.hang(gui, 0, 0, 14, 138, 214, 460)
	local tabSet = {}
	for i, t in TABS do local _, _, set = Ui.button(side, t[2], 0, (i - 1) * 43, 214, 40, function() Menu.pick(t[1]) end) tabSet[t[1]] = set end
	Ui.button(side, "Свой прицел", 0, #TABS * 43, 214, 40, function() Sight.show(true) end)
	Ui.button(side, "Управление", 0, #TABS * 43 + 43, 214, 40, function() require(script.Parent.MenuKeys).show(true) end)
	local out = Ui.button(side, "Сменить сторону", 0, #TABS * 43 + 98, 214, 40, function() RS.Hall:FireServer("out") end) -- из боя обратно в начальную комнату
	local home = Ui.button(side, "Назад", 0, #TABS * 43 + 141, 214, 40, function() Menu.show(false) end)
	local function inHall() return me.Character ~= nil and me.Character:GetAttribute("Hall") == true end
	Prof.build(gui)
	-- карточка вещи
	local card = Ui.hang(gui, 1, 0.5, -14, -24, 372, 474) Ui.plate(card, "card", 0, 0, 372, 474, { button = true })
	local info = Ui.box(card, 0, 0, 372, 474)
	local title = Ui.text(info, "", 48, 47, 276, 32, { max = 30, left = true, heavy = true, z = 2 })
	local about = Ui.text(info, "", 48, 82, 276, 52, { max = 17, left = true, low = true, color = C.dim, z = 2 }) about.TextWrapped = true about.TextYAlignment = Enum.TextYAlignment.Top
	local rows = {}
	for i = 1, 6 do
		local y = 140 + (i - 1) * 28
		local a = Ui.text(info, "", 48, y, 90, 22, { max = 17, left = true, z = 2 })
		local b, set = Ui.bar(info, 140, y + 3, 94, 16, { ZIndex = 2 })
		local n = Ui.text(info, "", 238, y, 86, 22, { max = 17, right = true, z = 2 })
		rows[i] = { a, b, n, set }
	end
	local swatch = Ui.box(info, 48, 202, 276, 46)
	local swName = Ui.text(info, "", 48, 250, 276, 20, { max = 16, left = true, color = C.dim, z = 2 })
	local coin = Ui.img(info, "k_dog", 48, 282, 32, 32, { ZIndex = 2 })
	local price = Ui.text(info, "", 84, 282, 104, 32, { max = 28, left = true, heavy = true, color = C.amber, z = 2 })
	local lock = Ui.img(info, "k_lock", 190, 285, 26, 26, { ZIndex = 2 })
	local need = Ui.text(info, "", 218, 286, 106, 24, { max = 16, right = true, z = 2 })
	local wearOn = false
	local buyB, buyT, buySet = Ui.button(info, "", 44, 322, 284, 49, function() Menu.main() end, true)
	local rbB, rbT = Ui.button(info, "", 44, 375, 284, 47, function() Menu.robux() end)
	-- прокачка: те же рамки, другой лист
	local list = Ui.box(card, 0, 0, 372, 474) list.Visible = false
	local mode, pickUp = "info", 1
	local uTitle = Ui.text(list, "", 48, 47, 276, 30, { max = 26, left = true, heavy = true, z = 2 })
	local uXp = Ui.text(list, "", 48, 78, 276, 20, { max = 17, left = true, color = C.amber, z = 2 })
	local uRow = {}
	for i = 1, 6 do
		local y = 104 + (i - 1) * 30
		local b = Ui.new("TextButton", list, { Position = UDim2.fromOffset(44, y), Size = UDim2.fromOffset(284, 28), BackgroundColor3 = C.amber, BackgroundTransparency = 1, BorderSizePixel = 0, Text = "", AutoButtonColor = false, ZIndex = 2 })
		local n = Ui.text(b, "", 6, 3, 128, 22, { max = 17, left = true, z = 3 })
		local pip = {}
		for k = 1, 4 do pip[k] = Ui.box(b, 140 + (k - 1) * 19, 8, 15, 12, { ZIndex = 3, BackgroundTransparency = 0 }) Ui.new("UIStroke", pip[k], { Thickness = 1, Color = C.ink }) end
		local v = Ui.text(b, "", 222, 3, 56, 22, { max = 17, right = true, z = 3 })
		b.Activated:Connect(function() pickUp = i Menu.fresh() end)
		uRow[i] = { b = b, n = n, pip = pip, v = v }
	end
	local uText = Ui.text(list, "", 48, 287, 276, 20, { max = 16, left = true, low = true, color = C.dim, z = 2 })
	local uCost = Ui.text(list, "", 48, 303, 276, 19, { max = 16, left = true, low = true, z = 2 })
	local uB, uT, uSet = Ui.button(list, "", 44, 324, 284, 48, function() if Menu.can then ev:FireServer("up", Menu.id, pickUp) end end, true)
	local urB, urT = Ui.button(list, "", 44, 375, 284, 47, function() ev:FireServer("boost", Menu.id, pickUp) end)
	local tabs = Ui.box(card, 0, -49, 372, 46)
	local _, _, t1 = Ui.button(tabs, "Описание", 0, 0, 182, 44, function() mode = "info" Menu.fresh() end, true)
	local _, t2T, t2 = Ui.button(tabs, "Прокачка", 190, 0, 182, 44, function() mode = "ups" Menu.fresh() end)
	local function freshUps(id, own)
		local l = Ups.list(id)
		local s = Ups.of(me, id)
		tabs.Visible = #l > 0
		if #l == 0 then mode = "info" end
		t1(mode == "info") t2(mode == "ups")
		t2T.Text = Ui.up("Прокачка ") .. math.floor(Ups.done(id, s) * 100 + 0.5) .. " %"
		info.Visible, list.Visible = mode == "info", mode == "ups"
		if mode == "info" then return end
		pickUp = math.min(pickUp, #l)
		local have = me:GetAttribute("ix_" .. id) or 0
		uTitle.Text = Ui.up(nameOf(id))
		uXp.Text = Ui.up("Опыт " .. (Cat.By[id] and "машины " or "оружия ")) .. Goods.num(have)
		for i, r in uRow do
			local u = l[i]
			r.b.Visible = u ~= nil
			if not u then continue end
			local lv = Ups.level(s, i)
			local on = i == pickUp
			r.b.BackgroundTransparency = on and 0.05 or 1
			r.n.Text = Ui.up(u.name) r.n.TextColor3 = on and C.ink or C.bone r.v.TextColor3 = on and C.ink or lv > 0 and C.green or C.dim
			for _, t in { r.n, r.v } do local st = t:FindFirstChildOfClass("UIStroke") if st then st.Enabled = not on end end
			r.v.Text = lv > 0 and (u.k > 0 and "+" or "-") .. math.abs(u.k * lv) .. " %" or "0 %"
			for k, z in r.pip do z.BackgroundColor3 = k <= lv and (on and C3(56, 104, 38) or C3(142, 190, 84)) or on and C3(176, 122, 34) or C3(38, 42, 38) end
		end
		local u, lv = l[pickUp], Ups.level(s, pickUp) + 1
		uText.Text = "Ступень " .. math.min(lv, Ups.MAX) .. ": " .. u.text .. " " .. (u.k > 0 and "+" or "-") .. math.abs(u.k) .. " %"
		if lv > Ups.MAX then uText.Text = "Улучшено полностью" uCost.Text = "" uT.Text = Ui.up("Готово") uSet(false) urB.Visible = false Menu.can = false return end
		local xp, coin, rb = Ups.cost(id, lv)
		local cash = me:GetAttribute("coin") or 0
		uCost.Text = "Нужно: " .. Goods.num(xp) .. " опыта и " .. Goods.num(coin) .. " жетонов"
		uCost.TextColor3 = have >= xp and cash >= coin and C.green or C.red
		Menu.can = own and have >= xp and cash >= coin
		uT.Text = Ui.up(not own and "Сначала открой" or have < xp and "Ещё " .. Goods.num(xp - have) .. " опыта" or cash < coin and "Не хватает жетонов" or "Улучшить")
		uSet(Menu.can)
		urB.Visible = own and (Goods.Boost[rb] > 0 or STUDIO)
		urT.Text = Ui.up("Сразу за ") .. rb .. " " .. utf8.char(0xE002)
	end
	-- лента вещей внизу
	local belt = Ui.hang(gui, 0.5, 1, 0, -2, 1252, 126)
	-- полки над лентой: танки, БТР, истребители, автоматы
	local shelf = Ui.hang(gui, 0.5, 1, 0, -2, 1252, 166)
	local sect = {} -- вкладка -> выбранная полка
	local roll = Ui.new("ScrollingFrame", belt, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 5, ScrollBarImageColor3 = C.amber, ScrollingDirection = Enum.ScrollingDirection.X, CanvasSize = UDim2.new(), ElasticBehavior = Enum.ElasticBehavior.Never })
	local cells = {}
	-- ячейки бойца с 1 по 6, как в бою: нажал на ячейку, и выбранное оружие лежит в ней
	local bag = Ui.hang(gui, 0.5, 1, -78, -178, 634, 58)
	local slot = {}
	local function lay(n)
		local id = Menu.id
		if Goods.By[id].kind ~= "gun" then return end
		if not owned(id) then Menu.say("Сначала купи") return end
		if Belt.of(me)[n] ~= id then ev:FireServer("slot", n, id) Ui.pop(slot[n].b, 0.92) end
	end
	for n = 1, Belt.N do
		local b = Ui.plate(bag, "slotw", (n - 1) * 106.4, 2, 102, 55, { button = true })
		local ic = Ui.img(b, "g_ak12", 25, 9, 68, 37, { ZIndex = 2 })
		Ui.live(b, "g_" .. n, 7, 7, 17, { ZIndex = 3 })
		b.Activated:Connect(function() lay(n) end)
		slot[n] = { b = b, ic = ic }
	end

	local function money(id) local g = Goods.By[id] return g.price > 0 and Goods.num(g.price) or (g.once or g.kind == "coin") and g.rb .. R or "" end
	local function cellState(id, q)
		local own = Goods.By[id].kind ~= "supply" and owned(id)
		local far = not own and rank() < Goods.By[id].rank
		q.lock.Visible = far
		q.cost.Text = own and "" or money(id) q.coin.Visible = not own and Goods.By[id].price > 0
		q.name.Position = UDim2.fromOffset(16, own and 72 or 63)
		q.pic.ImageColor3 = own and C.white or far and C3(120, 122, 118) or C3(205, 205, 200)
		Ui.set(q.f, id == Menu.id and "slotwOn" or "slotw")
	end
	local note, noteT = nil, 0
	local function fresh()
		local id = Menu.id
		local g = Goods.By[id]
		local n, k = Goods.rank(me:GetAttribute("xp") or 0)
		rkName.Text = Ui.up(Goods.Ranks[n][2]) rkBar(k, C.amber)
		rkNum.Text = Goods.Ranks[n + 1] and Goods.num(me:GetAttribute("xp") or 0) .. " / " .. Goods.num(Goods.Ranks[n + 1][1]) or ""
		coins.Text = Goods.num(me:GetAttribute("coin") or 0)
		title.Text = Ui.up(nameOf(id))
		about.Text = TEXT[id] or Set.TEXT[id] or Cat.By[id] and Cat.By[id].text or g.kind == "suit" and suit(id).text or ""
		local st = stats(id)
		about.Size = UDim2.fromOffset(276, #st == 0 and 120 or 52)
		for i, r in rows do
			local q = st[i]
			r[1].Visible, r[2].Visible, r[3].Visible = q ~= nil, q ~= nil, q ~= nil
			local y = 140 + (i - 1) * (#st > 5 and 23.4 or 28)
			for k, x in { 48, 140, 238 } do r[k].Position = UDim2.fromOffset(x, k == 2 and y + 3 or y) end
			if q then r[1].Text, r[3].Text = Ui.up(q[1]), Ui.up(q[3]) r[4](q[2], C.bone) end
		end
		-- расцветки
		for _, c in swatch:GetChildren() do c:Destroy() end
		swName.Text = ""
		if g.kind == "suit" then
			for i, q in suit(id).kinds do
				local on = q.id == kind(id)
				local b = Ui.new("TextButton", swatch, { Position = UDim2.fromOffset((i - 1) * 54 + 2, 2), Size = UDim2.fromOffset(44, 40), BackgroundColor3 = q.tone, BorderSizePixel = 0, Text = "", AutoButtonColor = false, ZIndex = 2 })
				Ui.new("UIStroke", b, { Thickness = on and 3 or 1.5, Color = on and C.amber or C.ink, ApplyStrokeMode = Enum.ApplyStrokeMode.Border })
				b.Activated:Connect(function() kindOf[id] = q.id put(id) fresh() end)
				if on then swName.Text = Ui.up("Расцветка: " .. q.name) end
			end
		end
		local own = g.kind ~= "supply" and owned(id)
		local far = rank() < g.rank
		local cash = g.once == true or g.kind == "coin" -- только за робуксы
		coin.Visible, price.Visible = not own and not cash, not own or cash
		price.Text = money(id)
		price.Position = UDim2.fromOffset(cash and 48 or 84, 282)
		lock.Visible = not own and far
		need.Text = g.once and Ui.up(own and "Вылетов: " .. (me:GetAttribute("stock_" .. id) or 0) or "За один вылет") or own and Ui.up("Есть у тебя") or far and Ui.up(Goods.Ranks[g.rank][2]) or ""
		need.TextColor3 = own and C.green or C.red
		if g.kind == "coin" and g.n > 10000 then need.Text, need.TextColor3 = Ui.up("Выгода " .. gain(g) .. " %"), C.green end
		local main = ""
		local l, at = Belt.of(me), nil
		if g.kind == "gun" then
			at = table.find(l, id)
			for n, s in slot do Ui.set(s.ic, "g_" .. l[n]) Ui.set(s.b, n == at and "slotwOn" or "slotw") end
		end
		if own then
			if g.kind == "machine" then main = not inHall() and (Yard.near() and "Выехать" or "Выезд с базы") or me:GetAttribute("ride") == id and "Взято в бой" or "Взять в бой"
			elseif g.kind == "suit" then local w = me:GetAttribute("suit") == suit(id).id .. ":" .. kind(id) main = w and "Надето" or "Надеть" wearOn = w
			else main = at and "В ячейке " .. at or "Положить в ячейку " .. Belt.home(l, id) end
		elseif g.once then main = "Нет вылетов"
		else main = far and "Нужно звание" or (me:GetAttribute("coin") or 0) < g.price and "Не хватает " .. Goods.num(g.price - (me:GetAttribute("coin") or 0)) or "Купить" end
		if note and os.clock() < noteT then main = note end
		buyT.Text = Ui.up(main)
		local can = g.kind == "coin" or own and (g.kind == "machine" and main ~= "Взято в бой" and main ~= "Выезд с базы" or g.kind == "suit" and not wearOn or g.kind == "gun" and not at) or not own and main == "Купить"
		buySet(can)
		rbB.Visible = g.kind ~= "coin" and (not own or g.once == true) and g.rb > 0 and (g.product > 0 or STUDIO)
		rbT.Text = Ui.up(g.once and "Вылет за " or "Сразу за ") .. g.rb .. " " .. utf8.char(0xE002)
		for i, q in cells do cellState(i, q) end
		freshUps(id, own)
	end
	Menu.fresh = fresh
	function Menu.say(s) note, noteT = s, os.clock() + 1.6 fresh() task.delay(1.65, function() if Menu.open and os.clock() >= noteT then note = nil fresh() end end) end
	function Menu.main()
		local id, g = Menu.id, Goods.By[Menu.id]
		if g.kind ~= "supply" and owned(id) then
			if g.kind == "machine" then if inHall() then ev:FireServer("ride", me:GetAttribute("ride") ~= id and id or nil) else ev:FireServer("go", id) end
			elseif g.kind == "suit" then RS.Suit:FireServer(suit(id).id .. ":" .. kind(id))
			else local l = Belt.of(me) if not table.find(l, id) then lay(Belt.home(l, id)) end end
		elseif g.kind == "coin" then Menu.robux()
		elseif g.price > 0 and rank() >= g.rank then
			local less = g.price - (me:GetAttribute("coin") or 0)
			if less <= 0 then ev:FireServer("buy", id) return end
			for _, q in Goods.Coins do if Goods.By[q].n >= less then Menu.pick("coin", q) return end end -- не хватает: показать набор, которого хватит
			Menu.pick("coin", "coins5")
		end
	end
	function Menu.robux()
		local g = Goods.By[Menu.id]
		if g.product > 0 then MP:PromptProductPurchase(me, g.product) elseif STUDIO then ev:FireServer("try", Menu.id) end
	end
	function Menu.choose(id) Menu.id = id fresh() task.spawn(put, id) end
	function Menu.pick(tab, id)
		Menu.tab = tab
		for t, set in tabSet do set(t == tab) end
		local who = tab == "profile"
		Prof.show(who) card.Visible, belt.Visible, rk.Visible, bag.Visible = not who, not who, not who, tab == "gun"
		shelf:ClearAllChildren() Ui.fit(shelf)
		if who then task.spawn(put, "me") return end
		roll:ClearAllChildren() table.clear(cells)
		local l = lists(tab)
		local sh = Set.shelves(tab, l)
		if #sh > 1 then
			local at = id and Set.of(id) or sect[tab] or sh[1][1]
			sect[tab] = at
			-- ширина кнопки по длине слова, все вместе не шире ленты
			local wide, sum = {}, 0
			for i, q in sh do wide[i] = 46 + utf8.len(q[2]) * 9.6 sum += wide[i] end
			local k = math.min(1.25, (1252 - #sh * 5) / sum)
			local x = 626 - (sum * k + (#sh - 1) * 5) / 2
			for i, q in sh do
				Ui.button(shelf, q[2], x, 0, wide[i] * k, 34, function() sect[tab] = q[1] Menu.pick(tab) end, q[1] == at)
				x += wide[i] * k + 5
			end
			local keep = {} for _, q in l do if Set.of(q) == at then table.insert(keep, q) end end
			l = keep
		end
		local w = 196
		local x0 = math.max(0, (1252 - #l * w) / 2)
		for i, q in l do
			local f = Ui.plate(roll, "slotw", x0 + (i - 1) * w + 3, 0, 190, 113, { button = true, ZIndex = 2 })
			local g = Goods.By[q]
			local art = g.kind == "machine" and "v_" .. q or g.kind == "gun" and "g_" .. q or g.kind == "supply" and "g_" .. Goods.Supply[q] or g.kind == "coin" and "k_" .. q or "u_" .. suit(q).id .. "_" .. kind(q)
			local pic = Ui.img(f, art, 20, 15, 150, 48, { ZIndex = 3 })
			if g.kind == "suit" then pic.ImageRectOffset, pic.ImageRectSize = Vector2.new(20, 40), Vector2.new(360, 235) end
			cells[q] = { f = f, pic = pic, name = Ui.text(f, nameOf(q), 16, 63, 158, 17, { max = 15, z = 3 }), lock = Ui.img(f, "k_lock", 154, 15, 20, 20, { ZIndex = 4 }), coin = Ui.img(f, "k_dog", 56, 81, 15, 15, { ZIndex = 3 }), cost = Ui.text(f, "", 75, 81, 80, 15, { max = 14, left = true, color = C.amber, z = 3 }) }
			f.Activated:Connect(function() if Menu.id ~= q then Menu.choose(q) end end)
		end
		roll.CanvasSize = UDim2.fromOffset(#l * w > 1252 and #l * w or 0, 0) local n = table.find(l, id or l[1]) or 1
		task.defer(function() roll.CanvasPosition = Vector2.new(math.max(0, (n - 3.7) * w) * roll.AbsoluteSize.X / math.max(roll.Size.X.Offset, 1252), 0) end)
		Menu.choose(id or l[1])
	end
	ev.OnClientEvent:Connect(function(what, r, id)
		if what ~= "buy" or not Menu.open then return end
		if r == "ok" then Menu.say("Куплено") Ui.pop(card, 0.96) elseif r == "up" then fresh() Ui.pop(card, 0.96) elseif r == "coin" then Menu.say("Не хватает жетонов") elseif r == "rank" then Menu.say("Нужно звание") elseif r == "far" then Menu.say("Только на базе") elseif r == "wait" then Menu.say("Подожди немного") elseif r == "busy" then Menu.say("Полоса занята") elseif r == "no" then Menu.say("Сейчас нельзя") end
	end)
	me.AttributeChanged:Connect(function() if Menu.open and Menu.tab ~= "profile" then fresh() end end)

	-- ---------- камера ----------
	local drag, last = false, nil
	sheet.InputBegan:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then drag = true last = i.Position end end)
	UIS.InputEnded:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then drag = false end end)
	UIS.InputChanged:Connect(function(i)
		if not Menu.open or Sight.open then return end
		if drag and (i.UserInputType == Enum.UserInputType.MouseMovement or i.UserInputType == Enum.UserInputType.Touch) then
			local d = i.Position - last last = i.Position
			angle += d.X * 0.008 lift = math.clamp(lift + d.Y * 0.004, 0.02, 0.62) spinAt = os.clock() + 1.6
		end
	end)
	sheet.InputChanged:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseWheel then zoom = math.clamp(zoom * (i.Position.Z > 0 and 0.9 or 1.11), 0.55, 1.35) end end)
	local function frame(dt)
		local c = me.Character
		local h = c and c:FindFirstChildOfClass("Humanoid")
		if Menu.fight and (inHall() or not h or h.Health <= 0 or c:GetAttribute("In")) then Menu.show(false) return end -- бой кончился, погиб или сел в машину
		if os.clock() > spinAt and not drag then angle += dt * math.pi * 2 / 26 end
		if Menu.fight then local v = cam.ViewportSize Yard.frame(stage, dt, angle, lift, zoom, math.min(v.X / 1280, v.Y / 760)) return end
		if not stage then return end
		local Room = Area
		stage.place(angle) Room.turn(angle)
		local v = cam.ViewportSize
		local k = math.min(v.X / 1280, v.Y / 760)
		local f = v.Y / (2 * math.tan(math.rad(FOV / 2))) / k -- точек экрана на единицу
		local want = math.max(f * stage.size / 640, f * stage.tall / 400) * zoom
		if stage.fresh ~= true then stage.fresh = true dist, mid = want * 1.12, stage.mid end
		dist += (want - dist) * math.min(dt * 7, 1)
		cam.CameraType = Enum.CameraType.Scriptable
		cam.FieldOfView = FOV
		cam.CFrame = CF(Room.at + mid) * CFrame.Angles(0, Room.face or 0, 0) * CFrame.Angles(-lift, 0, 0) * CF(stage.dx / f * dist, -14 / f * dist, dist)
		cam.Focus = CF(Room.at + mid)
		Room.focus(dist, stage.size * 0.7 + 1)
	end
	local first = true
	function Menu.show(on, quiet, tab)
		if on == Menu.open then return end
		local c = me.Character
		if on and c and c:GetAttribute("In") then return end
		-- в бою игрок остаётся там, где стоял: вещь крутится перед глазами (MenuYard)
		if on then
			Menu.fight = not inHall()
			if Menu.fight then Yard.set() Area = Yard elseif Area == Yard then Area = Room end
		end
		if Menu.fight and c then -- признак Hangar тут только у себя: он прячет радар, ленту и метки, сервер его не видит
			c:SetAttribute("Hangar", on or nil) me:SetAttribute("Shop", on or nil)
		end
		Menu.open = on
		gui.Enabled = on
		if on then
			Sight.show(false)
			Gun.setOff(true)
			Area.light(true)
			if not Menu.fight then ev:FireServer("hangar", true) end
			for _, g in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat } do pcall(SG.SetCoreGuiEnabled, SG, g, false) end
			out.Visible = RS:FindFirstChild("HallArt") ~= nil and not RS:GetAttribute("NoHangar") and not inHall()
			home.Position = UDim2.fromOffset(0, #TABS * 43 + (out.Visible and 141 or 98)) -- выше полок, иначе кнопка прячется под ними
			if tab then first = false Menu.pick(tab, tab == Menu.tab and Menu.id or nil) elseif first then first = false Menu.pick(Menu.tab, Menu.id) elseif Menu.tab == "profile" then Menu.pick("profile") else Menu.choose(Menu.id) end
			if not workspace:GetAttribute("hangar") then task.delay(2.6, function() workspace:SetAttribute("hangar", true) end) end
			Run:BindToRenderStep("hangar", Enum.RenderPriority.Camera.Value + 5, frame)
		else
			Run:UnbindFromRenderStep("hangar")
			token += 1 clear()
			Area.light(false)
			for _, g in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat } do pcall(SG.SetCoreGuiEnabled, SG, g, true) end
			if Menu.fight then Yard.back() end
			cam.CameraType = Enum.CameraType.Custom cam.FieldOfView = 70
			if not quiet and not Menu.fight then ev:FireServer("hangar", false) end
			if not (me.Character and me.Character:GetAttribute("In")) then Gun.setOff(false) end
		end
	end
	-- выехал на машине или погиб: ангар закрывается сам
	local function watch(ch) ch:GetAttributeChangedSignal("In"):Connect(function() if ch:GetAttribute("In") and Menu.open then Menu.show(false, true) Gun.setOff(true) cam.CameraType = Enum.CameraType.Scriptable end end) end
	me.CharacterAdded:Connect(function(ch) watch(ch) if Menu.open and Menu.fight then Menu.show(false) return end if Menu.open then ch:WaitForChild("HumanoidRootPart", 8) task.wait(0.6) ev:FireServer("hangar", true) Gun.setOff(true) end end)
	if me.Character then watch(me.Character) end
	UIS.InputBegan:Connect(function(i, gp)
		if not Keys.is(i, "hangar") or Keys.lost(i, gp) or Sight.open or Keys.open then return end
		if Menu.open then Menu.show(false) elseif not Gun.off or inHall() then Menu.show(true) end
	end)
	-- кнопка на экране бойца
	local open = Ui.new("ScreenGui", me.PlayerGui, { Name = "Кнопка ангара", ResetOnSpawn = false, DisplayOrder = 5, IgnoreGuiInset = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling })
	local ob = Ui.hang(open, 1, 0, -14, 486, 196, 44.6)
	Ui.hot(ob, "Ангар", "hangar", function() Menu.show(true) end)
	Run.Heartbeat:Connect(function() open.Enabled = not Menu.open and not Gun.away() and not Sight.open end)
	if STUDIO then
		local t = Instance.new("BindableFunction") t.Name = "MenuTest" t.Parent = RS
		t.OnInvoke = function(cmd, a, b2) if cmd == "show" then Menu.show(a) elseif cmd == "pick" then Menu.pick(a, b2) elseif cmd == "kind" then kindOf[a] = b2 put(a) fresh() elseif cmd == "ups" then mode = a pickUp = b2 or 1 fresh() elseif cmd == "main" then Menu.main() elseif cmd == "robux" then Menu.robux() elseif cmd == "look" then angle, lift, spinAt = a, b2, os.clock() + 1e6 end return Menu.id, gui.Enabled end
	end
	-- при входе в игру сразу ангар (в Studio для проверок отключается признаком NoHangar)
	task.spawn(function()
		while not workspace:GetAttribute("loaded") or not me:GetAttribute("shop") or not me.Character do task.wait(0.1) end
		if not RS:GetAttribute("NoHangar") and not RS:FindFirstChild("HallArt") then Menu.show(true) end -- есть начальная комната: сначала туда (MenuHall)
	end)
end
return Menu
