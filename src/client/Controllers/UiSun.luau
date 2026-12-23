-- Блики солнца в объективе: сияние, звезда лучей, полоса и цепочка кружков через центр экрана. Солнце зашло за дом или гору, блики плавно гаснут.
local RS, Run, L = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("Lighting")
local Ui = require(script.Parent.Ui)
local Art = require(RS.Shared.SunArt)
local new = Ui.new
local me = game:GetService("Players").LocalPlayer
local Sun = { order = 72, power = 1 }
local C = Color3.fromRGB
-- место на линии «солнце, центр экрана»: 0 у солнца, 1 в центре, 2 напротив. Размер в долях высоты экрана
local KIT = {
	{ "glow", 0, 1.9, C(255, 214, 158), 0.5 }, { "glow", 0, 0.7, C(255, 240, 214), 0.55 }, { "star", 0, 1.15, C(255, 232, 196), 0.6 }, { "ring", 0, 0.62, C(255, 178, 110), 0.1 },
	{ "line", 0, 1.8, C(255, 206, 150), 0.45, 0.16 },
	{ "ghost", 0.55, 0.05, C(255, 190, 110), 0.22 }, { "ghost", 0.82, 0.11, C(130, 210, 170), 0.1 }, { "ghost", 1.3, 0.07, C(255, 170, 110), 0.16 }, { "ghost", 1.62, 0.2, C(120, 160, 255), 0.08 }, { "ghost", 1.95, 0.09, C(255, 196, 130), 0.12 }, { "ring", 2.35, 0.42, C(150, 220, 200), 0.07 },
}
function Sun.start()
	local gui = Ui.gui("Блики", 1)
	local pics = {}
	for i, k in KIT do pics[i] = new("ImageLabel", gui, { AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1, Image = "rbxassetid://" .. string.format("%d", Art[k[1]]), ImageColor3 = k[4], ImageTransparency = 1 }) end
	local rule = RaycastParams.new() rule.FilterType = Enum.RaycastFilterType.Exclude
	-- пять лучей по краям солнечного диска по очереди: солнце выходит из-за угла постепенно
	local seen, turn, now = { 0, 0, 0, 0, 0 }, 0, 0
	Run.RenderStepped:Connect(function(dt)
		local cam = workspace.CurrentCamera
		local at, dir = cam.CFrame, L:GetSunDirection()
		local p = cam:WorldToViewportPoint(at.Position + dir * 1000)
		local v = cam.ViewportSize
		local want = 0
		if p.Z > 0 and dir.Y > 0 and at.Position.Y < 2500 then
			turn = turn % 5 + 1
			local a = turn * math.pi * 2 / 5
			local aim = (CFrame.lookAt(Vector3.zero, dir) * CFrame.new(math.cos(a) * 0.012, math.sin(a) * 0.012, -1)).Position
			rule.FilterDescendantsInstances = { me.Character, cam }
			seen[turn] = workspace:Raycast(at.Position, aim * 3000, rule) and 0 or 1
			-- у края экрана блики слабеют, а не пропадают рывком
			local edge = math.min(p.X, v.X - p.X, p.Y, v.Y - p.Y) / v.Y
			want = (seen[1] + seen[2] + seen[3] + seen[4] + seen[5]) / 5 * math.clamp(1 + edge / 0.18, 0, 1)
		end
		now += (want - now) * math.min(1, dt * 12)
		Sun.now = now -- сколько солнца в глазах, по нему UiSky прикрывает выдержку
		gui.Enabled = now > 0.01
		if not gui.Enabled then return end
		local s, mid = Vector2.new(p.X, p.Y), v / 2
		local close = 1 - math.clamp((s - mid).Magnitude / v.Y, 0, 1) * 0.5 -- смотришь прямо на солнце: ярче
		for i, k in KIT do
			local o, q = pics[i], s + (mid - s) * k[2]
			local h = k[3] * v.Y
			o.Position = UDim2.fromOffset(q.X, q.Y)
			o.Size = UDim2.fromOffset(h, h * (k[6] or 1))
			o.ImageTransparency = 1 - k[5] * now * close * Sun.power
		end
	end)
end
return Sun
