--!strict
-- Показывает машину или оружие: каждая часть (корпус, башня, пушка) поворачивается вокруг своей оси.
-- Целая вещь гладкая, кубики видны только в пробоинах (MachineSkin).
local Skin = require(script.Parent:WaitForChild("MachineSkin")) :: any
local Paint = require(script.Parent:WaitForChild("MachinePaint")) :: any
local RS = game:GetService("ReplicatedStorage")
local Fx = (require(RS.Shared.GunParts) :: any).fx
local View = {}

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
	if w.axis then return w.at * (w.axis == "y" and CFrame.Angles(0, m.rotor, 0) or CFrame.Angles(m.rotor * 4, 0, 0)) end
	local a = -m.roll[w.side < 0 and 1 or 2] / w.r
	return w.at * CFrame.Angles(0, w.steer and m.steer * (w.z < -10 and 1 or 0.7) or 0, 0) * CFrame.Angles(a, 0, 0) * CFrame.Angles(0, w.side < 0 and math.pi or 0, 0)
end
-- вмятина или дырка от пули на целой модели: картинка, кубики не трогаем
local function dent(m: Machine, pt: any, p: Vector3, n: Vector3, r: number, base: CFrame)
	if m.dents >= 46 then return end
	m.dents += 1
	local q = Instance.new("Part")
	q.Anchored = true q.CanTouch = false q.CanCollide = false q.CanQuery = false q.CastShadow = false q.Transparency = 1
	local w = r < 0.3 and 0.3 or r < 0.45 and 0.55 or 1.7
	q.Size = Vector3.new(w, w, 0.05)
	local d = Instance.new("Decal") d.Face = Enum.NormalId.Front d.Texture = "rbxassetid://" .. string.format("%d", r < 0.45 and Fx.hole or Fx.soot) d.Parent = q
	local at = (pt.at + p - pt.pivot) * m.spec.cell
	local o = CFrame.lookAt(at, at + n) * CFrame.Angles(0, 0, p.X * 3 + p.Z)
	m.parts[pt.name][{ k = "dent" }] = { p = q, o = o }
	q.CFrame = base * o q.Parent = m.folders[pt.name]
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
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

-- пробоина в точке мира: dir куда летел снаряд, deep и r в стадах. Отдаёт, сколько кубиков вылетело
function View.hit(m: Machine, name: string, pos: Vector3, dir: Vector3, deep: number, r: number, seed: number): number
	local s = m.spec.cell
	local base = bases(m)[name]
	for _, pt in m.spec.parts do
		if pt.name ~= name then continue end
		local p = base:PointToObjectSpace(pos) / s + pt.pivot - pt.at
		local q = p + base:VectorToObjectSpace(dir).Unit * (deep / s)
		if m.spec.art and r < 0.6 then
			local dl = base:VectorToObjectSpace(dir).Unit
			local c = Skin.first(m.skins[name], p, dl)
			if c then dent(m, pt, c - dl * 0.6, -dl, r, base) return r > 0.25 and 4 or 1 end
		end
		local gone, add, n = Skin.hit(m.skins[name], p, q, r / s, seed)
		for _, it in gone do
			local e = m.parts[name][it]
			if e then e.p:Destroy() m.parts[name][it] = nil m.count -= 1 end
		end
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
