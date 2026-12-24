-- Вкладка «Профиль» в ангаре: слева карьера, справа рекорды и оружие, посередине стоит сам боец (его ставит MenuHangar).
-- Счёт ведёт сервер (GunScore) и кладёт в признак игрока st. Prof.build(gui) собирает, Prof.show(да/нет), Prof.gun(): любимое оружие бойца.
local RS = game:GetService("ReplicatedStorage")
local Http = game:GetService("HttpService")
local Players = game:GetService("Players")
local me = Players.LocalPlayer
local Goods = require(RS.Shared.Goods) :: any
local Cat = require(RS.Shared.Catalog)
local Guns = require(RS.Shared.Guns)
local Suits = require(RS.Shared.Suits)
local Art = require(RS.Shared.HudArt) :: any
local Ui = require(script.Parent.Ui)
local Prof = { open = false }
local C = Ui.C

local function read(): any
	local s = me:GetAttribute("st")
	local ok, r = pcall(function() return Http:JSONDecode(s) end)
	r = ok and type(r) == "table" and r or {}
	for _, k in { "k", "d", "head", "win", "mk", "mach", "best", "run", "sec" } do r[k] = r[k] or 0 end
	r.w = r.w or {} r.t = r.t or {}
	return r
end
local function sorted(t) local l = {} for k, n in t do table.insert(l, { k, n }) end table.sort(l, function(a, b) return a[2] == b[2] and a[1] < b[1] or a[2] > b[2] end) return l end
local WHAT = { rgd5 = "Граната", molotov = "Коктейль Молотова", tm62 = "Мина" }
local function title(id) return WHAT[id] or Guns.By[id] and Guns.By[id].name or Cat.By[id] and Cat.By[id].name or id end
local function clock(sec) local m = math.floor(sec / 60) return m >= 60 and string.format("%.1f ч", m / 60):gsub("%.", ",") or m .. " мин" end
local function num2(x) return (string.format("%.2f", x):gsub("%.", ",")) end

-- с каким оружием стоит боец: из чего больше всего убил
function Prof.gun(): string
	for _, q in sorted(read().w) do local g = Guns.By[q[1]] if g and (g.kind == "gun" or g.kind == "launch") then return q[1] end end
	return "ak74m"
end

-- тело игрока: его лицо и цвет кожи из Roblox. Капюшоны, плащи, питомцы и прочие аксессуары не берём, их место занимает форма. Не скачалось: nil
local skin: Model?, tried = nil, false
function Prof.avatar(): Model?
	if tried then return skin end
	tried = true
	for _ = 1, 3 do
		local ok, m = pcall(function() return Players:CreateHumanoidModelFromDescription(Suits.bare(Players:GetHumanoidDescriptionFromUserId(math.max(me.UserId, 1))), Enum.HumanoidRigType.R15) end)
		if ok and m then
			for _, d in m:GetDescendants() do if d:IsA("LuaSourceContainer") then d:Destroy() elseif d:IsA("BasePart") then d.CanCollide, d.CanQuery, d.CanTouch = false, false, false end end
			Suits.slim(m)
			m.Name = "Скин" m.Humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None m.HumanoidRootPart.Anchored = true
			skin = m
			return m
		end
		warn("[Профиль] скин не скачался: " .. tostring(m)) task.wait(1)
	end
	return nil
end

function Prof.build(gui)
	-- карьера
	local a = Ui.hang(gui, 0, 0.5, 240, -8, 340, 474) Ui.plate(a, "card", 0, 0, 340, 474)
	local x0, w0 = 47, 246
	local face = Ui.new("ImageLabel", a, { Position = UDim2.fromOffset(x0, 54), Size = UDim2.fromOffset(74, 74), BackgroundColor3 = Color3.fromRGB(112, 118, 106), BorderSizePixel = 0, Image = "rbxthumb://type=AvatarHeadShot&id=" .. me.UserId .. "&w=150&h=150", ZIndex = 2 })
	Ui.new("UIStroke", face, { Thickness = 2, Color = C.ink })
	Ui.text(a, me.DisplayName, x0 + 86, 52, w0 - 86, 28, { max = 25, left = true, heavy = true, low = true, z = 2 })
	local rank = Ui.text(a, "", x0 + 86, 80, w0 - 86, 21, { max = 18, left = true, color = C.amber, z = 2 })
	local _, bar = Ui.bar(a, x0 + 86, 103, w0 - 86, 13, { ZIndex = 2 })
	local xp = Ui.text(a, "", x0 + 86, 117, w0 - 86, 15, { max = 13, left = true, color = C.dim, z = 2 })
	local function head(f, s, x, y, w)
		Ui.text(f, s, x, y, w, 20, { max = 17, left = true, color = C.amber, z = 2 })
		Ui.box(f, x, y + 22, w, 1, { BackgroundColor3 = C.bone, BackgroundTransparency = 0.55, ZIndex = 2 })
	end
	head(a, "За всё время", x0, 142, w0)
	local cell = {}
	for i, s in { "Очки", "Убийства", "Убийств на смерть", "Победы", "Смерти", "Время в игре" } do
		local x, y = x0 + ((i - 1) % 2) * 127, 172 + ((i - 1) // 2) * 84
		cell[i] = Ui.text(a, "", x, y, 116, 40, { max = 34, left = true, heavy = true, z = 2 })
		Ui.text(a, s, x, y + 41, 116, 18, { max = 15, left = true, color = C.dim, z = 2 })
		if i < 5 then Ui.box(a, x, y + 70, 116, 1, { BackgroundColor3 = C.bone, BackgroundTransparency = 0.75, ZIndex = 2 }) end
	end
	-- рекорды и оружие
	local b = Ui.hang(gui, 1, 0.5, -14, -8, 372, 474) Ui.plate(b, "card", 0, 0, 372, 474)
	local x1, w1 = 52, 268
	local rec, all = Ui.box(b, 0, 0, 372, 474), Ui.box(b, 0, 0, 372, 474, { Visible = false })
	local pic = function(f, id, x, y, w, h) return Ui.img(f, id, x, y, w, h, { ZIndex = 2 }) end
	local R = {}
	for i, q in { { "Убийств за бой", "f_ak74m" }, { "Лучшая серия", "f_svd" }, { "Попаданий в голову", "f_m82" }, { "Убийств с техники", "f_t90m" }, { "Подбито машин", "f_rpg7" } } do
		local y = 52 + (i - 1) * 34
		pic(rec, q[2], x1, y + 3, 62, 26)
		Ui.text(rec, q[1], x1 + 72, y + 5, 138, 22, { max = 17, left = true, z = 2 })
		R[i] = Ui.text(rec, "", x1 + 210, y + 1, 58, 30, { max = 26, right = true, heavy = true, z = 2 })
	end
	head(rec, "Лучшее оружие", x1, 230, w1)
	local best = {}
	for i = 1, 3 do
		local y = 257 + (i - 1) * 31
		best[i] = { pic(rec, "f_ak74m", x1, y, 86, 27), Ui.text(rec, "", x1 + 98, y + 3, 112, 21, { max = 17, left = true, z = 2 }), Ui.text(rec, "", x1 + 212, y, 56, 27, { max = 23, right = true, heavy = true, z = 2 }) }
	end
	local none = Ui.text(rec, "Первый враг ещё впереди", x1, 284, w1, 24, { max = 18, color = C.dim, z = 2 })
	head(rec, "Время по режимам", x1, 354, w1)
	local modes = {}
	for i = 1, 2 do
		local y = 382 + (i - 1) * 23
		local n = Ui.text(rec, "", x1, y, 104, 19, { max = 16, left = true, z = 2 })
		local f, set = Ui.bar(rec, x1 + 108, y + 3, 96, 13, { ZIndex = 2 })
		modes[i] = { n, f, Ui.text(rec, "", x1 + 210, y, 58, 19, { max = 16, right = true, color = C.dim, z = 2 }), set }
	end
	local roll = Ui.new("ScrollingFrame", all, { Position = UDim2.fromOffset(x1, 54), Size = UDim2.fromOffset(w1, 366), BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 4, ScrollBarImageColor3 = C.amber, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.None, ScrollingDirection = Enum.ScrollingDirection.Y, ZIndex = 2 })
	local empty = Ui.text(all, "Здесь появится всё, чем ты победил врага", x1, 210, w1, 50, { max = 19, color = C.dim, low = true, z = 2 }) empty.TextWrapped = true
	local tabs = Ui.box(b, 0, -49, 372, 46)
	local t1, t2
	local function turn(v) rec.Visible, all.Visible = not v, v t1(not v) t2(v) end
	local _, _, s1 = Ui.button(tabs, "Рекорды", 0, 0, 182, 44, function() turn(false) end, true)
	local _, _, s2 = Ui.button(tabs, "Всё оружие", 190, 0, 182, 44, function() turn(true) end)
	t1, t2 = s1, s2
	Prof.turn = turn

	local function fresh()
		local s, x = read(), me:GetAttribute("xp") or 0
		local n, k = Goods.rank(x)
		rank.Text = Ui.up(Goods.Ranks[n][2]) bar(k, C.amber)
		xp.Text = Goods.Ranks[n + 1] and Ui.up("Опыт ") .. Goods.num(x) .. " / " .. Goods.num(Goods.Ranks[n + 1][1]) or Ui.up("Высшее звание")
		for i, v in { Goods.num(x), Goods.num(s.k), num2(s.k / math.max(s.d, 1)), Goods.num(s.win), Goods.num(s.d), clock(s.sec) } do cell[i].Text = v end
		for i, v in { s.best, s.run, s.head, s.mk, s.mach } do R[i].Text = Goods.num(v) end
		local w = sorted(s.w)
		none.Visible = #w == 0
		for i, q in best do
			local g = w[i]
			for j = 1, 3 do q[j].Visible = g ~= nil end
			if g then if Art["f_" .. g[1]] then Ui.set(q[1], "f_" .. g[1]) else q[1].Image = "" end q[2].Text = Ui.up(title(g[1])) q[3].Text = Goods.num(g[2]) end
		end
		local t = sorted(s.t)
		for i, q in modes do
			local g = t[i]
			for j = 1, 3 do q[j].Visible = g ~= nil end
			if g then q[1].Text = Ui.up(g[1]) q[3].Text = clock(g[2]) q[4](g[2] / math.max(t[1][2], 1), C.bone) end
		end
		roll:ClearAllChildren()
		empty.Visible = #w == 0
		for i, g in w do
			local y = (i - 1) * 36
			if Art["f_" .. g[1]] then Ui.img(roll, "f_" .. g[1], 0, y + 4, 86, 27, { ZIndex = 3 }) end
			Ui.text(roll, title(g[1]), 98, y + 7, 104, 21, { max = 17, left = true, z = 3 })
			Ui.text(roll, Goods.num(g[2]), 204, y + 4, 56, 27, { max = 23, right = true, heavy = true, z = 3 })
			Ui.box(roll, 0, y + 35, 262, 1, { BackgroundColor3 = C.bone, BackgroundTransparency = 0.8, ZIndex = 3 })
		end
		roll.CanvasSize = UDim2.fromOffset(0, #w * 36)
	end
	function Prof.show(v) Prof.open = v a.Visible, b.Visible = v, v if v then fresh() end end
	me.AttributeChanged:Connect(function(k) if Prof.open and (k == "st" or k == "xp") then fresh() end end)
	Prof.show(false)
end
return Prof
