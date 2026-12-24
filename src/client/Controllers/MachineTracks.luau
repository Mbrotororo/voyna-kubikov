--!strict
-- Гусеницы крутятся. Рядом с камерой вместо цельной ленты стоят отдельные траки, они бегут вокруг катков вперёд и назад, левая и правая сами по себе.
-- Вдали остаётся лента одним куском. Путь и модель трака: Links.luau (пишет tools/machines/links_data.py).
local RS = game:GetService("ReplicatedStorage")
local Links = require(RS.Shared.Links) :: any
local Paint = require(script.Parent.MachinePaint) :: any
local Tracks = {}
local FINE = 16 -- положений между двумя соседними траками
local NEAR, FAR, MOST = 260, 320, 6 -- стадов до камеры: включить, выключить; сколько машин сразу, кроме своей
type Way = { n: number, pit: number, x: number, at: { CFrame } }
local ways: { [string]: Way } = {}

local function way(id: string): Way
	if ways[id] then return ways[id] end
	local q = Links[id]
	local p, n = q.path, #q.path / 3
	local mid = CFrame.new(q.mid[1], q.mid[2], q.mid[3])
	local at, steps = {}, {}
	for i = 0, n - 1 do
		local a, b = i * 3, (i + 1) % n * 3
		local da = (p[b + 3] - p[a + 3] + math.pi) % (2 * math.pi) - math.pi
		table.insert(steps, math.sqrt((p[b + 1] - p[a + 1]) ^ 2 + (p[b + 2] - p[a + 2]) ^ 2))
		for k = 0, FINE - 1 do
			local f = k / FINE
			table.insert(at, CFrame.new(0, p[a + 2] + (p[b + 2] - p[a + 2]) * f, p[a + 1] + (p[b + 1] - p[a + 1]) * f) * CFrame.Angles(p[a + 3] + da * f, 0, 0) * mid)
		end
	end
	table.sort(steps)
	ways[id] = { n = n, pit = steps[n // 2], x = q.x, at = at }
	return ways[id]
end

-- лента одной стороны: деталь модели или nil, когда её разворотило на кубики
local function belt(v: any, key: string): BasePart?
	for it, e in v.parts.hull do if it.k == "mesh" and string.sub(it.n, 1, 4) == "trk" .. key and e.p.Parent then return e.p end end
	return nil
end
function Tracks.can(v: any): boolean return v.spec.art ~= nil and Links[v.spec.art] ~= nil and (RS :: any).MachineArt[v.spec.art]:FindFirstChild("link") ~= nil end

function Tracks.on(v: any)
	if v.links or not Tracks.can(v) then return end
	local w = way(v.spec.art)
	local src = (RS :: any).MachineArt[v.spec.art].link
	local set = { way = w, L = nil :: any, R = nil :: any }
	for _, key in { "L", "R" } do
		local b = belt(v, key)
		if not b then continue end
		local list = table.create(w.n)
		local cut = v.cut and v.cut[key]
		for i = 1, w.n do
			local p = src:Clone()
			Paint.on(p, v.spec.art)
			p.Transparency, p.CastShadow = cut and 1 or 0, i % 2 == 0 and not cut
			list[i] = p
		end
		set[key] = { parts = list, belt = b, x = key == "L" and -w.x or w.x }
		b.Transparency = 1
	end
	v.links = set
	local ps, cs = {}, {}
	Tracks.add(v, v.cf * CFrame.new(v.spec.parts[1].pivot * v.spec.cell), ps, cs)
	workspace:BulkMoveTo(ps, cs, Enum.BulkMoveMode.FireCFrameChanged)
	for _, key in { "L", "R" } do if set[key] then for _, p in set[key].parts do p.Parent = v.folders.hull end end end
end
function Tracks.off(v: any)
	local set = v.links
	if not set then return end
	v.links = nil
	for _, key in { "L", "R" } do
		local s = set[key]
		if s then for _, p in s.parts do p:Destroy() end if s.belt.Parent then s.belt.Transparency = v.cut and v.cut[key] and 1 or 0 end end
	end
end
-- гусеницу сбили или починили
function Tracks.cut(v: any, key: string, gone: boolean)
	v.cut = v.cut or {} v.cut[key] = gone
	local s = v.links and v.links[key]
	if not s then return end
	for i, p in s.parts do p.Transparency = gone and 1 or 0 p.CastShadow = not gone and i % 2 == 0 end
	s.belt.Transparency = 1
end
-- дописать траки в общий список передвижения; base: где стоит корпус
function Tracks.add(v: any, base: CFrame, parts: { BasePart }, cfs: { CFrame })
	local set = v.links
	local w: Way = set.way
	local home = base * CFrame.new(-v.spec.parts[1].pivot * v.spec.cell)
	local all = w.n * FINE
	for i, key in { "L", "R" } do
		local s = set[key]
		if not s then continue end
		if not s.belt.Parent then for _, p in s.parts do p:Destroy() end set[key] = nil continue end -- бок разворотило
		if v.cut and v.cut[key] then continue end
		local at = home * CFrame.new(s.x, 0, 0)
		local go = math.floor(v.roll[i] / w.pit * FINE + 0.5)
		for k, p in s.parts do table.insert(parts, p) table.insert(cfs, at * w.at[(k * FINE + go) % all + 1]) end
	end
end

-- d: сколько лента прошла за кадр. Быстрее трети трака за кадр глаз видит стоящую или едущую назад ленту, поэтому на большой скорости она бежит чуть медленнее земли
function Tracks.slow(v: any, d: number): number
	if not v.links then return d end
	local most = v.links.way.pit * 0.34
	return math.clamp(d, -most, most)
end

local wait_ = 0
-- кому сейчас нужны отдельные траки: своей машине и ближайшим; за кадр включаем одну
function Tracks.pick(all: { [any]: any }, own: any, eye: Vector3, zoom: number, dt: number)
	wait_ -= dt
	if wait_ > 0 then return end
	wait_ = 0.15
	local list = {}
	for _, m in all do
		if m.c.kind ~= "tank" or not m.spec.art then continue end
		local d = m == own and 0 or (m.cf.Position - eye).Magnitude * zoom
		if m.dead or m.lost or d > (m.view.links and FAR or NEAR) then Tracks.off(m.view) else table.insert(list, { m = m, d = d }) end
	end
	table.sort(list, function(a, b) return a.d < b.d end)
	local new = false
	for i, q in list do
		if i > MOST + 1 then Tracks.off(q.m.view) elseif not q.m.view.links and not new and Tracks.can(q.m.view) then new = true Tracks.on(q.m.view) end
	end
end
return Tracks
