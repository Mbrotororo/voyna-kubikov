-- Небо и картинка боя «как с шейдерами» (просьба 1DEX1): своё небо с объёмными облаками для каждой карты (tools/gen/sky.html), тёплое солнце и
-- прохладные тени, сияние, лучи, привыкание глаза к яркости, пылинки в воздухе. Погоду и время ставит Weather (часть напарника), здесь поверх неё только краски.
local RS, Run, L = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("Lighting")
local Map = require(RS.Shared.Map)
local Ground = require(RS.Shared.Ground)
local Parts = require(RS.Shared.GunParts)
local Art = require(RS.Shared.SkyArt) :: any
local Sun = require(script.Parent.UiSun)
local Sky = { order = 7 }
local C, V, NR = Color3.fromRGB, Vector3.new, NumberRange.new
-- bright солнце, exp выдержка, amb и out свет в тени, top тёплый оттенок сверху, diff и spec свет и отражения от неба; воздух: dens, off, air, decay, haze, glare; краски: con, sat, tint
local LOOK = {
	desert = { bright = 4.1, exp = 0, amb = C(66, 64, 72), out = C(108, 104, 112), top = C(44, 25, 2), diff = 0.42, spec = 0.7, dens = 0.25, off = 0.08, air = C(230, 222, 210), decay = C(228, 200, 164), haze = 0.25, glare = 0.12, con = 0.19, sat = 0.17, tint = C(255, 250, 243) },
	forest = { bright = 4, exp = 0.02, amb = C(62, 66, 74), out = C(104, 110, 116), top = C(42, 26, 4), diff = 0.42, spec = 0.7, dens = 0.24, off = 0.1, air = C(222, 226, 226), decay = C(222, 214, 200), haze = 0.35, glare = 0.12, con = 0.19, sat = 0.14, tint = C(255, 251, 243) },
	city = { bright = 4, exp = 0.02, amb = C(62, 66, 76), out = C(102, 108, 118), top = C(44, 26, 4), diff = 0.42, spec = 0.8, dens = 0.25, off = 0.1, air = C(222, 224, 228), decay = C(224, 210, 194), haze = 0.4, glare = 0.12, con = 0.19, sat = 0.14, tint = C(255, 251, 245) },
	winter = { bright = 3.2, exp = -0.05, amb = C(66, 74, 94), out = C(108, 120, 146), top = C(34, 20, 4), diff = 0.4, spec = 0.7, dens = 0.26, off = 0.1, air = C(222, 228, 236), decay = C(222, 212, 204), haze = 0.3, glare = 0.1, con = 0.2, sat = 0.14, tint = C(255, 252, 249) },
}
local own: Sky?, usual: Sky?, look
local plain, dark = false, 0
local set = {}
local function fx(class: string): any return L:FindFirstChildOfClass(class) or Instance.new(class, L) end

-- в ангаре и в начальной комнате своё солнце и своё небо: там возвращаем обычное
function Sky.plain(on: boolean)
	plain = on
	if own and usual then own.Parent, usual.Parent = (not on) and L or nil, on and L or nil end
	local c = workspace.Terrain:FindFirstChildOfClass("Clouds")
	if c and own then c.Enabled = on end
end

-- пылинки и пыльца, которые видно на солнце
local function motes(kind: string)
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency, p.Size = "Пылинки", true, false, false, false, 1, V(46, 22, 46)
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxassetid://" .. string.format("%d", Parts.fx.glow)
	e.Shape, e.ShapeStyle = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume
	e.Color = ColorSequence.new(kind == "forest" and C(255, 246, 196) or C(255, 232, 190))
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.028, 0.012), NumberSequenceKeypoint.new(1, 0.028, 0.012) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.3, 0.45), NumberSequenceKeypoint.new(0.7, 0.45), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime, e.Speed, e.SpreadAngle, e.Acceleration, e.Rate = NR(4, 8), NR(0.2, 1), Vector2.new(180, 180), V(kind == "desert" and 0.5 or 0.1, 0.03, 0.12), 26
	e.LightInfluence, e.LightEmission = 1, 0.5
	e.Parent = p p.Parent = workspace
	return p, e
end

function Sky.start()
	Map.ready()
	local kind, w = Map.kind, workspace:GetAttribute("weather") or "clear"
	if w ~= "clear" then return end -- ночь, туман и осадки как настроил напарник
	look = LOOK[kind]
	local ids = Art[kind] or Art.forest
	if not look then return end
	local d = look
	L.Brightness, L.OutdoorAmbient, L.ColorShift_Top, L.EnvironmentSpecularScale, L.ShadowSoftness = d.bright, d.out, d.top, d.spec, 0.16
	local a = fx("Atmosphere") a.Density, a.Offset, a.Color, a.Decay, a.Haze, a.Glare = d.dens, d.off, d.air, d.decay, d.haze, d.glare
	local cc = fx("ColorCorrectionEffect") cc.Contrast, cc.Saturation, cc.TintColor = d.con, d.sat, d.tint
	local b = fx("BloomEffect") b.Intensity, b.Size, b.Threshold = 0.55, 38, 1.25
	local r = fx("SunRaysEffect") r.Intensity, r.Spread = 0.065, 0.65
	usual = L:FindFirstChildOfClass("Sky")
	if ids and usual then
		own = usual:Clone()
		for side, id in ids do (own :: any)["Skybox" .. side] = "rbxassetid://" .. string.format("%d", id) end
		own.SunAngularSize = 9
		Sky.plain(plain)
	end
	local mote, dust = motes(kind)
	local was, acc = V(0, 0, 0), 0
	local exp = d.exp
	Run.RenderStepped:Connect(function(dt)
		if plain then dust.Enabled = false return end
		local at = workspace.CurrentCamera.CFrame.Position
		acc += dt
		if acc > 0.1 then -- десять раз в секунду
			set.under = Ground.inside(at)
			dust.Enabled = not set.under and (at - was).Magnitude / acc < 90 -- на скорости пылинки не нужны
			was, acc = at, 0
			mote.Position = at
			local high = math.clamp((at.Y - Ground.height(at.X, at.Z) - 60) / 400, 0, 1) -- с высоты дымка гуще у горизонта, но даль видно дальше
			a.Haze, a.Density = d.haze + high * 0.9, d.dens * (1 - high * 0.3)
		end
		-- под землёй темно; глаз привыкает: против солнца прикрылся, в темноте раскрылся
		local want = set.under and 1 or 0
		dark += math.clamp(want - dark, -dt * 1.6, dt * 1.6)
		L.Ambient = d.amb:Lerp(C(20, 19, 21), dark)
		L.EnvironmentDiffuseScale = d.diff * (1 - dark)
		exp += (d.exp - 0.24 * (Sun.now or 0) + 0.3 * dark - exp) * math.min(dt * 1.4, 1)
		L.ExposureCompensation = exp
	end)
end
return Sky
