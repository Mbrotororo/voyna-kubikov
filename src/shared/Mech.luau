--!native
--!strict
-- Счёт по технике: где стоят части, в какой кубик попал снаряд, наклон брони, пробитие. Одинаково на сервере и у игрока.
local Cat = require(script.Parent.Catalog) :: any
local Plates = require(script.Parent.Plates) :: any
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
-- где у части перёд, нос и крыша: считаем один раз по кубикам
local function face(pt: any): any
	if pt.face then return pt.face end
	local b = pt.b
	local z0, z1, x0, x1, y1 = b.nz, 0, b.nx, 0, 0
	local first: { [number]: number } = {}
	for y = 0, b.ny - 1 do
		for x = 0, b.nx - 1 do
			for z = 0, b.nz - 1 do
				if get(b, b.v, x, y, z) ~= 0 then
					if math.abs(x + pt.at.X + 0.5) < 4 and (not first[y] or z < first[y]) then first[y] = z end
					z0, z1, x0, x1, y1 = math.min(z0, z), math.max(z1, z), math.min(x0, x), math.max(x1, x), math.max(y1, y)
				end
			end
		end
	end
	local lo, sum, n = b.nz, 0, 0
	for _, z in first do lo = math.min(lo, z) end
	for y, z in first do if z <= lo + 1 then sum += y n += 1 end end
	pt.face = { z0 = z0, z1 = z1, x0 = x0, x1 = x1, y1 = y1, nose = n > 0 and sum / n or 0, front = lo }
	return pt.face
end
-- лист, в который пришёл снаряд: толщина и куда лист смотрит (в осях части). nl: грубый наклон по кубикам, dl: полёт снаряда
function Mech.plate(spec: any, cat: any, part: string, cell: Vector3, nl: Vector3, dl: Vector3): (number, Vector3)
	local p = Plates[cat.id]
	local pt = nil
	for _, q in spec.parts do if q.name == part then pt = q end end
	if not p or not pt or part ~= "hull" and part ~= "turret" or part == "turret" and not p.tur then return Mech.armor(cat, part, cell, nl), nl end
	local f = face(pt)
	local x, w = cell.X - (f.x0 + f.x1) / 2, (f.x1 - f.x0) / 2
	local deep, len = cell.Z - f.front, f.z1 - f.z0
	local best, mm, dir = -9, 0, nl
	local function try(n: Vector3, bonus: number, t: number)
		if n:Dot(dl) > -0.03 then return end -- лист смотрит в другую сторону
		local s = n:Dot(nl) + bonus
		if s > best then best, mm, dir = s, t, n end
	end
	local function lean(a: number, az: number): Vector3 local r, y = math.rad(a), math.rad(az) return V(math.sin(y) * math.cos(r), math.sin(r), -math.cos(y) * math.cos(r)) end
	local side = x < 0 and -1 or 1
	if part == "hull" then
		local up = cell.Y > f.nose
		local rise = math.max(math.tan(math.rad(p.up[2])) * (f.y1 - f.nose), 4) -- на сколько верхний лист уходит назад
		local edge = math.abs(x) > w - 4
		try(lean(p.up[2], 0), up and deep < math.min(rise + 3, len * 0.36) and 0.6 or -0.9, p.up[1])
		try(lean(-p.nose[2], 0), not up and deep < len * 0.22 and 0.6 or -0.9, p.nose[1])
		local s = p.side or 0
		try(lean(up and s or -s * 0.5, 90 * side), edge and 0.3 or -0.35, cat.hull.side)
		try(V(0, 0, 1), cell.Z > f.z1 - 6 and 0.3 or -0.3, cat.hull.rear)
		try(V(0, 1, 0), 0.1, cat.hull.top)
		try(V(0, -1, 0), 0, cat.hull.low)
	else
		local t = cat.turret
		if cell.Y >= f.y1 - 2 or nl.Y > 0.85 then try(V(0, 1, 0), 0.4, t.top) end
		try(V(0, -1, 0), -0.4, t.low)
		if p.round then -- литая: лист смотрит туда, где стоит точка на круге
			local az = math.deg(math.atan2(x, (f.z0 + f.z1) / 2 - cell.Z))
			local a = math.abs(az)
			local k = a <= 40 and t.front or a < 80 and t.front + (t.side - t.front) * (a - 40) / 40 or a <= 120 and t.side or t.side + (t.rear - t.side) * math.min((a - 120) / 40, 1)
			try(lean(a < 80 and p.tur[1] or p.ts, az), 0.6, k)
		else
			local fore = cell.Z - f.z0 < len * 0.45
			local az = math.abs(x) < 2.5 and 0 or p.tur[2] * side -- середина закрыта маской пушки, она смотрит прямо
			try(lean(p.tur[1], az), fore and 0.5 or -0.5, t.front)
			try(lean(p.ts or 0, 90 * side), math.abs(x) > w * 0.55 and 0.3 or -0.3, t.side)
			try(V(0, 0, 1), cell.Z > f.z1 - 8 and 0.3 or -0.3, t.rear)
		end
	end
	if best == -9 then return Mech.armor(cat, part, cell, nl), nl end
	return mm, dir
end
-- пробьёт ли снаряд это место: 1 да, 0 на грани, -1 нет. То же, что считает сервер, для цвета прицела
function Mech.guess(spec: any, cat: any, h: Hit, turn: CFrame, dir: Vector3, s: any, dist: number, grid: buffer?, bare: boolean?): number
	local pt = nil
	for _, q in spec.parts do if q.name == h.part then pt = q end end
	if not pt then return 1 end
	local dl = turn:VectorToObjectSpace(dir).Unit
	local pen = Cat.pen(s, dist)
	local chem = s.kind == "heat" or s.kind == "atgm"
	if cat.era and not bare and Mech.ERA[h.m % 64] and s.kind ~= "mg" and (chem or s.r >= 2) and get(pt.b, grid or pt.b.v, h.cell.X, h.cell.Y, h.cell.Z) ~= 0 then pen *= chem and 0.14 or 0.78 end
	local mm, n = Mech.plate(spec, cat, h.part, h.cell, turn:VectorToObjectSpace(h.n), dl)
	local cos = math.max(0, -dl:Dot(n))
	if Mech.meet(s.kind, pen, mm, cos) == "rico" then return -1 end
	local k = pen / (mm / math.max(cos, 0.12))
	return k > 1.12 and 1 or k > 0.92 and 0 or -1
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
