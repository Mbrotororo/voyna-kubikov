-- Как выглядит ядерный взрыв: вспышка на весь экран, огненный шар, гриб, пыльная волна по земле, гарь на месте.
-- Урон считает сервер (Services/MachineNuke). Модель гриба лежит в ReplicatedStorage.NukeArt, без неё гриб из дыма.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Debris = game:GetService("Debris")
local Tween = game:GetService("TweenService")
local Ground = require(RS.Shared.Ground)
local Fx = require(script.Parent.GunFx)
local Snd = require(script.Parent.GunSound)
local A = require(script.Parent.MachineAirFx)
local Ui = require(script.Parent.Ui)
local Nuke = { order = 76, SPEED = 620 }
local V, C3, CF = Vector3.new, Color3.fromRGB, CFrame.new
local CS, NR = ColorSequence.new, NumberRange.new
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local cam = workspace.CurrentCamera

local function ease(t) return 1 - (1 - math.clamp(t, 0, 1)) ^ 3 end
local function puff(p, d) d.Texture = SMOKE d.LightInfluence = d.LightInfluence or 0.8 return A.emit(p, d) end

-- tsar: Царь-бомба, всё в полтора раза больше
function Nuke.blow(at: Vector3, tsar: boolean?)
	local B = tsar and 2.5 or 1.65 -- во сколько раз больше модели гриба
	local R = 714 * (tsar and 1.35 or 1) -- радиус полного уничтожения, как на сервере
	local g = V(at.X, Ground.height(at.X, at.Z), at.Z)
	local home = Instance.new("Folder") home.Name = "Ядерный взрыв" home.Parent = Fx.home
	-- вспышка: сильнее, если смотришь в ту сторону
	local to = at - cam.CFrame.Position
	local dist = to.Magnitude
	local face = math.clamp(cam.CFrame.LookVector:Dot(to.Unit) * 0.5 + 0.6, 0.25, 1)
	-- гром приходит вместе с волной
	local late = dist / Nuke.SPEED
	Snd.here("bigboom", 1100, 0.5, late) Snd.here("wave", 900, 0.6, late) Snd.here("deep", 900, 0.6, late + 0.25) Snd.here("bigboom", 500, 0.38, late + 2.2)
	local gui = Ui.gui("Вспышка", 90)
	local w = Ui.new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = C3(255, 252, 240), BackgroundTransparency = 1, BorderSizePixel = 0 })
	local full = 1 - face * math.clamp(1.25 - dist / 4200, 0.25, 1)
	Tween:Create(w, TweenInfo.new(0.07), { BackgroundTransparency = full }):Play()
	task.delay(0.35, function() Tween:Create(w, TweenInfo.new(2.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play() end)
	Debris:AddItem(gui, 3.2)
	local cc = Instance.new("ColorCorrectionEffect") cc.TintColor = C3(255, 214, 160) cc.Brightness = 0.12 cc.Contrast = 0.15 cc.Parent = game:GetService("Lighting")
	Tween:Create(cc, TweenInfo.new(9), { TintColor = C3(255, 255, 255), Brightness = 0, Contrast = 0 }):Play()
	Debris:AddItem(cc, 9.2)
	-- огненный шар
	local ball = A.bit(V(1, 1, 1), C3(255, 246, 214)) ball.Shape = Enum.PartType.Ball ball.Material = Enum.Material.Neon ball.Position = at ball.Parent = home
	local halo = A.bit(V(1, 1, 1), C3(0, 0, 0)) halo.Transparency = 1 halo.Position = at halo.Parent = home
	local l = Instance.new("PointLight") l.Color = C3(255, 200, 130) l.Range = 60 l.Brightness = 40 l.Parent = halo -- дальше 60 Roblox не светит
	-- прозрачная волна в воздухе и пыль по земле
	local dome = A.bit(V(1, 1, 1), C3(255, 250, 240)) dome.Shape = Enum.PartType.Ball dome.Material = Enum.Material.ForceField dome.Transparency = 0.2 dome.Position = g dome.Parent = home
	local dust = {}
	local N = tsar and 72 or 60
	for i = 1, N do
		local p = A.bit(V(6, 1, 6), C3(0, 0, 0)) p.Transparency = 1 p.Parent = home
		local e = puff(p, { Color = CS(C3(196, 176, 146), C3(150, 138, 120)), Size = A.seq(0, 30, 0.4, 96, 1, 150), Transparency = A.seq(0, 0.3, 0.5, 0.5, 1, 1), Lifetime = NR(2.6, 5), Rate = 26, Speed = NR(4, 16), SpreadAngle = Vector2.new(60, 60), RotSpeed = NR(-20, 20), Drag = 1, Enabled = true })
		dust[i] = { p = p, e = e, a = i / N * math.pi * 2 }
	end
	-- гарь на земле (под воронкой её не видно)
	local burn = A.bit(V(0.3, 1, 1), C3(26, 23, 21)) burn.Shape = Enum.PartType.Cylinder burn.Material = Enum.Material.Slate burn.CFrame = CF(g + V(0, 0.08, 0)) * CFrame.Angles(0, 0, math.pi / 2) burn.Parent = home
	-- гриб
	local art = RS:FindFirstChild("NukeArt")
	local cloud = {}
	if art then
		for _, src in art:GetChildren() do
			local c = src:Clone() c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
			c.Parent = home
			table.insert(cloud, { p = c, size = src.Size * B, o = src.CFrame, kind = src.Name, sa = c:FindFirstChildOfClass("SurfaceAppearance") })
		end
	end
	local stem, cap = {}, {}
	local function smoke(tb, n, size, rate)
		for i = 1, n do
			local p = A.bit(V(4, 4, 4), C3(0, 0, 0)) p.Transparency = 1 p.Position = at p.Parent = home
			local e = puff(p, { Color = CS(C3(255, 176, 92), C3(104, 92, 84)), Size = A.seq(0, math.min(size * B * 0.5, 100), 0.3, math.min(size * B, 160), 1, math.min(size * B * 1.3, 200)), Transparency = A.seq(0, 0.25, 0.6, 0.35, 1, 1), Lifetime = NR(4, 7), Rate = rate, Speed = NR(0, 5), SpreadAngle = Vector2.new(180, 180), RotSpeed = NR(-10, 10), LightEmission = 0.25, Enabled = true })
			table.insert(tb, { p = p, e = e, k = i / n, r = math.random() })
		end
	end
	smoke(stem, art and 4 or 8, 44, art and 3 or 7) smoke(cap, art and 8 or 18, 70, art and 2 or 7)
	local t, hit = 0, false
	local H = 560 * B -- высота шляпки
	local con con = Run.RenderStepped:Connect(function(dt)
		t += dt
		local front = t * Nuke.SPEED
		local b = 250 * B * ease(t / 1.1) * (1 - 0.35 * ease((t - 1.4) / 4))
		local up = 40 * ease(t / 2) + math.max(t - 1, 0) * 34 * B
		ball.Size = V(b, b, b) ball.Position = at + V(0, math.min(up, H * 0.8), 0)
		ball.Color = C3(255, 246, 214):Lerp(C3(236, 96, 26), math.clamp(t / 3.4, 0, 1))
		ball.Transparency = math.clamp((t - 1.5) / 3, 0, 1)
		l.Brightness = 40 * math.max(1 - t / 5, 0)
		if front < 2600 then dome.Size = V(front, front, front) * 2 dome.Transparency = math.clamp(0.25 + front / 2600, 0, 1) else dome.Transparency = 1 end
		if dome.Size.X > 2040 then dome.Transparency = 1 end
		for _, q in dust do
			local r = math.min(front, R * 1.8)
			local p = V(g.X + math.cos(q.a) * r, 0, g.Z + math.sin(q.a) * r)
			q.p.Position = V(p.X, Ground.height(p.X, p.Z) + 3, p.Z)
			if front > R * 1.8 then q.e.Enabled = false end
		end
		local br = 0.3 * ease(t / 1.2) -- гарь теперь даёт сама воронка
		burn.Size = V(0.3, br, br)
		-- волна дошла до камеры: трясёт
		if not hit and front > dist then hit = true Fx.shake = math.max(Fx.shake or 0, math.clamp(4 - dist / (R * 1.6), 0.6, 3.6)) end
		local rise = ease(t / 13)
		local hot = math.max(1 - t / 11, 0)
		for _, q in cloud do
			local s, y, sy
			if q.kind == "cap" then s = 0.14 + 0.86 * ease(t / 12) y = H * rise sy = s
			elseif q.kind == "stem" then s = 0.3 + 0.7 * ease(t / 6) y = 0 sy = math.max(rise, 0.02)
			else s = 0.2 + 0.8 * ease(t / 5) sy = s * 0.6 y = -q.size.Y * sy * 0.22 end -- низ вала утоплен в землю
			q.p.Size = V(q.size.X * s, q.size.Y * sy, q.size.Z * s)
			q.p.CFrame = CF(g + V(0, y + (q.kind == "cap" and 0 or q.size.Y * sy / 2), 0)) * CFrame.Angles(0, t * 0.02, 0)
			-- камера внутри куска: изнанка модели рассыпается на осколки, поэтому кусок тает и остаётся один дым
			local c = q.p.CFrame:PointToObjectSpace(cam.CFrame.Position) / q.p.Size * 2
			q.near = (q.near or 0) + (math.clamp((1.22 - c.Magnitude) / 0.14, 0, 1) - (q.near or 0)) * math.min(dt * 5, 1)
			q.p.Transparency = math.max(math.clamp(1 - t / 0.9, 0, 1), math.clamp((t - (q.kind == "skirt" and 2.6 or 26)) / (q.kind == "skirt" and 0.9 or 9), 0, 1), q.near) -- вал у земли сменяет настоящая пыль, пока его не видно
			if q.sa then q.sa.EmissiveStrength = hot * hot * 7 q.sa.Color = C3(255, 226, 200):Lerp(C3(214, 206, 200), 1 - hot) end
		end
		for _, q in stem do q.p.Position = g + V(math.sin(q.k * 9 + t * 0.2) * 14 * B, H * rise * q.k * 0.95 + 8, math.cos(q.k * 7 + t * 0.2) * 14 * B) end
		for i, q in cap do
			local a = i * 2.4 + t * 0.03
			local r = (i % 3 == 0 and 40 or 60 + 95 * q.r) * B * (0.25 + 0.75 * ease(t / 12))
			q.p.Position = g + V(math.cos(a) * r, H * rise + (i % 3 == 0 and 46 * B or -r * 0.12) + 10, math.sin(a) * r)
		end
		if t > 24 then for _, q in stem do q.e.Enabled = false end for _, q in cap do q.e.Enabled = false end end
		if t > 36 then con:Disconnect() home:Destroy() end
	end)
	Fx.shake = math.max(Fx.shake or 0, 0.4)
end
function Nuke.start()
	task.delay(12, function() local art = RS:FindFirstChild("NukeArt") if art then pcall(function() game:GetService("ContentProvider"):PreloadAsync(art:GetChildren()) end) end end)
end
return Nuke
