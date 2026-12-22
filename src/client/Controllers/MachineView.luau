--!strict
-- Показывает машину или оружие из кубиков: каждая часть (корпус, башня, пушка) поворачивается вокруг своей оси.
local RS = game:GetService("ReplicatedStorage")
local Shared = RS:FindFirstChild("Shared")
local View = {}

local function look(p: Part, k: any, variant: string)
	p.Color = k.c
	p.Material = k.m or Enum.Material.SmoothPlastic
	if not k.m then p.MaterialVariant = k.v or variant end
	p.Transparency = k.t or 0
	p.Reflectance = k.r or 0
end

export type Machine = { model: Model, spec: any, cf: CFrame, turn: { [string]: CFrame }, lists: { [string]: { { p: Part, o: CFrame } } }, count: number }

function View.build(spec: any, vox: any?): Machine
	local Vox = vox or require((Shared :: any).Vox)
	local model = Instance.new("Model")
	model.Name = spec.id
	local s = spec.cell
	local variant = s > 0.3 and "Cube10" or "Cube3"
	local out: { number } = {}
	local lists, count = {}, 0
	for _, pt in spec.parts do
		local b = pt.b
		local f = Instance.new("Folder") f.Name = pt.name f.Parent = model
		local list = {}
		for cy = 0, (b.ny - 1) // 16 do for cz = 0, (b.nz - 1) // 16 do for cx = 0, (b.nx - 1) // 16 do
			local n = Vox.mesh(b, cx, cy, cz, out)
			for i = 1, n, 7 do
				local w, h, d = out[i + 3], out[i + 4], out[i + 5]
				local p = Instance.new("Part")
				p.Anchored = true p.CanTouch = false p.CanCollide = false
				p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
				p.Size = Vector3.new(w, h, d) * s
				look(p, spec.pal[out[i + 6] % 64] or spec.pal[63], variant)
				local c = pt.at + Vector3.new(out[i] + w / 2, out[i + 1] + h / 2, out[i + 2] + d / 2) - pt.pivot
				table.insert(list, { p = p, o = CFrame.new(c * s) })
				p.Parent = f
				count += 1
			end
		end end end
		lists[pt.name] = list
	end
	local m: Machine = { model = model, spec = spec, cf = CFrame.new(), turn = {}, lists = lists, count = count }
	View.place(m, CFrame.new())
	return m
end

-- поставить машину; turn.turret, turn.gun: повороты частей вокруг своих осей
function View.place(m: Machine, cf: CFrame)
	m.cf = cf
	local s = m.spec.cell
	local at: { [string]: CFrame } = {}
	local pv: { [string]: Vector3 } = {}
	local parts, cfs = {}, {}
	for _, pt in m.spec.parts do
		local base = pt.parent and at[pt.parent] * CFrame.new((pt.pivot - pv[pt.parent]) * s) or cf * CFrame.new(pt.pivot * s)
		base *= m.turn[pt.name] or CFrame.new()
		at[pt.name], pv[pt.name] = base, pt.pivot
		for _, it in m.lists[pt.name] do table.insert(parts, it.p) table.insert(cfs, base * it.o) end
	end
	workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
end

return View
