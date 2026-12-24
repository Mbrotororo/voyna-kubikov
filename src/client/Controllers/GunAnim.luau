-- Движения оружия в руках: перезарядка, бросок, удар, лечение. Каждая функция по доле времени k (0..1) отдаёт позу.
-- Поза: gun сдвиг оружия вокруг рукояти, left/right цель кисти (точка у оружия), mag/part сдвиг деталей, slide 0..1 ход затвора.
local Anim = {}
local V, rad = Vector3.new, math.rad
local function A(rx, ry, rz, x, y, z) return CFrame.new(x or 0, y or 0, z or 0) * CFrame.Angles(rad(rx), rad(ry), rad(rz)) end
local I = CFrame.identity
Anim.A = A

-- значение по ключам {время, значение, время, значение…} с мягким ходом
local function K(k, t)
	local n = #t
	if k <= t[1] then return t[2] end
	for i = 3, n, 2 do
		if k <= t[i] then
			local a, b = t[i - 1], t[i + 1]
			local u = (k - t[i - 2]) / math.max(t[i] - t[i - 2], 1e-4)
			u = u * u * (3 - 2 * u)
			return type(a) == "number" and a + (b - a) * u or a:Lerp(b, u)
		end
	end
	return t[n]
end
Anim.K = K

local function around(p, cf) return CFrame.new(p) * cf * CFrame.new(-p) end
Anim.around = around

-- магазин: c середина магазина, empty: патронник пуст, надо дёрнуть затвор
local reload = {}
function reload.ak(k, g, c, empty)
	local tilt = A(10, 16, -26, -0.05, 0.12, 0.08)
	local lip = c + V(0, 0.32, -0.2)
	local out = A(0, 0, 0, -0.3, -1.7, 0.35)
	local mag = K(k, { 0.13, I, 0.21, around(lip, A(-32, 0, 0)), 0.31, out * A(-40, 0, 20), 0.36, out * A(-30, 0, 0), 0.5, around(lip, A(-30, 0, 0)) * CFrame.new(0, -0.34, -0.02), 0.57, around(lip, A(-24, 0, 0)), 0.64, I })
	local hold = V(-0.06, -0.26, 0)
	local bolt = g.eject + V(0.16, 0.0, 0.02)
	local grip = g.grip + V(0.015, -0.03, 0.03)
	local hand = K(k, { 0, g.fore, 0.12, c + hold, 0.65, c + hold, 0.76, g.fore })
	if k > 0.12 and k < 0.65 then hand = mag * (c + hold) elseif k <= 0.12 or k > 0.76 then hand = g.fore end
	-- затвор справа: правая кисть уходит с рукояти, оттягивает и отпускает
	local s = empty and K(k, { 0.79, 0, 0.85, 1, 0.87, 1, 0.89, 0 }) or 0
	local right = nil
	if empty and k > 0.7 and k < 0.97 then right = K(k, { 0.7, grip, 0.78, bolt, 0.89, bolt + V(0.05, 0, g.back + 0.1), 0.97, grip }) if k > 0.79 and k < 0.87 then right = bolt + V(0, 0, s * g.back) end end
	local open = A(9, 13, -30, -0.1, 0.12, -0.12)
	local gun = empty and K(k, { 0, I, 0.12, tilt, 0.55, tilt, 0.6, tilt * A(3, 0, 0, 0, -0.03, 0), 0.66, tilt * A(-3, 0, 0, 0, 0.04, 0), 0.76, open, 0.85, open * A(3, 0, 0, 0, 0, 0.09), 0.89, open * A(-2, 0, 0, 0, 0, -0.03), 0.92, open, 1, I })
		or K(k, { 0, I, 0.12, tilt, 0.55, tilt, 0.6, tilt * A(3, 0, 0, 0, -0.03, 0), 0.67, tilt * A(-3, 0, 0, 0, 0.05, 0), 0.75, tilt, 1, I })
	return { gun = gun, left = hand, right = right, mag = mag, slide = s, noMag = k > 0.3 and k < 0.36 }
end
function reload.m4(k, g, c, empty)
	local tilt = A(8, 18, -20, -0.05, 0.1, 0.06)
	local out = CFrame.new(-0.35, -1.7, 0.3)
	local mag = K(k, { 0.14, I, 0.2, CFrame.new(0, -0.4, 0.05), 0.3, out * A(20, 0, 20), 0.36, out, 0.5, CFrame.new(0, -0.5, 0.04) * A(-6, 0, 0), 0.6, I })
	local hold = V(-0.06, -0.24, 0.02)
	local tap = V(-0.16, 0, (g.eject and g.eject.Z or 0) + 0.12)
	local hand = K(k, { 0, g.fore, 0.13, c + hold, 0.62, c + hold, 0.74, empty and tap or g.fore, 0.8, empty and tap + V(0.05, 0, 0) or g.fore, 0.96, g.fore })
	if k > 0.13 and k < 0.62 then hand = mag * (c + hold) end
	local s = empty and K(k, { 0, 1, 0.79, 1, 0.81, 0 }) or 0
	return { gun = K(k, { 0, I, 0.12, tilt, 0.55, tilt, 0.6, tilt * A(4, 0, 0, 0, 0.06, 0), 0.67, tilt, 0.79, A(5, 12, -14, 0, 0.05, 0.03), 0.82, A(3, 10, -12, 0, 0.03, 0.05), 1, I }), left = hand, mag = mag, slide = s, noMag = k > 0.3 and k < 0.36 }
end
function reload.box(k, g, c, empty)
	local tilt = A(14, 24, -16, -0.02, 0.18, 0.1)
	local out = CFrame.new(-1.0, -1.8, 0.4)
	local mag = K(k, { 0.2, I, 0.25, CFrame.new(-0.1, -0.12, 0) * A(0, 0, -8), 0.35, out * A(0, 0, -30), 0.42, out, 0.55, CFrame.new(-0.16, -0.3, 0) * A(0, 0, -10), 0.61, CFrame.new(0, -0.05, 0), 0.64, I })
	local hold = V(-0.2, -0.24, 0)
	local top = V(-0.02, 0.24, c.Z - 0.05)
	local bolt = V(g.id == "pkm" and 0.18 or 0.16, 0, g.id == "pkm" and 0.6 or 1.85)
	local hand = K(k, { 0, g.fore, 0.08, top, 0.12, top + V(0, 0.2, 0), 0.19, c + hold, 0.65, c + hold, 0.7, top + V(0, 0.18, 0), 0.73, top, 0.76, top, 0.81, bolt, 0.9, bolt, 0.98, g.fore })
	if k > 0.19 and k < 0.65 then hand = mag * (c + hold) end
	local s = K(k, { 0.81, 0, 0.86, 1, 0.885, 1, 0.905, 0 })
	if k > 0.81 and k < 0.9 then hand = bolt + V(0, 0, s * g.back) end
	return { gun = K(k, { 0, I, 0.1, tilt, 0.6, tilt, 0.64, tilt * A(2, 0, -3, 0, 0.05, 0), 0.73, tilt * A(3, 0, 0, 0, -0.05, 0), 0.8, A(8, 4, 8, 0, 0.1, 0.03), 0.86, A(6, 4, 8, 0, 0.1, 0.12), 0.91, A(9, 4, 6, 0, 0.1, 0), 1, I }), left = hand, mag = mag, slide = s, noMag = k > 0.35 and k < 0.42 }
end
function reload.pistol(k, g, c, empty)
	local tilt = A(18, 14, -24, -0.06, 0.16, 0.1)
	local ax = V(0, -1, 0.3).Unit -- магазин выходит вдоль рукояти
	local pouch = V(-0.7, -1.5, 0.9)
	local mag = k < 0.33 and K(k, { 0.1, I, 0.14, CFrame.new(ax * 0.12), 0.3, CFrame.new(ax * 2.6) }) or K(k, { 0.33, CFrame.new(pouch), 0.5, CFrame.new(ax * 0.75), 0.6, I })
	local rest = g.grip + V(-0.17, -0.04, -0.06)
	local hold = c + V(-0.02, -0.26, 0.05)
	local top = V(0, 0.1, 0.12)
	local hand = K(k, { 0, rest, 0.1, rest, 0.3, pouch + hold, 0.62, hold, 0.72, top, 0.86, top, 0.97, rest })
	if k > 0.33 and k < 0.62 then hand = mag * hold end
	local s = empty and K(k, { 0, 1, 0.72, 1, 0.78, 1.1, 0.81, 0 }) or K(k, { 0.72, 0, 0.78, 1, 0.81, 0 })
	if k > 0.72 and k < 0.81 then hand = top + V(0, 0, (s - 0.6) * g.back) end
	return { gun = K(k, { 0, I, 0.1, tilt, 0.56, tilt, 0.61, tilt * A(5, 0, 0, 0, 0.07, 0), 0.68, tilt, 0.78, A(4, 4, -10, 0, 0.08, 0.1), 0.82, A(10, 3, -6, 0, 0.06, -0.02), 1, I }), left = hand, mag = mag, slide = s, noMag = k > 0.3 and k < 0.33 }
end
-- один патрон в дробовик
function reload.pump(k, g)
	local tilt = A(12, 14, -34, -0.04, 0.16, 0.08)
	local pouch = V(-0.35, -1.2, 0.5)
	local port = V(0, -0.24, 0.22)
	local hand = K(k, { 0, port + V(0, -0.05, 0.05), 0.35, pouch, 0.72, port + V(0, -0.06, 0.12), 0.92, port + V(0, 0.03, -0.12), 1, port + V(0, -0.05, 0.05) })
	return { gun = tilt * K(k, { 0, I, 0.72, I, 0.9, A(-3, 0, 0, 0, 0.04, 0), 1, I }), left = hand, shell = k > 0.34 and k < 0.93, slide = 0 }
end
function reload.rocket(k, g)
	local tilt = A(13, 30, 8, 0.05, -0.12, -0.25)
	local far = CFrame.new(-0.9, -2.2, 0.2) * A(10, 30, 0)
	local at = V(0, 0, -2.45)
	local r = K(k, { 0.2, far, 0.45, CFrame.new(-0.08, -0.1, -1.0) * A(0, 6, 0), 0.52, CFrame.new(0, 0, -0.9), 0.7, CFrame.new(0, 0, -0.06), 0.73, CFrame.new(0, 0, -0.06), 0.76, I })
	local hand = K(k, { 0, g.fore, 0.18, far * at, 0.78, at, 0.84, V(0, -0.05, -0.93), 0.89, V(0, -0.08, -0.85), 0.98, g.fore })
	if k > 0.18 and k < 0.78 then hand = r * (at + V(0, -0.12, 0)) end
	return { gun = K(k, { 0, I, 0.18, tilt, 0.7, tilt, 0.76, tilt * A(0, 0, 0, 0, 0, 0.08), 0.8, tilt, 1, I }), left = hand, rocket = r, noRocket = k < 0.2, slide = 0 }
end
function reload.tube(k, g)
	local low = A(-38, 24, 16, 0.3, -2.6, 0.7)
	return { gun = K(k, { 0, I, 0.3, low, 0.52, low, 0.84, A(4, -3, 0, 0, 0.05, 0.04), 1, I }), slide = 0 }
end
-- затвор на рукояти: насколько отведён, насколько повёрнут вверх и где в это время кисть. t: секунды после выстрела, q: во сколько раз медленнее
function Anim.cycle(t, g, q)
	t /= q or 1
	local s, up = K(t, { 0.34, 0, 0.48, 1, 0.56, 1, 0.7, 0 }), K(t, { 0.24, 0, 0.34, 1, 0.7, 1, 0.8, 0 })
	local at = CFrame.Angles(0, 0, rad(62 * up)) * g.knob + V(0.03, 0.02, s * g.back + 0.03)
	local rest = g.grip + V(0.015, -0.03, 0.03)
	local hand = nil
	if t > 0.08 and t < 1 then hand = t < 0.24 and K(t, { 0.08, rest, 0.24, at }) or t > 0.8 and K(t, { 0.8, at, 1, rest }) or at end
	return s, up, hand
end
-- винтовка с магазином и ручным затвором: магазин как у автомата, потом затвор
function reload.bolt(k, g, c, empty)
	local P = reload.ak(k, g, c, false)
	if empty and k > 0.68 then P.slide, P.lift, P.right = Anim.cycle((k - 0.68) / 0.32, g) end
	return P
end
-- Мосина: открыл затвор, вдавил обойму сверху, закрыл
function reload.clip(k, g)
	local tilt = A(10, 12, -20, -0.04, 0.1, 0.06)
	local pouch, port = V(-0.5, -1.4, 0.8), g.eject + V(-0.05, 0.16, 0)
	local s, up = K(k, { 0.14, 0, 0.22, 1, 0.76, 1, 0.84, 0 }), K(k, { 0.09, 0, 0.14, 1, 0.84, 1, 0.9, 0 })
	local at = CFrame.Angles(0, 0, rad(62 * up)) * g.knob + V(0.03, 0.02, s * g.back + 0.03)
	local rest = g.grip + V(0.015, -0.03, 0.03)
	local right = k < 0.09 and K(k, { 0, rest, 0.09, at }) or k > 0.9 and K(k, { 0.9, at, 1, rest }) or at
	local left = K(k, { 0.2, g.fore, 0.34, pouch, 0.5, port, 0.55, port, 0.66, port + V(0, -0.12, 0), 0.72, port + V(-0.2, 0.05, 0), 0.86, g.fore })
	return { gun = K(k, { 0, I, 0.12, tilt, 0.55, tilt, 0.63, tilt * A(4, 0, 0, 0, -0.05, 0), 0.68, tilt, 0.84, tilt * A(-2, 0, 0, 0, 0, -0.03), 1, I }), left = left, right = right, slide = s, lift = up, shell = k > 0.32 and k < 0.66 }
end
-- обрез: стволы откидываются вниз на шарнире, два патрона разом, захлопнул
local HINGE = V(0, -0.061, 0.036)
function reload.double(k, g)
	local tilt = A(14, 16, -14, -0.06, 0.1, 0.05)
	local open = K(k, { 0.12, 0, 0.24, 1, 0.72, 1, 0.8, 0 })
	local mag = around(HINGE, A(-40 * open, 0, 0))
	local pouch, port = V(-0.6, -1.3, 0.9), mag * V(0, 0.06, 0.14)
	local hold = mag * g.fore
	local left = K(k, { 0.28, hold, 0.42, pouch, 0.56, port, 0.64, port + V(0, -0.03, -0.1), 0.72, hold })
	return { gun = K(k, { 0, I, 0.12, tilt, 0.2, tilt * A(8, 0, 0, 0, 0.05, 0), 0.7, tilt * A(4, 0, 0, 0, 0.04, 0), 0.79, tilt * A(-6, 0, 0, 0, 0.03, 0), 0.84, tilt, 1, I }), left = left, mag = mag, shell = k > 0.4 and k < 0.63, slide = 0 }
end
function reload.flame(k, g)
	local low = A(-30, 20, 12, 0.2, -2.1, 0.5)
	return { gun = K(k, { 0, I, 0.25, low, 0.6, low, 0.88, A(3, -2, 0, 0, 0.04, 0.03), 1, I }), slide = 0 }
end
Anim.reload = reload

-- бросок: чека, замах, бросок (отпускаем на THROW), следующая граната
Anim.THROW = 0.62
function Anim.throw(k, g, next)
	local ring = V(-0.2, 0.3, 0.06)
	local gun = K(k, { 0, I, 0.14, A(8, 10, 8, -0.24, 0.12, -0.5), 0.3, A(8, 10, 8, -0.24, 0.12, -0.5), 0.5, A(62, -10, -20, 0.28, 0.72, 0.95), 0.545, A(62, -10, -20, 0.28, 0.72, 0.95), 0.64, A(-50, 6, 10, -0.28, 0.42, -0.85), 0.74, A(-80, 0, 20, -0.3, -1.4, -0.2), 0.78, A(0, 0, 0, 0.2, -1.6, 0.4), 1, I })
	local left = K(k, { 0, V(-0.6, -0.6, 0.5), 0.13, ring, 0.2, ring, 0.3, ring + V(-0.6, -0.15, 0.1), 0.42, V(-1.1, -0.7, 0.4), 1, V(-0.9, -1.2, 0.7) })
	local pull = K(k, { 0.2, I, 0.3, CFrame.new(-0.6, -0.15, 0.1) * A(0, 50, 0) })
	return { gun = gun, left = left, ring = pull, noRing = k > 0.33 and k < 0.78, hide = k > Anim.THROW and k < 0.78 or (k >= 0.78 and not next), free = k > 0.42 }
end

-- кувалда: замах над головой, удар на HIT
Anim.HIT = { hammer = 0.47, wrench = 0.4, m9knife = 0.36, mpl50 = 0.42 }
Anim.rest = {
	hammer = CFrame.fromOrientation(rad(24), rad(48), 0), wrench = A(28, 18, -10), saw = A(6, 8, -26, 0.06, -0.04, -0.1), m9knife = A(34, 26, -12), mpl50 = A(34, 20, -12), medkit = A(-24, 172, 0), bandage = A(10, 24, -14), rgd5 = A(6, 24, -6), m18 = A(6, 24, -6), molotov = A(8, 20, -8), tm62 = A(16, 0, 0),
}
-- куда смотрит боёк: вверх, влево, крен; потом сдвиг правой кисти. Удары: 1 сверху, 2 наискось справа, 3 сбоку слева
local RH = Anim.rest.hammer
local function to(p, y, r, x, up, z) return RH:Inverse() * CFrame.new(x, up, z) * CFrame.fromOrientation(rad(p), rad(y), rad(r)) end
local SWING = {
	{ 0, I, 0.26, to(84, 10, 0, -0.14, 0.3, -0.42), 0.37, to(100, 10, 0, -0.14, 0.36, -0.4), 0.47, to(2, 4, 0, -0.18, 0.16, -0.5), 0.55, to(-20, 3, 0, -0.18, 0.04, -0.46), 0.66, to(-18, 5, 0, -0.16, 0.03, -0.4), 1, I },
	{ 0, I, 0.26, to(56, -48, -20, 0.06, 0.26, -0.36), 0.37, to(62, -62, -26, 0.1, 0.3, -0.34), 0.47, to(4, 8, 24, -0.14, 0.16, -0.5), 0.55, to(-18, 44, 34, -0.24, 0.02, -0.4), 0.66, to(-18, 48, 30, -0.24, 0.02, -0.36), 1, I },
	{ 0, I, 0.26, to(30, 100, 50, -0.26, 0.24, 0.02), 0.37, to(32, 112, 60, -0.3, 0.26, -0.12), 0.47, to(6, 6, -30, -0.1, 0.18, -0.5), 0.55, to(-6, -42, -46, 0.06, 0.08, -0.4), 0.66, to(-8, -46, -44, 0.08, 0.06, -0.36), 1, I },
}
Anim.SWINGS = #SWING
function Anim.hammer(k, _, var) return { gun = K(k, SWING[var or 1] or SWING[1]) } end
function Anim.wrench(k) return { gun = K(k, { 0, I, 0.25, A(26, -8, -30, 0.05, 0.22, 0.2), 0.42, A(-34, 10, 34, -0.24, 0.06, -0.45), 0.6, A(-30, 10, 30, -0.22, 0.06, -0.4), 1, I }) } end
-- нож: укол вперёд или взмах наискось. Лопатка рубит сверху
function Anim.m9knife(k, _, var)
	if var == 2 then return { gun = K(k, { 0, I, 0.24, A(10, -50, -50, 0.24, 0.16, 0.05), 0.38, A(-18, 22, -70, -0.16, 0.08, -0.55), 0.56, A(-20, 60, -80, -0.42, 0, -0.3), 1, I }) } end
	return { gun = K(k, { 0, I, 0.24, A(-14, -6, -20, 0.08, 0.1, 0.3), 0.38, A(-30, 0, -40, -0.22, 0.14, -0.85), 0.52, A(-30, 0, -36, -0.2, 0.12, -0.76), 1, I }) }
end
function Anim.mpl50(k) return { gun = K(k, { 0, I, 0.27, A(34, -10, -24, 0.06, 0.3, 0.2), 0.43, A(-42, 8, 26, -0.26, 0.04, -0.5), 0.6, A(-38, 8, 24, -0.24, 0.02, -0.42), 1, I }) } end
function Anim.mine(k) return { gun = K(k, { 0, I, 0.35, A(-10, 0, 0, 0, -0.35, -0.4), 0.7, A(-34, 0, 0, 0, -1.15, -0.55), 0.86, A(-34, 0, 0, 0, -1.2, -0.5), 1, A(0, 0, 0, 0, -1.7, 0.3) }), hide = k > 0.8 } end
-- аптечка: поднёс, открыл, приложил
function Anim.medkit(k, g)
	return { gun = K(k, { 0, I, 0.16, A(-14, -12, 0, 0.34, 0.24, -0.05), 0.3, A(-14, -10, 3, 0.34, 0.22, -0.05), 0.42, A(-14, -12, -3, 0.34, 0.26, -0.05), 0.56, A(-14, -10, 2, 0.34, 0.22, -0.05), 0.72, A(-34, -8, 0, 0.3, 0.1, -0.5), 0.84, A(-36, -8, 0, 0.3, 0.12, -0.56), 1, I }),
		left = K(k, { 0, V(0.6, -0.9, -0.6), 0.16, V(0.42, 0.2, -0.2), 0.26, V(0.05, 0.24, -0.24), 0.36, V(0.42, 0.1, -0.24), 0.46, V(0.05, 0.05, -0.24), 0.56, V(0.44, 0.0, -0.2), 0.75, V(0.5, 0, 0), 1, V(0.6, -0.9, -0.6) }) }
end
return Anim
