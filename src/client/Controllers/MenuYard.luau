-- Магазин в бою: игрок стоит там же, где стоял, вещь крутится у него перед глазами, вокруг видно бой (решение 1DEX1 24.12).
-- Оружие, форму и припасы можно менять и докупать где угодно, техника выезжает только со своей базы.
local RS = game:GetService("ReplicatedStorage")
local Map = require(RS.Shared.Map) :: any
local Ray = require(script.Parent.GunRay) :: any
local me = game:GetService("Players").LocalPlayer
local Yard = { at = Vector3.zero, top = 0, real = true }
local V, CF, A = Vector3.new, CFrame.new, CFrame.Angles
local FOV = 70 -- как в бою: взгляд бойца не меняется
local dof: DepthOfFieldEffect? = nil
local from: CFrame? = nil -- куда игрок смотрел, когда открыл
local yaw, pitch, want, room = 0, 0, 0, 12
local rel = V(0, 1.6, 0)

local function base() return Map.Bases and Map.Bases[me:GetAttribute("Side") or "red"] end
local function root(): BasePart? local c = me.Character return c and c:FindFirstChild("HumanoidRootPart") :: BasePart? end
-- на своей ли базе игрок: только тут выезжает техника
function Yard.near(): boolean
	local b, c = base(), me.Character
	local r = root()
	if not b then return true end -- карта без баз
	if not r or c:GetAttribute("Hall") then return false end
	local d = r.Position - b.at
	return math.abs(d.X) < 420 and math.abs(d.Z) < 430
end
-- сколько свободного места впереди в эту сторону
local function free(eye: Vector3, y: number): number
	local d = 14
	for _, k in { -0.2, 0, 0.2 } do
		local h = Ray.cast(eye, A(0, y + k, 0).LookVector, 14)
		if h then d = math.min(d, (h.Position - eye).Magnitude) end
	end
	return d
end
-- открыли: запомнить взгляд и найти сторону, где перед глазами нет стены
function Yard.set()
	local cam, r = workspace.CurrentCamera, root()
	if not r then return end
	from = cam.CFrame
	rel = cam.CFrame.Position - r.Position
	if rel.Magnitude > 4 then rel = V(0, 1.6, 0) end
	local eye = r.Position + rel
	Yard.at = eye
	pitch, yaw = cam.CFrame:ToOrientation()
	want, room = yaw, 0
	for _, k in { 0, 0.45, -0.45, 0.9, -0.9, 1.5, -1.5, 2.3, -2.3, math.pi } do
		local d = free(eye, yaw + k)
		if d > room + 0.5 then want, room = yaw + k, d end
		if d > 11 then break end
	end
end
function Yard.light(on: boolean)
	if on == (dof ~= nil) then return end
	if on then
		local d = Instance.new("DepthOfFieldEffect") d.NearIntensity, d.FarIntensity = 0, 0.22 d.Parent = game:GetService("Lighting") dof = d
	else (dof :: any):Destroy() dof = nil end
end
-- закрыли: взгляд туда же, куда был
function Yard.back() if from then workspace.CurrentCamera.CFrame = from.Rotation + workspace.CurrentCamera.CFrame.Position end from = nil end

-- вещь ужимается до размера, который помещается перед глазами: танк висит как макет
function Yard.take(s: any)
	if s.man then return end
	local k = math.clamp(s.size, 1.8, 4.2) / s.size
	local mid = CF(Yard.at + s.mid)
	local parts, cfs = {}, {}
	for _, p in s.folder:GetDescendants() do
		if not p:IsA("BasePart") then continue end
		local c = mid:ToObjectSpace(p.CFrame)
		p.Size *= k
		p.CastShadow = false
		table.insert(parts, p) table.insert(cfs, c.Rotation + c.Position * k)
	end
	s.size *= k s.tall *= k
	s.put = function(at: CFrame)
		local l = table.create(#cfs)
		for i, c in cfs do l[i] = at * c end
		workspace:BulkMoveTo(parts, l, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- каждый кадр: камера в глазах бойца, вещь перед ней
function Yard.frame(s: any, dt: number, angle: number, lift: number, zoom: number, k: number)
	local cam, r = workspace.CurrentCamera, root()
	if not r then return end
	local q = 1 - math.exp(-9 * dt)
	yaw += (want - yaw) * q pitch += (-0.03 - pitch) * q
	local eye = CF(r.Position + rel) * A(0, yaw, 0) * A(pitch, 0, 0)
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = FOV
	cam.CFrame = eye
	if not s then return end
	local f = cam.ViewportSize.Y / (2 * math.tan(math.rad(FOV / 2))) / k -- точек экрана на единицу
	local d = math.max(f * s.size / 600, f * s.tall / 330) * zoom
	if s.man then
		d = math.clamp(d, 4, math.max(room - 1.5, 4))
		local p = (CF(eye.Position) * A(0, yaw, 0) * CF(-s.dx / f * d, 0, -d)).Position
		local h = Ray.cast(p + V(0, 1, 0), V(0, -1, 0), 14)
		s.man.HumanoidRootPart.CFrame = CF(p.X, (h and h.Position.Y or p.Y - 4.6) + 3.2, p.Z) * A(0, yaw + angle + math.pi, 0)
	else
		s.put(eye * CF(-s.dx / f * d, 14 / f * d, -d) * A(lift, 0, 0) * A(0, angle, 0))
	end
	cam.Focus = eye * CF(0, 0, -d)
	if dof then dof.FocusDistance, dof.InFocusRadius = d, s.size * 0.7 + 1.5 end
end
return Yard
