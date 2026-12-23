-- Три режима боя (решение 1DEX1 23.12.2026), идут по очереди:
-- base: уничтожить базу, 60 минут. У каждой базы 30 000 хп, снимают их взрывы по её зданиям и ядерные бомбы. Ноль: другая сторона победила; вышло время: у кого больше.
-- flag: флаг в середине карты, 30 минут. Чей флаг поднят, тому капают проценты, первый до 100 победил.
-- points: точки A, B, C, 20 минут. Каждая своя точка даёт очко в секунду, первый до FULL победил.
-- Что видит игрок: признаки workspace Mode (название), ModeId, Red, Blue, Full и папка «Точки» (признаки Id, C, Own, Foe у каждой). Рисует Controllers/MenuPoints.
-- В Studio режим можно назначить признаком ReplicatedStorage.ModeId, время боя признаком FightSec.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Map = require(RS.Shared.Map) :: any
local MH = require(RS.Shared.MapHomes) :: any
local Ground = require(RS.Shared.Ground)
local Gun = require(script.Parent.Gun)
local Machine = require(script.Parent.Machine)
local Shop = require(script.Parent.Shop)
local World = require(script.Parent.World) :: any
local Mode = { order = 60, id = "base", HP = 30000, HIT = 0.25, PAY = 100 } -- HIT: сколько хп базы снимает единица урона взрыва; PAY: за столько хп одна награда
local V = Vector3.new
Mode.List = {
	base = { name = "Уничтожить базу", time = 3600, full = 30000 },
	flag = { name = "Удержать флаг", time = 1800, full = 100, hold = 600 }, -- hold: столько секунд держать до 100 процентов
	points = { name = "Захват точек", time = 1200, full = 1500 },
}
local ORDER = { "base", "flag", "points" }
Mode.R = 118 -- радиус круга захвата, стадов
local TAKE = 11 -- секунд одному бойцу, чтобы поднять флаг на ничьей точке
local nextOne = 0
local score = { red = 0, blue = 0 }
local boxes: { [string]: { any } } = { red = {}, blue = {} }
local points: { any } = {}
local over: string? = nil
local on = false
local owe: { [Player]: number } = {}
local home: Folder? = nil

local function foe(side: string): string return side == "red" and "blue" or "red" end
local function show()
	for s, k in { red = "Red", blue = "Blue" } do
		local n = score[s]
		workspace:SetAttribute(k, Mode.id == "flag" and math.floor(n * 10) / 10 or math.ceil(n))
	end
end
-- ---------- база ----------
-- снять хп с базы side. by: чей боец
function Mode.hurt(side: string, hp: number, by: Model?)
	if not on or Mode.id ~= "base" or over or hp <= 0 then return end
	local was = score[side]
	score[side] = math.max(was - hp, 0)
	local p = by and Players:GetPlayerFromCharacter(by)
	if p and p:GetAttribute("Side") ~= side then
		owe[p] = (owe[p] or 0) + was - score[side]
		local n = owe[p] // Mode.PAY
		if n > 0 then owe[p] -= n * Mode.PAY Shop.earn(p, "base", n) end
	end
	if score[side] <= 0 then over = foe(side) end
end
-- взрыв в точке: задел ли он здание чьей-то базы. Своим базу не повредить
local function boom(pos: Vector3, r: number, dmg: number, by: Model?)
	if not on or Mode.id ~= "base" or math.abs(pos.X) < 6600 then return end
	local side = pos.X < 0 and "red" or "blue"
	if by and by:GetAttribute("Side") == side then return end
	local R = r * 1.2
	for _, b in boxes[side] do
		local l = pos - b.at
		if l.X > -R and l.Y > -R - 6 and l.Z > -R and l.X < b.size.X + R and l.Y < b.size.Y + R and l.Z < b.size.Z + R then Mode.hurt(side, dmg * Mode.HIT * math.min((r / 7) ^ 2, 1), by) return end -- мелкие снаряды автопушек базу почти не берут
	end
end
-- база пала: здания рвутся одно за другим, пока идёт итог
local function fall(side: string)
	local l = table.clone(boxes[side])
	table.sort(l, function(a, b) return a.size.X * a.size.Y * a.size.Z > b.size.X * b.size.Y * b.size.Z end)
	task.spawn(function()
		for i, b in l do
			if workspace:GetAttribute("Phase") ~= "end" or i > 34 then return end
			local mid = b.at + V(b.size.X / 2, b.size.Y * 0.4, b.size.Z / 2)
			Gun.push("boom", mid, 14)
			World.blast(mid, 3, true)
			World.raze(b.id, 5)
			task.wait(i < 8 and 0.38 or 0.14)
		end
	end)
end

-- ---------- точки ----------
local function crowd(q): (number, number, { [string]: { Player } })
	local n, who = { red = 0, blue = 0 }, { red = {}, blue = {} }
	for _, p in Players:GetPlayers() do
		local s, c = p:GetAttribute("Side"), p.Character
		if not s or not c or c:GetAttribute("Hall") or c:GetAttribute("Hangar") then continue end
		local h = c:FindFirstChildOfClass("Humanoid")
		if not h or h.Health <= 0 then continue end
		local at
		local id = c:GetAttribute("In")
		if id then
			local m = Machine.All[id]
			if not m or m.dead or m.c.air and Machine.up(m) > 6 then continue end -- с воздуха точку не взять
			at = m.cf.Position
		else local r = c:FindFirstChild("HumanoidRootPart") if not r then continue end at = r.Position end
		if ((at - q.at) * V(1, 0, 1)).Magnitude > Mode.R or math.abs(at.Y - q.at.Y) > 60 then continue end
		n[s] += 1 table.insert(who[s], p)
	end
	return n.red, n.blue, who
end
local function flags(dt: number)
	for _, q in points do
		local r, b, who = crowd(q)
		local net = r - b
		local was = q.own
		if net ~= 0 then
			q.c = math.clamp(q.c + (net > 0 and 1 or -1) * dt / TAKE * (0.6 + 0.4 * math.min(math.abs(net), 4)), -1, 1)
		elseif r == 0 then -- никого: флаг сам возвращается к хозяину
			local to = q.own == "red" and 1 or q.own == "blue" and -1 or 0
			q.c += math.clamp(to - q.c, -dt / TAKE * 0.5, dt / TAKE * 0.5)
		end
		if q.own == "red" and q.c <= 0 or q.own == "blue" and q.c >= 0 then q.own = nil end
		if q.c >= 1 then q.own = "red" elseif q.c <= -1 then q.own = "blue" end
		if q.own and q.own ~= was then
			if Mode.id == "points" then for _, p in who[q.own] do Shop.earn(p, "point") end end
		end
		-- держат флаг в середине
		if Mode.id == "flag" and q.own and not over then
			q.held = (q.held or 0) + dt
			if q.held >= 10 then q.held = 0 for _, p in who[q.own] do Shop.earn(p, "flag") end end
		end
		local p: Part = q.part
		local c = math.floor(q.c * 50 + 0.5) / 50
		if p:GetAttribute("C") ~= c then p:SetAttribute("C", c) end
		if p:GetAttribute("Own") ~= q.own then p:SetAttribute("Own", q.own) end
		local hot = r > 0 and b > 0
		if (p:GetAttribute("Foe") or false) ~= hot then p:SetAttribute("Foe", hot or nil) end
		if q.own then
			score[q.own] = math.min(score[q.own] + (Mode.id == "flag" and dt * 100 / Mode.List.flag.hold or dt), Mode.List[Mode.id].full)
			if score[q.own] >= Mode.List[Mode.id].full then over = q.own end
		end
	end
end
local function clean()
	points = {}
	if home then home:Destroy() home = nil end
end

-- ---------- ход боя: зовёт LobbyRound ----------
-- пошёл отсчёт: какой режим будет
function Mode.pick()
	nextOne = nextOne % #ORDER + 1
	local id = RS:GetAttribute("ModeId")
	Mode.id = Mode.List[id] and id or ORDER[nextOne]
	local d = Mode.List[Mode.id]
	over = nil
	table.clear(owe)
	score.red, score.blue = 0, 0
	if Mode.id == "base" then score.red, score.blue = Mode.HP, Mode.HP end
	clean()
	if Mode.id ~= "base" then
		local f = Instance.new("Folder") f.Name = "Точки"
		for _, k in Mode.id == "flag" and { "center" } or { "A", "B", "C" } do
			local at = Map.Points[k]
			at = V(at.X, Ground.height(at.X, at.Z), at.Z)
			local p = Instance.new("Part")
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = true, false, false, false, false, 1
			p.Name, p.Size, p.Position = k, V(1, 1, 1), at
			-- мачта: ближе всего к середине, но не в колодце и не в доме
			local pole = at
			for i = 0, 60 do
				local a, d = i * 2.4, math.sqrt(i) * 7
				local x, z = at.X + math.cos(a) * d, at.Z + math.sin(a) * d
				local free = true
				for _, it in Map.Items do if x > it.at.X - 5 and x < it.at.X + it.size.X + 5 and z > it.at.Z - 5 and z < it.at.Z + it.size.Z + 5 then free = false break end end
				if free then pole = V(x, Ground.height(x, z), z) break end
			end
			p:SetAttribute("Pole", CFrame.new(pole))
			p:SetAttribute("Id", k) p:SetAttribute("C", 0) p:SetAttribute("R", Mode.R)
			p.Parent = f
			table.insert(points, { part = p, at = at, c = 0, own = nil })
		end
		f.Parent = workspace home = f
	end
	workspace:SetAttribute("Full", d.full)
	workspace:SetAttribute("ModeId", Mode.id)
	workspace:SetAttribute("Mode", d.name)
	show()
end
function Mode.begin(): number
	if workspace:GetAttribute("ModeId") == nil then Mode.pick() end
	on = true
	return RS:GetAttribute("FightSec") or Mode.List[Mode.id].time
end
-- шаг боя. Кто победил: "red", "blue", пока никто: nil
function Mode.step(dt: number): string?
	if not on then return nil end
	if #points > 0 then flags(dt) end
	show()
	return over
end
-- время вышло
function Mode.judge(): string?
	return score.red > score.blue and "red" or score.blue > score.red and "blue" or nil
end
function Mode.stop(won: string?)
	on = false
	if Mode.id == "base" and won and score[foe(won)] <= 0 then fall(foe(won)) end
end
-- все ушли в зал
function Mode.done()
	on = false
	clean()
	for _, k in { "ModeId", "Mode", "Full" } do workspace:SetAttribute(k, nil) end
end
function Mode.score(side: string, n: number) score[side] = n end -- для проверок (MachineDev)

function Mode.start()
	for _, it in Map.Items do
		local x = it.at.X + it.size.X / 2
		for s, b in Map.Bases or {} do
			if math.abs(x - b.at.X) < 520 and math.abs(it.at.Z) < 760 and MH.Size[it.kind] then table.insert(boxes[s], { id = it.id, at = it.at, size = it.size }) end
		end
	end
	Gun.base = boom
	if Machine.nuke then Machine.nuke.base = Mode.hurt end
	Players.PlayerRemoving:Connect(function(p) owe[p] = nil end)
end
return Mode
