-- Ядерная бомба: сирена при сбросе, взрыв над землёй, ударная волна идёт кругом и достаёт всех по очереди.
-- Ту-160 несёт одну за бой, 3М платный вылет: одна бомба, и волна догоняет его самого, где бы он ни был.
-- Внутри стен баз укрытие: там волна никого не трогает.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Air = require(RS.Shared.Air)
local Ground = require(RS.Shared.Ground)
local Guns = require(RS.Shared.Guns)
local World = require(script.Parent.World)
local Gun = require(script.Parent.Gun)
local Machine = require(script.Parent.Machine)
local Nuke = { order = 61, SPEED = 620, KILL = 420, HURT = 820, WAIT = 600, safe = nil } -- safe(место): укрытие ли это (ставит Base)
local V = Vector3.new
local last: { [string]: number } = {} -- когда сторона сбрасывала бомбу с Ту-160
local ev: RemoteEvent

-- можно ли сбросить сейчас
function Nuke.can(m): boolean
	return m.c.once or os.clock() - (last[m.side] or -1e9) > Nuke.WAIT
end
function Nuke.blow(at: Vector3, side: string, by: Model?, own: any?)
	ev:FireAllClients("nuke", at, side)
	local t0 = os.clock()
	local done: { [any]: boolean } = {}
	-- дома: чем ближе, тем больше выносит. Очередь по расстоянию, чтобы не считать всё за один кадр
	local jobs = {}
	for id, o in World.Objs do
		local mid = o.at + V(o.b.nx, o.b.ny, o.b.nz) / 2
		local d = ((mid - at) * V(1, 0, 1)).Magnitude
		if d > Nuke.HURT then continue end
		local near = d < Nuke.KILL
		local face = ((at - mid) * V(1, 0, 1)).Unit
		local step = near and 15 or 30
		for x = step / 2, math.max(o.b.nx, step / 2), step do for z = step / 2, math.max(o.b.nz, step / 2), step do
			local q = o.at + V(math.min(x, o.b.nx), 0, math.min(z, o.b.nz))
			if near then
				for y = 7, math.max(o.b.ny * 0.9, 7), 15 do table.insert(jobs, { d, V(q.X, o.at.Y + y, q.Z), 9 + 4 * (1 - d / Nuke.KILL), true }) end
			elseif (q - mid):Dot(face) > 0 then table.insert(jobs, { d, V(q.X, o.at.Y + o.b.ny * (0.3 + math.random() * 0.5), q.Z) + face * 4, 4.5, false }) end
		end end
	end
	table.sort(jobs, function(a, b) return a[1] < b[1] end)
	task.spawn(function()
		local n = 0
		for _, q in jobs do
			while (os.clock() - t0) * Nuke.SPEED < q[1] do task.wait() end
			World.blast(q[2], q[3], q[4])
			n += 1
			if n % 3 == 0 then task.wait() end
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
				if d > Nuke.HURT or Nuke.safe and Nuke.safe(h.Position) then continue end
				local k = d < Nuke.KILL and 10 or 1.1 * (1 - (d - Nuke.KILL) / (Nuke.HURT - Nuke.KILL))
				Gun.man(z, "body", 100 * k, 999, by, h, h.Position, (h.Position - at).Unit, "nuke")
			end
			for id, m in Machine.All do
				if m.dead or done[m] then continue end
				local d = (m.cf.Position - at).Magnitude
				if d > front then continue end
				done[m] = true
				local mine = m == own and m.c.once
				if not mine and (d > Nuke.HURT or Nuke.safe and Nuke.safe(m.cf.Position)) then continue end
				m.last, m.with = m ~= own and by or nil, "nuke"
				Machine.shock(m, mine and 1 or d < Nuke.KILL * (m.c.kind == "tank" and 0.6 or 1) and 1 or 0.75 * (1 - d / Nuke.HURT))
			end
			local far = own and not own.dead and own.c.once and Machine.All[own.id] == own
			if front > (far and 9000 or Nuke.HURT + 50) then break end
			task.wait(0.05)
		end
	end)
end
-- сброс: сервер сам ведёт бомбу, чтобы взрыв не зависел от лётчика
function Nuke.drop(m, from: Vector3, vel: Vector3)
	local by, side = m.by, m.side
	m.used = true
	if not m.c.once then last[side] = os.clock() end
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
		Nuke.blow(p, side, by, m)
	end)
end
Machine.nuke = Nuke

function Nuke.start()
	ev = RS:WaitForChild("Machine") :: RemoteEvent
end
return Nuke
