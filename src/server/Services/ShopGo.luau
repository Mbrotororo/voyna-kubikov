-- Ангар и выезд: пока игрок в ангаре, его боец ждёт в стороне от боя; «В бой» возвращает к точке появления, «Выехать» ставит машину и сажает за руль.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Cat = require(RS.Shared.Catalog)
local Goods = require(RS.Shared.Goods) :: any
local Map = require(RS.Shared.Map)
local Ground = require(RS.Shared.Ground)
local Shop = require(script.Parent.Shop)
local Machine = require(script.Parent.Machine)
local Base = require(script.Parent.Base)
local Go = { order = 65 }
local V = Vector3.new
local from: { [Player]: CFrame? } = {}
local Hall = require(RS.Shared.HallPlan)
local mine: { [Player]: { id: number, t: number, m: any } } = {}
local rest: { [Player]: { [string]: any } } = {} -- перезарядка прошлых машин игрока: новая такая же машина её не сбрасывает

local function man(p: Player) local c = p.Character local h = c and c:FindFirstChildOfClass("Humanoid") local r = c and c:FindFirstChild("HumanoidRootPart") return h and h.Health > 0 and r and c or nil, r, h end
-- свободная стоянка на базе своей стороны; без баз место вдоль дороги у точки появления
local function free(side: string, c: any): CFrame?
	local spot = Base.spot(side, c.kind, c.big)
	if spot or c.air and Base.On then return spot end
	for i = 1, 24 do
		local x = Map.Spawn.X + (i % 2 == 0 and -1 or 1) * (6 + math.ceil(i / 2) * 15)
		local at = V(x, 0, Map.Spawn.Z - 6)
		local ok = true
		for _, m in Machine.All do if (m.cf.Position - at).Magnitude < 24 then ok = false end end
		for _, p in Players:GetPlayers() do local _, r = man(p) if r and (r.Position - at).Magnitude < 9 then ok = false end end
		if ok then return CFrame.new(x, Ground.height(at.X, at.Z), at.Z) * CFrame.Angles(0, x > Map.Spawn.X and -math.pi / 2 or math.pi / 2, 0) end
	end
	return CFrame.new(Map.Spawn)
end
-- уйти в ангар или выйти из него
function Go.hangar(p: Player, on: boolean): boolean
	local c, r, h = man(p)
	if not c then return false end
	if on then
		if c:GetAttribute("In") or c:GetAttribute("Hangar") then return false end
		if Base.On and not c:GetAttribute("Hall") and not Run:IsStudio() then return false end -- в бою ангара нет, там магазин на базе
		if h.Health < h.MaxHealth and not Run:IsStudio() then return false end -- раненым из боя не уйти
		c:SetAttribute("Hangar", true)
		from[p] = c:GetAttribute("Hall") and r.CFrame or nil
		r.Anchored = true
		c:PivotTo(CFrame.new(p.UserId % 997 * 12, 3600, 0))
	elseif c:GetAttribute("Hangar") then
		c:PivotTo(c:GetAttribute("Hall") and (from[p] or CFrame.new(Hall.at + V(0, 3.1, 33))) or Base.point(Base.side(p))) -- пришёл из начальной комнаты, туда и вернётся
		r.Anchored = false
		c:SetAttribute("Hangar", nil)
	end
	return true
end
-- платный вылет: списываем, когда бомба сброшена или сбили в воздухе. Не взлетел: вылет остаётся
local function spent(m)
	if not m.c.once or m.paid or not m.owner or not m.owner.Parent then return end
	m.paid = true
	Shop.use(m.owner, m.kind)
end
function Go.start()
	if Machine.nuke then Machine.nuke.spent = spent end
	Machine.onDead = function(m) if m.flew then spent(m) end end
	Shop.hangar = Go.hangar
	Shop.here = Base.here
	-- на чём игрок сейчас воюет: туда и идёт опыт прокачки
	Shop.using = function(p: Player): string?
		local c = p.Character
		local m = c and c:GetAttribute("In") and Machine.All[c:GetAttribute("In")]
		return m and m.kind or c and c:GetAttribute("Gun")
	end
	Shop.go = function(p: Player, kind: any)
		local g = type(kind) == "string" and Goods.By[kind]
		if not g or g.kind ~= "machine" or not Cat.By[kind] or not Shop.owns(p, kind) then return "no" end
		local was = mine[p]
		if was and os.clock() - was.t < (Run:IsStudio() and 1 or 25) then return "wait" end
		local c = man(p)
		if not c or c:GetAttribute("In") or c:GetAttribute("Hall") then return "no" end
		if not c:GetAttribute("Hangar") and not Base.here(p) then return "far" end
		local side = Base.side(p)
		if Base.On and Cat.By[kind].air and not Base.spot(side, Cat.By[kind].kind, Cat.By[kind].big) then return "busy" end -- полоса занята
		-- у каждого одна машина: прежняя пустая уезжает
		if was and Machine.All[was.id] and not next(Machine.All[was.id].seats) then Machine.remove(was.id) end
		local cf = free(side, Cat.By[kind])
		if not cf then return "busy" end
		local id = Machine.spawn(kind, cf, side, p:GetAttribute("up_" .. kind))
		if not id then return "no" end
		local new = Machine.All[id]
		local kept = rest[p] or {} rest[p] = kept
		if was then kept[was.m.kind] = { next = was.m.next, rack = was.m.rack } end
		local k = kept[kind]
		if k then for i, n in k.next do new.next[i] = math.max(n, new.next[i] or 0) end new.rack = k.rack end
		mine[p] = { id = id, t = os.clock(), m = new }
		local late = Machine.nuke and Machine.nuke.load(new) -- ядерная одна на сторону в 10 минут
		new.owner = p
		Go.hangar(p, false)
		c:PivotTo(cf * CFrame.new(-10, 4, new.c.air and -new.c.len * 0.2 or 0))
		task.wait(0.1)
		Machine.enter(p, id)
		if late then task.delay(1.5, function() Machine.say(p, string.format("Ядерная через %d:%02d", late // 60, late % 60)) end) end
		return "ok"
	end
	Players.PlayerRemoving:Connect(function(p)
		local w = mine[p] mine[p] = nil from[p] = nil rest[p] = nil
		if w and Machine.All[w.id] then task.delay(60, function() local m = Machine.All[w.id] if m and not next(m.seats) then Machine.remove(w.id) end end) end
	end)
end
return Go
