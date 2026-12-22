--!strict
-- Сервер хранит мир как данные и решает, что сломалось. Игрокам уходит короткая запись удара.
local RS = game:GetService("ReplicatedStorage")
local Vox = require(RS.Shared.Vox)
local Homes = require(RS.Shared.Homes)
local Map = require(RS.Shared.Map)
local World = { order = 10 }

export type Obj = { id: number, b: Vox.Body, at: Vector3, fresh: number }
local objs: { [number]: Obj } = {}
local nextId = Map.FirstFree
local log = {} -- записи ударов для тех, кто зашёл позже
local Op: RemoteEvent
local crush: (any, any) -> ()
World.Objs = objs
World.RUBBLE_MIN = 90
World.FALL = 1.5

function World.start()
	Op = Instance.new("RemoteEvent") Op.Name = "Op" Op.Parent = RS
	for _, it in Map.Items do objs[it.id] = { id = it.id, b = Homes.Kinds[it.kind](it.seed), at = it.at, fresh = 0 } end
	local get = Instance.new("RemoteFunction") get.Name = "GetLog" get.Parent = RS
	get.OnServerInvoke = function() return log end
end

-- тяжёлый кусок падает на соседей: забор, дом рядом. Бьёт туда, куда кренится.
function crush(o: Obj, p: Vox.Piece)
	local b = p.body
	local lean = Vector3.new(p.lean[1], 0, p.lean[2])
	if lean.Magnitude < 0.3 then return end
	local dir = lean.Unit
	local side = Vector3.new(-dir.Z, 0, dir.X)
	local foot = o.at + Vector3.new(p.x + b.nx / 2, 0, p.z + b.nz / 2)
	local half = math.abs(dir.X) * b.nx / 2 + math.abs(dir.Z) * b.nz / 2 -- до края дома в сторону падения
	local wide = math.abs(dir.Z) * b.nx / 2 + math.abs(dir.X) * b.nz / 2
	local own = o.id
	task.delay(World.FALL * 0.8, function()
		local r = math.clamp((b.n / 900) ^ 0.5 + 2, 4, 9)
		local reach = b.ny * lean.Magnitude * 0.85
		local steps = math.min(6, math.ceil(reach / (r * 1.1)))
		for k = 0, steps do
			local far = half + 2 + reach * k / math.max(steps, 1)
			for i = -1, 1 do
				local q = foot + dir * far + side * (wide * 0.7 * i)
				World.blast(q + Vector3.new(0, 5, 0), r, false, own) -- у земли: заборы, машины
				local hi = b.ny * 0.45 * (1 - k / (steps + 1))
				if hi > 5 + r then World.blast(q + Vector3.new(0, hi, 0), r, false, own) end -- выше: соседние дома
			end
			task.wait()
		end
	end)
end

-- удар по миру в точке pos (стады), радиус r
function World.blast(pos: Vector3, r: number, burn: boolean, skip: number?): number
	local total = 0
	local list = {}
	for id, o in objs do
		if id == skip then continue end
		local l = pos - o.at
		local R = r * 2
		if l.X > -R and l.Y > -R and l.Z > -R and l.X < o.b.nx + R and l.Y < o.b.ny + R and l.Z < o.b.nz + R then table.insert(list, id) end
	end
	table.sort(list)
	for _, id in list do
		local o = objs[id]
		if not o then continue end
		local l = pos - o.at
		local seed = math.random(1, 1000000)
		local h = Vox.blast(o.b, l.X, l.Y, l.Z, r, seed, burn)
		if not h then continue end
		total += h.n
		local base = nextId
		if h.n > 0 then
			for _, p in Vox.collapse(o.b, h.y0, h.y1) do
				if p.body.n >= World.RUBBLE_MIN then
					local nid = nextId
					nextId += 1
					local heap, dx, dz = Vox.rubble(p, nid)
					local at = Vector3.new(o.at.X + p.x + dx, 0, o.at.Z + p.z + dz)
					if p.body.n > 1500 then crush(o, p) end
					task.delay(World.FALL, function() if heap.n > 0 then objs[nid] = { id = nid, b = heap, at = at, fresh = 0 } end end)
				end
			end
		end
		local rec = { id, l.X, l.Y, l.Z, r, seed, burn, base, #log + 1 }
		table.insert(log, rec)
		Op:FireAllClients(rec)
		if o.b.n == 0 then objs[id] = nil end
	end
	return total
end

return World
