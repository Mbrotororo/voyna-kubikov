-- Жетоны, звания и покупки. Кто чем владеет: признак own_<товар> у игрока; жетоны coin, опыт xp, запас stock_bandage и stock_medkit.
-- Награды зовут отсюда: Shop.earn(игрок, "man"). Свой прицел хранится в признаке sight, видит и рисует его только сам игрок.
local Players = game:GetService("Players")
local Http = game:GetService("HttpService")
local MP = game:GetService("MarketplaceService")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Goods = require(RS.Shared.Goods) :: any
local Sight = require(RS.Shared.Sight)
local Suits = require(RS.Shared.Suits)
local Ups = require(RS.Shared.Ups)
local Belt = require(RS.Shared.Belt)
local Guns = require(RS.Shared.Guns)
local Profile = require(script.Parent.Profile)
local Shop = { order = 30 }
local ev: RemoteEvent
local STUDIO = Run:IsStudio()

function Shop.owns(p: Player, id: string): boolean return Goods.free(id) or p:GetAttribute("own_" .. id) == true end
local function show(p: Player, d: any)
	p:SetAttribute("coin", d.coin) p:SetAttribute("xp", d.xp)
	for _, id in Goods.Supply do p:SetAttribute("stock_" .. id, d.stock[id] or 0) end
	for id, g in Goods.By do if g.once then local n = d.stock[id] or 0 p:SetAttribute("stock_" .. id, n) p:SetAttribute("own_" .. id, n > 0) end end -- разовые вылеты
end
local function give(p: Player, id: string)
	local d = Profile.of(p)
	if not d then return end
	local g = Goods.By[id]
	if g and g.kind == "supply" then local s = Goods.Supply[id] d.stock[s] = math.min((d.stock[s] or 0) + g.n, 999) show(p, d) return end
	if g and g.kind == "coin" then d.coin += g.n show(p, d) task.spawn(Profile.save, p) return end -- жетоны за робуксы, звание не растёт
	if g and g.once then d.stock[id] = (d.stock[id] or 0) + 1 show(p, d) return end
	d.own[id] = true
	p:SetAttribute("own_" .. id, true)
end
-- награда: жетоны и опыт. Копятся полсекунды, чтобы не слать по одной
local wait: { [Player]: any } = {}
-- n: сколько раз по столько же
function Shop.earn(p: Player?, why: string, n: number?)
	local d, r = p and Profile.of(p), Goods.Pay[why]
	if not p or not d or not r then return end
	local w = wait[p]
	if not w then
		w = { c = 0, x = 0, why = why } wait[p] = w
		task.delay(0.35, function()
			wait[p] = nil
			if Profile.of(p) ~= d then return end
			local was = Goods.rank(d.xp)
			d.coin += w.c d.xp += w.x
			show(p, d)
			local now = Goods.rank(d.xp)
			ev:FireClient(p, "earn", w.c, w.x, w.why, now > was and now or nil)
		end)
	end
	n = n or 1
	w.c += r[1] * n w.x += r[2] * n
	-- опыт самой вещи: столько же, но копится отдельно на каждой
	local it = Shop.using and Shop.using(p)
	if it and Goods.By[it] and #Ups.list(it) > 0 then d.ix[it] = (d.ix[it] or 0) + r[2] * n p:SetAttribute("ix_" .. it, d.ix[it]) end
	if r[1] >= (Goods.Pay[w.why][1]) then w.why = why end
end
-- одна единица из запаса; нет запаса: false
function Shop.spend(p: Player, id: string): boolean
	local d = Profile.of(p)
	if not d or (d.stock[id] or 0) <= 0 then return false end
	d.stock[id] -= 1
	show(p, d)
	return true
end
function Shop.use(p: Player, id: string) if Shop.spend(p, id) then if p:GetAttribute("ride") == id then p:SetAttribute("ride", nil) end task.spawn(Profile.save, p) end end
function Shop.stock(p: Player, id: string): number local d = Profile.of(p) return d and d.stock and d.stock[id] or 0 end

local function join(p: Player)
	local d = Profile.of(p) -- именно отсюда: событие отдаёт копию таблицы
	if not d then return end
	d.coin, d.xp, d.stock, d.ix, d.up = d.coin or 0, d.xp or 0, d.stock or {}, d.ix or {}, d.up or {}
	if STUDIO and not d.test then d.test = true d.coin = 300000 d.xp = 21500 d.stock = { bandage = 5, medkit = 2 } d.ix = { btr80 = 3200, ak74m = 2400, m1151 = 900 } end -- для проверки в Studio
	for id, v in d.ix do p:SetAttribute("ix_" .. id, v) end
	for id, v in d.up do p:SetAttribute("up_" .. id, v) end
	for id, g in Goods.By do if not g.once and (d.own[id] or Goods.free(id)) then p:SetAttribute("own_" .. id, true) end end
	local g = Goods.sight
	local has = d.own.sight == true
	if not has and g.pass > 0 then local ok, r = pcall(function() return MP:UserOwnsGamePassAsync(p.UserId, g.pass) end) has = ok and r end
	if has then give(p, "sight") else p:SetAttribute("own_sight", false) end
	if d.sight and Sight.read(d.sight) then p:SetAttribute("sight", d.sight) end
	if d.keys then p:SetAttribute("keys", d.keys) end
	if type(d.slots) == "string" then p:SetAttribute("slots", d.slots) end
	show(p, d)
	p:SetAttribute("shop", true)
end
-- купить за жетоны
local function buy(p: Player, d: any, id: any): string
	local g = type(id) == "string" and Goods.By[id]
	if not g or g.price <= 0 then return "no" end
	if g.kind ~= "supply" and Shop.owns(p, id) then return "own" end
	if Goods.rank(d.xp) < g.rank then return "rank" end
	if d.coin < g.price then return "coin" end
	d.coin -= g.price
	give(p, id) show(p, d)
	if g.kind ~= "supply" then task.spawn(Profile.save, p) end
	return "ok"
end
-- прокачка: поднять улучшение номер i на ступень
local function raise(p: Player, d: any, id: string, i: number)
	local s = d.up[id] or string.rep("0", #Ups.list(id))
	local lv = Ups.level(s, i) + 1
	if lv > Ups.MAX then return false end
	s = s:sub(1, i - 1) .. lv .. s:sub(i + 1)
	d.up[id] = s
	p:SetAttribute("up_" .. id, s)
	return true
end
local function upOk(p: Player, d: any, id: any, i: any): number? -- какую ступень открываем
	if type(id) ~= "string" or type(i) ~= "number" or not Goods.By[id] or not Ups.list(id)[i] or not Shop.owns(p, id) then return nil end
	local lv = Ups.level(d.up[id], i) + 1
	return lv <= Ups.MAX and lv or nil
end
local function upgrade(p: Player, d: any, id: any, i: any): string
	local lv = upOk(p, d, id, i)
	if not lv then return "no" end
	local xp, coin = Ups.cost(id, lv)
	if (d.ix[id] or 0) < xp then return "ix" end
	if d.coin < coin then return "coin" end
	d.ix[id] -= xp d.coin -= coin
	p:SetAttribute("ix_" .. id, d.ix[id])
	raise(p, d, id, i) show(p, d)
	return "up"
end
-- ступень сразу за робуксы. Какую именно, помним в профиле до оплаты
local function boost(p: Player, d: any, id: any, i: any)
	local lv = upOk(p, d, id, i)
	if not lv then return end
	local _, _, rb = Ups.cost(id, lv)
	local product = Goods.Boost[rb]
	if product > 0 then d.pend = { id = id, i = i, rb = rb } MP:PromptProductPurchase(p, product)
	elseif STUDIO then raise(p, d, id, i) ev:FireClient(p, "buy", "up", id) end
end
-- робуксы: товар выдан, только когда он записан в сохранение
local function receipt(i)
	local p = Players:GetPlayerByUserId(i.PlayerId)
	local d = p and Profile.of(p)
	if not p or not d then return Enum.ProductPurchaseDecision.NotProcessedYet end
	d.bought = d.bought or {}
	if not table.find(d.bought, i.PurchaseId) then
		local got = nil
		for id, g in Goods.By do if g.product ~= 0 and g.product == i.ProductId then got = id end end
		local step = nil
		for rb, id in Goods.Boost do if id ~= 0 and id == i.ProductId then step = rb end end
		if step then -- ступень прокачки: ту, что выбрали, а если она уже открыта, то любую такой же цены
			local q = d.pend
			if not (q and q.rb == step and raise(p, d, q.id, q.i)) then
				local ok = false
				for id in Goods.By do if not ok and Shop.owns(p, id) then for n in Ups.list(id) do local lv = Ups.level(d.up[id], n) + 1 if not ok and lv <= Ups.MAX and select(3, Ups.cost(id, lv)) == step then ok = raise(p, d, id, n) end end end end
				if not ok then return Enum.ProductPurchaseDecision.NotProcessedYet end
			end
			d.pend = nil got = "up"
		end
		if not got then return Enum.ProductPurchaseDecision.NotProcessedYet end
		if not step then give(p, got) end
		table.insert(d.bought, i.PurchaseId)
		if #d.bought > 60 then table.remove(d.bought, 1) end
		ev:FireClient(p, "buy", step and "up" or "ok", got)
	end
	return Profile.save(p) and Enum.ProductPurchaseDecision.PurchaseGranted or Enum.ProductPurchaseDecision.NotProcessedYet
end
function Shop.start()
	ev = Instance.new("RemoteEvent") ev.Name = "Shop" ev.Parent = RS
	Profile.Ready:Connect(join)
	for _, p in Players:GetPlayers() do local d = Profile.of(p) if d then task.spawn(join, p) end end
	MP.PromptGamePassPurchaseFinished:Connect(function(p, pass, bought)
		if bought and pass == Goods.sight.pass and pass > 0 then give(p, "sight") Profile.save(p) end
	end)
	MP.ProcessReceipt = receipt
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(p) last[p] = nil wait[p] = nil end)
	ev.OnServerEvent:Connect(function(p, what, a, b)
		if what ~= "hangar" and os.clock() - (last[p] or 0) < 0.25 then return end
		last[p] = os.clock()
		local d = Profile.of(p)
		if not d or not d.coin then return end
		if what == "buy" then local r = buy(p, d, a) ev:FireClient(p, "buy", r, a)
		elseif what == "up" then ev:FireClient(p, "buy", upgrade(p, d, a, b), a)
		elseif what == "boost" then boost(p, d, a, b)
		elseif what == "try" and STUDIO and type(a) == "string" and (a == "sight" or Goods.By[a]) then give(p, a) ev:FireClient(p, "buy", "ok", a) -- только проверка в Studio
		elseif what == "go" and Shop.go then local r = Shop.go(p, a) if r ~= "ok" then ev:FireClient(p, "buy", r, a) end
		elseif what == "ride" and Shop.ride then Shop.ride(p, a)
		elseif what == "hangar" and Shop.hangar then Shop.hangar(p, a == true)
		elseif what == "slot" then -- положить вещь b в ячейку a
			if type(a) ~= "number" or a % 1 ~= 0 or a < 1 or a > Belt.N or type(b) ~= "string" or not Guns.By[b] or not Shop.owns(p, b) then return end
			local c = p.Character
			if Shop.here and not Shop.here(p) and not (c and c:GetAttribute("Hangar")) then ev:FireClient(p, "buy", "far", b) return end
			d.slots = table.concat(Belt.put(Belt.of(p), a, b), ",")
			p:SetAttribute("slots", d.slots)
		elseif what == "keys" then -- свои клавиши игрока
			if type(a) == "string" and #a < 4000 and pcall(Http.JSONDecode, Http, a) then d.keys = a p:SetAttribute("keys", a) end
		elseif what == "sight" then
			if a == nil then d.sight = nil p:SetAttribute("sight", nil) return end -- вернуть обычный
			if Shop.owns(p, "sight") and Sight.read(a) then d.sight = a p:SetAttribute("sight", a) end
		end
	end)
end
return Shop
