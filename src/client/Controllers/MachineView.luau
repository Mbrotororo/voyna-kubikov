--!strict
-- Показывает машину или оружие: каждая часть (корпус, башня, пушка) поворачивается вокруг своей оси.
-- Целая вещь гладкая, кубики видны только в пробоинах (MachineSkin).
local Skin = require(script.Parent:WaitForChild("MachineSkin")) :: any
local Paint = require(script.Parent:WaitForChild("MachinePaint")) :: any
local RS = game:GetService("ReplicatedStorage")
local Fx = (require(RS.Shared.GunParts) :: any).fx
local View = {}

local Tracks = require(script.Parent.MachineTracks) :: any
local BLACK = Color3.fromRGB(20, 18, 16)
local HALF = math.pi / 2
local TURN = { CFrame.new(), CFrame.Angles(0, 0, HALF), CFrame.Angles(0, HALF, 0) }

export type Machine = { model: Model, spec: any, cf: CFrame, turn: { [string]: CFrame }, skins: { [string]: any }, folders: { [string]: Folder }, parts: { [string]: { [any]: { p: BasePart, o: CFrame, s: any? } } }, count: number, roll: { number }, steer: number, rotor: number, fan: number, dents: number }

-- один блок, скос или круг
local function make(m: Machine, pt: any, it: any)
	local s = m.spec.cell
	if it.k == "mesh" then
		local src = (RS :: any).MachineArt[it.src or m.spec.art][it.n]
		local p = src:Clone()
		if it.size then p.Size *= it.size end
		Paint.on(p, it.src or m.spec.art)
		m.parts[pt.name][it] = { p = p, o = it.o, s = it.spin }
		m.count += 1
		return p
	end
	if it.k == "plug" then
		local p: any = Instance.new(it.wedge and "WedgePart" or "Part")
		if it.glass then p.Size, p.Color, p.Material, p.Reflectance = it.size, Color3.fromRGB(14, 26, 40), Enum.Material.SmoothPlastic, 0.05
		else p.Shape = Enum.PartType.Cylinder p.Size = it.size p.Color = BLACK p.Material = Enum.Material.Metal end
		p.Anchored = true p.CanTouch = false p.CanCollide = false p.CanQuery = false p.CastShadow = false
		m.parts[pt.name][it] = { p = p, o = it.o }
		return p
	end
	local k = m.spec.pal[it.m % 64] or m.spec.pal[63]
	local lo, hi = Vector3.new(it.x0, it.y0, it.z0), Vector3.new(it.x1, it.y1, it.z1)
	local at = CFrame.new((pt.at + (lo + hi) / 2 - pt.pivot) * s)
	local size = (hi - lo) * s
	local p: BasePart
	if it.k == "wedge" then
		p = Instance.new("WedgePart")
		local U = it.a == 1 and Vector3.zAxis or Vector3.xAxis
		local V = it.a == 3 and Vector3.yAxis or it.a == 1 and Vector3.yAxis or Vector3.zAxis
		local Z, Y = U * it.su, V * it.sv
		local X = Y:Cross(Z)
		size = Vector3.new(math.abs(size:Dot(X)), math.abs(size:Dot(Y)), math.abs(size:Dot(Z)))
		at *= CFrame.fromMatrix(Vector3.zero, X, Y, Z)
	else
		local q = Instance.new("Part")
		if it.k == "cyl" then
			q.Shape = Enum.PartType.Cylinder
			local len = it.a == 1 and size.X or it.a == 2 and size.Y or size.Z
			size = Vector3.new(len, it.r * 2 * s, it.r * 2 * s)
			at *= TURN[it.a]
		end
		p = q
	end
	p.Anchored = true p.CanTouch = false p.CanCollide = false p.CanQuery = false
	p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = size
	p.Color = it.m >= 64 and k.c:Lerp(BLACK, 0.62) or k.c
	p.Material = k.m or Enum.Material.SmoothPlastic
	if it.raw and not k.m then p.MaterialVariant = s > 0.3 and "Cube10" or "Cube3" end
	p.Transparency = k.t or 0
	p.Reflectance = k.r or 0
	m.parts[pt.name][it] = { p = p, o = at }
	m.count += 1
	return p
end

function View.build(spec: any): Machine
	local model = Instance.new("Model")
	model.Name = spec.id
	local m: Machine = { model = model, spec = spec, cf = CFrame.new(), turn = {}, skins = {}, folders = {}, parts = {}, count = 0, roll = { 0, 0 }, steer = 0, rotor = 0, fan = 0, dents = 0 }
	for _, pt in spec.parts do
		local f = Instance.new("Folder") f.Name = pt.name f.Parent = model
		m.folders[pt.name], m.parts[pt.name] = f, {}
		local skin, items = Skin.new(pt.b)
		m.skins[pt.name] = skin
		for _, it in items do make(m, pt, it).Parent = f end
	end
	View.place(m, CFrame.new())
	return m
end

-- где сейчас стоит каждая часть
local function bases(m: Machine): { [string]: CFrame }
	local s = m.spec.cell
	local at: { [string]: CFrame }, pv: { [string]: Vector3 } = {}, {}
	for _, pt in m.spec.parts do
		local base = pt.parent and at[pt.parent] * CFrame.new((pt.pivot - pv[pt.parent]) * s) or m.cf * CFrame.new(pt.pivot * s)
		at[pt.name], pv[pt.name] = base * (m.turn[pt.name] or CFrame.new()), pt.pivot
	end
	return at
end

-- каток или колесо: поворот руля и качение; винт вертолёта: вращение
function View.turn(m: Machine, w: any): CFrame
	if w.axis == "z" then return w.at * CFrame.Angles(0, 0, m.fan) end
	if w.axis then return w.at * (w.axis == "y" and CFrame.Angles(0, m.rotor * (w.back and -1 or 1), 0) or CFrame.Angles(m.rotor * 4, 0, 0)) end
	local a = -m.roll[w.side < 0 and 1 or 2] / w.r
	return w.at * CFrame.Angles(0, w.steer and m.steer * (w.z < -10 and 1 or 0.7) or 0, 0) * CFrame.Angles(a, 0, 0) * CFrame.Angles(0, w.side < 0 and math.pi or 0, 0)
end
-- Пробоины на целой модели: модель остаётся гладкой, а в ней дыра, внутри видны кубики. Вокруг содранная краска и копоть,
-- у пробоины от снаряда ещё и рваный отогнутый металл (RS.HoleArt, tools/studio/holes.luau), край пару секунд раскалён.
local HOLES = { -- до какого радиуса, размер картинки в стадах, картинки
	{ r = 0.4, size = 0.95, pic = { "h_gun1", "h_gun2" } },
	{ r = 0.75, size = 2.2, pic = { "h_auto1", "h_auto2" }, crown = "auto", hot = 2 },
	{ r = 1.45, size = 4.2, pic = { "h_ap1", "h_ap2" }, crown = "ap", hot = 4 },
}
local SCAR = { size = 2.4, pic = { "h_no" }, hot = 1.2 }
local SCUFF = { size = 0.5, pic = { "h_no" } }
local MOST = 64 -- следов на одной машине: новые вытесняют самые старые
local function flat(size: number, pic: string): (Part, Decal)
	local q = Instance.new("Part")
	q.Anchored = true q.CanTouch = false q.CanCollide = false q.CanQuery = false q.CastShadow = false q.Transparency = 1
	q.Size = Vector3.new(size, size, 0.05)
	local d = Instance.new("Decal") d.Face = Enum.NormalId.Front d.Texture = "rbxassetid://" .. string.format("%d", Fx[pic] or Fx.hole) d.Parent = q
	return q, d
end
local function undent(m: any, name: string, e: any)
	for _, k in e.keys do local x = m.parts[name][k] if x then x.p:Destroy() m.parts[name][k] = nil end end
end
local function dent(m: any, pt: any, c: Vector3, dl: Vector3, how: any, base: CFrame, seed: number)
	local cell = m.spec.cell
	local skin = m.skins[pt.name]
	local size = how.size * (0.88 + (seed * 7919 % 100) / 400)
	local p, n, fit = Skin.plane(skin, c, dl, size / 2 / cell)
	size *= math.max(fit, how.crown and 0.55 or 0.4)
	local at = (pt.at + p - pt.pivot) * cell
	local up = math.abs(n.Y) > 0.92 and Vector3.zAxis or Vector3.yAxis
	local o = CFrame.lookAt(at + n * 0.05, at + n, up) * CFrame.Angles(0, 0, (seed * 104729 % 100 / 100 - 0.5) * 0.9)
	local e = { keys = {}, name = pt.name, lab = Skin.label(skin, c), big = how.crown == "ap" }
	local function put(q: BasePart, off: CFrame) local k = { k = "dent" } table.insert(e.keys, k) m.parts[pt.name][k] = { p = q, o = off } q.CFrame = base * off q.Parent = m.folders[pt.name] end
	put((flat(size, how.pic[seed % #how.pic + 1])), o)
	local art = how.crown and (RS :: any):FindFirstChild("HoleArt")
	local src = art and art:FindFirstChild(how.crown .. (seed % 3 + 1))
	if src then local q = src:Clone() :: BasePart q.Size *= size / how.size put(q, o * CFrame.new(0, 0, 0.02) * src.PivotOffset:Inverse()) end
	if how.hot then
		local q, d = flat(size, "h_hot")
		put(q, o * CFrame.new(0, 0, -0.03))
		local key = e.keys[#e.keys]
		game:GetService("TweenService"):Create(d, TweenInfo.new(how.hot, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Transparency = 1 }):Play()
		task.delay(how.hot, function() local x = m.parts[pt.name][key] if x then x.p:Destroy() m.parts[pt.name][key] = nil end end)
	end
	m.dentList = m.dentList or {}
	table.insert(m.dentList, e)
	if #m.dentList > MOST then undent(m, m.dentList[1].name, table.remove(m.dentList, 1)) end
end

-- поставить машину; turn.turret, turn.gun: повороты частей вокруг своих осей
function View.place(m: Machine, cf: CFrame)
	m.cf = cf
	local at = bases(m)
	local parts, cfs = {}, {}
	for name, list in m.parts do
		local base = at[name]
		for _, it in list do table.insert(parts, it.p) table.insert(cfs, base * (it.s and View.turn(m, it.s) * it.o or it.o)) end
	end
	if (m :: any).links then Tracks.add(m, at.hull, parts, cfs) end
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

-- пробоина в точке мира: dir куда летел снаряд, deep и r в стадах. Отдаёт, сколько кубиков вылетело
-- tear: кусок обшивки вырвало целиком, на его месте кубики. Так при гибели, от ракет и после трёх снарядов в одно место
function View.hit(m: Machine, name: string, pos: Vector3, dir: Vector3, deep: number, r: number, seed: number, tear: boolean?): number
	local s = m.spec.cell
	local base = bases(m)[name]
	for _, pt in m.spec.parts do
		if pt.name ~= name then continue end
		local p = base:PointToObjectSpace(pos) / s + pt.pivot - pt.at
		local q = p + base:VectorToObjectSpace(dir).Unit * (deep / s)
		if m.spec.art and not tear and r <= 1.45 then
			local dl = base:VectorToObjectSpace(dir).Unit
			local c = Skin.first(m.skins[name], p, dl)
			if c then
				local how = SCAR
				if seed == 0 then how = r < 0.3 and SCUFF or SCAR else for _, h in HOLES do if r <= h.r then how = h break end end end
				local near = 0
				if how.crown == "ap" then local lab = Skin.label(m.skins[name], c) for _, e in (m :: any).dentList or {} do if e.big and e.name == name and e.lab == lab then near += 1 end end end
				if near < 3 then
					dent(m, pt, c, dl, how, base, seed == 0 and math.floor(math.abs(p.X * 31 + p.Y * 17 + p.Z * 7)) + 1 or seed)
					return seed == 0 and 0 or r > 0.75 and 14 or r > 0.4 and 7 or 2
				end
			end
		end
		local gone, add, n = Skin.hit(m.skins[name], p, q, r / s, seed)
		for _, it in gone do
			local e = m.parts[name][it]
			if e then e.p:Destroy() m.parts[name][it] = nil m.count -= 1 end
		end
		local dl = (m :: any).dentList -- дырки ушли вместе с вырванным куском
		if dl then for i = #dl, 1, -1 do local e = dl[i] if e.name == name and m.skins[name].whole and not m.skins[name].whole[e.lab] then undent(m, name, e) table.remove(dl, i) end end end
		for _, it in add do
			local part = make(m, pt, it)
			part.CFrame = base * m.parts[name][it].o
			part.Parent = m.folders[name]
		end
		return n
	end
	return 0
end

return View
