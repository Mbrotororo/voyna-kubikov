-- Техника на сервере: где стоит, кто за рулём, выстрелы, броня, начинка, гусеницы, пожар, ремонт.
-- Водитель сам считает езду и шлёт место машины, сервер проверяет скорость и рассылает остальным.
-- Для ботов: Machine.spawn(вид, место, сторона), Machine.drive(номер, { thr, steer, aim = точка, fire = true, shell = 1 }).
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Cat = require(RS.Shared.Catalog)
local Mech = require(RS.Shared.Mech)
local Drive = require(RS.Shared.Drive)
local Ground = require(RS.Shared.Ground)
local Vox = require(RS.Shared.Vox)
local World = require(script.Parent.World)
local Gun = require(script.Parent.Gun)
local Shop = require(script.Parent.Shop)
local Score = require(script.Parent.GunScore)
local Ups = require(RS.Shared.Ups)
local Groza = require(RS.Shared.Groza)
local Air = require(RS.Shared.Air)
-- home(машина): стоит ли она на своей базе (ставит Base): там пополняют боезапас и чинят
local Machine = { order = 60, All = {}, home = nil }
local V, M = Vector3.new, Cat.M
local Limb = require(RS.Shared.Guns).Limb
local All = Machine.All
local Ev, Pos
local nextId = 1
local crush
-- снаряды в полёте: хозяин (игрок, у бота сама машина) -> номер выстрела -> запись. Живут отдельно от машины:
-- стрелок вышел, пересел или погиб, а снаряд всё равно долетит
local Flying: { [any]: { [number]: any } } = {}
local Burst = {} -- выстрелы скорострельных пушек копятся и уходят всем одной пачкой

local function tell(...) Ev:FireAllClients(...) end
local function pose(m) return { cf = m.cf, yaw = m.yaw, pitch = m.pitch, myaw = m.myaw, mpitch = m.mpitch } end
local function crewList(m) local l = {} for i = 1, m.c.seats do l[i] = m.seats[i] and m.seats[i].p.UserId or 0 end return l end
local function brief(m) return { id = m.id, kind = m.kind, up = m.up, side = m.side, cf = m.cf, yaw = m.yaw, pitch = m.pitch, myaw = m.myaw, mpitch = m.mpitch, mods = m.mods, marks = m.marks, dead = m.dead, seats = crewList(m), fire = m.fire, ammo = m.ammo, name = m.name, fl = m.fl, broken = m.broken, bare = m.bare, noGun = m.noGun, atom = m.atom } end

function Machine.spawn(kind: string, cf: CFrame, side: string?, up: string?)
	local c = Ups.machine(kind, up)
	if not c then return nil end
	local m = { id = nextId, kind = kind, up = up, c = c, spec = Cat.spec(kind), side = side or "red", cf = cf, yaw = 0, pitch = 0, myaw = 0, mpitch = 0, seats = {}, v = 0, mods = { trackL = 100, trackR = 100 }, marks = {}, era = {}, dead = nil, driver = nil, fire = false, ammo = {}, next = {}, seen = os.clock(), dirty = true }
	nextId += 1
	if c.air then m.mods = {} m.fl = c.flares m.vel = Vector3.zero end
	for _, q in c.mods do m.mods[q.id] = q.hp end
	for i, g in c.guns do m.ammo[i] = table.clone(g.ammo) m.next[i] = 0 end
	All[m.id] = m
	tell("new", brief(m))
	return m.id
end
-- боезапас, сколько ракет осталось в залпе и сколько ещё заряжать каждое орудие: экран стрелка сверяется с этим
function Machine.told(p: Player, m)
	local t, rest = os.clock(), {}
	for i, n in m.next do rest[i] = math.max(n - t, 0) end
	Ev:FireClient(p, "ammo", m.id, m.ammo, m.rack or 0, rest)
end
function Machine.remove(id: number)
	local m = All[id]
	if not m then return end
	Machine.empty(m)
	All[id] = nil
	tell("gone", id)
end

-- ---------- экипаж ----------
-- места: 1 ведёт, 2 за пулемётом или пушкой, остальные едут под бронёй
function Machine.seatOf(m, p: Player): number? for i = 1, m.c.seats do if m.seats[i] and m.seats[i].p == p then return i end end return nil end
local function seated(m)
	local d = m.seats[1]
	m.player, m.by, m.driver = d and d.p, d and d.ch, d and d.p.UserId
	tell("seat", m.id, crewList(m))
end
function Machine.enter(p: Player, id: number)
	local m, ch = All[id], p.Character
	local h = ch and ch:FindFirstChild("HumanoidRootPart")
	if not m or m.dead or m.bot or not h or ch:GetAttribute("In") or Air.near(m.c, m.cf, h.Position) > 22 or ch.Humanoid.Health <= 0 then return end
	for i = 1, m.c.seats do
		if not m.seats[i] then
			m.seats[i] = { p = p, ch = ch }
			ch:SetAttribute("Seat", i) ch:SetAttribute("In", id)
			h.Anchored = true
			ch:PivotTo(CFrame.new(id * 30, 3000 + i * 20, 0))
			seated(m)
			Machine.told(p, m)
			return
		end
	end
	Ev:FireClient(p, "full", id)
end
-- пересесть на следующее свободное место
function Machine.change(m, p: Player)
	local i = Machine.seatOf(m, p)
	if not i or (i == 1 and (math.abs(m.v) > 12 or Machine.up(m) > 4)) then return end
	for k = 1, m.c.seats - 1 do
		local j = (i + k - 1) % m.c.seats + 1
		if not m.seats[j] then
			m.seats[j], m.seats[i] = m.seats[i], nil
			p.Character:SetAttribute("Seat", j)
			seated(m)
			Machine.told(p, m)
			return
		end
	end
end
-- высота над землёй
function Machine.up(m): number return m.cf.Y - Ground.height(m.cf.X, m.cf.Z) end
function Machine.leave(m, p: Player)
	local i = Machine.seatOf(m, p)
	if not i then return end
	local ch = m.seats[i].ch
	m.seats[i] = nil
	if ch and ch.Parent and ch:GetAttribute("In") == m.id then
		ch:SetAttribute("In", nil) ch:SetAttribute("Seat", nil)
		local at = m.cf * CFrame.new(i % 2 == 1 and -9 or 9, 0, 2 + math.floor((i - 1) / 2) * 3)
		local _, yaw = m.cf:ToOrientation()
		local fly = m.c.air and Machine.up(m) > 9
		if fly then at = m.cf * CFrame.new((i % 3 - 1) * 7, 9 + i, 4) elseif m.c.air then at = m.cf * CFrame.new(i % 2 == 1 and -9 or 9, 0, -m.c.len * 0.2 + math.floor((i - 1) / 2) * 3) end
		ch:PivotTo(CFrame.new(at.Position + V(0, 4, 0)) * CFrame.Angles(0, yaw, 0))
		if fly and Machine.chute and not m.dead then Machine.chute(ch, m.vel or V(0, 0, 0)) end
		local h = ch:FindFirstChild("HumanoidRootPart") if h then h.Anchored = false end
	end
	seated(m)
end
function Machine.empty(m) for i = 1, m.c.seats do if m.seats[i] then Machine.leave(m, m.seats[i].p) end end end

-- ---------- урон ----------
local function crew(m): (number, number)
	local n, all = 0, 0
	for _, q in m.c.mods do if q.crew then all += 1 if m.mods[q.id] > 0 then n += 1 end end end
	return n, all
end
-- подвешенные ракеты, бомбы и баки: копят урон и рвутся прямо под крылом. d: урон, by: кто стрелял
local BOOMS = 4 -- на обломках по-настоящему рвутся не больше четырёх, остальные сгорают с ними
local burn
local function armAt(m, j: number): Vector3 return (m.cf * m.spec.boxes[j][1]).Position end
function Machine.arm(m, j: number, d: number, by: Model?): boolean
	if not m.spec.boxes or not m.spec.boxes[j] then return false end
	local there, left, i = Air.hung(m.c, m.ammo, m.broken, j)
	if not there then return false end
	local h = Air.Hang[m.spec.arms[j][1]]
	m.armHp = m.armHp or {}
	m.armHp[j] = (m.armHp[j] or (not h and 180 or h.rocket and 240 or h.bomb and 420 or 270)) - d
	if m.armHp[j] > 0 then return false end
	m.broken = m.broken or {} m.broken[j] = true
	if i then m.ammo[i][1] = math.max(m.ammo[i][1] - left, 0) end
	local pos = armAt(m, j)
	tell("hang", m.id, j, m.ammo)
	if h and left <= 0 then return true end -- пустой блок просто отвалился
	if m.dead then m.booms = (m.booms or 0) + 1 if m.booms > BOOMS then return true end end
	if by and not m.dead then m.last = by m.with = nil end
	Gun.boom(pos, h and (h.rocket and 3 + 3 * left / h.n or h.bomb and h.r * 0.75 or h.r + 1) or 5, h and h.dmg or 110, true, by)
	if not m.dead and (not h or math.random() < 0.5) then burn(m) end
	return true
end
-- взрыв рядом трясёт подвески: соседние рвутся следом
function Machine.rattle(m, pos: Vector3, r: number, by: Model?)
	if not m.spec.boxes or (m.cf.Position - pos).Magnitude > r * 1.6 + 95 then return end
	for j in m.spec.boxes do
		local d = (armAt(m, j) - pos).Magnitude
		if d < r * 1.6 then task.delay(0.06 + math.random() * 0.22, function() if All[m.id] == m then Machine.arm(m, j, 46 * r * (1 - d / (r * 1.6)), by) end end) end
	end
end
-- на горящих обломках всё, что висело, рвётся само
local function cook(m, fast: boolean)
	for j in m.spec.boxes or {} do
		task.delay(fast and 0.15 + math.random() * 1.6 or 2 + math.random() * 10, function() if All[m.id] == m then Machine.arm(m, j, 1e4, m.last) end end)
	end
end
-- крыло отлетело вместе с подвесками: стрелять ими нельзя, рвутся на земле
local function strip(m, id: string)
	if not m.spec.boxes or id ~= "wingL" and id ~= "wingR" then return end
	local any = false
	for j, a in m.spec.arms do
		if (a[2] < 0) ~= (id == "wingL") or math.abs(a[2]) < (m.c.wing or 0) * 0.15 or a[4] > m.c.len * 0.34 then continue end
		local there, left, i = Air.hung(m.c, m.ammo, m.broken, j)
		if not there then continue end
		if i then m.ammo[i][1] = math.max(m.ammo[i][1] - left, 0) end
		m.broken = m.broken or {} m.broken[j] = true any = true
		task.delay(1.5 + math.random() * 3, function() if All[m.id] == m then tell("hang", m.id, j, m.ammo) end end)
	end
	if any then tell("load", m.id, m.ammo, m.fl, m.broken) end
end
local function kill(m, how: string)
	if m.dead then return end
	m.dead = how m.fire = false
	if (how == "crash" or how == "left") and not m.last then m.with = "fall" end -- сам врезался
	local vel = m.c.air and how ~= "crash" and Machine.up(m) > 5 and (m.vel or m.cf.LookVector * m.v) or nil -- сбит в воздухе: падает
	local in_ = {}
	for i = 1, m.c.seats do if m.seats[i] then table.insert(in_, { m.seats[i].ch, i }) end end
	Machine.empty(m)
	tell("dead", m.id, how, math.random(1, 1e6), vel)
	-- машина погибла, погибли и все, кто в ней сидел (решение 1DEX1 23.12.2026). Спасается только тот, кто вышел или выпрыгнул раньше
	for _, q in in_ do if q[1].Parent then Gun.man(q[1], "body", 999, 999, m.last, nil, nil, nil, m.with or not m.last and "crew" or nil) end end
	Score.machine(m.kind, m.c.name or m.kind, m.side, m.last, m.with or Gun.tool(m.last))
	if vel then Machine.drop(m, vel)
	elseif how == "crash" then Machine.slam(m, m.cf.Position, m.vel or m.cf.LookVector * m.v)
	elseif how == "ammo" then Gun.boom(m.cf.Position + V(0, 6, 0), 5, 120, true, m.last, nil, m.with) end
	if not vel then cook(m, how == "crash" or how == "ammo") end
	task.delay(45, function() Machine.remove(m.id) end)
	if Machine.onDead then Machine.onDead(m) end
	local hunter = m.atom and m.last and m.last:GetAttribute("Side") ~= m.side and game.Players:GetPlayerFromCharacter(m.last)
	if hunter then Shop.earn(hunter, "atom") end -- сбил самолёт с ядерной бомбой
end
Machine.kill = kill
-- удар о землю или дом: взрыв, а быстрая тяжёлая машина ещё и пробивает дом насквозь
function Machine.slam(m, p: Vector3, vel: Vector3)
	local r = m.c.big and 16 or 9
	Gun.boom(p + V(0, 2.5, 0), r, 200, true, m.last, nil, m.with)
	local go = vel * V(1, 0, 1)
	if go.Magnitude < 45 then return end
	for i = 1, m.c.big and 4 or 2 do task.delay(0.07 * i, World.blast, p + go.Unit * r * 0.8 * i + V(0, 2, 0), r * (0.85 - 0.13 * i), false) end
end
-- дыра в обшивке самолёта от взрыва рядом: осколки летят от точки взрыва
local function shred(m, pos: Vector3, r: number)
	local n = 0
	for _ = 1, 9 do
		if n >= math.clamp(math.floor(r * 0.9), 2, 5) or #m.marks > 60 then break end
		local z = m.c.mods[math.random(#m.c.mods)]
		local to = m.cf * (z.at * m.spec.cell + V(math.random() * 8 - 4, math.random() * 2 - 1, math.random() * 8 - 4))
		local d = (to - pos).Unit
		local h = Mech.ray(m.spec, nil, pose(m), pos - d * 6, to + d * 8)
		if not h then continue end
		n += 1
		local b = Mech.bases(m.spec, pose(m))[h.part]
		local rec = { "mark", m.id, h.part, b:PointToObjectSpace(h.pos), b:VectorToObjectSpace(d), 2.4, math.max(0.8 + math.random() * math.min(r * 0.12, 0.9), m.spec.cell * 1.1), math.random(1, 1e6) }
		table.insert(m.marks, rec) tell(table.unpack(rec))
	end
end
-- сбитый самолёт летит до земли или дома и взрывается там
function Machine.drop(m, vel: Vector3)
	task.spawn(function()
		local p, v = m.cf.Position, vel
		local rot = m.cf.Rotation
		local tip = rot.RightVector * V(1, 0, 1) * (m.c.wing or 0) * 0.33 -- крылом тоже цепляет дома
		for _ = 1, 260 do
			local dt = task.wait(0.05)
			v += V(0, -20, 0) * dt
			local d = v * dt
			local hit = nil
			if d.Magnitude > 0.05 then
				for _, o in { Vector3.zero, tip, -tip } do
					local h = Machine.march(p + o, d.Unit, d.Magnitude)
					if h then hit = h - o break end
				end
			end
			p = hit or p + d
			m.cf = rot + p
			if hit or p.Y <= Ground.height(p.X, p.Z) + 1 then break end
		end
		tell("crash", m.id, p, v)
		Machine.slam(m, p, v)
		cook(m, true)
	end)
end
local LOSE = { wingL = true, wingR = true, tail = true, rotor = true, trotor = true }
local function harm(m, id: string, d: number): boolean -- вышло из строя
	local was = m.mods[id]
	if not was or was <= 0 or d <= 0 then return false end
	m.mods[id] = math.max(0, was - d)
	m.modDirty = true
	if m.mods[id] <= 0 and LOSE[id] then tell("lose", m.id, id, true) strip(m, id) end -- отлетело крыло, хвост или винт
	return m.mods[id] <= 0
end
function burn(m)
	if m.fire or m.dead then return end
	m.fire = true
	tell("fire", m.id, true)
	task.spawn(function()
		for _ = 1, 14 do
			task.wait(1)
			if m.dead or not m.fire then return end
			for _, q in m.c.mods do harm(m, q.id, m.c.air and (q.crew and 1.5 or LOSE[q.id] and 2 or 5) or q.crew and 6 or q.id == "ammo" and 5 or 8) end
			if (m.mods.ammo or 1) <= 0 and not m.c.vent or (m.mods.rack or 1) <= 0 then kill(m, "ammo") return end
			if crew(m) < 1 then kill(m, "fire") return end
		end
		m.fire = false tell("fire", m.id, false)
	end)
end
-- место механика или наводчика занимает другой живой член экипажа
local function swap(m, t: number)
	if m.c.air then -- у вертолёта за пилота садится стрелок
		if (m.mods.pilot or 1) > 0 or (m.mods.gunner or 0) <= 0 then m.swap = nil return end
		if not m.swap then m.swap = t + 2.5 tell("swap", m.id, "pilot", 2.5) return end
		if t >= m.swap then m.swap = nil m.mods.pilot, m.mods.gunner = m.mods.gunner, 0 m.modDirty = true end
		return
	end
	for _, need in { "driver", "gunner" } do
		if (m.mods[need] or 1) > 0 then continue end
		local who = (m.mods.loader or 0) > 0 and "loader" or (m.mods.commander or 0) > 0 and "commander" or need == "driver" and (m.mods.gunner or 0) > 0 and "gunner" or nil
		if not who then m.swap = nil return end
		if not m.swap then m.swap = t + 7 tell("swap", m.id, need, 7) return end
		if t >= m.swap then m.swap = nil m.mods[need], m.mods[who] = m.mods[who], 0 m.modDirty = true end
		return
	end
	m.swap = nil
end
-- гусеница или колесо: номер стороны по месту попадания
local function track(m, left: boolean, d: number, at: Vector3?): boolean
	local id = left and "trackL" or "trackR"
	if (m.mods[id] or 0) <= 0 then return false end
	if harm(m, id, d) then tell("track", m.id, left, true, at or m.cf.Position) return true end
	return false
end
Machine.track = track

-- снаряд встретил машину. part, cell: куда попал, dir: полёт в мире, s: снаряд, dist: пролетел. Отдаёт итог словом
function Machine.strike(m, part: string, cell: Vector3, dir: Vector3, s: any, dist: number, by: Model?): (string, { string })
	local info = {}
	if part == "arm" then
		local gone = Machine.arm(m, cell.X, s.dmg, by)
		return gone and "arm" or "hit", gone and { "arm" } or info
	end
	if m.dead then return "dead", info end
	local pt for _, q in m.spec.parts do if q.name == part then pt = q end end
	if not pt then return "no", info end
	m.last = by m.with = nil
	local base = Mech.bases(m.spec, pose(m))[part]
	local b = pt.b
	local mat = Vox.get(b, cell.X, cell.Y, cell.Z)
	local nl = Mech.normal(b, b.v, cell.X, cell.Y, cell.Z)
	local dl = base:VectorToObjectSpace(dir).Unit
	local lp = (cell + V(0.5, 0.5, 0.5) + pt.at - pt.pivot) * m.spec.cell -- место в осях части, стады
	local pos = base * lp
	local pen = Cat.pen(s, dist)
	local chem = s.kind == "heat" or s.kind == "atgm"
	local mid = cell.X + pt.at.X + 0.5
	-- ходовая
	if not m.c.air and part == "hull" and cell.Y + pt.at.Y <= 10 and math.abs(mid) > (m.c.kind == "tank" and 11.5 or 7.5) and (Mech.TRACK[mat] or mat == 7 or mat == 6 or mat == 8) then
		local cut = track(m, mid < 0, s.kind == "mg" and pen * 0.12 or s.kind == "he" and 130 or 110, pos)
		if s.kind ~= "mg" then tell("mark", m.id, part, lp, dl, 0.9, 1.0, math.random(1, 1e6)) end
		if cut then table.insert(info, mid < 0 and "trackL" or "trackR") return "track", info end
		if s.kind ~= "ap" or pen < 200 then return "no", info end
	end
	-- динамическая защита: блок срабатывает один раз. Мелкие снаряды автопушек её не взрывают
	if m.c.era and not m.bare and Mech.ERA[mat] and s.kind ~= "mg" and (chem or s.r >= 2) then
		local key = part .. cell.X // 6 .. "," .. cell.Y // 5 .. "," .. cell.Z // 6
		if not m.era[key] then
			m.era[key] = true
			pen *= chem and 0.14 or 0.78
			tell("era", m.id, part, lp, dl, math.random(1, 1e6))
			table.insert(info, "era")
		end
	end
	local mm, plate = Mech.plate(m.spec, m.c, part, cell, nl, dl)
	nl = plate
	local cos = math.max(0, -dl:Dot(nl))
	local res, left = Mech.meet(s.kind, pen, mm, cos)
	if s.kind == "he" and res ~= "pen" and s.r >= 5 then -- фугас рвёт ходовую рядом и глушит экипаж
		if part == "hull" and math.abs(mid) > 9 and cell.Y + pt.at.Y < 14 then track(m, mid < 0, 120, pos) end
		if mm < s.pen * 1.2 and m.c.kind ~= "tank" then res, left = "pen", 10 end
	end
	if res == "rico" then
		local n = base:VectorToWorldSpace(nl)
		local out = (dir - 2 * dir:Dot(n) * n + n * 0.12).Unit
		tell("rico", pos, out, s.kind)
		if s.kind ~= "mg" then
			local far = Machine.march(pos + out * 2, out, 420)
			if far then task.delay((far - pos).Magnitude / (s.v * M * 0.6), World.blast, far, math.max(s.r * 0.7, 0.8), false) end
		end
		return "rico", info
	end
	if res == "no" then tell("mark", m.id, part, lp, dl, 0.36, s.kind == "mg" and 0.18 or 0.5, 0) return #info > 0 and "era" or "no", info end
	-- пробил: конус осколков внутри ранит начинку
	local small = s.kind == "mg" or s.r <= 2 and s.dmg < 60
	local hole = s.kind == "mg" and 0.3 or small and 0.6 or chem and 0.8 or 1.05 -- пуля, автопушка, кумулятивный, снаряд
	if m.c.air then hole = small and s.r < 0.5 and 0.3 or math.max(small and 0.62 + s.r * 0.6 or 1.9, m.spec.cell * (small and 0.95 or 1.5)) end -- тонкая обшивка: снаряд пушки рвёт дыру
	local rec = { "mark", m.id, part, lp, dl, small and hole < 0.6 and 0.8 or 2.2, hole, math.random(1, 1e6) }
	if #m.marks < 60 then table.insert(m.marks, rec) end
	tell(table.unpack(rec))
	if s.kind == "he" and s.r >= 5 and m.c.kind ~= "tank" then -- фугас внутри лёгкой машины: осколки не оставляют никого
		for _, q in m.c.mods do if m.mods[q.id] > 0 then m.mods[q.id] = 0 table.insert(info, q.id) end end
		tell("mods", m.id, m.mods) kill(m, "frag") return "pen", info
	end
	local bs = Mech.bases(m.spec, pose(m))
	local reach = small and 9 or 16
	local wide = s.kind == "he" and s.r >= 5 and not s.near -- снаряд зенитки рвётся снаружи, осколки внутрь танка не идут
	for _, q in m.c.mods do
		if m.mods[q.id] <= 0 then continue end
		local qp = m.spec.parts[1] for _, z in m.spec.parts do if z.name == q.part then qp = z end end -- у танка без башни всё сидит в корпусе
		local at = (bs[q.part] or bs.hull) * ((q.at - qp.pivot) * m.spec.cell)
		local k = wide and 0 or math.clamp((at - pos):Dot(dir), 0, reach)
		local off = (at - pos - dir * k).Magnitude
		local R = q.r * m.spec.cell + (wide and s.r or small and 0.25 or 0.5 + k * 0.13)
		if off < R and harm(m, q.id, s.dmg * (small and 0.6 or 1.1) * (1 - 0.5 * off / R) * (0.7 + math.random() * 0.6)) then
			table.insert(info, q.id)
			if q.id == "ammo" or q.id == "rack" then
				if q.id == "ammo" and m.c.vent then -- вышибные панели: заряды сгорели, экипаж цел
					for i = 1, #m.ammo[1] do m.ammo[1][i] = 0 end
					if m.player then Ev:FireClient(m.player, "ammo", m.id, m.ammo) end
					burn(m)
				elseif math.random() < (small and 0.35 or 0.6) then kill(m, "ammo") return "pen", info
				else m.mods[q.id] = 8 burn(m) end
			elseif q.id == "fuel" and math.random() < 0.8 or (q.id == "engine" or q.id == "engineL" or q.id == "engineR") and math.random() < 0.4 then burn(m) end
		end
	end
	local n, all = crew(m)
	if n == 0 or (all >= 3 and n <= 1) then kill(m, "crew") table.insert(info, "crew") end
	return "pen", info
end
-- взрыв рядом: рвёт ходовую, лёгкую технику ранит
function Machine.wave(pos: Vector3, r: number, by: Model?, skip: any?)
	for _, m in All do
		if m.spec.boxes then Machine.rattle(m, pos, r, by) end
		if m.dead or m == skip then continue end
		if m.c.air then -- авиация: осколки достают то, что ближе
			local R = r * 3
			if Air.near(m.c, m.cf, pos) > R + (m.c.wing or 0) * 0.5 then continue end
			local any = false
			for _, q in m.c.mods do
				local d = (m.cf * (q.at * m.spec.cell) - pos).Magnitude - q.r * m.spec.cell * 0.5
				if m.mods[q.id] > 0 and d < R then
					if not any then any = true m.last = by m.with = nil end
					if harm(m, q.id, 27 * r * (Machine.soft or 1) * (1 - math.max(d, 0) / R) * (q.crew and 0.5 or 1) * (0.7 + math.random() * 0.6)) and (q.id == "fuel" or q.id:sub(1, 6) == "engine") and math.random() < 0.5 then burn(m) end
				end
			end
			if any then shred(m, pos, r) end
			if any and crew(m) == 0 then kill(m, "crew") end
			continue
		end
		local l = m.cf:PointToObjectSpace(pos)
		local dx, dz = math.max(math.abs(l.X) - 6, 0), math.max(math.abs(l.Z) - 13, 0)
		local d = V(dx, math.max(math.abs(l.Y - 3) - 3, 0), dz).Magnitude
		if d > r * 1.5 then continue end
		local k = 1 - d / (r * 1.5)
		if math.abs(l.X) > 3 then track(m, l.X < 0, 150 * k * (r / 7), pos) end
		if m.c.hull.side < 20 and r >= 4 then m.last = by m.with = nil for _, q in m.c.mods do harm(m, q.id, 55 * k * (r / 7) * (10 / m.c.hull.side)) end if crew(m) == 0 then kill(m, "crew") end end
	end
end
-- наехал на человека: под танком смерть всегда, колёсная машина сбивает насмерть на скорости
function crush(m)
	local b, c = m.spec.parts[1].b, m.spec.cell
	local w, l = m.c.air and 4 or b.nx * c / 2 + 0.3, b.nz * c / 2 + 0.9
	if m.c.air and Machine.up(m) > 3 then return end
	for _, z in CS:GetTagged("Man") do
		local h = z:FindFirstChild("HumanoidRootPart")
		if not h or z:GetAttribute("In") then continue end
		local q = m.cf:PointToObjectSpace(h.Position)
		if math.abs(q.X) < w and math.abs(q.Z) < l and q.Y > -1 and q.Y < 4.6 and (m.c.mass > 30 or math.abs(m.v) >= 12) then
			Gun.man(z, "body", 999, 999, m.by, h, h.Position, m.cf.LookVector * math.sign(m.v), m.kind)
		end
	end
end
-- ---------- ядерная волна ----------
-- Правило одно для любой техники. Ближе K уничтожена. От K до 2K случай и броня решают: уничтожит, отбросит или сорвёт всё, чем машина воюет и ездит.
-- От 2K до 3K слетает динамическая броня и навесное, часть модулей побита. Дальше ничего.
-- вся динамическая броня разом
local function bare(m)
	if not m.c.era or m.bare then return end
	m.bare = true
	tell("bare", m.id, math.random(1, 1e6))
end
-- ствол вылетел из башни: в поле его не поставить, только на своей базе
local function gunOff(m)
	if m.noGun or m.c.air then return end
	m.noGun = true
	m.mods.breech = 0 m.modDirty = true
	tell("lose", m.id, "gun", true)
end
-- навесное срывает с пилонов: улетает целым, под крылом не рвётся, иначе одна ракета утянет за собой весь самолёт
local function drops(m, share: number)
	for j in m.spec.boxes or {} do
		if math.random() >= share then continue end
		local there, left, i = Air.hung(m.c, m.ammo, m.broken, j)
		if not there then continue end
		if i then m.ammo[i][1] = math.max(m.ammo[i][1] - left, 0) end
		m.broken = m.broken or {} m.broken[j] = true
		tell("hang", m.id, j, m.ammo)
	end
end
-- сорвало части. Танк остаётся крутить башню, самолёт падает, с земли уже не взлететь
function Machine.maim(m)
	bare(m)
	if m.c.air then
		local up, heli = Machine.up(m) > 5, m.c.kind == "heli"
		local l = heli and { "rotor", "trotor" } or { "wingL", "wingR" }
		if up and not heli then l = { l[math.random(2)], math.random() < 0.5 and "tail" or nil } end
		for _, id in l do harm(m, id, 1e4) end
		for _, id in { "engine", "engineL", "engineR" } do if math.random() < 0.6 then harm(m, id, 1e4) end end
		if up then burn(m) end
		return
	end
	track(m, true, 1e4) track(m, false, 1e4)
	gunOff(m)
	for _, q in m.c.mods do if q.crew then harm(m, q.id, math.min(q.hp * 0.7 * math.random(), m.mods[q.id] - 1)) elseif q.id ~= "ammo" and q.id ~= "rack" then harm(m, q.id, q.hp * (0.4 + math.random() * 0.8)) end end
end
-- отбросило: летит дугой, крутится и падает на гусеницы, если не перевернуло совсем
function Machine.toss(m, at: Vector3, k: number)
	if m.c.air and Machine.up(m) > 5 then -- в воздухе бросает и кренит, остальное сделает лётчик
		if m.player then Ev:FireClient(m.player, "gust", (m.cf.Position - at).Unit * 90 * k, (math.random() < 0.5 and -1 or 1) * (1.2 + math.random() * 1.6) * k) end
		return
	end
	local way = (m.cf.Position - at) * V(1, 0, 1)
	way = way.Magnitude > 1 and way.Unit or V(1, 0, 0)
	local mass = m.c.mass
	local far, up = k * (mass > 30 and 46 or mass > 10 and 78 or 112), k * (mass > 30 and 10 or mass > 10 and 19 or 28)
	local from = m.cf.Position + V(0, 5, 0)
	local wall = World.ray(from, way, far + 12)
	if wall then far = math.max((wall - from).Magnitude - 12, 0) end
	local p = m.cf.Position + way * far
	local _, yaw = m.cf:ToOrientation()
	yaw += (math.random() < 0.5 and -1 or 1) * (0.5 + math.random() * 2)
	local s = Drive.new(CFrame.new(p.X, Ground.height(p.X, p.Z), p.Z) * CFrame.Angles(0, yaw, 0))
	s.n = Ground.normal(p.X, p.Z)
	local a, b, t = m.cf, Drive.cf(s), 2 * math.sqrt(2 * up / 35)
	m.cf, m.v, m.toss, m.dirty = b, 0, os.clock() + t, true
	tell("toss", m.id, a, b, up, t)
	task.delay(t, function()
		if All[m.id] ~= m or m.dead then return end
		for _, l in { true, false } do if math.random() < 0.6 then track(m, l, 1e4) end end
		for _, q in m.c.mods do if q.crew and math.random() < 0.6 then harm(m, q.id, math.min(q.hp * (0.2 + 0.5 * math.random()), m.mods[q.id] - 1)) end end
	end)
end
-- d: до центра взрыва, K: радиус полного уничтожения, sure: гибнет где угодно (платный вылет)
function Machine.shock(m, at: Vector3, K: number, sure: boolean?): string?
	if m.dead then return nil end
	local d = (m.cf.Position - at).Magnitude
	local fly = m.c.air and Machine.up(m) > 5
	local function die() kill(m, fly and "nuke" or "ammo") return "dead" end
	if sure or d < K then return die() end
	if d > K * 3 then return nil end
	if d > K * 2 then
		local k = 1 - (d / K - 2)
		bare(m) drops(m, 0.35 + 0.4 * k)
		for _, q in m.c.mods do if math.random() < 0.25 + 0.4 * k then harm(m, q.id, math.min(q.hp * (0.25 + 0.6 * math.random()), m.mods[q.id] - 1)) end end
		if fly then Machine.toss(m, at, 0.5 * k) end
		return "hurt"
	end
	local k = 2 - d / K -- 1 у края полного уничтожения, 0 у дальнего края
	local soft = m.c.air and 1 or m.c.kind == "tank" and 0 or 0.7 -- чем тоньше броня, тем вернее гибель
	local r = math.random()
	local dead = 0.12 + 0.38 * k + 0.22 * soft
	if r < dead then return die() end
	if r < dead + (1 - dead) * 0.4 then bare(m) drops(m, 0.7) Machine.toss(m, at, 0.6 + 0.5 * k) return "toss" end
	Machine.maim(m)
	if crew(m) == 0 then kill(m, "crew") return "dead" end
	return "maim"
end
-- мина под гусеницей
local function mines(m)
	for i = #Gun.mines, 1, -1 do
		local q = Gun.mines[i]
		local l = m.cf:PointToObjectSpace(q.pos)
		if math.abs(l.X) < 7 and math.abs(l.Z) < 13 and math.abs(l.Y) < 3 then
			table.remove(Gun.mines, i) q.x:Destroy()
			m.last = q.by m.with = "tm62"
			Gun.push("boom", q.pos, 6) World.blast(q.pos, 5, false)
			track(m, l.X < 0, 999, q.pos)
			for _, z in m.c.mods do harm(m, z.id, (m.c.hull.low < 10 and 90 or 22) * math.random()) end
			if crew(m) == 0 then kill(m, "crew") end
		end
	end
end

-- ---------- мир ----------
-- первый занятый кубик, дерево или земля на пути по данным сервера
function Machine.march(from: Vector3, dir: Vector3, dist: number): Vector3?
	return (World.ray(from, dir, dist))
end

-- выстрел: g номер орудия, s номер снаряда
-- vel: скорость самолёта в миг пуска, tg: номер захваченной машины
function Machine.shoot(m, g: number, s: number, seq: number, from: Vector3, dir: Vector3, seed: number, vel: Vector3?, tg: number?, far: number?, who: Player?): boolean
	local w = m.c.guns[g]
	local sh = w and w.shells[s]
	if not sh or m.dead or (m.ammo[g][s] or 0) <= 0 or workspace:GetAttribute("Hold") then return false end
	local t = os.clock()
	local step = w.mg and 60 / w.rpm or w.reload * (m.mods.loader and m.mods.loader <= 0 and 1.6 or 1)
	if w.salvo then -- залп: ракеты сходят одна за другой, потом долгая перезарядка всей установки
		m.rack = m.rack or w.salvo
		if m.rack > 1 then step = w.gap end
	end
	if t < m.next[g] - math.min(step * 0.3, 0.25) then return false end
	if w.roof then -- пулемёту на крыше всё это не мешает
	elseif m.mods.breech and m.mods.breech <= 0 and g == 1 or m.mods.gunner and m.mods.gunner <= 0 and (m.mods.commander or 0) <= 0 then return false end
	if sh.nuke and not (Machine.nuke and Machine.nuke.can(m)) then if m.player then Ev:FireClient(m.player, "note", "Ядерная уже была в этом бою") end return false end
	if (from - m.cf.Position).Magnitude > (m.c.air and 70 + math.abs(m.v) * 0.4 or 36) or math.abs(dir.Magnitude - 1) > 0.02 then return false end
	-- захваченная цель: враг, живой, в пределах дальности ракеты
	if not w.dome and (w.hang or w.sam) then
		local to = tg and All[tg]
		if not (sh.seek == "ir" or sh.seek == "rad") or not to or to.dead or to.side == m.side or (to.cf.Position - from).Magnitude > sh.reach * 1.25 then tg = nil end
	end
	if w.sam and not tg then return false end -- ракета ПВО без захвата не уходит
	if w.groza then -- «Гроза» по базе не бьёт, а о пуске знают все
		if not far or (dir * V(1, 0, 1)).Magnitude < 0.01 then return false end
		far = -math.clamp(math.abs(far), 20, (sh.max or 7000) * M)
		local v, gr = Cat.launch(sh, dir, far) -- куда она упадёт на самом деле, если пусковая ещё не поднялась
		local T = 2 * v.Y / gr
		local at = from + V(v.X, 0, v.Z) * T
		if T <= 0 or ((at - from) * V(1, 0, 1)).Magnitude < (sh.min or 0) * M * 0.9 then if m.player then Ev:FireClient(m.player, "note", "Слишком близко") end return false end
		if Groza.near(at) then if m.player then Ev:FireClient(m.player, "note", "Близко к базе") end return false end
		Ev:FireAllClients("siren", at, m.side, T, m.id, "groza", seed)
	end
	m.next[g] = math.max(m.next[g], t - math.min(step, 0.3)) + step -- запас на задержку сети не больше 0,3 секунды: стоял молча, лишних выстрелов не накопил
	m.ammo[g][s] -= 1
	if w.salvo then m.rack = m.rack > 1 and m.rack - 1 or w.salvo end
	if w.dome then vel = nil -- перехватчик: tg это номер снаряда врага
	elseif w.hang or w.sam then
		if not vel or vel.Magnitude > m.c.vmax / Air.KMH * 1.5 + 12 then vel = m.vel or Vector3.zero end
	else vel, tg = nil, nil end
	if sh.nuke then
		tell("shot", m.id, g, s, from, dir, seed, vel, nil)
		Machine.nuke.drop(m, from, vel or Vector3.zero, sh.tsar)
		return true
	end
	if w.mg or w.hang or sh.kind == "atgm" then far = nil elseif far and w.lob then far = -math.abs(far) elseif far and far < 0 and not m.c.lob then far = -far end
	local v0, grav = nil, nil
	if not w.mg and not w.hang and sh.kind ~= "atgm" then v0, grav = Cat.launch(sh, dir, far) end
	local own = who or m
	local list = Flying[own] or {} Flying[own] = list
	list[seq] = { m = m, ch = who and who.Character, t = t, from = from, dir = dir, s = sh, vel = vel, tg = tg, seed = seed, v0 = v0, grav = grav, dome = w.dome, mg = w.mg, groza = w.groza }
	if tg and not w.dome then table.insert(Machine.homing, { t = t, tg = tg, seed = seed, seek = sh.seek, life = sh.reach / (sh.v * M) + 2 }) end
	if w.mg and not vel and not tg then table.insert(Burst, { m.id, g, s, from, dir, seed }) else tell("shot", m.id, g, s, from, dir, seed, vel, tg, far) end
	return true
end
-- снаряд или ракета врага, которую сбил перехватчик: у всех пропадает со вспышкой. Отдаёт хозяина, если снаряд ещё летел и был рядом с точкой pos
function Machine.cut(seed: number, side: string?, pos: Vector3): any?
	for _, list in Flying do
		for seq, q in list do
			if q.seed ~= seed or q.mg or q.dome or q.m.side == side then continue end
			local t = os.clock() - q.t
			if t > 45 then return nil end
			if q.v0 then -- снаряд идёт по дуге: где он сейчас, известно. Запас на задержку сети полсекунды
				local at = q.from + q.v0 * t - V(0, q.grav * t * t / 2, 0)
				if (at - pos).Magnitude > 90 + (q.v0 - V(0, q.grav * t, 0)).Magnitude * 0.5 then return nil end
			elseif (pos - q.from).Magnitude > (q.s.v * M + (q.vel and q.vel.Magnitude or 0)) * (t + 0.35) * 1.15 + 60 then return nil end
			list[seq] = nil
			tell("cut", seed, pos)
			return q.m
		end
	end
	return nil
end
-- воронка от обычного снаряда или бомбы: на полосе и стоянках базы их не бывает (иначе не взлететь), дважды в одно место тоже
function Machine.pit(x: number, z: number, r: number, d: number)
	World.pit(x, z, r, d)
end
function Machine.say(p: Player, s: string) Ev:FireClient(p, "note", s) end
Machine.homing = {} -- ракеты, которые сейчас за кем-то летят
-- ловушки: залп по четыре. Тепловую ракету уводят почти всегда, радарную реже
function Machine.flare(m): boolean
	local t = os.clock()
	if m.dead or (m.fl or 0) <= 0 or t < (m.flT or 0) then return false end
	m.flT = t + 0.9
	m.fl = math.max(m.fl - 4, 0)
	tell("flare", m.id, m.fl)
	for i = #Machine.homing, 1, -1 do
		local q = Machine.homing[i]
		if t - q.t > q.life then table.remove(Machine.homing, i)
		elseif q.tg == m.id and math.random() < (q.seek == "ir" and 0.75 or 0.35) then
			table.remove(Machine.homing, i)
			tell("decoy", q.seed, m.cf.Position - m.cf.LookVector * 12 - V(0, 6, 0))
			for _, list in Flying do for _, z in list do if z.seed == q.seed then z.tg, z.lost = nil, true end end end
		end
	end
	return true
end
-- снаряд прилетел: в машину, бойца или стену
function Machine.land(q, pos: Vector3, by: Model?, mc: any?, part: string?, cell: Vector3?, man: Model?, limb: string?): (string, { string })
	local s = q.s
	local dist = (pos - q.from).Magnitude
	local dir = q.v0 and q.last or s.kind == "atgm" and (q.last or (pos - q.from).Unit) or (pos - q.from).Magnitude > 4 and (pos - q.from).Unit or q.dir
	local res, info = "", {}
	if mc then res, info = Machine.strike(mc, part, cell, dir, s, dist, by) end
	if s.r >= 1.6 and s.kind ~= "ap" then
		if s.hole and not mc then World.blast(pos + dir * 1.5, s.hole, false) end -- фугас в стену: огромная дыра
		if s.pit and not mc and math.abs(pos.Y - Ground.height(pos.X, pos.Z)) < 5 then Machine.pit(pos.X, pos.Z, s.pit * M / 2, s.pit * 0.3 * M) end -- воронка: pit это ширина в метрах
		Machine.soft = s.soft -- снаряд зенитки: осколков меньше, чем у ракеты
		Gun.boom(pos - dir * 0.4, s.r, s.dmg, s.kind ~= "he", by, not (mc and mc.c.air) and mc or nil)
		Machine.soft = nil
	elseif not mc then
		if man then
			local p = man:FindFirstChild(limb)
			if p and (p.Position - pos).Magnitude < 9 then Gun.man(man, Limb[limb] or "body", s.dmg * (s.kind == "ap" and 4 or 1), math.max(s.pen, 15), by, p, pos, dir) end
		elseif s.kind == "ap" then
			World.blast(pos, s.r, false)
			if s.r >= 2 then for i = 1, 3 do World.blast(pos + dir * (i * 3.2), s.r * (1 - i * 0.2), false) end end
		else Gun.wall(pos, s.dmg * 2.4) end
	end
	return res, info
end

-- ---------- боты ----------
function Machine.drive(id: number, o: any) local m = All[id] if m and not m.player then m.bot = o end end
local function sim(m, dt: number)
	local o = m.bot
	m.st = m.st or Drive.new(m.cf)
	local spec = m.spec.parts[1].b
	local H = { height = function(x, z) return Ground.height(x, z) end, block = function(cf, v)
		local f = cf.LookVector * math.sign(v)
		local hit = Machine.march(cf.Position + V(0, 4, 0), f, spec.nz * 0.18 + 1)
		if not hit then return 1 end
		World.blast(hit, 3, false) return m.c.kind == "tank" and 0.6 or 0.1
	end }
	Drive.step(m.st, m.c, { thr = o.thr or 0, steer = o.steer or 0, left = m.mods.trackL <= 0, right = m.mods.trackR <= 0, dead = m.mods.engine <= 0 or m.mods.driver <= 0 }, dt, H, spec.nz * 0.18, spec.nx * 0.15)
	m.cf = Drive.cf(m.st) m.v = m.st.v m.dirty = true
	if o.aim then
		local mz = Mech.bases(m.spec, { cf = m.cf, yaw = 0, pitch = 0 }).gun
		local l = mz:PointToObjectSpace(o.aim)
		local y, p = math.atan2(-l.X, -l.Z), math.atan2(l.Y, math.sqrt(l.X * l.X + l.Z * l.Z))
		local dy = m.c.arc and Cat.yaw(m.c, y) - m.yaw or (y - m.yaw + math.pi) % (2 * math.pi) - math.pi
		m.yaw += math.clamp(dy, -math.rad(m.c.tur) * dt, math.rad(m.c.tur) * dt)
		m.pitch += math.clamp(math.clamp(p, math.rad(m.c.lo), math.rad(m.c.hi)) - m.pitch, -math.rad(m.c.elev) * dt, math.rad(m.c.elev) * dt)
		if o.fire and math.abs(dy) < 0.02 then
			local cf = Mech.muzzle(m.spec, pose(m))
			local d = cf.LookVector
			local si = o.shell or 1
			if Machine.shoot(m, 1, si, 0, cf.Position, d, math.random(1, 1e6)) then
				local s = m.c.guns[1].shells[si]
				local L = math.min((s.max or 2000) * M, 2600)
				local far = Machine.march(cf.Position, d, L) or cf.Position + d * L
				local mc, hit = Machine.find(cf.Position, far, m.id)
				local man, limb, mp = Machine.findMan(cf.Position, hit and hit.pos or far)
				local at = mp or hit and hit.pos or far
				task.delay((at - cf.Position).Magnitude / (s.v * M), function() Machine.land({ s = s, from = cf.Position, dir = d }, at, m.botModel, not man and mc or nil, hit and hit.part, hit and hit.cell, man, limb) end)
			end
		end
	end
end
function Machine.find(from: Vector3, to: Vector3, skip: number?): (any?, any?)
	local mc, best = nil, nil
	for id, m in All do
		if id == skip then continue end
		local h = Mech.ray(m.spec, nil, pose(m), from, to)
		if h and (not best or h.t < best.t) then mc, best = m, h end
		local a = Mech.arms(m.spec, m.cf, from, to, function(j) return (Air.hung(m.c, m.ammo, m.broken, j)) end)
		if a and (not best or a.t < best.t) then mc, best = m, a end
	end
	return mc, best
end
function Machine.findMan(from: Vector3, to: Vector3): (Model?, string?, Vector3?)
	local d = to - from
	local bt, bm, bl, bp = 2, nil, nil, nil
	for _, m in CS:GetTagged("Man") do
		if m:GetAttribute("In") then continue end
		for name in Limb do
			local p = m:FindFirstChild(name)
			if p then
				local k = (p.Position - from):Dot(d) / d:Dot(d)
				if k > 0 and k < 1 and k < bt and (from + d * k - p.Position).Magnitude < 0.8 then bt, bm, bl, bp = k, m, name, from + d * k end
			end
		end
	end
	return bm, bl, bp
end

function Machine.start()
	Ev = Instance.new("RemoteEvent") Ev.Name = "Machine" Ev.Parent = RS
	Pos = Instance.new("UnreliableRemoteEvent") Pos.Name = "MachinePos" Pos.Parent = RS
	local get = Instance.new("RemoteFunction") get.Name = "MachineList" get.Parent = RS
	get.OnServerInvoke = function() local r = {} for _, m in All do table.insert(r, brief(m)) end return r end
	Gun.machine = Machine

	local num = function(x) return type(x) == "number" and x == x end
	local vec = function(x) return typeof(x) == "Vector3" and x == x end
	local A = {}
	function A.enter(p, _, id) if num(id) then Machine.enter(p, id) end end
	function A.leave(p, m, _) local s = p.Character:GetAttribute("Seat") if m and (s ~= 1 or m.c.air or math.abs(m.v) < 12) then Machine.leave(m, p) if s == 1 and m.c.air and not m.dead and Machine.up(m) > 9 then m.last = nil kill(m, "left") end end end
	function A.swap(p, m) if m then Machine.change(m, p) end end
	function A.shot(p, m, g, s, seq, from, dir, seed, vel, tg, far)
		if m and num(g) and num(s) and num(seq) and vec(from) and vec(dir) and num(seed) and m.c.guns[g] then
			-- у каждого места своё оружие
			local seat = p.Character:GetAttribute("Seat")
			local need = m.c.guns[g].hang and 1 or m.c.guns[g].roof and 2 or m.c.second == "main" and m.seats[2] and 2 or 1
			if seat ~= need then return end
			if not Machine.shoot(m, g, s, seq, from, dir, seed, vec(vel) and vel or nil, num(tg) and tg or nil, num(far) and far or nil, p) then Machine.told(p, m) end
		end
	end
	function A.hit(p, _, seq, pos, mc, part, cell, man, limb)
		local list = Flying[p]
		local q = list and num(seq) and list[seq]
		if not q or not vec(pos) then return end
		list[seq] = nil
		local m, side = q.m, q.m.side -- машина могла уже сгореть, а стрелок выйти
		local by = p.Character or q.ch
		local t = os.clock() - q.t
		local d = pos - q.from
		local own = q.vel and q.vel.Magnitude or 0
		if q.s.max and d.Magnitude > q.s.max * M * 1.08 + 30 then return end
		if d.Magnitude > (q.s.v * M + own) * (t + 0.35) * 1.15 + 30 + (q.s.bomb and 30 * t * t or 0) then return end
		if q.v0 then -- снаряд пушки: точка должна лежать на его дуге
			local flat = d * V(1, 0, 1)
			local go = q.v0 * V(1, 0, 1)
			local s1 = flat.Magnitude / math.max(go.Magnitude, 1)
			if d.Magnitude > 40 and t + 0.5 < s1 * 0.9 then return end -- прилетел раньше, чем мог
			if d.Magnitude > 40 and (flat.Unit:Dot(go.Unit) < 0.98 or math.abs(d.Y - (q.v0.Y * s1 - q.grav * s1 * s1 / 2)) > 14 + d.Magnitude * 0.05) then return end
			q.last = (q.v0 - V(0, q.grav * s1, 0)).Unit -- как он падает: сверху в крышу или прямо в лоб
		elseif q.s.kind ~= "atgm" and not q.s.bomb and d.Magnitude > 20 and d.Unit:Dot(q.dir) < 0.97 then return end
		if q.s.reach and not q.s.bomb and d.Magnitude > q.s.reach * 1.25 + 60 then return end
		if q.dome then -- перехватчик долетел
			if q.tg and Machine.cut(q.tg, side, pos) then Shop.earn(p, "cut") Ev:FireClient(p, "result", "cut", {}) else tell("puff", pos) end
			return
		end
		if q.groza and Groza.near(pos) then tell("puff", pos) return end
		local to = num(mc) and All[mc] or nil
		if to and (not vec(cell) or type(part) ~= "string" or (to.cf.Position - pos).Magnitude > (to.c.air and 130 or 40)) then to = nil end
		if q.s.seek == "ir" or q.s.seek == "rad" then -- ракета с головкой бьёт того, за кем летела. Без захвата летит прямо, уведённая ловушкой никого не бьёт
			if q.lost or q.tg and to and to.id ~= q.tg then to = nil
			elseif not q.tg and d.Magnitude > 60 and d.Unit:Dot(q.dir) < 0.9 then return end
		end
		if typeof(man) ~= "Instance" or not man:IsA("Model") or not CS:HasTag(man, "Man") or type(limb) ~= "string" then man = nil end
		local gone = to and to.dead -- добивать обломки можно, но похвалы за это нет
		local was = not to or to.dead or to.side == side
		local res, info = Machine.land(q, pos, by, to, part, cell and V(cell.X // 1, cell.Y // 1, cell.Z // 1), man, limb)
		if to and not gone then
			Ev:FireClient(p, "result", res, info, to.dead)
			if not was then if to.dead then Shop.earn(p, "machine") elseif info then for _, w in info do if w ~= "era" then Shop.earn(p, "module") end end end end
		end
	end
	-- таран: ломаем то, во что упёрлись
	function A.ram(p, m, pos, hard, tree)
		if not m or not vec(pos) or (pos - m.cf.Position).Magnitude > 24 or os.clock() < (m.ram or 0) then return end
		m.ram = os.clock() + 0.09
		if tree == true then World.fell(pos, m.cf.LookVector * (m.v < 0 and -1 or 1), Drive.trunk(m.c)) return end
		local k = m.c.mass > 30 and 1 or m.c.mass > 10 and 0.8 or 0.55
		if math.abs(m.v) * k > 5 then
			-- пролом по ширине корпуса и по высоте башни
			local b, side = m.spec.parts[1].b, m.v > 0 and -1 or 1
			local cf = m.cf * CFrame.new(0, 0, side * (b.nz * 0.4 * m.spec.cell + 1.2))
			local w, r = b.nx * m.spec.cell * 0.34, m.c.mass > 30 and 3.4 or 2.7
			for _, q in { V(-w, 3.4, 0), V(0, 3.6, 0), V(w, 3.4, 0), V(-w * 0.55, 7, -side * 0.6), V(w * 0.55, 7, -side * 0.6) } do World.blast(cf * q, r, false) end
		end
	end
	-- прыжок с высоты
	function A.fall(p, m, speed)
		if not m or not num(speed) or os.clock() < (m.fell or 0) then return end
		m.fell = os.clock() + 1
		if speed > 27 then track(m, math.random() < 0.5, 999) end
		if speed > 42 then track(m, true, 999) track(m, false, 999) for _, z in m.c.mods do harm(m, z.id, (speed - 40) * 2) end if crew(m) == 0 then kill(m, "crew") end end
	end
	-- самолёт или вертолёт врезался
	function A.crash(p, m, cf)
		if not m or not m.c.air or m.player ~= p or m.dead then return end
		if typeof(cf) == "CFrame" and cf == cf and (cf.Position - m.cf.Position).Magnitude < 90 then m.cf = cf end
		kill(m, "crash")
	end
	function A.flare(p, m) if m and m.player == p then Machine.flare(m) end end
	-- ремонт экипажем: стоим и держим кнопку, раз в секунду
	function A.fix(p, m)
		if not m or math.abs(m.v) > 1.5 or os.clock() < (m.fix or 0) then return end
		m.fix = os.clock() + 0.95
		Machine.repair(m, 13 * (m.c.fixK or 1))
	end
	Ev.OnServerEvent:Connect(function(p, kind, ...)
		local ch = p.Character
		local id = ch and ch:GetAttribute("In")
		local m = id and All[id]
		if m and not Machine.seatOf(m, p) then m = nil end
		if m and m.player ~= p and (kind == "ram" or kind == "fall" or kind == "fix") then return end
		local f = type(kind) == "string" and A[kind]
		if f and (ch or kind == "hit") then f(p, m, ...) end
	end)
	Pos.OnServerEvent:Connect(function(p, cf, yaw, pitch, v, thr)
		local ch = p.Character
		local m = ch and All[ch:GetAttribute("In") or 0]
		if m and not m.dead and cf == "aim" then -- второй игрок крутит свой пулемёт или башню
			if m.seats[2] and m.seats[2].p == p and num(yaw) and num(pitch) then
				if m.c.second == "mg" then m.myaw, m.mpitch = yaw, math.clamp(pitch, -0.35, 1.1) else m.yaw, m.pitch = yaw, math.clamp(pitch, math.rad(m.c.lo) - 0.05, math.rad(m.c.hi) + 0.05) end
				m.dirty = true
			end
			return
		end
		if not m or m.player ~= p or m.dead or typeof(cf) ~= "CFrame" or cf ~= cf or math.abs(cf.Y) > 4000 or not num(yaw) or not num(pitch) or not num(v) then return end
		local t = os.clock()
		if m.toss and t < m.toss + 0.25 then m.seen = t return end -- летит от взрыва: место считает сервер
		local dt = math.clamp(t - m.seen, 0.03, 1)
		-- запас хода: копится со временем, больше чем на секунду вперёд не накопить. Сколько проехал, столько и потратил
		local top = (m.c.air and m.c.vmax / Air.KMH or m.c.vmax) * 1.5 + 12
		m.room = math.min((m.room or 6) + top * math.min(t - m.seen, 1), top + 6)
		m.seen = t
		if m.c.still then cf = m.cf end -- зенитка на станке не ездит
		local way = ((cf.Position - m.cf.Position) * V(1, 0, 1)).Magnitude
		if way > m.room or not m.c.air and way > 0.5 and math.abs(cf.Y - Ground.height(cf.X, cf.Z)) > 70 then Ev:FireClient(p, "back", m.id, m.cf) return end
		m.room -= way
		v = math.clamp(v, -top, top)
		m.move = (m.move or 0) + (way / dt - (m.move or 0)) * 0.3
		if m.c.air then m.vel = ((cf.Position - m.cf.Position) / dt):Lerp(m.vel or Vector3.zero, 0.4) end
		-- стоит на месте: последнее место повторяем ещё секунду (вдруг пакет потерялся) и молчим
		if way > 0.01 or math.abs(cf.Y - m.cf.Y) > 0.01 or m.c.air or math.abs(yaw - m.yaw) + math.abs(pitch - m.pitch) > 0.001 or (cf.LookVector - m.cf.LookVector).Magnitude > 0.0005 or v ~= m.v then m.hot = t + 1 end
		m.cf, m.v = cf, v
		if t < (m.hot or 0) then m.dirty = true end
		if m.c.kind == "plane" then m.myaw = num(thr) and math.clamp(thr, 0, 1) or 0 end -- пулемёта на крыше нет, здесь едет тяга: по ней у всех горит огонь
		if not (m.c.second == "main" and m.seats[2]) then m.yaw, m.pitch = Cat.yaw(m.c, yaw), math.clamp(pitch, math.rad(m.c.lo) - 0.05, math.rad(m.c.hi) + 0.05) end
	end)
	game.Players.PlayerRemoving:Connect(function(p) for _, m in All do Machine.leave(m, p) end Flying[p] = nil end)
	-- такт: боты, мины, рассылка
	local acc, burstT = 0, 0
	-- на своей базе: боезапас, ловушки и ремонт
	task.spawn(function()
		while task.wait(1) do
			local t = os.clock()
			for own, list in Flying do -- улетевшие в небо
				for k, q in list do if t - q.t > (q.mg and 6 or 45) then list[k] = nil end end
				if not next(list) then Flying[own] = nil end
			end
			for i = #Machine.homing, 1, -1 do local q = Machine.homing[i] if t - q.t > q.life then table.remove(Machine.homing, i) end end
			for _, m in All do if not m.dead and math.abs(m.v) < 1.5 and (not m.player or t - m.seen > 1 or (m.move or 0) < 3) and Machine.home and Machine.home(m) then Machine.supply(m) end end
		end
	end)
	game:GetService("RunService").Heartbeat:Connect(function(dt)
		for _, m in All do if m.bot and not m.dead and not m.c.air then sim(m, math.min(dt, 0.1)) end end
		burstT += dt
		if burstT > 0.06 then burstT = 0 if #Burst > 0 then tell("shots", Burst) Burst = {} end end
		acc += dt
		if acc < 1 / 15 then return end
		acc = 0
		local list = {}
		for id, m in All do
			if m.dirty then
				m.dirty = false
				if #Gun.mines > 0 then mines(m) end
				table.insert(list, m)
			end
			if not m.dead then swap(m, os.clock()) end
			if m.c.air and not m.flew and m.cf.Y > 40 then m.flew = true end
			if m.modDirty then m.modDirty = false tell("mods", id, m.mods) end
			for i = 1, m.c.seats do local q = m.seats[i] if q and (not q.ch.Parent or q.ch.Humanoid.Health <= 0) then Machine.leave(m, q.p) end end
			if math.abs(m.v) > 3 and not m.dead then crush(m) end
		end
		for i = 1, #list, Cat.PACK do Pos:FireAllClients(Cat.pack(list, i, math.min(i + Cat.PACK - 1, #list))) end
	end)
end
-- пополнение раз в секунду: по пятой части запаса
function Machine.supply(m)
	local more = false
	if m.broken then more = true m.broken, m.armHp = nil, nil end -- новые подвески вместо взорванных
	for i, g in m.c.guns do for j, full in g.ammo do if m.ammo[i][j] < full and not g.shells[j].nuke then more = true m.ammo[i][j] = math.min(full, m.ammo[i][j] + math.ceil(full / 5)) end end end
	if m.fl and m.fl < m.c.flares then more = true m.fl = math.min(m.c.flares, m.fl + math.ceil(m.c.flares / 5)) end
	if more then tell("load", m.id, m.ammo, m.fl, m.broken) end
	Machine.repair(m, 34)
end
-- чинит сначала ходовую, потом остальное. Экипаж не лечится
-- ответ true: модуль снова цел
function Machine.repair(m, k: number): boolean?
	if m.dead then return nil end
	for _, id in { "trackL", "trackR", "engine", "breech", "fuel", "engineL", "engineR", "rotor", "trotor", "wingL", "wingR", "tail" } do
		local full = 100
		for _, q in m.c.mods do if q.id == id then full = q.hp end end
		if id == "breech" and m.noGun and not (Machine.home and Machine.home(m)) then continue end -- вырванный ствол меняют только на базе
		if m.mods[id] and m.mods[id] < full then
			local was = m.mods[id]
			m.fixing = m.fixing or {}
			m.fixing[id] = (was <= 0 and (m.fixing[id] or 0) or was) + full * k / 100
			if was > 0 or m.fixing[id] >= full then
				m.mods[id] = math.min(full, m.fixing[id]) m.fixing[id] = nil
				if was <= 0 and (id == "trackL" or id == "trackR") then tell("track", m.id, id == "trackL", false) elseif was <= 0 and LOSE[id] then tell("lose", m.id, id, false) elseif id == "breech" and m.noGun then m.noGun = nil tell("lose", m.id, "gun", false) end
			end
			m.modDirty = true
			tell("fix", m.id, id, m.fixing[id] and m.fixing[id] / full or m.mods[id] / full)
			return m.mods[id] >= full
		end
	end
	if m.fire then m.fire = false tell("fire", m.id, false) return true end
	return nil
end
return Machine
