-- Сервер хранит мир как данные и решает, что сломалось. Игрокам уходит короткая запись удара.
-- World.blast(pos, r, burn): взрыв. World.ray(from, dir, dist): первый кубик на пути пули.
local RS = game:GetService("ReplicatedStorage")
local Vox = require(RS.Shared.Vox)
local Homes = require(RS.Shared.MapHomes)
local Map = require(RS.Shared.Map)
local Ground = require(RS.Shared.Ground)
local Grid = require(RS.Shared.MapGrid)
local Props = require(RS.Shared.MapProps)
local World = { order = 10 }

export type Obj = { id: number, b: Vox.Body?, at: Vector3, size: Vector3, item: any, changed: boolean }
local objs: { [number]: Obj } = {}
local grid = Grid.new()
local nextId = Map.FirstFree
local seq = 0
local dead: { number } = {} -- целиком исчезнувшие тела из Map.Items
local soon: { [number]: Obj } = {} -- кучи, которые появятся, когда кусок долетит
local treeHurt: { [number]: number } = {}
local Op: RemoteEvent
World.Objs = objs
World.RUBBLE_MIN = 90
World.FALL = 1.5

-- тело собирается, когда впервые понадобились его кубики. До этого известны только размеры
local function lazy(it: any): any
	local s = it.size
	return setmetatable({ nx = s.X, ny = s.Y, nz = s.Z, ground = true, hard = Homes.Hard[it.kind] }, { __index = function(t, k)
		if k ~= "v" and k ~= "n" then return nil end
		local b = (Homes.City and Homes.body or Homes.make)(it.kind, it.var, it.rot, Map.white) -- в городе целые дома одной модели делят одни кубики
		rawset(t, "v", b.v) rawset(t, "n", b.n)
		if (b :: any).shared then rawset(t, "shared", true) rawset(t, "src", b) end
		return rawget(t, k)
	end })
end
local function body(o: Obj): Vox.Body return o.b :: any end
World.body = body
-- тело, которое можно ломать: общее сначала копируем. Не задело: вернуть прежнее
local function own(o: Obj): (Vox.Body, any)
	local was = body(o)
	local _ = was.v
	if not (was :: any).shared then return was, nil end
	local b = Vox.own(was);
	(b :: any).src = (was :: any).src
	o.b = b
	return b, was
end

local function place(o: Obj)
	objs[o.id] = o
	grid:add(o.id, o.at.X, o.at.Z, o.at.X + o.size.X, o.at.Z + o.size.Z)
end
local function drop(id: number)
	objs[id] = nil
	grid:remove(id)
	if id < Map.FirstFree then table.insert(dead, id) end
end

local function send(rec: { any })
	seq += 1
	rec[1] = seq
	Op:FireAllClients(rec)
end

-- снимок мира для того, кто зашёл посреди боя: только то, что изменилось
local function snapshot()
	local list = {}
	local function pack(o: Obj)
		local b = o.b :: any
		table.insert(list, { o.id, o.at, b.nx, b.ny, b.nz, Vox.pack(b) })
	end
	for _, o in objs do if o.changed and o.b then pack(o) end end
	for _, o in soon do pack(o) end
	local keys = {}
	for k in Props.Broken do table.insert(keys, k) end
	return { k = seq, items = list, dead = dead, props = keys, holes = Ground.Holes }
end

-- номера тел рядом с прямоугольником
function World.near(x0: number, z0: number, x1: number, z1: number): { number } return grid:near(x0, z0, x1, z1) end

function World.start()
	Op = Instance.new("RemoteEvent") Op.Name = "Op" Op.Parent = RS
	for _, it in Map.Items do place({ id = it.id, b = lazy(it), at = it.at, size = it.size, item = it, changed = false }) end
	local get = Instance.new("RemoteFunction") get.Name = "GetWorld" get.Parent = RS
	local last: { [Player]: number } = {}
	get.OnServerInvoke = function(plr)
		if os.clock() - (last[plr] or -99) < 5 then return nil end
		last[plr] = os.clock()
		return snapshot()
	end
	game.Players.PlayerRemoving:Connect(function(p) last[p] = nil end)
end

-- ---------- тяжёлый кусок падает: давит людей и бьёт соседей туда, куда кренится ----------
local function hurt(o: Obj, p: Vox.Piece)
	local b = p.body
	local lean = Vector3.new(p.lean[1], 0, p.lean[2])
	local mid = o.at + Vector3.new(p.x + b.nx / 2, p.y, p.z + b.nz / 2) + lean * b.ny * 0.45
	local hx = b.nx / 2 + math.abs(lean.X) * b.ny * 0.45 + 2
	local hz = b.nz / 2 + math.abs(lean.Z) * b.ny * 0.45 + 2
	for _, plr in game.Players:GetPlayers() do
		local ch = plr.Character
		local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
		local hum = ch and ch:FindFirstChildOfClass("Humanoid")
		if root and hum then
			local d = root.Position - mid
			if math.abs(d.X) < hx and math.abs(d.Z) < hz and d.Y < b.ny + 4 and d.Y > -p.y - 6 then hum:TakeDamage(math.min(100, 15 + b.n / 120)) end
		end
	end
end

local function crush(o: Obj, p: Vox.Piece)
	local b = p.body
	local lean = Vector3.new(p.lean[1], 0, p.lean[2])
	if lean.Magnitude < 0.3 then return end
	local dir = lean.Unit
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local foot = o.at + Vector3.new(p.x + b.nx / 2, 0, p.z + b.nz / 2)
	local half = math.abs(dir.X) * b.nx / 2 + math.abs(dir.Z) * b.nz / 2 -- до края дома в сторону падения
	local wide = math.abs(dir.Z) * b.nx / 2 + math.abs(dir.X) * b.nz / 2
	local r = math.clamp((b.n / 900) ^ 0.5 + 2, 4, 7.4) -- меньше ракеты, чтобы соседи не сыпались цепью без конца
	local reach = b.ny * lean.Magnitude * 0.85
	local steps = math.min(6, math.ceil(reach / (r * 1.1)))
	for k = 0, steps do
		local far = half + 2 + reach * k / math.max(steps, 1)
		for i = -1, 1 do
			local q = foot + dir * far + side * (wide * 0.7 * i)
			q = Vector3.new(q.X, Ground.height(q.X, q.Z), q.Z)
			World.blast(q + Vector3.new(0, 5, 0), r, false, o.id) -- у земли: заборы, машины
			local hi = b.ny * 0.45 * (1 - k / (steps + 1))
			if hi > 5 + r then World.blast(q + Vector3.new(0, hi, 0), r, false, o.id) end -- выше: соседние дома
		end
		task.wait()
	end
end

-- предел нагрузки после удара: ракета и бомба осыпают дом сразу, снаряд ослабляет, кувалда только вырезает
local function limit(r: number, n: number): number
	if Homes.City and n > 20000 then return r >= 20 and 30 or r >= 12 and 45 or Vox.LIMIT end -- город: снаряд дырявит, бомба под стену валит, небоскрёбу надо несколько
	if r >= 8 then return n < 60000 and 0 or 18 end
	if r >= 6 then return 42 end
	return Vox.LIMIT
end

-- удар по одному телу. l: точка взрыва в клетках тела. pit: под телом выкопали воронку такого радиуса (Vox.scoop). Вернёт, сколько клеток выбито
local function strike(o: Obj, l: Vector3, r: number, burn: boolean, pit: number?): number
	local seed = math.random(1, 1000000)
	local b, was = own(o)
	local h = if pit then Vox.scoop(b, l.X, l.Z, pit, seed) else Vox.blast(b, l.X, l.Y, l.Z, r, seed, burn)
	if not h then if was then o.b = was end return 0 end
	o.changed = true
	local base = nextId
	local lim = limit(r, b.n)
	if h.n > 0 then
		for _, p in Vox.collapse(b, h.lo, h.hi, lim, h) do
			if p.body.n < World.RUBBLE_MIN then continue end
			local nid = nextId
			nextId += 1
			local heap, at = World.heap(o.at, p, nid)
			local fresh: Obj = { id = nid, b = heap, at = at, size = Vector3.new(heap.nx, heap.ny, heap.nz), item = nil, changed = true }
			if heap.n > 0 then soon[nid] = fresh end
			if p.body.n > 1500 then task.delay(World.FALL * 0.8, function() hurt(o, p) crush(o, p) end) end
			task.delay(World.FALL, function()
				if soon[nid] == fresh then soon[nid] = nil place(fresh) end
			end)
		end
	end
	if b.n == 0 then drop(o.id) end
	send({ 0, "b", o.id, l.X, l.Y, l.Z, r, seed, burn, base, lim, pit })
	return h.n
end

-- Воронка от снаряда или бомбы. Под стоящим домом её нет (сначала рушится дом), а руины, кучи обломков, заборы и мешки
-- над ней разлетаются. Поэтому вторая бомба по тому же дому копает землю на месте фундамента
World.LOW = 15 -- что ниже этого, уже руина
function World.pit(x: number, z: number, r: number, d: number): boolean
	if World.may and not World.may(x, z, r, d) then return false end
	local R = r * 0.95
	local g = Ground.height(x, z)
	for _, o in soon do -- сюда ещё падает кусок дома: куча легла бы над пустотой
		if x > o.at.X - R and z > o.at.Z - R and x < o.at.X + o.size.X + R and z < o.at.Z + o.size.Z + R then return false end
	end
	local low: { Obj } = {}
	for _, id in grid:near(x - R, z - R, x + R, z + R) do
		local o = objs[id]
		if not o then continue end
		local lx, lz = x - o.at.X, z - o.at.Z
		if lx < -R or lz < -R or lx > o.size.X + R or lz > o.size.Z + R or o.at.Y > g + World.LOW then continue end
		if o.size.Y > World.LOW and Vox.tall(body(o), lx, lz, R, g - o.at.Y + World.LOW) then
			if lx > -2 and lz > -2 and lx < o.size.X + 2 and lz < o.size.Z + 2 then return false end -- взрыв в самом доме
		else table.insert(low, o) end
	end
	if not World.crater(x, z, r, d) then return false end
	for _, o in low do strike(o, Vector3.new(x - o.at.X, g - o.at.Y, z - o.at.Z), math.max(r * 0.8, 1), true, R) end
	return true
end

-- удар по миру в точке pos (стады), радиус r. burn: взрыв с огнём
function World.blast(pos: Vector3, r: number, burn: boolean, skip: number?): number
	if pos ~= pos or r ~= r or r <= 0 then return 0 end
	r = math.min(r, 40)
	burn = burn == true
	local total = 0
	local R = r * 2
	if burn then Op:FireAllClients({ 0, "x", pos, r }) end -- вспышка, её в снимок не пишем
	if burn and r >= 3 and math.abs(pos.Y - Ground.height(pos.X, pos.Z)) < r * 0.9 then World.pit(pos.X, pos.Z, r * 1.25, math.min(r * 0.5, 9)) end -- взрыв у самой земли
	for _, id in grid:near(pos.X - R, pos.Z - R, pos.X + R, pos.Z + R) do
		if id == skip then continue end
		local o = objs[id]
		if not o then continue end
		local l = pos - o.at
		if l.X < -R or l.Y < -R or l.Z < -R or l.X > o.size.X + R or l.Y > o.size.Y + R or l.Z > o.size.Z + R then continue end
		total += strike(o, l, r, burn)
	end
	return total + World.uproot(pos, r)
end

-- куча обломков там, где кусок упал. Так же считает и игрок (WorldSync)
function World.heap(at: Vector3, p: Vox.Piece, nid: number): (Vox.Body, Vector3)
	local heap, dx, dz = Vox.rubble(p, nid)
	local x, z = at.X + p.x + dx, at.Z + p.z + dz
	return heap, Vector3.new(x, math.floor(Ground.height(x + heap.nx / 2, z + heap.nz / 2)), z)
end

-- дом в эпицентре ядерного взрыва: одним махом до обгорелого фундамента, без десятков взрывов и обвалов
function World.raze(id: number, left: number) -- left: сколько стадов стены остаётся, 0: ничего (дом провалился в воронку)
	local o = objs[id]
	if not o then return end
	local b, seed = own(o), math.random(1, 1000000)
	if not Vox.raze(b, seed, left) then return end
	o.changed = true
	send({ 0, "z", id, seed, left })
	if b.n == 0 then drop(id) end
end

-- большая воронка (ядерная бомба). d < 0: засыпать такую же обратно
function World.crater(x: number, z: number, r: number, d: number): boolean
	if not Ground.dig(x, z, r, d) then return false end
	send({ 0, "h", x, z, r, d })
	return true
end
-- новый бой: дома, лес и земля снова целые. Зовёт LobbyRound, когда все вернулись в зал
World.Epoch = 0
function World.reset()
	World.Epoch += 1
	table.clear(soon) table.clear(treeHurt) table.clear(dead) table.clear(Props.Broken)
	Ground.heal()
	for id in table.clone(objs) do if id >= Map.FirstFree then drop(id) end end
	for _, it in Map.Items do
		local o = objs[it.id]
		if o and not o.changed then continue end
		if o then grid:remove(it.id) end
		place({ id = it.id, b = lazy(it), at = it.at, size = it.size, item = it, changed = false })
	end
	send({ 0, "r" })
end
-- лес в кольце от r0 до r1 вокруг точки ложится весь или частью (share). few: сколько стволов падает на глазах, остальные просто исчезают
function World.level(pos: Vector3, r0: number, r1: number, share: number, few: number)
	local keys = {}
	Props.each(pos.X - r1, pos.Z - r1, pos.X + r1, pos.Z + r1, function(p)
		local d = math.sqrt((p.x - pos.X) ^ 2 + (p.z - pos.Z) ^ 2)
		if d >= r0 and d < r1 and (share >= 1 or math.random() < share) then table.insert(keys, p.key) end
	end)
	for _, k in keys do Props.Broken[k] = true treeHurt[k] = nil end
	for i = 1, #keys, 300 do send({ 0, "t", table.move(keys, i, math.min(i + 299, #keys), 1, {}), pos, 9, few }) end
end

-- деревья и камни рядом со взрывом
function World.uproot(pos: Vector3, r: number): number
	local reach = r * 1.7 + 3
	local keys = {}
	Props.each(pos.X - reach, pos.Z - reach, pos.X + reach, pos.Z + reach, function(p)
		local k = Props.Kinds[p.kind]
		local d = math.sqrt((p.x - pos.X) ^ 2 + (p.z - pos.Z) ^ 2) - k.r * p.s
		if d > r * 1.7 or pos.Y > p.y + k.h * p.s + r or pos.Y < p.y - r then return end
		local h = (treeHurt[p.key] or 0) + r * r * (d < r and 1 or 0.4)
		if h >= math.min(k.hp, 34) * p.s then -- камень раскалывает и обычный снаряд
			treeHurt[p.key] = nil
			table.insert(keys, p.key)
		else treeHurt[p.key] = h end
	end)
	if #keys == 0 then return 0 end
	send({ 0, "t", keys, pos, r })
	for _, k in keys do Props.Broken[k] = true end
	return #keys
end

-- Техника валит дерево, которое стоит в точке, в сторону dir. Отдаёт толщину ствола в стадах, дерева нет: nil.
-- thick (можно не давать): толще этого ствол не валится, но толщина всё равно возвращается, чтобы БТР об него остановился.
function World.fell(pos: Vector3, dir: Vector3, thick: number?): number?
	local flat = Vector3.new(dir.X, 0, dir.Z)
	if pos ~= pos or flat ~= flat or flat.Magnitude < 1e-3 then return nil end
	local best, gap = nil, 4 -- не дальше 4 стадов от ствола
	Props.each(pos.X - 8, pos.Z - 8, pos.X + 8, pos.Z + 8, function(p)
		local k = Props.Kinds[p.kind]
		if k.mat ~= "wood" or pos.Y > p.y + k.h * p.s or pos.Y < p.y - 6 then return end
		local d = math.sqrt((p.x - pos.X) ^ 2 + (p.z - pos.Z) ^ 2) - k.r * p.s
		if d < gap then best, gap = p, d end
	end)
	if not best then return nil end
	local wide = Props.Kinds[best.kind].r * best.s * 2
	if thick and wide > thick then return wide end
	-- удар приходит с обратной стороны, поэтому у игроков дерево падает по ходу машины
	send({ 0, "t", { best.key }, Vector3.new(best.x, best.y, best.z) - flat.Unit * 4, 2 })
	Props.Broken[best.key] = true
	treeHurt[best.key] = nil
	return wide
end

-- ---------- пуля ----------
-- Отдаёт точку, номер тела (0 земля, -1 дерево или камень) и материал; ничего не встретила: nil
function World.ray(from: Vector3, dir: Vector3, dist: number): (Vector3?, number?, string?)
	if dir.Magnitude < 1e-6 or from ~= from or dir ~= dir then return nil end
	dir = dir.Unit
	local best, id, mat = dist, nil :: number?, nil :: string?
	-- земля: шаг тем крупнее, чем выше пуля над ней
	local t, prev = 0, 0
	while t < best do
		local p = from + dir * t
		local gap = p.Y - Ground.height(p.X, p.Z)
		if gap <= 0 then
			local free = -Ground.cave(p.X, p.Y, p.Z) -- в пещере: сколько до стены
			if free > 0 then
				prev = t
				t += math.clamp(free * 0.8, 0.7, 10)
				continue
			end
			local a, b = prev, t
			for _ = 1, 12 do
				local m = (a + b) / 2
				local q = from + dir * m
				if q.Y > Ground.height(q.X, q.Z) or Ground.cave(q.X, q.Y, q.Z) < 0 then a = m else b = m end
			end
			best, id, mat = b, 0, "ground"
			break
		end
		if gap > 420 and dir.Y >= 0 then break end
		prev = t
		t += math.clamp(gap * 0.4, 1.5, 48)
	end
	-- постройки и кучи
	local seen = {}
	Grid.walk(from.X, from.Z, dir.X, dir.Z, best, Grid.CELL, function(ix, iz, out)
		local bin = grid.bins[(ix + 1024) * 2048 + iz + 1024]
		if bin then
			for oid in bin do
				if seen[oid] then continue end
				seen[oid] = true
				local o = objs[oid]
				if not o then continue end
				local l = from - o.at
				-- сначала грубая коробка, чтобы не собирать дом зря
				local miss = false
				local a, c = 0, best
				for _, q in { { l.X, dir.X, o.size.X }, { l.Y, dir.Y, o.size.Y }, { l.Z, dir.Z, o.size.Z } } do
					if math.abs(q[2]) < 1e-9 then if q[1] < 0 or q[1] > q[3] then miss = true end
					else
						local u, w = -q[1] / q[2], (q[3] - q[1]) / q[2]
						a, c = math.max(a, math.min(u, w)), math.min(c, math.max(u, w))
					end
				end
				if miss or a > c then continue end
				local d, m = Vox.ray(body(o), l.X, l.Y, l.Z, dir.X, dir.Y, dir.Z, best)
				if d and d < best then best, id, mat = d, oid, Vox.Mat[m % 64].id end
			end
		end
		return best < out
	end)
	-- стволы деревьев и камни
	local flat = math.sqrt(dir.X * dir.X + dir.Z * dir.Z)
	if flat > 1e-4 then
		Grid.walk(from.X, from.Z, dir.X, dir.Z, best, Props.CELL, function(ix, iz, out)
			local p = Props.at(ix, iz)
			if p then
				local k = Props.Kinds[p.kind]
				local rx, rz = p.x - from.X, p.z - from.Z
				local along = (rx * dir.X + rz * dir.Z) / (flat * flat)
				local off = math.abs(rx * dir.Z - rz * dir.X) / flat
				local rad = k.r * p.s
				if off < rad and along > 0 then
					local d = along - math.sqrt(rad * rad - off * off) / flat
					local y = from.Y + dir.Y * d
					if d > 0 and d < best and y > p.y and y < p.y + k.h * p.s then best, id, mat = d, -1, k.mat end
				end
			end
			return best < out
		end)
	end
	if not id then return nil end
	return from + dir * best, id, mat
end

return World
