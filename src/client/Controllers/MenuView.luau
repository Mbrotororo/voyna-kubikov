-- Живой вид из ворот ангара. Слои сняты из Blender (tools/base/live.py) и лежат на одной плоскости: небо, облака, горы с базой, машины, вода, блики.
-- View.build(плоскость) ставит слои, View.step(dt) двигает их, View.sun говорит, насколько сейчас открыто солнце: 1 ясно, 0 за облаком.
local RS = game:GetService("ReplicatedStorage")
local Art = require(RS.Shared.ViewArt)
local SunArt = require(RS.Shared.SunArt)
local View = { sun = 1 }
local W, H = 2048, 853
local SUN = Vector2.new(0.5 - 0.17, 1 - (0.15 - (0.1125 - 1 / 4.8)) * 2.4) -- где солнце на снимке: SX и SY из view.py
local C = Color3.fromRGB
local now, steps, box, sheet = 0, {}, nil, nil
local wins, plane, seenAt = {}, nil, nil -- окна зала, плоскость вида, где камера была в прошлый раз

local function id(n) return "rbxassetid://" .. string.format("%d", n) end
local function pic(img, x, y, w, h, z, more)
	local o = Instance.new("ImageLabel")
	o.BackgroundTransparency, o.Image, o.ZIndex = 1, type(img) == "number" and id(img) or id(Art.id[img]), z
	o.Position, o.Size = UDim2.fromScale(x, y), UDim2.fromScale(w, h)
	for k, v in more or {} do (o :: any)[k] = v end
	o.Parent = box
	return o
end
local function each(f) table.insert(steps, f) end
-- лист кадров: показывает по одному, fps кадров в секунду
local function film(name, z, fps)
	local q = Art[name]
	local o = pic(name, q.x, q.y, q.w, q.h, z, { ImageRectSize = Vector2.new(q.pw, q.ph) })
	each(function(t) local i = math.floor(t * fps) % q.n o.ImageRectOffset = Vector2.new(i % 4 * q.pw, i // 4 * q.ph) end)
	return o
end
local function full(name, z) return { pic(name .. "1", 0, 0, 0.5005, 1, z), pic(name .. "2", 0.5, 0, 0.5, 1, z) } end

-- окно зала: за стеклом тот же вид. side: окно в боковой стене, там видны горы по сторону
function View.window(cf: CFrame, w: number, h: number, side: boolean, parent: Instance)
	local p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size, p.CFrame, p.Color, p.Material = Vector3.new(w, h, 0.04), cf, C(120, 100, 96), Enum.Material.SmoothPlastic p.Parent = parent
	local g = Instance.new("SurfaceGui") g.Face, g.SizingMode, g.CanvasSize = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(320, math.floor(320 * h / w))
	g.LightInfluence, g.Brightness, g.MaxDistance, g.ClipsDescendants, g.Parent = 0, 1.25, 0, true, p
	local all = Instance.new("Frame") all.BackgroundTransparency = 1 all.Parent = g
	local keepBox = box box = all full("sky", 1) full("front", 2) full("near", 3)
	-- стекло чуть отсвечивает
	local gl = Instance.new("Frame") gl.Size, gl.BackgroundColor3, gl.BackgroundTransparency, gl.BorderSizePixel, gl.ZIndex = UDim2.fromScale(1, 1), C(255, 214, 160), 0.86, 0, 4 gl.Parent = g
	box = keepBox
	table.insert(wins, { f = all, at = cf.Position, w = w, h = h, side = side })
end
-- картинка в окне сдвигается вслед за взглядом, как настоящая даль
local function look()
	local c = workspace.CurrentCamera.CFrame.Position
	if seenAt and (seenAt - c).Magnitude < 0.01 then return end
	seenAt = c
	local mid, pw, ph = plane.Position, plane.Size.X, plane.Size.Y
	for _, q in wins do
		local u0, u1, v0, v1
		if q.side then
			local dx = c.X - q.at.X
			local function u(z) return 0.5 + (math.atan2(c.Z - z, dx) - 0.87) / 1.15 end
			u0, u1 = u(q.at.Z + q.w / 2), u(q.at.Z - q.w / 2)
			local d = math.sqrt(dx * dx + (c.Z - q.at.Z) ^ 2)
			local function v(y) return 1 - ((y - c.Y) / d + 0.0958) * 2.4 end
			v0, v1 = v(q.at.Y + q.h / 2), v(q.at.Y - q.h / 2)
		else
			local k = (mid.Z - c.Z) / (q.at.Z - c.Z)
			local function u(x) return (c.X + (x - c.X) * k - mid.X) / pw + 0.5 end
			local function v(y) return 0.5 - (c.Y + (y - c.Y) * k - mid.Y) / ph end
			u0, u1, v0, v1 = u(q.at.X - q.w / 2), u(q.at.X + q.w / 2), v(q.at.Y + q.h / 2), v(q.at.Y - q.h / 2)
		end
		q.f.Size = UDim2.fromScale(1 / (u1 - u0), 1 / (v1 - v0))
		q.f.Position = UDim2.fromScale(-u0 / (u1 - u0), -v0 / (v1 - v0))
	end
end
-- одна картина на два места: ворота ангара и даль лётного поля
function View.show(back: Part)
	if not box then View.build(back) end
	plane = back sheet.Parent = back seenAt = nil
end
-- продолжение вида в стороны: та же картина в зеркале, края сходятся без шва
function View.side(p: Part, dx: number)
	local g = Instance.new("SurfaceGui") g.Face, g.SizingMode, g.CanvasSize = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(W, H)
	g.LightInfluence, g.Brightness, g.MaxDistance, g.ClipsDescendants, g.ZIndexBehavior = 0, 1.2, 0, true, Enum.ZIndexBehavior.Global g.Parent = p
	local was = box
	box = Instance.new("Frame") box.Size, box.BackgroundTransparency, box.ClipsDescendants = UDim2.fromScale(1, 1), 1, true box.Parent = g
	for z, n in { "sky", "front", "near" } do
		for i, h in { "2", "1" } do pic(n .. h, (i - 1) * 0.5, 0, 0.5005, 1, z, { ImageRectSize = Vector2.new(-1024, 1024), ImageRectOffset = Vector2.new(1024, 0) }) end
	end
	-- сияние солнца переходит через край кадра
	for _, q in { { 1.7, 2, C(255, 200, 128), 0.2 }, { 1.1, 14, C(255, 222, 170), 0.6 } } do pic(SunArt.glow, SUN.X - dx, SUN.Y, q[1] * H / W, q[1], q[2], { AnchorPoint = Vector2.new(0.5, 0.5), ImageColor3 = q[3], ImageTransparency = q[4] }) end
	box = was
end
function View.build(back: Part)
	if box then return end
	plane = back
	local g = Instance.new("SurfaceGui") g.Face, g.SizingMode, g.CanvasSize = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(W, H)
	g.LightInfluence, g.Brightness, g.MaxDistance, g.ClipsDescendants, g.ZIndexBehavior = 0, 1.2, 0, true, Enum.ZIndexBehavior.Global g.Parent = back sheet = g
	box = Instance.new("Frame") box.Size, box.BackgroundTransparency, box.ClipsDescendants = UDim2.fromScale(1, 1), 1, true box.Parent = g
	full("sky", 1)
	-- облака плывут кольцом, второй ряд выше, крупнее и быстрее
	for i, q in { { 1 / 260, 0, 1, 0 }, { 1 / 170, -0.16, 1.5, 0.35 } } do
		local a, b = pic("cloud", 0, q[2], q[3], q[3], 1 + i, { ImageTransparency = q[4] }), pic("cloud", 0, q[2], q[3], q[3], 1 + i, { ImageTransparency = q[4] })
		each(function(t) local x = (t * q[1] / q[3]) % 1 * q[3] a.Position = UDim2.fromScale(x, q[2]) b.Position = UDim2.fromScale(x - q[3], q[2]) end)
	end
	-- солнце дышит: сияние и медленно вращающаяся звезда лучей, облако его притушивает
	local function spot(n, h, z, col) return pic(SunArt[n], SUN.X, SUN.Y, h * H / W, h, z, { AnchorPoint = Vector2.new(0.5, 0.5), ImageColor3 = col, ImageTransparency = 1 }) end
	local halo, core, star, star2 = spot("glow", 1.7, 4, C(255, 200, 128)), spot("glow", 0.7, 4, C(255, 246, 226)), spot("star", 1.15, 14, C(255, 226, 180)), spot("star", 0.8, 14, C(255, 236, 206))
	local over = spot("glow", 1.1, 14, C(255, 222, 170)) -- то же сияние поверх гор: контровой свет съедает край
	each(function(t)
		local s = math.clamp(0.88 + 0.3 * math.noise(t / 11, 3.3) + 0.25 * math.noise(t / 29, 8.1), 0.6, 1)
		View.sun = s
		halo.ImageTransparency = 1 - 0.85 * s core.ImageTransparency = 1 - 0.95 * s over.ImageTransparency = 1 - 0.42 * s
		star.ImageTransparency = 1 - 0.8 * s * (0.8 + 0.2 * math.sin(t * 0.9)) star2.ImageTransparency = 1 - 0.65 * s * (0.75 + 0.25 * math.sin(t * 1.4 + 2))
		star.Rotation = t * 1.1 star2.Rotation = 20 - t * 1.7
		local k = 1.7 + 0.08 * math.sin(t * 0.6) halo.Size = UDim2.fromScale(k * H / W, k)
	end)
	-- горы, лес, база: чуть темнеют, когда солнце за облаком
	local land = full("front", 5)
	local near = full("near", 10)
	each(function() local k = 0.8 + 0.2 * View.sun local c = Color3.new(k, k * 0.99, k + (1 - k) * 0.25) for i = 1, 2 do land[i].ImageColor3 = c near[i].ImageColor3 = c end end)
	-- туман ползёт по лесу
	for i, q in { { 1 / 130, 0.52, 0.2, 0.62 }, { -1 / 190, 0.6, 0.16, 0.7 } } do
		local a, b = pic("fog", 0, q[2], 1, q[3], 6, { ImageTransparency = q[4] }), pic("fog", 0, q[2], 1, q[3], 6, { ImageTransparency = q[4] })
		each(function(t) local x = (t * q[1]) % 1 a.Position = UDim2.fromScale(x, q[2]) b.Position = UDim2.fromScale(x - 1, q[2]) end)
	end
	film("radar", 7, 5) film("sock", 11, 7) film("flagr", 11, 11) film("flagb", 11, 11)
	-- машины по полосе: то одна, то другая, в обе стороны, с зажжёнными фарами
	local cars = { "c_truck", "c_jeep", "c_btr", "c_tank", "c_jeep" }
	local speed = { c_truck = 24, c_jeep = 14, c_btr = 19, c_tank = 27 } -- за сколько секунд проезжает кадр
	for line = 1, 2 do
		local car = pic("c_jeep", -1, 0, 0.1, 0.1, 8)
		local lamp = pic(SunArt.glow, -1, 0, 0.03, 0.03 * W / H, 9, { AnchorPoint = Vector2.new(0.5, 0.5), ImageColor3 = C(255, 240, 200) })
		local x, dir, name, rest = 2, 1, "c_jeep", line * 5 - 4
		each(function(t, dt)
			local q = Art[name]
			if x > 1.15 or x < -0.25 then
				rest -= dt
				if rest > 0 then return end
				rest = 3 + math.random() * 8 dir = line == 1 and 1 or -1 name = cars[math.random(#cars)] q = Art[name] x = dir > 0 and -0.2 or 1.1
				car.Image = id(Art.id[name]) car.Size = UDim2.fromScale(q.w, q.h)
				car.ImageRectSize = Vector2.new(-q.pw * dir, q.ph) car.ImageRectOffset = Vector2.new(dir > 0 and q.pw or 0, 0) -- на снимке машина смотрит влево
			end
			x += dir * dt / speed[name]
			local y = q.y + (line - 1) * 0.012 + math.abs(math.sin(t * 9)) * 0.0007
			car.Position = UDim2.fromScale(x, y)
			lamp.Position = UDim2.fromScale(x + (dir > 0 and q.w * 0.97 or q.w * 0.03), y + q.h * 0.56)
			lamp.ImageTransparency = 0.25 + 0.1 * math.sin(t * 13)
		end)
	end
	-- стая птиц: летит от края к краю, иногда планирует
	local flock = {}
	for i = 1, 9 do flock[i] = { o = pic("bird", -1, 0, 0.012, 0.012 * W / H, 12, { ImageRectSize = Vector2.new(64, 64) }), dx = -math.abs(i - 5) * 0.016 - math.random() * 0.006, dy = (i - 5) * 0.012 + math.random() * 0.008, f = math.random() * 6 } end
	each(function(t)
		local k = (t % 46) / 34 -- 34 секунды летят, потом небо отдыхает
		for _, b in flock do
			local glide = math.noise(t * 0.3, b.f) > 0.12
			b.o.ImageRectOffset = Vector2.new((glide and 1 or math.floor(t * 9 + b.f) % 6) * 64, 0)
			b.o.Position = UDim2.fromScale(-0.1 + k * 1.25 + b.dx, 0.33 - k * 0.14 + b.dy + math.sin(t * 0.8 + b.f) * 0.006)
		end
	end)
	-- вода на бетоне блестит двумя узорами, они переливаются друг в друга
	for i = 1, 2 do
		local o = pic("glit" .. i, 0, Art.glit, 1, 1 - Art.glit, 13)
		each(function(t) o.ImageTransparency = 1 - View.sun * (0.5 + 0.5 * math.sin(t * 1.7 + i * math.pi)) * (0.75 + 0.25 * math.sin(t * 5.3 + i)) end)
	end
	-- красные огни на вышке и мачтах
	local n = 0
	for k, p in Art.spots do
		n += 1 local at = n * 0.37
		local o = pic(SunArt.glow, p.X, p.Y, 0.022, 0.022 * W / H, 12, { AnchorPoint = Vector2.new(0.5, 0.5), ImageColor3 = C(255, 60, 40) })
		each(function(t) o.ImageTransparency = (t + at) % 1.6 < 0.28 and 0 or 1 end)
	end
	-- блики в объективе через середину кадра
	for _, q in { { 0.45, 0.09, C(255, 190, 110), 0.2 }, { 0.8, 0.2, C(130, 210, 170), 0.09 }, { 1.25, 0.12, C(255, 170, 110), 0.14 }, { 1.7, 0.34, C(120, 160, 255), 0.07 } } do
		local o = pic(SunArt.ghost, SUN.X + (0.5 - SUN.X) * q[1], SUN.Y + (0.5 - SUN.Y) * q[1], q[2] * H / W, q[2], 15, { AnchorPoint = Vector2.new(0.5, 0.5), ImageColor3 = q[3] })
		each(function() o.ImageTransparency = 1 - q[4] * View.sun end)
	end
end
function View.step(dt: number)
	if not box then return end
	now += dt
	for _, f in steps do f(now, dt) end
	look()
end
return View
