-- Только в Studio: по одной машине каждого вида на тестовой улице и команды проверки.
local Mech = require(game:GetService("ReplicatedStorage").Shared.Mech)
local function plate(mc: any, h: any, d: Vector3): string -- лист под снарядом: толщина, наклон к снаряду и сколько брони на пути
	local b = Mech.bases(mc.spec, mc)[h.part]
	local dl = b:VectorToObjectSpace(d)
	local mm, n = Mech.plate(mc.spec, mc.c, h.part, h.cell, b:VectorToObjectSpace(h.n), dl)
	local cos = math.max(-dl.Unit:Dot(n), 0.12)
	return string.format("%d лист %d° итог %d", mm, math.deg(math.acos(math.min(cos, 1))), mm / cos)
end
local Dev = { order = 96 }
function Dev.start()
	if not game:GetService("RunService"):IsStudio() then return end
	local RS = game:GetService("ReplicatedStorage")
	local Machine = require(script.Parent.Machine)
	local Cat = require(RS.Shared.Catalog)
	-- выставка всей техники у точки Map.Spawn: только с признаком Parade у ReplicatedStorage. Наземная на улице, авиация двумя рядами в поле
	local n = 0
	for i, c in RS:GetAttribute("Parade") and Cat.List or {} do
		if c.air then
			if not c.big then n += 1 Machine.spawn(c.id, CFrame.new(-420 + (n - 1) % 10 * 92, 0, n <= 10 and 220 or 330), n % 2 == 0 and "blue" or "red")
			else Machine.spawn(c.id, CFrame.new(c.id == "b2" and -200 or 200, 0, 520), "blue") end
		else Machine.spawn(c.id, CFrame.new(28 + i * 20, 0, -27), i % 2 == 0 and "blue" or "red") end
	end
	local b = Instance.new("BindableFunction") b.Name = "MachineDev" b.Parent = game.ServerStorage
	b.OnInvoke = function(cmd, id, x, y, z)
		local m = Machine.All[id]
		if cmd == "enter" then Machine.enter(game.Players:GetPlayers()[1], id)
		elseif cmd == "leave" then local p = game.Players:GetPlayers()[1] Machine.leave(Machine.All[p.Character:GetAttribute("In")], p)
		elseif cmd == "spawn" then return Machine.spawn(id, x, y)
		elseif cmd == "move" then m.cf = x m.dirty = true
		elseif cmd == "down" then m.cf, m.vel, m.dirty = x, y, true task.wait(0.15) m.vel = y Machine.wave((x * CFrame.new(0, 5, -m.c.len * 0.3)).Position, 9, nil) return m.dead -- сбить в воздухе на скорости y
		elseif cmd == "order" then Machine.drive(id, x)
		elseif cmd == "track" then Machine.track(m, x, 999)
		elseif cmd == "kill" then Machine.kill(m, x or "crew") elseif cmd == "hurt" then m.mods[x] = y m.modDirty = true
		elseif cmd == "fix" then Machine.repair(m, x)
		elseif cmd == "nuke" then Machine.nuke.blow(id, x, game.Players:GetPlayers()[1].Character, nil, y) -- взрыв в точке id от стороны x, y: Царь-бомба
		elseif cmd == "more" then return m and { bare = m.bare, noGun = m.noGun, toss = m.toss, atom = m.atom, with = m.with }
		elseif cmd == "score" then require(script.Parent.LobbyMode).score(id, x) -- счёт режима: сторона и число
		elseif cmd == "blast" then require(script.Parent.Gun).boom(id, x, y or 100, true, z and game.Players:GetPlayers()[1].Character or nil)
		elseif cmd == "launch" then -- ракета g машины id по машине x из её места
			local to = Machine.All[x].cf.Position + Vector3.new(0, 5, 0)
			local from = m.cf.Position + Vector3.new(0, -4, 0)
			return Machine.shoot(m, y, 1, 0, from, (to - from).Unit, math.random(1, 1e6), m.vel or Vector3.zero, x)
		elseif cmd == "lob" then -- машина id бьёт навесом в точку x
			local Cat = require(game.ReplicatedStorage.Shared.Catalog)
			local from = (m.cf * CFrame.new(0, 8, -10)).Position
			local d = x - from
			local up = Cat.arc(m.c.guns[1].shells[1], -d.Magnitude)
			m.next[1] = 0
			return Machine.shoot(m, 1, 1, math.random(1, 1e6), from, (d + Vector3.new(0, up, 0)).Unit, math.random(1, 1e6), nil, nil, -d.Magnitude)
		elseif cmd == "flare" then return Machine.flare(m)
		elseif cmd == "fire" then -- выстрел из точки x в точку y снарядом z
			local s = z
			local d = (y - x).Unit
			local mc, h = Machine.find(x, x + d * 3000)
			if not h then return "мимо" end
			local n = h.n
			local r, info = Machine.strike(mc, h.part, h.cell, d, s, s.dist or (h.pos - x).Magnitude)
			if h.part == "arm" then return "подвеска " .. h.cell.X .. " " .. r end
			return mc.id .. " " .. h.part .. " угол " .. math.floor(math.deg(math.acos(math.clamp(-d:Dot(n), -1, 1)))) .. " броня " .. plate(mc, h, d) .. " итог " .. r .. " " .. table.concat(info, ",") .. (mc.dead and " УБИТ " .. mc.dead or "")
		elseif cmd == "shell" then -- настоящий снаряд z из id в точку y: в машину или в стену
			local d = (x - id).Unit
			local mc, h = Machine.find(id, id + d * 3000)
			local wall = Machine.march(id, d, 600)
			local q = { s = y, from = id, dir = d }
			if h and (not wall or (h.pos - id).Magnitude < (wall - id).Magnitude) then local r, info = Machine.land(q, h.pos, nil, mc, h.part, h.cell) return mc.kind .. " " .. mc.id .. " " .. r .. " " .. table.concat(info, ",") .. " итог " .. tostring(mc.dead) end
			if wall then Machine.land(q, wall, nil) return "стена " .. tostring(wall) end
			return "мимо"
		elseif cmd == "state" then return m and { cf = m.cf, yaw = m.yaw, pitch = m.pitch, v = m.v, mods = m.mods, dead = m.dead, ammo = m.ammo, driver = m.driver, fire = m.fire } end
		return nil
	end
end
return Dev
