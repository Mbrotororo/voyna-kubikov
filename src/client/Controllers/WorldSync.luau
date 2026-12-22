--!strict
-- Мир у игрока: строит дома из данных и повторяет удары, которые прислал сервер.
local RS = game:GetService("ReplicatedStorage")
local Vox = require(RS.Shared.Vox)
local Homes = require(RS.Shared.Homes)
local Map = require(RS.Shared.Map)
local View = require(script.Parent:WaitForChild("VoxView"))
local Fall = require(script.Parent:WaitForChild("Fall"))
local Sync = { order = 10 }
local RUBBLE_MIN, FALL = 90, 1.5

-- ---------- удары с сервера ----------
local waiting: { [number]: () -> () } = {}
local seq = 0
local function apply(rec: { any }, quiet: boolean)
	local id, x, y, z, r, seed, burn, base, k = table.unpack(rec)
	if k <= seq then return end
	seq = k
	if waiting[id] then waiting[id]() end
	local o = View.Objs[id]
	if not o then return end
	local h = Vox.blast(o.b, x, y, z, r, seed, burn)
	if not h then return end
	local x0, y0, z0, x1, y1, z1 = h.x0, h.y0, h.z0, h.x1, h.y1, h.z1
	if h.n > 0 then
		local pos = o.at + Vector3.new(x, y, z)
		if not quiet then Fall.spray(o, pos, h, r, burn) end
		for _, p in Vox.collapse(o.b, h.y0, h.y1) do
			x0, y0, z0 = math.min(x0, p.x), math.min(y0, p.y), math.min(z0, p.z)
			x1, y1, z1 = math.max(x1, p.x + p.body.nx), math.max(y1, p.y + p.body.ny), math.max(z1, p.z + p.body.nz)
			if not quiet then Fall.piece(o, p) end
			if p.body.n >= RUBBLE_MIN then
				local nid = base
				base += 1
				local heap, dx, dz = Vox.rubble(p, nid)
				local at = Vector3.new(o.at.X + p.x + dx, 0, o.at.Z + p.z + dz)
				local look = o.look
				local function put()
					if not waiting[nid] then return end
					waiting[nid] = nil
					if heap.n > 0 then local n = View.add(nid, Vox.new(1, 1, 1), at, 1) n.b = heap n.look = look View.dirty(n, 0, 0, 0, heap.nx, heap.ny, heap.nz) end
				end
				waiting[nid] = put
				if quiet then put() else task.delay(FALL, put) end
			end
		end
	end
	View.dirty(o, x0, y0, z0, x1, y1, z1)
	if o.b.n == 0 then View.remove(id) end
end

function Sync.start()
	for _, it in Map.Items do View.add(it.id, Homes.Kinds[it.kind](it.seed), it.at, it.seed) end
	for _, rec in RS:WaitForChild("GetLog"):InvokeServer() do apply(rec, true) end
	RS:WaitForChild("Op").OnClientEvent:Connect(function(rec) apply(rec, false) end)
end

return Sync
