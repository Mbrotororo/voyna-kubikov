-- Ядерная бомба: сирена при сбросе, взрыв над землёй, ударная волна идёт кругом и достаёт всех по очереди.
-- Правила 1DEX1: рядом с центром гибнут все, и свои, и чужие, и укрытия нет нигде; хп снимает только с базы врага; на земле остаётся огромная воронка.
-- K: радиус полного уничтожения. До 2K технику уничтожает, отбрасывает или срывает с неё всё (Machine.shock), пехота гибнет. До 3K пехоту ранит, технику бьёт.
-- Ту-160 получает бомбу при выезде, не чаще раза в WAIT секунд на сторону. 3М платный вылет: Царь-бомба, волна больше и догоняет его самого, где бы он ни был.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Air = require(RS.Shared.Air)
local Ground = require(RS.Shared.Ground)
local Guns = require(RS.Shared.Guns)
local Map = require(RS.Shared.Map) :: any
local World = require(script.Parent.World) :: any
local Gun = require(script.Parent.Gun)
local Shop = require(script.Parent.Shop)
local Machine = require(script.Parent.Machine)
local M = Guns.M
local Nuke = { order = 61, SPEED = 620, K = 200 * M, TSAR = 1.35, WAIT = 600, PIT = 170, DEEP = 46, FILL = 60, base = nil, dug = nil }
-- base(сторона, хп, кто): снять хп с базы (режим «Уничтожить базу»). dug(x, z, r, есть ли): воронка на базе (Base)
local V = Vector3.new
local last: { [string]: number } = {} -- когда сторона получила бомбу
local ev: RemoteEvent

-- номер орудия с ядерной бомбой
local function slot(m): number? for i, g in m.c.guns do if g.shells[1] and g.shells[1].nuke then return i end end return nil end
function Nuke.has(m): boolean local i = slot(m) return i ~= nil and (m.ammo[i][1] or 0) > 0 end
function Nuke.can(m): boolean return true end
-- бесплатный бомбардировщик выехал: дать бомбу или, если рано, вернуть, сколько секунд ждать
function Nuke.load(m): number?
	local i = slot(m)
	if not i or m.c.once then return nil end
	local left = Nuke.WAIT - (os.clock() - (last[m.side] or -1e9))
	if left <= 0 then last[m.side] = os.clock() return nil end
	m.ammo[i][1] = 0
	return left
end
-- сколько хп снимет с базы за столько стадов от её середины: в центр 5000, за километр 2000, дальше ещё меньше
function Nuke.hp(d: number): number
	local km = d / M / 1000
	return km > 3.5 and 0 or math.floor(5000 * 0.4 ^ km)
end
-- воронка на полосе мешает взлетать: через минуту её засыпают
local function pit(at: Vector3, k: number)
	local h = Ground.height(at.X, at.Z)
	local r, d = Nuke.PIT * k, math.min(Nuke.DEEP * k, h - 6)
	if d < 4 then return end
	World.crater(at.X, at.Z, r, d)
	if Nuke.dug then Nuke.dug(at.X, at.Z, r, true) end
	for _, b in Map.Bases or {} do
		local lane = b.runway
		if not lane or math.abs(at.X - lane.from.X) > r * 1.5 + 40 or at.Z < math.min(lane.from.Z, lane.to.Z) - r * 1.5 or at.Z > math.max(lane.from.Z, lane.to.Z) + r * 1.5 then continue end
		local n = World.Epoch
		task.delay(Nuke.FILL, function()
			if World.Epoch ~= n then return end -- начался новый бой, земля уже целая
			World.crater(at.X, at.Z, r, -d)
			if Nuke.dug then Nuke.dug(at.X, at.Z, r, false) end
		end)
		break
	end
end
function Nuke.blow(at: Vector3, side: string, by: Model?, own: any?, tsar: boolean?)
	ev:FireAllClients("nuke", at, side, tsar or nil)
	local with = tsar and "tsar" or "nuke"
	local k = tsar and Nuke.TSAR or 1
	local K = Nuke.K * k
	local t0 = os.clock()
	local done: { [any]: boolean } = {}
	local me = by and Players:GetPlayerFromCharacter(by)
	pit(at, k)
	-- база врага
	local foe = side == "red" and "blue" or "red"
	local b = Map.Bases and Map.Bases[foe]
	if b and Nuke.base then
		local n = Nuke.hp(((b.at - at) * V(1, 0, 1)).Magnitude)
		if n > 0 then Nuke.base(foe, n, by) end
	end
	-- дома: в K сносит целиком, дальше выбивает стены с той стороны, откуда пришла волна. Очередь по расстоянию, чтобы не считать всё за один кадр
	local jobs = {}
	for id, o in World.Objs do
		local mid = o.at + V(o.size.X, o.size.Y, o.size.Z) / 2
		local d = ((mid - at) * V(1, 0, 1)).Magnitude
		if d > K * 1.8 then continue end
		if d < K then table.insert(jobs, { d, id, false, d < Nuke.PIT * k * 1.15 + o.size.X / 2 and 0 or 6 }) continue end
		local face = ((at - mid) * V(1, 0, 1)).Unit
		local step = 30
		for x = math.min(step, o.size.X) / 2, o.size.X, step do for z = math.min(step, o.size.Z) / 2, o.size.Z, step do
			local q = o.at + V(x, 0, z)
			if (q - mid):Dot(face) >= 0 then table.insert(jobs, { d, V(q.X, o.at.Y + o.size.Y * (0.3 + math.random() * 0.5), q.Z) + face * 4, 5.4 * (1.9 - d / K) }) end
		end end
	end
	table.sort(jobs, function(a, b) return a[1] < b[1] end)
	task.spawn(function()
		local spent, n = os.clock(), 0
		for _, q in jobs do
			while (os.clock() - t0) * Nuke.SPEED < q[1] do task.wait() spent, n = os.clock(), 0 end
			if q[3] then World.blast(q[2], q[3], false) else World.raze(q[2], q[4]) end
			n += 1
			if os.clock() - spent > 0.005 or n >= 2 then task.wait() spent, n = os.clock(), 0 end -- не больше двух домов за кадр
		end
	end)
	-- лес: кольцами вслед за волной
	task.spawn(function()
		local w = 70
		for r = 0, K * 1.6, w do
			while (os.clock() - t0) * Nuke.SPEED < r do task.wait() end
			World.level(at, r, r + w, r < K and 1 or 0.75 * (1.6 - r / K), 5)
			task.wait()
		end
	end)
	task.spawn(function()
		while true do
			local front = (os.clock() - t0) * Nuke.SPEED
			for _, z in CS:GetTagged("Man") do
				local h = z:FindFirstChild("HumanoidRootPart")
				if not h or done[z] or z:GetAttribute("In") or z:GetAttribute("Hall") or z:GetAttribute("Hangar") then continue end
				local d = (h.Position - at).Magnitude
				if d > front then continue end
				done[z] = true
				if d > K * 3 then continue end
				Gun.man(z, "body", d < K * 2 and 999 or 85 * (3 - d / K) + 12, 999, by, h, h.Position, (h.Position - at).Unit, with)
			end
			for _, m in Machine.All do
				if m.dead or done[m] then continue end
				local d = (m.cf.Position - at).Magnitude
				if d > front then continue end
				done[m] = true
				local mine = m == own and m.c.once
				if not mine and d > K * 3 then continue end
				m.last, m.with = m ~= own and by or nil, with
				local res = Machine.shock(m, at, K, mine)
				if me and res and m.side ~= side then Shop.earn(me, res == "dead" and "machine" or "module") end
			end
			local far = own and not own.dead and own.c.once and Machine.All[own.id] == own
			if front > (far and 9000 or K * 3 + 60) then break end
			task.wait(0.05)
		end
	end)
end
-- сброс: сервер сам ведёт бомбу, чтобы взрыв не зависел от лётчика
function Nuke.drop(m, from: Vector3, vel: Vector3, tsar: boolean?)
	local by, side = m.by, m.side
	m.used = true
	if m.c.once and Nuke.spent then Nuke.spent(m) end
	-- сколько осталось падать
	local function fall(p: Vector3, v: Vector3, step: (Vector3) -> ()?): (Vector3, number)
		local t = 0
		while t < 60 do
			local dt = step and task.wait(0.05) or 0.05
			t += dt
			v = Air.chute(v, dt)
			p += v * dt
			if step then step(p) end
			if p.Y < Ground.height(p.X, p.Z) + Air.LOW then break end
			local hit = Machine.march(p, v.Unit, v.Magnitude * 0.06)
			if hit then break end
		end
		return p, t
	end
	local v0 = vel - V(0, 6, 0)
	local at, t = fall(from, v0, nil)
	ev:FireAllClients("siren", at, side, t, m.id)
	task.spawn(function()
		local p = fall(from, v0, function() end)
		Nuke.blow(p, side, by, m, tsar)
	end)
end
Machine.nuke = Nuke

-- кто сейчас везёт бомбу: враг видит его издалека (Controllers/MachineAtom). Взлетел: сирена врагу. Сбросил или сбит: метка пропадает
local function watch()
	for id, m in Machine.All do
		local on = m.c.air and not m.dead and (m.atom or Machine.up(m) > 14) and Nuke.has(m) or nil
		if on == m.atom then continue end
		m.atom = on
		ev:FireAllClients("atom", id, on or false)
	end
end
function Nuke.start()
	ev = RS:WaitForChild("Machine") :: RemoteEvent
	task.spawn(function() while task.wait(0.4) do watch() end end)
	workspace:GetAttributeChangedSignal("Phase"):Connect(function() if workspace:GetAttribute("Phase") == "count" then table.clear(last) end end)
end
return Nuke
