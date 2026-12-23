--!native
--!strict
-- Счёт по технике: где стоят части, в какой кубик попал снаряд, наклон брони, пробитие. Одинаково на сервере и у игрока.
local Cat = require(script.Parent.Catalog) :: any
local Mech = {}
local r8 = buffer.readu8
local V = Vector3.new

export type Pose = { cf: CFrame, yaw: number, pitch: number, back: number?, myaw: number?, mpitch: number? } -- myaw, mpitch: пулемёт на крыше, back: откат ствола в кубиках
export type Hit = { t: number, part: string, cell: Vector3, m: number, pos: Vector3, n: Vector3 }

-- положение осей частей
function Mech.bases(spec: any, p: Pose): { [string]: CFrame }
	local s = spec.cell
	local at: { [string]: CFrame }, pv: { [string]: Vector3 } = {}, {}
	for _, pt in spec.parts do
		local turn = pt.name == "turret" and CFrame.Angles(0, p.yaw, 0) or pt.name == "gun" and CFrame.Angles(p.pitch, 0, 0) * CFrame.new(0, 0, (p.back or 0) * s) or pt.name == "mg" and CFrame.Angles(0, p.myaw or 0, 0) * CFrame.Angles(p.mpitch or 0, 0, 0) or CFrame.identity
		local base = pt.parent and at[pt.parent] * CFrame.new((pt.pivot - pv[pt.parent]) * s) or p.cf * CFrame.new(pt.pivot * s)
		at[pt.name], pv[pt.name] = base * turn, pt.pivot
	end
	return at
end
-- дуло: передний край самого длинного круглого ствола
function Mech.muzzle(spec: any, p: Pose): CFrame
	local b = Mech.bases(spec, p)
	if not b.gun then -- авиация: ствол сидит в корпусе, у вертолёта он ещё и поворачивается
		return b.hull * CFrame.new(spec.muzzle * spec.cell) * CFrame.Angles(0, p.yaw, 0) * CFrame.Angles(p.pitch, 0, 0)
	end
	if not spec.mz and spec.muzzle then
		for _, pt in spec.parts do if pt.name == "gun" then spec.mz = (spec.muzzle - pt.pivot) * spec.cell end end
		spec.mz = spec.mz or spec.muzzle * spec.cell
	end
	if not spec.mz then
		for _, pt in spec.parts do
			if pt.name == "gun" then
				local best = nil
				for _, q in (pt.b :: any).rounds do if q.a == 3 and (not best or q.t0 < best.t0) then best = q end end
				spec.mz = (V(best and best.c1 or pt.b.nx / 2, best and best.c2 or pt.b.ny / 2, best and best.t0 or 0) + pt.at - pt.pivot) * spec.cell
			end
		end
	end
	return b.gun * CFrame.new(spec.mz)
end
-- дуло пулемёта на крыше
function Mech.roof(spec: any, p: Pose): CFrame?
	for _, pt in spec.parts do if pt.name == "mg" then return Mech.bases(spec, p).mg * CFrame.new(0, 0, (pt.at.Z - pt.pivot.Z) * spec.cell) end end
	return nil
end
local function get(b: any, v: buffer, x: number, y: number, z: number): number
	if x < 0 or y < 0 or z < 0 or x >= b.nx or y >= b.ny or z >= b.nz then return 0 end
	return r8(v, x + b.nx * (z + b.nz * y))
end
-- наклон брони: куда в среднем смотрит пустота вокруг кубика. Берём широко, чтобы мелкие детали не сбивали угол
local BALL: { Vector3 } = {}
for dy = -5, 5 do for dz = -5, 5 do for dx = -5, 5 do
	local q = dx * dx + dy * dy + dz * dz
	if q > 0 and q <= 27 then table.insert(BALL, V(dx, dy, dz)) end
end end end
function Mech.normal(b: any, v: buffer, x: number, y: number, z: number): Vector3
	local n = Vector3.zero
	for _, d in BALL do if get(b, v, x + d.X, y + d.Y, z + d.Z) == 0 then n += d end end
	if n.Magnitude < 1 then return Vector3.yAxis end
	n = n.Unit
	-- почти ровный лист считаем ровным
	local m = math.max(math.abs(n.X), math.abs(n.Y), math.abs(n.Z))
	if m > 0.9 then return m == math.abs(n.X) and V(math.sign(n.X), 0, 0) or m == math.abs(n.Y) and V(0, math.sign(n.Y), 0) or V(0, 0, math.sign(n.Z)) end
	return n
end
-- первый кубик машины на отрезке. grids: живые сетки частей (nil = целая)
function Mech.ray(spec: any, grids: { [string]: buffer }?, p: Pose, from: Vector3, to: Vector3): Hit?
	local c = p.cf.Position + V(0, 4, 0)
	if not spec.reach then local h = spec.parts[1].b spec.reach = math.max(27, math.sqrt(h.nx * h.nx + h.nz * h.nz) * spec.cell * 0.56) end
	local d = to - from
	local L = d.Magnitude
	if L < 1e-4 then return nil end
	local k = math.clamp((c - from):Dot(d) / (L * L), 0, 1)
	if (from + d * k - c).Magnitude > spec.reach then return nil end
	local best: Hit? = nil
	local bs = Mech.bases(spec, p)
	for _, pt in spec.parts do
		if pt.name == "mg" then continue end
		local b = pt.b
		local v = grids and grids[pt.name] or b.v
		local cf = bs[pt.name]
		local o = cf:PointToObjectSpace(from) / spec.cell + pt.pivot - pt.at
		local e = cf:PointToObjectSpace(to) / spec.cell + pt.pivot - pt.at
		local D = e - o
		-- вход и выход из коробки
		local t0, t1 = 0, 1
		for _, ax in { { o.X, D.X, b.nx }, { o.Y, D.Y, b.ny }, { o.Z, D.Z, b.nz } } do
			if math.abs(ax[2]) < 1e-6 then if ax[1] < 0 or ax[1] > ax[3] then t0 = 2 end
			else
				local a, z = -ax[1] / ax[2], (ax[3] - ax[1]) / ax[2]
				t0, t1 = math.max(t0, math.min(a, z)), math.min(t1, math.max(a, z))
			end
		end
		if t0 >= t1 or (best and t0 > best.t) then continue end
		local step = 0.45 / D.Magnitude
		local t = t0
		while t <= t1 do
			local q = o + D * t
			local x, y, z = math.floor(q.X), math.floor(q.Y), math.floor(q.Z)
			local m = get(b, v, x, y, z)
			if m ~= 0 then
				if not best or t < best.t then
					best = { t = t, part = pt.name, cell = V(x, y, z), m = m, pos = from + d * t, n = cf:VectorToWorldSpace(Mech.normal(b, v, x, y, z)) }
				end
				break
			end
			t += step
		end
	end
	return best
end

-- подвески под крылом: ближайшая ракета, бомба или бак на отрезке. there(j): висит ли она ещё
function Mech.arms(spec: any, cf: CFrame, from: Vector3, to: Vector3, there: (number) -> boolean): Hit?
	if not spec.boxes then return nil end
	local d = to - from
	local L = d.Magnitude
	if L < 1e-4 then return nil end
	local k = math.clamp((cf.Position - from):Dot(d) / (L * L), 0, 1)
	if (from + d * k - cf.Position).Magnitude > (spec.reach or 90) then return nil end
	local a, b = cf:PointToObjectSpace(from), cf:PointToObjectSpace(to)
	local best: Hit? = nil
	for j, q in spec.boxes do
		local o = q[1]:PointToObjectSpace(a)
		local D = q[1]:PointToObjectSpace(b) - o
		local h = q[2]
		local t0, t1, n = 0, 1, Vector3.yAxis
		for i, ax in { { o.X, D.X, h.X }, { o.Y, D.Y, h.Y }, { o.Z, D.Z, h.Z } } do
			if math.abs(ax[2]) < 1e-6 then if math.abs(ax[1]) > ax[3] then t0 = 2 end
			else
				local s = math.sign(ax[2])
				local u, w = (-s * ax[3] - ax[1]) / ax[2], (s * ax[3] - ax[1]) / ax[2]
				if u > t0 then t0 = u n = V(i == 1 and -s or 0, i == 2 and -s or 0, i == 3 and -s or 0) end
				t1 = math.min(t1, w)
			end
		end
		if t0 < t1 and (not best or t0 < best.t) and there(j) then
			best = { t = t0, part = "arm", cell = V(j, 0, 0), m = 1, pos = from + d * t0, n = (cf * q[1]):VectorToWorldSpace(n) }
		end
	end
	return best
end

-- толщина брони в месте попадания; n: наклон в осях части
function Mech.armor(cat: any, part: string, cell: Vector3, n: Vector3): number
	local z = part == "hull" and cat.hull or cat.turret
	if part == "gun" then return cat.turret.front * 0.8 end
	local a, b, c = n.X * n.X, n.Y * n.Y, n.Z * n.Z
	local fz = n.Z < 0 and z.front or z.rear
	if part == "hull" and n.Z < 0 and cat.kind == "tank" and cell.Y <= 6 then fz *= 0.42 end -- нижний лобовой лист слабее
	-- скошенный лоб: лист один, поэтому верх лба считается лбом
	if n.Z < -0.3 and n.Y > 0 and c > a then return fz end
	return a * z.side + b * (n.Y > 0 and z.top or z.low) + c * fz
end
-- итог встречи снаряда с бронёй: "rico", "no", "pen" и остаток пробития
function Mech.meet(kind: string, pen: number, mm: number, cos: number): (string, number)
	local lim = kind == "ap" and 0.31 or kind == "mg" and 0.4 or 0.2 -- косинус: 72, 66 и 78 градусов
	if kind ~= "he" and cos < lim and pen < mm * 7 then return "rico", 0 end
	local need = mm / math.max(cos, 0.12)
	if pen >= need then return "pen", pen - need end
	return "no", 0
end
-- материалы: ходовая и динамическая защита
Mech.TRACK = { [4] = true, [5] = true }
Mech.ERA = { [10] = true, [11] = true, [12] = true }
return Mech
