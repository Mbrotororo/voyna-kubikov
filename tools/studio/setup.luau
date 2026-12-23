-- пол, свет и точка появления для проверочной улицы
local L = game.Lighting
for _, n in { "Земля", "Дорога", "Появление" } do local o = workspace:FindFirstChild(n) if o then o:Destroy() end end
local function P(name, size, at, color, mat)
	local p = Instance.new("Part") p.Name = name p.Anchored = true p.Size = size p.Position = at p.Color = color p.Material = mat
	p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth p.Parent = workspace return p
end
P("Земля", Vector3.new(1400, 8, 1400), Vector3.new(0, -4, 0), Color3.fromRGB(96, 116, 62), Enum.Material.Grass)
P("Дорога", Vector3.new(700, 0.2, 40), Vector3.new(0, 0, -6), Color3.fromRGB(70, 70, 72), Enum.Material.Asphalt)
local s = Instance.new("SpawnLocation") s.Name = "Появление" s.Anchored = true s.Size = Vector3.new(8, 0.4, 8) s.Position = Vector3.new(0, 0.2, 0) s.Transparency = 1 s.CanCollide = false s.Duration = 0 s.Neutral = true s.Parent = workspace
for _, d in s:GetChildren() do d:Destroy() end
L:ClearAllChildren()
L.ClockTime = 16.1 L.GeographicLatitude = -40 L.Brightness = 3.1 L.EnvironmentDiffuseScale = 0.45 L.EnvironmentSpecularScale = 1 L.GlobalShadows = true
L.Ambient = Color3.fromRGB(92, 88, 82) L.OutdoorAmbient = Color3.fromRGB(140, 134, 126) L.ColorShift_Top = Color3.fromRGB(38, 28, 12) L.ShadowSoftness = 0.15 L.ExposureCompensation = 0.1
pcall(function() L.LightingStyle = Enum.LightingStyle.Realistic L.PrioritizeLightingQuality = true end) -- настоящие тени и отражения
local a = Instance.new("Atmosphere") a.Density = 0.26 a.Offset = 0.15 a.Color = Color3.fromRGB(214, 210, 200) a.Decay = Color3.fromRGB(212, 146, 98) a.Glare = 0.3 a.Haze = 1.9 a.Parent = L
local sk = Instance.new("Sky") sk.SunAngularSize = 11 sk.Parent = L
local c = Instance.new("ColorCorrectionEffect") c.Contrast = 0.12 c.Saturation = 0.14 c.TintColor = Color3.fromRGB(255, 246, 234) c.Parent = L
local b = Instance.new("BloomEffect") b.Intensity = 0.55 b.Size = 26 b.Threshold = 1.35 b.Parent = L
local r = Instance.new("SunRaysEffect") r.Intensity = 0.06 r.Spread = 0.5 r.Parent = L
workspace.StreamingEnabled = false
return "ok"
