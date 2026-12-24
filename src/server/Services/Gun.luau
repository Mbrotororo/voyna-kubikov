-- Оружие на сервере: патроны, темп стрельбы, проверка попаданий, взрывы, гранаты, лечение.
-- Игрок сам считает полёт пули и сообщает, куда попал, сервер проверяет и решает. Для ботов: Gun.join(модель), Gun.take, Gun.shoot, Gun.man.
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Guns = require(RS.Shared.Guns)
local World = require(script.Parent.World)
local Vox = require(RS.Shared.Vox)
local Health = require(script.Parent.GunHealth)
local Shop = require(script.Parent.Shop)
local Score = require(script.Parent.GunScore)
local STUDIO = game:GetService("RunService"):IsStudio()
local Goods = require(RS.Shared.Goods)
local Ups = require(RS.Shared.Ups)
local Belt = require(RS.Shared.Belt)
local Gun = { order = 50, ARMOR = 15 } -- ARMOR: силовую броню берёт только пробитие от 15 мм (снайперки) и взрыв
local V = Vector3.new
type State = { gun: string, ammo: { [string]: number }, spare: { [string]: number }, count: { [string]: number }, shots: { [number]: any }, next: number, busy: number }
local S: { [Model]: State } = {}
Gun.S = S
local out = {} -- события за тик, уходят всем одной пачкой
local Fx, Ammo
local mines = {}

-- числа ствола с прокачкой хозяина
local function def(m: Model, id: any): any return type(id) == "string" and Ups.gun(id, Ups.of(game.Players:GetPlayerFromCharacter(m), id)) or nil end
local function push(...) table.insert(out, { ... }) end
Gun.push = push
local function root(m: Model): BasePart? return m:FindFirstChild("HumanoidRootPart") :: BasePart? end
local function alive(m: Model): boolean local h = m and m:FindFirstChildOfClass("Humanoid") return h ~= nil and h.Health > 0 end

-- бесплатные плюс купленные, но не больше, чем влезет в карман
local function refill(p: Player, s: any) for id, max in Goods.CARRY do s.count[id] = math.min(s.free[id] + Shop.stock(p, id), max) end end
function Gun.join(m: Model)
	local s = { gun = "", ammo = {}, spare = {}, count = {}, shots = {}, next = 0, busy = 0 }
	for _, g in Guns.List do s.ammo[g.id] = g.mag s.spare[g.id] = g.spare s.count[g.id] = g.count end
	local p = game.Players:GetPlayerFromCharacter(m)
	if p then s.free = {} for id in Goods.CARRY do s.free[id] = s.count[id] end refill(p, s) end
	S[m] = s
	m.Destroying:Once(function() S[m] = nil end)
	return s
end
local function tell(m: Model)
	local p = game.Players:GetPlayerFromCharacter(m)
	local s = S[m]
	if p and s then Ammo:FireClient(p, s.ammo, s.spare, s.count) end
end
Gun.tell = tell
-- запас загрузился или докуплен в ангаре
local function restock(p: Player)
	for id in Goods.CARRY do p:GetAttributeChangedSignal("stock_" .. id):Connect(function() local c = p.Character local s = c and S[c] if s and s.free then refill(p, s) tell(c) end end) end
end
game.Players.PlayerAdded:Connect(restock) for _, p in game.Players:GetPlayers() do restock(p) end
function Gun.take(m: Model, id: string)
	local s = S[m]
	if not s or not (Guns.By[id] or id == "") then return end
	if id ~= "" and not Health.armed(m) then id = "" end -- без руки оружие не удержать
	s.gun = id s.busy = 0
	m:SetAttribute("Gun", id) m:SetAttribute("Act", nil)
end

-- урон бойцу. pen: пробитие пули, взрыв передаёт 999
-- with: чем убили (id оружия или техники). Не сказано: машина, в которой сидит стрелявший, или оружие в его руках
local function tool(by: Model?): string?
	if not by then return nil end
	local mc = by:GetAttribute("In") and Gun.machine and Gun.machine.All[by:GetAttribute("In")]
	return mc and mc.kind or S[by] and S[by].gun ~= "" and S[by].gun or nil
end
Gun.tool = tool
function Gun.man(m: Model, limb: string, dmg: number, pen: number, by: Model?, part: BasePart?, at: Vector3?, dir: Vector3?, with: string?): number
	if not alive(m) then return 0 end
	if m:GetAttribute("Armor") and pen < Gun.ARMOR then push("ping", part, at, dir) return 0 end
	-- в голову: снайперка 100, автомат и пистолет 50-70
	local d = pen >= 900 and dmg or limb == "head" and (dmg >= 80 and 100 or math.clamp(dmg * 2, 40, 70)) or dmg * (Guns.LimbK[limb] or 1)
	if pen == 6 then d = dmg end -- молот: всегда 25
	Score.mark(m, by, with or tool(by), limb == "head")
	Health.way[m] = { dir, pen >= 900 and dir ~= nil }
	local n, dead = Health.hurt(m, limb, d, by and by.Name)
	if pen == 6 and math.random() < 0.5 then -- молот отрывает или плющит
		if limb == "body" then limb = ({ "larm", "rarm", "lleg", "rleg" })[math.random(1, 4)] end
		Health.lose(m, limb, true)
		dead = dead or limb == "head"
	elseif pen >= 900 and d >= 70 and d < 900 and limb ~= "none" then Health.lose(m, limb == "body" and ({ "larm", "rarm", "lleg", "rleg" })[math.random(1, 4)] or limb) end
	if part and at then push("blood", part, part.CFrame:PointToObjectSpace(at), dir or V(0, 0, 1), math.floor(d)) end
	local p = by and game.Players:GetPlayerFromCharacter(by)
	if p and n > 0 then Fx:FireClient(p, { { "mark", limb == "head", dead } }) end
	if p and dead and by ~= m and (not m:GetAttribute("Side") or m:GetAttribute("Side") ~= by:GetAttribute("Side")) then Shop.earn(p, limb == "head" and "head" or "man") end
	return n
end
-- мины на земле рвутся от пули и от взрыва рядом
function Gun.pop(pos: Vector3, reach: number): boolean
	local any = false
	for i = #Gun.mines, 1, -1 do
		local q = Gun.mines[i]
		if q and (q.pos - pos).Magnitude < reach then
			any = true
			table.remove(Gun.mines, i)
			task.delay(0.05 + math.random() * 0.12, function() q.x:Destroy() Gun.boom(q.pos + V(0, 0.8, 0), Guns.By.tm62.r, Guns.By.tm62.dmg, true, q.by, nil, "tm62") end)
		end
	end
	return any
end
-- skip: машина, в которую уже попали напрямую
function Gun.boom(pos: Vector3, r: number, dmg: number, burn: boolean, by: Model?, skip: any?, with: string?)
	push("boom", pos, r)
	World.blast(pos, r, burn)
	if Gun.base then Gun.base(pos, r, dmg, by) end -- взрыв по зданиям базы (LobbyMode)
	if Gun.machine then Gun.machine.wave(pos, r, by, skip) end
	Gun.pop(pos, r * 1.2)
	for _, m in CS:GetTagged("Man") do
		local h = root(m)
		if h and alive(m) and not m:GetAttribute("In") then
			local d = (h.Position - pos).Magnitude
			local R = r * 2.6
			if d < R then
				local k = 1 - d / R
				local limb = k > 0.6 and "body" or ({ "lleg", "rleg", "larm", "rarm" })[math.random(1, 4)]
				local part = m:FindFirstChild(Guns.Wrap[limb]) :: BasePart?
				Gun.man(m, limb, dmg * k, 999, by, part or h, (part or h).Position, (h.Position - pos).Unit, with)
			end
		end
	end
end

-- стены от пуль: каждый кубик копит урон и вылетает
local HARD = { 200, 200, 280, 130, 90, 150, 12, 420, 260, 80, 100, 280 }
local wear, wearN = {}, 0
local function wall(pos: Vector3, dmg: number)
	if Gun.pop(pos, 1.3) then return end
	for _, id in World.near(pos.X - 2, pos.Z - 2, pos.X + 2, pos.Z + 2) do
		local o = World.Objs[id]
		if not o then continue end
		local l = pos - o.at
		if l.X > -1 and l.Y > -1 and l.Z > -1 and l.X < o.b.nx + 1 and l.Y < o.b.ny + 1 and l.Z < o.b.nz + 1 then
			local x, y, z = l.X // 1, l.Y // 1, l.Z // 1
			local mat = Vox.get(o.b, x, y, z)
			if mat == 0 then continue end
			local key = id .. ":" .. x .. ":" .. y .. ":" .. z
			local w = (wear[key] or 0) + dmg
			if w >= (HARD[mat % 64] or 200) then
				wear[key] = nil
				World.blast(V(o.at.X + x + 0.5, o.at.Y + y + 0.5, o.at.Z + z + 0.5), dmg >= 400 and 1.3 or 0.7, false)
			else
				if not wear[key] then wearN += 1 end
				wear[key] = w
				if wearN > 4000 then wear = {} wearN = 0 end
			end
			return
		end
	end
end
Gun.wall = wall

-- огнемёт: где упала смесь, там ещё пять секунд горит. Огонь портит стены и жжёт всех, кто в нём стоит
local lit: { { pos: Vector3, t: number, m: Model } } = {}
local function burn(m: Model, s: any, pos: Vector3)
	local t = os.clock()
	if t < (s.lit or 0) then return end
	s.lit = t + 0.3
	World.blast(pos, 1.1, true)
	for _, q in lit do if (q.pos - pos).Magnitude < 2.6 then q.t = t + 5 q.m = m return end end
	table.insert(lit, { pos = pos, t = t + 5, m = m })
	if #lit > 60 then table.remove(lit, 1) end
	if #lit > 1 then return end
	task.spawn(function()
		while #lit > 0 do
			task.wait(0.5)
			local now = os.clock()
			for i = #lit, 1, -1 do if lit[i].t < now then table.remove(lit, i) end end
			for _, z in CS:GetTagged("Man") do
				local h = root(z)
				if h then for _, q in lit do
					local d = h.Position - q.pos
					if d.X * d.X + d.Z * d.Z < 9 and math.abs(d.Y) < 5 then Gun.man(z, "none", 5, 999, q.m, nil, nil, nil, "flame") break end
				end end
			end
		end
	end)
end

-- выстрел: from откуда, dir куда, seed разброс дроби
function Gun.shoot(m: Model, id: string, seq: number, from: Vector3, dir: Vector3, seed: number, tg: number?): boolean
	local s, g = S[m], def(m, id)
	if not s or not g or s.gun ~= id or not alive(m) or not g.mag then return false end
	local t = os.clock()
	local step = 60 / (g.rpm or 60)
	if t < s.next - math.min(step * 0.5, 0.12) or t < s.busy or (s.ammo[id] or 0) <= 0 then return false end
	local h = root(m)
	if not h or (h.Position - from).Magnitude > 14 or dir ~= dir or math.abs(dir.Magnitude - 1) > 0.02 then return false end
	-- самонаведение: цель должна быть вражеской, того рода, что ловит ракета, и в пределах дальности
	local q = g.seek and tg and Gun.machine and Gun.machine.All[tg]
	if not (q and not q.dead and q.side ~= m:GetAttribute("Side") and (q.c.air == true) == (g.seek.air == true) and (q.cf.Position - from).Magnitude < g.reach * Guns.M * 1.15) then q = nil end
	if g.seek and g.seek.air and not q then return false end -- зенитная ракета без захвата не уходит
	s.next = math.max(s.next, t - math.min(step, 0.3)) + step
	s.ammo[id] -= 1
	s.shots[seq] = { t = t, g = g, from = from, dir = dir, left = g.pellets or 1, tg = q and tg }
	if q then table.insert(Gun.machine.homing, { t = t, tg = tg, seed = seed, seek = "ir", life = g.reach / g.seek.v + 3 }) end
	push("shot", m, id, from, dir, seed, q and tg or nil)
	return true
end

function Gun.start()
	Health.onLose = function(m, limb) if (limb == "larm" or limb == "rarm") and S[m] then Gun.take(m, "") end end
	Health.onFall = function(m, dead) push("fall", m, dead) end
	Fx = Instance.new("RemoteEvent") Fx.Name = "GunFx" Fx.Parent = RS
	Ammo = Instance.new("RemoteEvent") Ammo.Name = "GunAmmo" Ammo.Parent = RS
	local act = Instance.new("RemoteEvent") act.Name = "GunAct" act.Parent = RS
	local look = Instance.new("UnreliableRemoteEvent") look.Name = "GunLook" look.Parent = RS
	local function add(p: Player)
		local function on(ch) Gun.join(ch) task.defer(tell, ch) end
		p.CharacterAdded:Connect(on)
		if p.Character then on(p.Character) end
	end
	game.Players.PlayerAdded:Connect(add)
	for _, p in game.Players:GetPlayers() do add(p) end

	local num = function(x) return type(x) == "number" and x == x end
	local vec = function(x) return typeof(x) == "Vector3" and x == x end
	local A = {}
	function A.take(m, s, id)
		if type(id) ~= "string" then return end
		local p = game.Players:GetPlayerFromCharacter(m)
		if id ~= "" and p and not STUDIO and not (Shop.owns(p, id) and Belt.at(Belt.of(p), id)) then return end -- в руки берётся только своё и только из ячеек
		Gun.take(m, id)
	end
	function A.shot(m, s, id, seq, from, dir, seed, tg) if type(id) == "string" and num(seq) and vec(from) and vec(dir) and num(seed) then if not Gun.shoot(m, id, seq, from, dir, seed, num(tg) and tg or nil) then tell(m) end end end
	-- попадание: man боец или nil, part имя части тела
	function A.hit(m, s, seq, pos, man, part, mid, cell)
		local q = num(seq) and s.shots[seq]
		if not q or not vec(pos) then return end
		local g = q.g
		local t = os.clock() - q.t
		if q.left <= 0 or t > (g.seek and 20 or g.kind == "launch" and 9 or 4) then s.shots[seq] = nil return end
		q.left -= 1
		local d = pos - q.from
		if d.Magnitude > 6 and not q.tg and d.Unit:Dot(q.dir) < (g.pellets and 0.97 or g.kind == "launch" and 0.8 or 0.985) then return end
		local fast = q.tg and g.seek and math.max(g.seek.v * Guns.M * 1.15, 1) or g.speed
		if d.Magnitude > fast * (t + 0.35) * 1.1 + 20 or g.reach and d.Magnitude > g.reach * Guns.M * 1.08 + 20 then return end
		-- попал в технику: броню считает Machine
		if q.tg then -- самонаводящаяся бьёт только того, за кем летела. Мимо него может упасть лишь впереди стрелка
			if mid ~= q.tg then mid = nil end
			local to = Gun.machine and Gun.machine.All[q.tg]
			if not (to and (to.cf.Position - pos).Magnitude < 110) and d.Magnitude > 30 and d.Unit:Dot(q.dir) < 0.4 then return end
		end
		local mc = num(mid) and Gun.machine and Gun.machine.All[mid]
		if mc and g.style == "flame" then burn(m, s, pos) return end -- броню огнём не взять
		if mc and vec(cell) and type(part) == "string" and (mc.cf.Position - pos).Magnitude < (mc.c.air and 130 or 40) then
			local far, was = d.Magnitude, mc.dead
			local res, info = Gun.machine.strike(mc, part, Vector3.new(cell.X // 1, cell.Y // 1, cell.Z // 1), far > 5 and d.Unit or q.dir, { kind = g.kind == "launch" and "heat" or "mg", pen = g.pen, far = g.kind == "launch" and 1 or 0.5, v = g.speed / Guns.M, dmg = g.kind == "launch" and g.dmg * 0.7 or g.dmg, r = 0 }, far, m)
			local p = game.Players:GetPlayerFromCharacter(m)
			if p and (g.kind == "launch" or res == "pen" or res == "arm" or res == "hit") then RS.Machine:FireClient(p, "result", res, info, mc.dead) end
			if p and not was and mc.side ~= m:GetAttribute("Side") then if mc.dead then Shop.earn(p, "machine") else for _, w in info do if w ~= "era" then Shop.earn(p, "module") end end end end
			if g.kind == "launch" then Gun.boom(pos, g.r, g.dmg, true, m, mc, g.id) end
			return
		end
		if g.kind == "launch" then Gun.boom(pos, g.r, g.dmg, true, m, nil, g.id) return end
		if g.style == "flame" then burn(m, s, pos) if not man then return end end
		if typeof(man) == "Instance" and man:IsA("Model") and CS:HasTag(man, "Man") and type(part) == "string" and Guns.Limb[part] and man ~= m then
			local p = man:FindFirstChild(part)
			if p and p:IsA("BasePart") and (p.Position - pos).Magnitude < 9 then
				local dmg = g.dmg * Guns.fade(g, d.Magnitude / Guns.M)
				if g.snipe and Guns.Limb[part] == "head" then dmg = math.max(dmg, 100) end -- снайперка в голову убивает с любого расстояния
				Gun.man(man, Guns.Limb[part], dmg, g.pen, m, p, p.CFrame:PointToWorldSpace(p.CFrame:PointToObjectSpace(pos)), q.dir, g.id)
			end
		elseif not man then wall(pos, g.wall or 30) end
	end
	function A.reload(m, s, id)
		local g = def(m, id)
		if not g or s.gun ~= id or not g.mag or s.ammo[id] >= g.mag or s.spare[id] <= 0 then return end
		m:SetAttribute("Act", "reload") 
		s.busy = os.clock() + g.reload * 0.75
		task.delay(g.reload * 0.75, function()
			if S[m] ~= s or s.gun ~= id or not alive(m) then return end
			local n = math.min(g.style == "pump" and 1 or g.mag - s.ammo[id], s.spare[id])
			s.ammo[id] += n s.spare[id] -= n
			m:SetAttribute("Act", nil)
			tell(m)
		end)
	end
	-- бросок гранаты: полёт считает бросивший, взрыв подтверждает сервер
	function A.throw(m, s, id, seq, from, dir)
		local g = def(m, id)
		local h = root(m)
		if not g or g.kind ~= "throw" or s.gun ~= id or (s.count[id] or 0) <= 0 or not num(seq) or not vec(from) or not vec(dir) or not h or (h.Position - from).Magnitude > 14 then return end
		if os.clock() < s.next then return end
		s.next = os.clock() + 0.6
		s.count[id] -= 1
		s.shots[seq] = { t = os.clock(), g = g, from = from, dir = dir, left = 1, nade = true }
		push("shot", m, id, from, dir.Unit, 0)
		tell(m)
	end
	function A.land(m, s, seq, pos)
		local q = num(seq) and s.shots[seq]
		if not q or not q.nade or not vec(pos) then return end
		s.shots[seq] = nil
		if (pos - q.from).Magnitude > 260 then return end
		if q.g.id == "rgd5" then Gun.boom(pos, q.g.r, q.g.dmg, false, m, nil, "rgd5")
		elseif q.g.id == "m18" then push("smoke", pos, 24)
		else
			push("fire", pos, 11)
			World.blast(pos, q.g.r, true)
			task.spawn(function()
				for _ = 1, 22 do
					task.wait(0.5)
					for _, z in CS:GetTagged("Man") do local h = root(z) if h and ((h.Position - pos) * V(1, 0, 1)).Magnitude < 4.6 and math.abs(h.Position.Y - pos.Y) < 6 then Gun.man(z, "none", q.g.dmg / 2, 999, m, nil, nil, nil, q.g.id) end end
				end
			end)
		end
	end
	-- замах: остальные игроки видят тот же удар
	function A.swing(m, s, id, var)
		local g = def(m, id)
		if not g or g.kind ~= "melee" or s.gun ~= id or os.clock() < (s.swing or 0) then return end
		s.swing = os.clock() + g.use * 0.8
		local n = (m:GetAttribute("Swing") or 0) // 10 + 1
		m:SetAttribute("Swing", (n % 1000) * 10 + (var == 2 and 2 or var == 3 and 3 or 1))
	end
	function A.melee(m, s, id, pos, man, part)
		local g = def(m, id)
		local h = root(m)
		if not g or g.kind ~= "melee" or s.gun ~= id or not vec(pos) or not h or (h.Position - pos).Magnitude > 15 or os.clock() < s.next then return end
		s.next = os.clock() + g.use * 0.8
		if id == "wrench" and Gun.machine then
			for _, mc in Gun.machine.All do local l = mc.cf:PointToObjectSpace(pos) if math.abs(l.X) < 9 and math.abs(l.Z) < 18 and math.abs(l.Y) < 11 then
				-- починил чужую машину своей стороны: награда за каждый готовый модуль
				local p = game.Players:GetPlayerFromCharacter(m)
				if Gun.machine.repair(mc, 7) and p and mc.side == m:GetAttribute("Side") and mc.owner ~= p then Shop.earn(p, "fix") end
				return
			end end
		end
		if typeof(man) == "Instance" and man:IsA("Model") and CS:HasTag(man, "Man") and Guns.Limb[part] then
			local p = man:FindFirstChild(part)
			if p and p:IsA("BasePart") and (p.Position - pos).Magnitude < 6 then Gun.man(man, Guns.Limb[part], g.dmg, id == "hammer" and 6 or 3, m, p, pos, (pos - h.Position).Unit, id) end
		elseif g.r then World.blast(pos, g.r, false) end
	end
	function A.heal(m, s, id, limb, who)
		local g = def(m, id)
		if not g or g.kind ~= "heal" or s.gun ~= id or (s.count[id] or 0) <= 0 then return end
		local to = m
		if typeof(who) == "Instance" and who:IsA("Model") and CS:HasTag(who, "Man") and root(who) and root(m) and (root(who).Position - root(m).Position).Magnitude < 9 then to = who end
		m:SetAttribute("Act", id)
		s.busy = os.clock() + g.use * 0.9
		task.delay(g.use * 0.88, function()
			if S[m] ~= s or s.gun ~= id or not alive(m) or m:GetAttribute("Act") ~= id then return end
			m:SetAttribute("Act", nil)
			local ok = true
			if id == "bandage" then ok = Health.bandage(to, limb) else Health.medkit(to) end
			if ok then
				s.count[id] -= 1
				local p = game.Players:GetPlayerFromCharacter(m)
				if p and s.free then if s.free[id] > 0 then s.free[id] -= 1 else Shop.spend(p, id) end end
				if p and to ~= m then Shop.earn(p, "heal") end
			end
			tell(m)
		end)
	end
	function A.stop(m, s) m:SetAttribute("Act", nil) end
	function A.mine(m, s, pos, n)
		local g = Guns.By.tm62
		local h = root(m)
		if s.gun ~= "tm62" or (s.count.tm62 or 0) <= 0 or not vec(pos) or not vec(n) or not h or (h.Position - pos).Magnitude > 12 then return end
		s.count.tm62 -= 1
		local art = RS:FindFirstChild("GunArt")
		if art then
			local x = art.tm62:Clone() x.Name = "Мина"
			x.WorldPivot = CFrame.new() x:PivotTo(CFrame.new(pos + n * 0.1) * CFrame.Angles(0, math.random() * 6, 0)) x.Parent = workspace
			for _, b in x:GetDescendants() do if b:IsA("BasePart") then b.Anchored, b.CanCollide, b.CanQuery = true, false, true end end if x:IsA("BasePart") then x.Anchored, x.CanCollide, x.CanQuery = true, false, true end
			table.insert(mines, { x = x, pos = pos, by = m })
		end
		tell(m)
	end
	function A.aim(m, s, on) m:SetAttribute("Aim", on == true or nil) end
	Gun.mines = mines

	act.OnServerEvent:Connect(function(p, kind, ...)
		local m = p.Character
		local s = m and S[m]
		local f = type(kind) == "string" and A[kind]
		if f and s and alive(m) then f(m, s, ...) end
	end)
	look.OnServerEvent:Connect(function(p, a) local m = p.Character if m and num(a) then m:SetAttribute("Pitch", math.clamp(math.round(a * 20) / 20, -1.5, 1.5)) end end)
	task.spawn(function()
		while true do
			task.wait(0.06)
			if #out > 0 then local l = out out = {} Fx:FireAllClients(l) end
			local t = os.clock()
			for _, s in S do for k, q in s.shots do if t - q.t > 22 then s.shots[k] = nil end end end
		end
	end)
end
return Gun
