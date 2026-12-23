-- Блик прицела (просьба 1DEX1): враг целится в оптику, солнце светит ему в стекло, и вспышку видно издалека.
-- Ярче всего, когда он смотрит прямо на тебя. Целится против солнца или из тени: блик выдаёт, солнце за спиной: нет. Свои не бликуют, чтобы не путать.
local RS, Run, CS, L = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("CollectionService"), game:GetService("Lighting")
local me = game:GetService("Players").LocalPlayer
local Guns = require(RS.Shared.Guns)
local Parts = require(RS.Shared.GunParts)
local Ray = require(script.Parent.GunRay)
local Glint = { order = 56 }
local V = Vector3.new
local M = Guns.M
local LENS = { mil = 1.15, pso = 1, clu = 1, pgo = 0.75 } -- чем больше стекло, тем ярче
local cam = workspace.CurrentCamera
local list = {} -- боец -> { часть, картинка, сила, свет, когда проверить тень }
local function soft(v, a, b) local k = math.clamp((v - a) / (b - a), 0, 1) return k * k * (3 - 2 * k) end

local function make(m)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency, p.Size = "Блик", true, false, false, false, false, 1, V(0.1, 0.1, 0.1)
	local b = Instance.new("BillboardGui")
	b.Adornee, b.LightInfluence, b.Brightness, b.AlwaysOnTop, b.MaxDistance, b.ResetOnSpawn = p, 0, 3, false, 1e5, false
	local i = Instance.new("ImageLabel")
	i.Image, i.BackgroundTransparency, i.Size, i.ImageTransparency = "rbxassetid://" .. string.format("%d", Parts.fx.glint), 1, UDim2.fromScale(1, 1), 1
	i.Parent = b b.Parent = p p.Parent = workspace
	local r = { p = p, b = b, i = i, k = 0, sun = false, at = 0, seed = math.random() * 99 }
	list[m] = r
	return r
end
local function drop(m) local r = list[m] if r then list[m] = nil r.p:Destroy() end end

-- куда смотрит боец и где у него стекло
local function lens(m)
	local g = m:GetAttribute("Aim") and Guns.By[m:GetAttribute("Gun") or ""]
	local size = g and LENS[g.scope or ""]
	local head, root = m:FindFirstChild("Head"), m:FindFirstChild("HumanoidRootPart")
	if not size or not head or not root then return nil end
	local flat = root.CFrame.LookVector * V(1, 0, 1)
	if flat.Magnitude < 0.01 then return nil end
	local dir = (CFrame.lookAt(Vector3.zero, flat) * CFrame.Angles(m:GetAttribute("Pitch") or 0, 0, 0)).LookVector
	return head.Position + dir * 1.9 + V(0, 0.1, 0), dir, size
end

function Glint.start()
	if (workspace:GetAttribute("weather") or "clear") ~= "clear" then return end -- солнца нет
	local soon = 0
	Run.RenderStepped:Connect(function(dt)
		local now = os.clock()
		if now > soon then -- четыре раза в секунду: кто сейчас целится в оптику
			soon = now + 0.25
			local mine = me:GetAttribute("Side")
			for _, m in CS:GetTagged("Man") do
				local foe = m ~= me.Character and m:IsDescendantOf(workspace) and (mine == nil or m:GetAttribute("Side") ~= mine)
				if foe and lens(m) then if not list[m] then make(m) end elseif list[m] and list[m].k < 0.01 then drop(m) end
			end
			for m in list do if not m:IsDescendantOf(workspace) then drop(m) end end
		end
		if next(list) == nil then return end
		local sun, eye = L:GetSunDirection(), cam.CFrame.Position
		local px = cam.ViewportSize.Y / 760 * (70 / math.max(cam.FieldOfView, 4)) ^ 0.3
		for m, r in list do
			local at, dir, size = lens(m)
			local want = 0
			if at then
				local to = eye - at
				local d = to.Magnitude
				want = soft(dir:Dot(to / math.max(d, 0.1)), 0.84, 0.985) * soft(dir:Dot(sun), 0.06, 0.42) * soft(d, 10 * M, 45 * M)
				if want > 0 then
					if now > r.at then r.at = now + 0.3 r.sun = Ray.any(at, sun * 900, { m, r.p }) == nil end -- стекло в тени дома или дерева не бликует
					if not r.sun then want = 0 end
				end
				r.p.Position, r.size = at, size
			end
			r.k += (want - r.k) * math.min(dt * 9, 1)
			-- стекло чуть качается в руках, поэтому блик мерцает
			local live = r.k * (0.72 + 0.28 * math.noise(now * 2.6, r.seed) * 2 + (math.noise(now * 0.9, r.seed, 7) > 0.3 and 0.25 or 0))
			local s = (64 + 190 * live) * (r.size or 1) * px
			r.b.Enabled = r.k > 0.01
			r.b.Size = UDim2.fromOffset(s, s)
			r.i.ImageTransparency = 1 - math.clamp(live * 1.8, 0, 1)
		end
	end)
end
return Glint
