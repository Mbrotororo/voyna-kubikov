-- Мир у игрока: заводит постройки карты и повторяет удары, которые прислал сервер.
local RS = game:GetService("ReplicatedStorage")
local Vox = require(RS.Shared.Vox)
local Homes = require(RS.Shared.MapHomes)
local Map = require(RS.Shared.Map)
local Ground = require(RS.Shared.Ground)
local Props = require(RS.Shared.MapProps)
local View = require(script.Parent:WaitForChild("VoxView")) :: any
local Fall = require(script.Parent:WaitForChild("Fall")) :: any
local Land = require(script.Parent:WaitForChild("MapLand")) :: any
local Sync = { order = 10 }
local RUBBLE_MIN, FALL = 90, 1.5

local waiting: { [number]: () -> () } = {}
local seq = 0
local ops = {}
local line: { any } = {} -- удары, которые ждут своей очереди

local function pile(id: number, b: Vox.Body, at: Vector3, look)
	local o = View.add(id, function() return b end, at, Vector3.new(b.nx, b.ny, b.nz))
	if look then o.look = look end
	o.b = b
	o.changed = true
	Fall.cover(o) -- кубики, что лежали на этом месте, ложатся на кучу
end

-- тело постройки карты. В городе у одинаковых домов оно общее (Homes.body)
local function maker(it: Map.Item): () -> Vox.Body
	return function() return (Homes.City and Homes.body or Homes.make)(it.kind, it.var, it.rot, Map.white) end
end
-- тело, которое можно ломать: общее сначала становится своим. Второе число: что было, если удар прошёл мимо
local function own(o): (Vox.Body, Vox.Body)
	View.wake(o) -- в городе далёкие дома спят
	local b = View.body(o)
	if (b :: any).shared then o.b = Vox.own(b) end
	return o.b, b
end

-- удар по телу
function ops.b(rec)
	local _, _, id, x, y, z, r, seed, burn, base, lim, pit = table.unpack(rec) -- pit: под телом выкопали воронку такого радиуса
	if waiting[id] then waiting[id]() end
	local o = View.Objs[id]
	if not o then return end
	local b, was = own(o)
	local h = if pit then Vox.scoop(b, x, z, pit, seed) else Vox.blast(b, x, y, z, r, seed, burn)
	if not h then o.b = was return end
	o.changed = true
	local x0, y0, z0, x1, y1, z1 = h.x0, h.y0, h.z0, h.x1, h.y1, h.z1
	local pos = o.at + Vector3.new(x, y, z)
	local left = 1
	local function done() -- дом перерисовывается, когда готовы все падающие глыбы: ничего не мигает
		left -= 1
		if left > 0 then return end
		View.dirty(o, x0, y0, z0, x1, y1, z1)
		if b.n == 0 then View.remove(id) end
	end
	if h.n > 0 then
		Fall.spray(o, pos, h, r, burn)
		for _, p in Vox.collapse(b, h.lo, h.hi, lim, h) do
			x0, y0, z0 = math.min(x0, p.x), math.min(y0, p.y), math.min(z0, p.z)
			x1, y1, z1 = math.max(x1, p.x + p.body.nx), math.max(y1, p.y + p.body.ny), math.max(z1, p.z + p.body.nz)
			if p.body.n >= RUBBLE_MIN then
				local nid = base
				base += 1
				local heap, dx, dz = Vox.rubble(p, nid)
				local hx, hz = o.at.X + p.x + dx, o.at.Z + p.z + dz
				local at = Vector3.new(hx, math.floor(Ground.height(hx + heap.nx / 2, hz + heap.nz / 2)), hz)
				waiting[nid] = function()
					if not waiting[nid] then return end
					waiting[nid] = nil
					if heap.n > 0 then pile(nid, heap, at, o.look) end
				end
				task.delay(FALL, function() if waiting[nid] then waiting[nid]() end end)
			end
			left += 1
			Fall.piece(o, p, pos, r, done)
		end
	end
	done()
end

-- дом снесён ядерным взрывом до фундамента. Обломки летят не больше чем от трёх домов за кадр
local razed, razeT = 0, 0
function ops.z(rec)
	local _, _, id, seed, left = table.unpack(rec)
	if waiting[id] then waiting[id]() end
	local o = View.Objs[id]
	if not o then return end
	local b, was = own(o)
	local h = Vox.raze(b, seed, left)
	if not h then o.b = was return end
	o.changed = true
	if os.clock() - razeT > 0.1 then razed, razeT = 0, os.clock() end
	razed += 1
	if razed <= 3 then Fall.spray(o, o.at + o.size / 2, h, 12, true) end
	View.dirty(o, 0, 0, 0, h.x1, h.y1, h.z1)
	if View.body(o).n == 0 then View.remove(id) end
end

-- деревья и камни
function ops.t(rec)
	local _, _, keys, pos, r, few = table.unpack(rec)
	for i, k in keys do
		local p = Props.fromKey(k)
		Props.Broken[k] = true
		Land.fell(k)
		if p and (not few or i <= few) then Fall.tree(p, pos, r) end -- few: ядерная волна кладёт лес сотнями, на глазах падают первые
	end
end

-- воронка
function ops.h(rec)
	local _, _, x, z, r, d = table.unpack(rec)
	if d > 0 then Fall.soil(x, z, r) end
	if Ground.dig(x, z, r, d) then
		Land.dug(x, z, r * 1.5, d < 0)
		if d > 0 then Fall.toss(Vector3.new(x, Ground.height(x, z), z), r) end
	end
	if r > 100 and d > 0 then Land.burn(x, z, r * 4.2) end -- воронка от ядерной: леса вокруг нет
end

-- новый бой: всё снова целое
function ops.r()
	table.clear(waiting) table.clear(Props.Broken)
	Ground.heal()
	for id in table.clone(View.Objs) do if id >= Map.FirstFree then View.remove(id) end end
	for _, it in Map.Items do
		local o = View.Objs[it.id]
		if o and not o.changed then continue end
		if o then View.remove(it.id) end
		View.add(it.id, maker(it), it.at, it.size, Homes.name(it.kind, it.var, Map.white), it.rot)
	end
	Land.reset()
end

-- вспышка
function ops.x(rec) Fall.boom(rec[3], rec[4]) end

function Sync.start()
	Map.ready()
	for _, it in Map.Items do
		View.add(it.id, maker(it), it.at, it.size, Homes.name(it.kind, it.var, Map.white), it.rot)
	end
	task.spawn(function()
		local get = RS:WaitForChild("GetWorld") :: RemoteFunction
		local s
		repeat s = get:InvokeServer() if not s then task.wait(5.5) end until s
		seq = s.k
		for _, c in s.holes do if Ground.dig(c[1], c[2], c[3], c[4]) then Land.dug(c[1], c[2], c[3] * 1.5, c[4] < 0) if c[3] > 100 and c[4] > 0 then Land.burn(c[1], c[2], c[3] * 4.2) end end end
		for _, k in s.props do Props.Broken[k] = true Land.fell(k) end
		for _, id in s.dead do View.remove(id) end
		for _, q in s.items do
			local id, at, nx, ny, nz, buf = table.unpack(q)
			local b = Vox.unpack(nx, ny, nz, buf)
			local o = View.Objs[id]
			if o then local w: any, c: any = View.body(o), b c.hard, c.src = w.hard, w.src or w.shared and w or nil o.b = c o.changed = true View.dirty(o, 0, 0, 0, nx, ny, nz)
			else pile(id, b, at) end
		end
		RS:WaitForChild("Op").OnClientEvent:Connect(function(rec)
			if rec[1] ~= 0 then
				if rec[1] <= seq then return end
				seq = rec[1]
			end
			-- вспышка сразу, а разрушения по очереди: много взрывов в один миг не должны дёргать кадр
			if rec[2] == "x" then ops.x(rec) return end
			table.insert(line, rec)
		end)
		local Run = game:GetService("RunService")
		while true do
			local t0, i = os.clock(), 0
			while i < #line and (i == 0 or os.clock() - t0 < 0.006) do
				i += 1
				local f = ops[line[i][2]]
				if f then
					local ok, err = pcall(f, line[i])
					if not ok then warn(err) end
				end
			end
			if i > 0 then table.move(line, i + 1, #line + i, 1) end
			Run.Heartbeat:Wait()
		end
	end)
end

return Sync
