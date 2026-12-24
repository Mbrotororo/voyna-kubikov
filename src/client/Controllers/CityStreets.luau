--!native
-- Улицы и дворы мегаполиса (карта city). Издалека каждая плитка это один прямоугольник со снимком сверху, рядом подробная сетка с бордюрами и люками.
-- В воронке плитка вырезана по стадам, и сквозь дыру видно настоящую землю (MapLand). Под ногами у бойца невидимые плиты.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Ground = require(RS.Shared.Ground)
local Map = require(RS.Shared.Map)
local MH = require(RS.Shared.MapHomes)
local City = require(RS.Shared.City)
local CG = require(RS.Shared.CityGrid)
local Mesh = require(script.Parent:WaitForChild("MapMesh")) :: any
local Land = require(script.Parent:WaitForChild("MapLand")) :: any
local S = { order = 11 }

local V = Vector3.new
local min, max, floor, ceil, abs = math.min, math.max, math.floor, math.ceil, math.abs
local NEAR, HURT, FEET = 330, 1100, 100 -- до скольких стадов плитка подробная, пробитая подробная, до скольких под ней стоят плиты для ног
type Tile = { kind: string, name: string, rot: number, x: number, z: number, w: number, d: number, W: number, D: number, y: number, cf: CFrame, far: { BasePart }, near: { BasePart }, lod: number, holes: number, redo: boolean, feet: { BasePart }? }
local all: { Tile } = {}
local at: { [number]: Tile } = {} -- полосы px * 128 + pz
local home: Folder, distant: Folder
local t0 = 0
local function breathe() if os.clock() - t0 > 0.003 then Run.Heartbeat:Wait() t0 = os.clock() end end

local function strip(l: { BasePart }) for _, p in l do Mesh.toss(p) end table.clear(l) end

-- какие стады плитки снесло. Сетка запечена кусками по 64 стада
local SIDE, PAD = 64, 2
local function scar(t: Tile, cx: number, cz: number): any
	local NX, NZ = SIDE + PAD * 2, SIDE + PAD * 2
	local near = buffer.create(NX * NZ)
	local any = false
	local x0, z0 = cx * SIDE - PAD, cz * SIDE - PAD
	for j = 0, NZ - 1 do
		for i = 0, NX - 1 do
			local p = t.cf * V(x0 + i + 0.5, 0, z0 + j + 0.5)
			local base = CG.height(p.X, p.Z)
			if base and abs(Ground.height(p.X, p.Z) - base) > 0.3 then buffer.writeu8(near, i + NX * j, 1) any = true end
		end
	end
	if not any then return nil end
	return { near = near, base = -x0 - NX * z0, kx = 1, ky = 0, kz = NX, x0 = x0, x1 = x0 + NX - 1, y0 = -30, y1 = 60, z0 = z0, z1 = z0 + NZ - 1 }
end

-- подробная плитка
local function detail(t: Tile, out: { BasePart }, f: Instance)
	if t.holes == 0 then Mesh.put(Mesh.whole(t.name, false, breathe, true), t.cf, 1, f, out, false) return end
	local bits = Mesh.cells(t.name, breathe)
	if not bits then return end
	for cz = 0, (t.D - 1) // SIDE do
		for cx = 0, (t.W - 1) // SIDE do
			local key = cx + 64 * cz
			local h = scar(t, cx, cz)
			breathe()
			local cut = h and Mesh.carve(t.name, key, h, breathe)
			if cut then Mesh.set(cut, t.cf, f, out) for _, b in cut do b.p.CastShadow = false end
			else Mesh.put(bits[key], t.cf, 1, f, out, false) end
			breathe()
		end
	end
end
local function build(t: Tile, lod: number)
	t.redo = false
	local out: { BasePart } = {}
	if lod == 1 then
		local f = Instance.new("Folder")
		detail(t, out, f)
		if #out == 0 then return end
		for _, p in f:GetChildren() do p.Parent = home end
		f:Destroy()
	end
	strip(t.near)
	t.near = out
	for _, p in t.far do p.Parent = lod ~= 1 and distant or nil end
	t.lod = lod
end

-- плиты под ногами: рельеф Roblox чуть ниже улицы и скругляет бордюры
local function slabs(t: Tile)
	local out = {}
	local function lay(x0: number, z0: number, x1: number, z1: number, y: number) -- в стадах от угла плитки на карте
		local n, k = max(1, ceil((x1 - x0) / 92)), max(1, ceil((z1 - z0) / 92))
		for i = 0, n - 1 do
			for j = 0, k - 1 do
				local a, b, c, d = t.x + x0 + (x1 - x0) * i / n, t.z + z0 + (z1 - z0) * j / k, (x1 - x0) / n, (z1 - z0) / k
				local ok = true
				if t.holes > 0 then
					for _, h in Ground.Holes do if h[1] + h[3] * 1.5 > a and h[1] - h[3] * 1.5 < a + c and h[2] + h[3] * 1.5 > b and h[2] - h[3] * 1.5 < b + d then ok = false break end end
				end
				if not ok then continue end
				local p = Instance.new("Part")
				p.Anchored, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency = true, false, false, false, 1
				p.Size, p.Position = V(c, 1, d), V(a + c / 2, y - 0.5, b + d / 2)
				p.Parent = home
				table.insert(out, p)
			end
		end
	end
	t.feet = out
	if t.y < 40 then return end -- река
	local up, y = CG.WALK, CG.Y
	if t.w == 368 and t.d == 368 then lay(0, 0, t.w, t.d, up) return end
	if t.w ~= 368 and t.d ~= 368 then -- перекрёсток: дорога и четыре угла тротуаров
		lay(0, 0, t.w, t.d, y)
		for _, a in { 0, t.w - 12 } do for _, b in { 0, t.d - 12 } do lay(a, b, a + 12, b + 12, up) end end
		return
	end
	local along = t.w == 368
	local w = along and t.d or t.w
	local function band(a: number, b: number, h: number) if along then lay(0, a, 368, b, h) else lay(a, 0, b, 368, h) end end
	band(0, 12, up) band(w - 12, w, up)
	if w == 128 then band(12, 54, y) band(54, 74, up) band(74, 116, y) else band(12, w - 12, y) end
end
local function bare(t: Tile) if t.feet then for _, p in t.feet do p:Destroy() end t.feet = nil end end

-- земля изменилась: воронка или её засыпали
function S.dug(x: number, z: number, r: number)
	for _, t in all do
		if x + r < t.x or x - r > t.x + t.w or z + r < t.z or z - r > t.z + t.d then continue end
		t.holes = 0
		for _, h in Ground.Holes do if h[1] + h[3] * 1.5 > t.x and h[1] - h[3] * 1.5 < t.x + t.w and h[2] + h[3] * 1.5 > t.z and h[2] - h[3] * 1.5 < t.z + t.d then t.holes += 1 end end
		t.redo = true
		bare(t)
	end
end
function S.reset() for _, t in all do if t.holes > 0 then t.holes = 0 t.redo = true bare(t) end end end

local function gap(t: Tile, eye: Vector3): number
	local dx, dz = max(t.x - eye.X, 0, eye.X - t.x - t.w), max(t.z - eye.Z, 0, eye.Z - t.z - t.d)
	local dy = max(eye.Y - CG.WALK - 40, 0)
	return math.sqrt(dx * dx + dz * dz + dy * dy)
end

function S.start()
	Map.ready()
	if Map.kind ~= "city" then return end
	home = Instance.new("Folder") home.Name = "Улицы" home.Parent = workspace:WaitForChild("Карта")
	distant = Instance.new("Folder") distant.Name = "Улицы вдали" distant.Parent = home
	for _, q in City.Tiles do
		local size = MH.Size[q.kind]
		if not size then continue end
		local r, W, D = q.rot, size.X, size.Z
		local y = CG.Y - (MH.Flat[q.kind] or 1)
		local cf = CFrame.new(q.x, y, q.z) * CFrame.new(r == 1 and D or r == 2 and W or 0, 0, r == 2 and D or r == 3 and W or 0) * CFrame.Angles(0, -r * math.pi / 2, 0)
		local t: Tile = { kind = q.kind, name = MH.name(q.kind, q.var % MH.Count[q.kind], false), rot = r, x = q.x, z = q.z, w = r % 2 == 1 and D or W, d = r % 2 == 1 and W or D, W = W, D = D, y = y, cf = cf, far = {}, near = {}, lod = 0, holes = 0, redo = false, feet = nil }
		table.insert(all, t)
		local px, pz = CG.part(q.x + 1), CG.part(q.z + 1)
		at[px * 128 + pz] = t
	end
	S.all = all
	local dug = Land.dug
	Land.dug = function(x, z, r, filled) dug(x, z, r, filled) S.dug(x, z, r) end
	local reset = Land.reset
	Land.reset = function() reset() S.reset() end
	-- сначала вся карта снимками сверху
	task.spawn(function()
		local eye = workspace.CurrentCamera.CFrame.Position
		local list = table.clone(all)
		table.sort(list, function(a, b) return gap(a, eye) < gap(b, eye) end)
		t0 = os.clock()
		for _, t in list do
			local bits = Mesh.whole(t.name, true, breathe, true)
			if bits then Mesh.put(bits, t.cf, 1, t.lod ~= 1 and distant or nil, t.far, false) if t.lod == 0 then t.lod = 2 end end
			breathe()
		end
		workspace:SetAttribute("streets", true)
	end)
	task.spawn(function()
		local close: { [Tile]: boolean } = {} -- кто сейчас подробный
		while true do
			local cam = workspace.CurrentCamera
			local eye, look = Land.look or cam.CFrame.Position, cam.CFrame.LookVector
			local zoom = math.tan(math.rad(cam.FieldOfView / 2)) / math.tan(math.rad(35))
			local R = zoom < 0.75 and min(NEAR / zoom, 2600) or HURT
			local best, score, lod = nil :: Tile?, math.huge, 1
			for px = max(0, (CG.part(eye.X - R))), min(72, (CG.part(eye.X + R))) do
				for pz = max(0, (CG.part(eye.Z - R))), min(72, (CG.part(eye.Z + R))) do
					local t = at[px * 128 + pz]
					if not t or t.lod == 0 then continue end
					local d = gap(t, eye)
					if zoom < 0.75 and d > 60 and (V(t.x + t.w / 2, CG.Y, t.z + t.d / 2) - eye).Unit:Dot(look) > 0.96 then d *= zoom end
					local edge = (t.holes > 0 and HURT or NEAR) * (t.lod == 1 and 1.12 or 1)
					local want = d < edge and 1 or 2
					if (want ~= t.lod or t.redo and want == 1) and d < score then best, score, lod = t, d, want end
				end
			end
			for t in close do if t ~= best and gap(t, eye) > R * 1.2 then best, score, lod = t, 0, 2 break end end
			t0 = os.clock()
			if best then
				local ok, e = pcall(build, best, lod)
				if not ok then warn("[CityStreets] " .. best.name .. " " .. tostring(e)) best.redo = false task.wait(0.5) end
				close[best] = best.lod == 1 or nil
				if os.clock() - t0 > 0.002 then Run.Heartbeat:Wait() end
			else S.Idle = true task.wait(0.15) end
		end
	end)
	-- плиты под ногами
	task.spawn(function()
		local have: { [Tile]: boolean } = {}
		while true do
			local ch = me.Character
			local root = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
			if root then
				local p = root.Position + root.AssemblyLinearVelocity * 0.3
				for t in have do if not t.feet then have[t] = nil elseif gap(t, p) > FEET * 1.5 then bare(t) have[t] = nil end end
				for px = max(0, (CG.part(p.X - FEET))), min(72, (CG.part(p.X + FEET))) do
					for pz = max(0, (CG.part(p.Z - FEET))), min(72, (CG.part(p.Z + FEET))) do
						local t = at[px * 128 + pz]
						if t and not t.feet and gap(t, p) < FEET then slabs(t) have[t] = true end
					end
				end
			end
			task.wait(0.2)
		end
	end)
end
return S
