--!native
--!strict
-- Рисует тела из кубиков: каждый кусок 16х16х16 перерисовывается отдельно, блоки берутся из запаса.
local RS = game:GetService("ReplicatedStorage")
local Vox = require(RS.Shared.Vox)
local View = {}

local M = Enum.Material
local C = Color3.fromRGB
type Look = { c: Color3, m: Enum.Material, t: number? }
local BASE: { Look } = {
	{ c = C(168, 84, 62), m = M.Brick }, { c = C(122, 66, 54), m = M.Brick }, { c = C(150, 150, 146), m = M.Concrete },
	{ c = C(222, 212, 190), m = M.Plaster }, { c = C(150, 105, 62), m = M.WoodPlanks }, { c = C(120, 52, 44), m = M.ClayRoofTiles },
	{ c = C(170, 215, 235), m = M.Glass, t = 0.55 }, { c = C(92, 98, 106), m = M.DiamondPlate }, { c = C(226, 222, 210), m = M.Concrete },
	{ c = C(160, 122, 84), m = M.WoodPlanks }, { c = C(108, 70, 42), m = M.Wood }, { c = C(134, 128, 120), m = M.Concrete },
}
local WALLS = { C(168, 84, 62), C(196, 150, 104), C(148, 158, 150), C(205, 188, 150), C(140, 92, 78), C(176, 176, 170) }
local ROOFS = { C(120, 52, 44), C(70, 78, 88), C(96, 74, 58), C(74, 96, 82) }
function View.look(seed: number): { Look }
	local L = table.clone(BASE)
	local wall = WALLS[seed % #WALLS + 1]
	L[1] = { c = wall, m = seed % 3 == 1 and M.Concrete or M.Brick }
	L[6] = { c = ROOFS[seed % #ROOFS + 1], m = M.ClayRoofTiles }
	for i = 1, 12 do
		local a = L[i]
		L[i + 64] = { c = a.c:Lerp(C(28, 25, 23), 0.68), m = a.m, t = a.t }
	end
	return L
end

local pool: { Part } = {}
local function take(): Part
	local p = table.remove(pool)
	if p then return p end
	p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CanTouch = false
	return p
end
local function give(p: Part)
	if #pool < 4000 then p.Parent = nil table.insert(pool, p) else p:Destroy() end
end

function View.paint(p: Part, k: Look)
	p.Color = k.c
	p.Material = k.m
	p.Transparency = k.t or 0
end

export type Obj = { id: number, b: Vox.Body, at: Vector3, look: { Look }, root: Folder, ch: { [number]: { Part } } }
View.Objs = {} :: { [number]: Obj }
View.Parts = 0
local home = Instance.new("Folder") home.Name = "Кубики" home.Parent = workspace

local tmp: { number } = {}
local function draw(o: Obj, cx: number, cy: number, cz: number)
	local key = cx + 64 * (cz + 64 * cy)
	local old = o.ch[key] or {}
	local n = Vox.mesh(o.b, cx, cy, cz, tmp)
	local list = table.create(n // 7)
	local at = o.at
	local c = 0
	for i = 1, n, 7 do
		c += 1
		local w, h, d = tmp[i + 3], tmp[i + 4], tmp[i + 5]
		local p = old[c]
		local isNew = not p
		if isNew then p = take() end
		p.Size = Vector3.new(w, h, d)
		p.Position = Vector3.new(at.X + tmp[i] + w / 2, at.Y + tmp[i + 1] + h / 2, at.Z + tmp[i + 2] + d / 2)
		View.paint(p, o.look[tmp[i + 6]])
		if isNew then p:SetAttribute("o", o.id) p.Parent = o.root end
		list[c] = p
	end
	for i = c + 1, #old do give(old[i]) end
	View.Parts += c - #old
	o.ch[key] = list
end
View.draw = draw

function View.add(id: number, b: Vox.Body, at: Vector3, seed: number): Obj
	local f = Instance.new("Folder") f.Name = tostring(id)
	local o: Obj = { id = id, b = b, at = at, look = View.look(seed), root = f, ch = {} }
	for cy = 0, (b.ny - 1) // 16 do for cz = 0, (b.nz - 1) // 16 do for cx = 0, (b.nx - 1) // 16 do draw(o, cx, cy, cz) end end end
	f.Parent = home
	View.Objs[id] = o
	return o
end

function View.dirty(o: Obj, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number)
	local b = o.b
	for cy = math.max(y0, 0) // 16, math.min(y1, b.ny - 1) // 16 do
		for cz = math.max(z0, 0) // 16, math.min(z1, b.nz - 1) // 16 do
			for cx = math.max(x0, 0) // 16, math.min(x1, b.nx - 1) // 16 do draw(o, cx, cy, cz) end
		end
	end
end

function View.remove(id: number)
	local o = View.Objs[id]
	if not o then return end
	for _, l in o.ch do View.Parts -= #l for _, p in l do give(p) end end
	o.root:Destroy()
	View.Objs[id] = nil
end

return View
