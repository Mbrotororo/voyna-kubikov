-- Флаги сторон: полотнище из полосок ткани с гербом, волна бежит от древка к краю. Рисунок делает tools/base/flag.py.
-- Flags.new(родитель, место древка у земли, красный) вернёт функцию хода(t). Флаги баз (деталь с меткой Flag) заменяются сами, далёкие не шевелятся.
local CS = game:GetService("CollectionService")
local Run = game:GetService("RunService")
local Flags = { order = 70 }
local ART = { red = { 111034533135054, 99941493166425 }, blue = { 91944608203141, 87043716049896 } } -- лицо и изнанка
local TONE = { red = Color3.fromRGB(120, 20, 18), blue = Color3.fromRGB(24, 54, 122) }
local W, H, N, TOP = 17.4, 10.2, 18, 38.6 -- размер, полосок, высота верхнего края
local V, CF = Vector3.new, CFrame.new

function Flags.new(parent: Instance, base: CFrame, side: string)
	local f = Instance.new("Folder") f.Name = "Флаг"
	local w = W / N
	local all = {}
	for i = 1, N do
		local p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, i % 2 == 0
		p.Size, p.Color, p.Material, p.TopSurface, p.BottomSurface = V(w + 0.09, H, 0.07), TONE[side], Enum.Material.Fabric, Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		-- полотнище идёт в сторону +X: спереди (−Z) рисунок лежит зеркально, там изнанка
		for face, id in { [Enum.NormalId.Back] = ART[side][1], [Enum.NormalId.Front] = ART[side][2] } do
			local t = Instance.new("Texture") t.Face, t.Texture, t.StudsPerTileU, t.StudsPerTileV = face, "rbxassetid://" .. string.format("%d", id), W, H
			t.OffsetStudsU = face == Enum.NormalId.Back and (i - 1) * w - 0.045 or (N - i) * w - 0.045
			t.Parent = p
		end
		p.Parent = f all[i] = p
	end
	f.Parent = parent
	local seed = base.X * 0.13 + base.Z * 0.07
	return function(t: number, to: CFrame?)
		t += seed
		local c = (to or base) * CF(0.35, TOP - H / 2, 0) * CFrame.Angles(0, math.sin(t * 0.43) * 0.14, 0)
		local gust = 0.75 + 0.25 * math.sin(t * 0.37) + 0.12 * math.sin(t * 1.1)
		for i, p in all do
			local k = i / N
			local a = math.sin(k * 7.4 - t * 4.1) * 0.62 * gust * math.min(k * 2.6, 1) + math.sin(k * 13 - t * 6.3) * 0.13 * k
			local sag = -0.075 * k -- край тяжелее, полотнище чуть провисает
			c *= CFrame.Angles(0, 0, sag / N * 3)
			local turn = c * CFrame.Angles(0, a, 0)
			p.CFrame = turn * CF(w / 2, 0, 0)
			c = CF((turn * CF(w, 0, 0)).Position) * c.Rotation
		end
	end, f
end
function Flags.start()
	local live = {}
	local function add(m)
		if not m:IsA("BasePart") then return end
		local at = m:GetAttribute("At")
		if typeof(at) ~= "CFrame" then return end
		m.LocalTransparencyModifier = 1 m.CastShadow = false
		local step, f = Flags.new(workspace, at, m:GetAttribute("Side") == "blue" and "blue" or "red")
		live[m] = { step, f, at.Position } step(0)
	end
	CS:GetInstanceAddedSignal("Flag"):Connect(add)
	CS:GetInstanceRemovedSignal("Flag"):Connect(function(m) if live[m] then live[m][2]:Destroy() live[m] = nil end end)
	for _, m in CS:GetTagged("Flag") do add(m) end
	Run.RenderStepped:Connect(function()
		local eye, t = workspace.CurrentCamera.CFrame.Position, os.clock()
		for _, q in live do if (q[3] - eye).Magnitude < 420 then q[1](t) end end
	end)
end
return Flags
