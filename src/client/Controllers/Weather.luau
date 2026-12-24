-- Свет, небо и погода карты. Карту и погоду выбирает сервер (атрибуты workspace map и weather), у всех одинаково.
local Lighting = game:GetService("Lighting")
local Run = game:GetService("RunService")
local Map = require(game:GetService("ReplicatedStorage").Shared.Map)
local Ground = require(game:GetService("ReplicatedStorage").Shared.Ground)
local View = require(script.Parent:WaitForChild("VoxView")) :: any
local Weather = { order = 6 }

local C = Color3.fromRGB
-- clock время, bright солнце, amb свет в тени, out свет снаружи, top оттенок верха и низа; dens, air, decay, haze, glare: дымка (густота, цвет, даль, мутность, сияние у солнца)
-- sat насыщенность, con контраст, tint общий тон, cover и thick облака, cloud их цвет. Краски приглушённые, солнце низкое и тёплое
local DAY = {
	winter = {
		clock = 14.8, bright = 2.7, amb = C(78, 84, 98), out = C(128, 136, 154), top = C(20, 12, 2), low = C(0, 0, 0), dens = 0.3, air = C(208, 214, 224), decay = C(166, 170, 186), haze = 1.8, glare = 0.35,
		sat = -0.1, con = 0.1, tint = C(253, 251, 250), cover = 0.66, thick = 0.5, cloud = C(238, 240, 246),
	},
	desert = {
		clock = 14.9, bright = 3.2, amb = C(92, 80, 66), out = C(144, 128, 106), top = C(28, 16, 2), low = C(0, 0, 0), dens = 0.31, air = C(224, 204, 172), decay = C(196, 154, 112), haze = 2.1, glare = 0.45,
		sat = -0.08, con = 0.1, tint = C(255, 248, 236), cover = 0.5, thick = 0.4, cloud = C(255, 244, 226),
	},
	city = {
		clock = 14.7, bright = 3.2, amb = C(80, 82, 86), out = C(138, 138, 136), top = C(30, 18, 4), low = C(0, 0, 0), dens = 0.32, air = C(208, 208, 204), decay = C(158, 150, 140), haze = 2, glare = 0.45,
		sat = -0.12, con = 0.12, tint = C(255, 248, 236), cover = 0.6, thick = 0.5, cloud = C(242, 240, 236),
	},
	forest = {
		clock = 14.7, bright = 3.2, amb = C(84, 82, 76), out = C(144, 140, 128), top = C(30, 18, 4), low = C(0, 0, 0), dens = 0.32, air = C(206, 204, 190), decay = C(150, 140, 124), haze = 2.1, glare = 0.45,
		sat = -0.14, con = 0.12, tint = C(255, 246, 230), cover = 0.64, thick = 0.55, cloud = C(240, 238, 232),
	},
}
local function one(class: string): any
	local o = Lighting:FindFirstChildOfClass(class)
	if not o then o = Instance.new(class) o.Parent = Lighting end
	return o
end

-- осадки: облако частиц едет над камерой
local function fallout(kind: string, heavy: boolean): ParticleEmitter
	local p = Instance.new("Part")
	p.Name = "Осадки" p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Transparency = 1
	p.Size = Vector3.new(130, 1, 130)
	local e = Instance.new("ParticleEmitter")
	e.EmissionDirection = Enum.NormalId.Bottom
	e.LightInfluence = 1
	local up = 34
	if kind == "winter" then
		e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		e.Color = ColorSequence.new(C(255, 255, 255))
		e.Size = NumberSequence.new(0.28, 0.2)
		e.Speed = NumberRange.new(7, 12) e.Lifetime = NumberRange.new(6, 8)
		e.SpreadAngle = Vector2.new(22, 22)
		e.Rate = heavy and 700 or 130
		e.Acceleration = Vector3.new(heavy and 3 or 0.6, 0, 0.8)
	elseif kind == "forest" or kind == "city" then
		e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		e.Color = ColorSequence.new(C(190, 208, 224))
		e.Size = NumberSequence.new(0.5)
		e.Squash = NumberSequence.new(3)
		e.Transparency = NumberSequence.new(0.45)
		e.Speed = NumberRange.new(80, 95) e.Lifetime = NumberRange.new(0.8, 1)
		e.Rate = 900
	else -- песчаная буря
		e.Texture = "rbxasset://textures/particles/smoke_main.dds"
		e.Color = ColorSequence.new(C(214, 176, 122))
		e.Size = NumberSequence.new(8, 10)
		e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.86), NumberSequenceKeypoint.new(1, 1) })
		e.Speed = NumberRange.new(2, 5) e.Lifetime = NumberRange.new(3, 5)
		e.Acceleration = Vector3.new(24, 0, 6)
		e.Rate = 60
		up = 14
	end
	if View.Phone then e.Rate *= 0.35 end
	e.Parent = p
	p.Parent = workspace
	Run.Heartbeat:Connect(function() p.Position = workspace.CurrentCamera.CFrame.Position + Vector3.new(0, up, 0) end)
	return e
end

function Weather.start()
	Map.ready()
	local kind = Map.kind :: string
	local w = workspace:GetAttribute("weather") or "clear"
	local d = DAY[kind]
	Lighting.ClockTime = d.clock
	Lighting.GeographicLatitude = -25 -- солнце градусов 30 над землёй: ниже 25 трава и крыши против света белеют
	Lighting.Brightness = d.bright
	Lighting.Ambient, Lighting.OutdoorAmbient = d.amb, d.out
	Lighting.ColorShift_Top, Lighting.ColorShift_Bottom = d.top, d.low
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0.2, 0.3 -- больше: листва и тени синие от неба
	Lighting.ShadowSoftness = 0.22
	Lighting.GlobalShadows = true
	Lighting.FogEnd = 1e6
	one("Sky")
	local a = one("Atmosphere")
	a.Density, a.Offset, a.Color, a.Decay, a.Haze, a.Glare = d.dens, 0.05, d.air, d.decay, d.haze, d.glare
	local cc = one("ColorCorrectionEffect")
	cc.Contrast, cc.Saturation, cc.TintColor = d.con, d.sat, d.tint
	local bloom = one("BloomEffect")
	bloom.Intensity, bloom.Size, bloom.Threshold = 0.45, 22, 1.5
	local rays = one("SunRaysEffect")
	rays.Intensity, rays.Spread = 0.07, 0.75
	local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
	clouds.Cover, clouds.Density, clouds.Color = d.cover, d.thick, d.cloud
	clouds.Parent = workspace.Terrain
	if not View.Phone then -- дальний план чуть мягче ближнего
		local deep = one("DepthOfFieldEffect")
		deep.NearIntensity, deep.FarIntensity, deep.FocusDistance, deep.InFocusRadius = 0, 0.09, 40, 420
	end
	if w == "night" then
		Lighting.ClockTime = 0.4
		Lighting.Brightness = 1.4
		Lighting.Ambient, Lighting.OutdoorAmbient = C(28, 34, 50), C(52, 62, 90)
		a.Color, a.Decay, a.Density = C(44, 56, 84), C(20, 26, 44), 0.2
		bloom.Intensity, bloom.Threshold = 0.7, 1.1
		rays.Enabled = false
		clouds.Color, clouds.Cover = C(60, 68, 90), 0.5
		Lighting.ColorShift_Top = C(0, 0, 0)
	elseif w == "fog" then
		a.Density, a.Haze, a.Offset = 0.56, 5, 0
		Lighting.Brightness = d.bright * 0.6
		clouds.Cover, clouds.Density = 0.9, 0.7
	elseif w == "wet" then
		a.Density, a.Haze, a.Offset = kind == "desert" and 0.52 or 0.42, 4, 0
		Lighting.Brightness = d.bright * 0.55
		cc.Saturation = d.sat - 0.08
		clouds.Cover, clouds.Density, clouds.Color = 0.92, 0.85, d.cloud:Lerp(C(120, 124, 132), 0.6)
	end
	local snow = (w == "wet" or kind == "winter") and fallout(kind, w == "wet") or nil
	-- под землёй темно и осадков нет, светят только лампы
	local amb, bright, dark = Lighting.Ambient, Lighting.EnvironmentDiffuseScale, 0
	task.spawn(function()
		while true do
			local dt = task.wait(0.05)
			local want = Ground.inside(workspace.CurrentCamera.CFrame.Position) and 1 or 0
			if want == dark then continue end
			dark = want > dark and math.min(1, dark + dt * 1.6) or math.max(0, dark - dt * 1.6)
			Lighting.Ambient = amb:Lerp(C(20, 19, 21), dark)
			Lighting.EnvironmentDiffuseScale = bright * (1 - dark)
			if snow then snow.Enabled = dark < 0.5 end
		end
	end)
end

return Weather
