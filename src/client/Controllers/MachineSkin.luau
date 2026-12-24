--!native
--!optimize 2
--!strict
-- Кожа техники и оружия. Внутри всё из кубиков, но целая вещь выглядит гладкой:
-- ступеньки закрыты скосами, катки и стволы круглые, сетки кубиков не видно.
-- Там, куда попали, кожа снимается и видны сами кубики. Только счёт, без Instance: рисует MachineView.
local Skin = {}
local r8, w8, r16, w16 = buffer.readu8, buffer.writeu8, buffer.readu16, buffer.writeu16
local WILD = 1000 -- кубик внутри: его не видно, блок может его накрыть
local FAR = 12 -- самая длинная ступенька, которую считаем скатом

-- краска: основной цвет, пятна и блоки защиты считаются одним материалом
local PAINT = {} for _, i in { 1, 2, 3, 6, 10, 11, 12, 16 } do PAINT[i] = true end

export type Item = { k: string, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: number, raw: boolean,
	a: number?, su: number?, sv: number?, r: number?, c1: number?, c2: number?, wheel: any?, i: number? }
export type Skin = { b: any, nx: number, ny: number, nz: number, own: buffer, claim: buffer, raw: buffer, st: buffer, items: { [Item]: boolean }, rounds: { any }, whole: { [number]: boolean }? }

local function at(s: Skin, x: number, y: number, z: number): number
	if x < 0 or y < 0 or z < 0 or x >= s.nx or y >= s.ny or z >= s.nz then return 0 end
	return r8(s.b.v, x + s.nx * (z + s.nz * y))
end
-- твёрдое для скосов: занято и не нарисовано круглым
local function hard(s: Skin, x: number, y: number, z: number): number
	if x < 0 or y < 0 or z < 0 or x >= s.nx or y >= s.ny or z >= s.nz then return 0 end
	local i = x + s.nx * (z + s.nz * y)
	if r16(s.claim, i * 2) ~= 0 then return 0 end
	return r8(s.b.v, i)
end

-- ---------- блоки ----------
local function states(s: Skin, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number)
	local nx, ny, nz, v, claim, own, raw, st = s.nx, s.ny, s.nz, s.b.v, s.claim, s.own, s.raw, s.st
	local A = nx * nz
	for y = math.max(y0, 0), math.min(y1, ny - 1) do for z = math.max(z0, 0), math.min(z1, nz - 1) do for x = math.max(x0, 0), math.min(x1, nx - 1) do
		local i = x + nx * (z + nz * y)
		local m = r8(v, i)
		local k = 0
		if m ~= 0 and r16(claim, i * 2) == 0 then
			local open = x == 0 or y == 0 or z == 0 or x == nx - 1 or y == ny - 1 or z == nz - 1
				or r8(v, i - 1) == 0 or r8(v, i + 1) == 0 or r8(v, i - nx) == 0 or r8(v, i + nx) == 0 or r8(v, i - A) == 0 or r8(v, i + A) == 0
				or r16(claim, i * 2 - 2) ~= 0 or r16(claim, i * 2 + 2) ~= 0 or r16(claim, (i - nx) * 2) ~= 0 or r16(claim, (i + nx) * 2) ~= 0
				or r16(claim, (i - A) * 2) ~= 0 or r16(claim, (i + A) * 2) ~= 0
			if not open then k = WILD
			elseif r8(own, i) == 0 then k = m + (r8(raw, i) ~= 0 and 128 or 0) end
		end
		w16(st, i * 2, k)
	end end end
end

local function mesh(s: Skin, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, out: { Item })
	local nx, ny, nz, st, own = s.nx, s.ny, s.nz, s.st, s.own
	local S = { 1, nx * nz, nx } -- шаг по x, y, z
	local N = { nx, ny, nz }
	-- можно ли занять слой; есть ли в нём нужные кубики
	local function layer(base: number, sa: number, na: number, sb: number, nb: number, key: number): (boolean, boolean)
		local has = false
		for p = 0, nb - 1 do
			local i = (base + sb * p) * 2
			for _ = 1, na do
				local k = r16(st, i)
				if k == key then has = true elseif k ~= WILD then return false, false end
				i += sa * 2
			end
		end
		return true, has
	end
	local ORD = { { 1, 3, 2 }, { 3, 1, 2 }, { 1, 2, 3 }, { 3, 2, 1 } }
	for y = math.max(y0, 0), math.min(y1, ny - 1) do for z = math.max(z0, 0), math.min(z1, nz - 1) do for x = math.max(x0, 0), math.min(x1, nx - 1) do
		local i0 = x + nx * (z + nz * y)
		local key = r16(st, i0 * 2)
		if key == 0 or key == WILD then continue end
		local pos = { x, y, z }
		local best, bl = 0, { 1, 1, 1 }
		for _, o in ORD do
			local l = { 1, 1, 1 }
			for q, ax in o do
				local b1, b2 = ax % 3 + 1, (ax + 1) % 3 + 1
				local n, last = 1, 1
				while pos[ax] + n < N[ax] do
					local ok, has = layer(i0 + S[ax] * n, S[b1], l[b1], S[b2], l[b2], key)
					if not ok then break end
					n += 1
					if has then last = n end
				end
				l[ax] = last
			end
			local vol = l[1] * l[2] * l[3]
			if vol > best then best, bl = vol, l end
		end
		for yy = 0, bl[2] - 1 do for zz = 0, bl[3] - 1 do for xx = 0, bl[1] - 1 do
			local i = i0 + xx + S[3] * zz + S[2] * yy
			if r16(st, i * 2) == key then w16(st, i * 2, 0) w8(own, i, 1) end
		end end end
		local it: Item = { k = "box", x0 = x, y0 = y, z0 = z, x1 = x + bl[1], y1 = y + bl[2], z1 = z + bl[3], m = key % 128, raw = key >= 128 }
		s.items[it] = true
		table.insert(out, it)
	end end end
end

-- ---------- скосы вместо ступенек ----------
local function wedges(s: Skin, out: { Item })
	local N = { s.nx, s.ny, s.nz }
	local used = buffer.create(s.nx * s.ny * s.nz)
	local cand = {}
	for _, ax in { { 1, 3, 2 }, { 2, 1, 3 }, { 3, 1, 2 } } do
		local A, U, V = ax[1], ax[2], ax[3]
		local c = { 0, 0, 0 }
		local function H(a: number, u: number, v: number): number c[A], c[U], c[V] = a, u, v return hard(s, c[1], c[2], c[3]) end
		local function E(a: number, u: number, v: number): boolean c[A], c[U], c[V] = a, u, v return at(s, c[1], c[2], c[3]) == 0 end
		-- сколько тянется полка (пусто над твёрдым), и упирается ли она в подъём
		local function run(a: number, u: number, v: number, du: number, sv: number): (number, boolean)
			for n = 0, FAR do
				if not E(a, u + du * n, v) then return n, H(a, u + du * n, v) ~= 0 end
				if H(a, u + du * n, v - sv) == 0 then return n, false end
			end
			return FAR + 1, false
		end
		for su = -1, 1, 2 do for sv = -1, 1, 2 do
			for u = 0, N[U] - 1 do for v = 0, N[V] - 1 do
				local cur
				for a = 0, N[A] do
					local r, h, m = 0, 0, 0
					if a < N[A] and E(a, u, v) then
						local base, wall = H(a, u, v - sv), H(a, u + su, v)
						if base ~= 0 and wall ~= 0 then
							local bump
							r, bump = run(a, u, v, -su, sv)
							h = 0
							while h <= FAR and E(a, u, v + sv * h) and H(a, u + su, v + sv * h) ~= 0 do h += 1 end
							if bump or r > FAR or h > FAR or not E(a, u, v + sv * h) or not (r == 1 or h == 1 or (r <= 3 and h <= 3)) then r = 0 end
							if r > 0 and r > 1 and h > 1 then
								for p = 0, r - 1 do for q = 0, h - 1 do if not E(a, u - su * p, v + sv * q) then r = 0 break end end if r == 0 then break end end
							end
							if r > 0 and r * h > 1 then -- это лестница ската или просто выступ?
								local k, ok = h / r, false
								local r2, up = run(a, u + su, v + sv * h, su, sv)
								if up and r2 > 0 and r2 <= FAR then
									local h2 = 0
									while h2 <= FAR and H(a, u + su * (1 + r2), v + sv * (h + h2)) ~= 0 and E(a, u + su * r2, v + sv * (h + h2)) do h2 += 1 end
									local q = h2 / r2 / k
									ok = q < 3.2 and q > 0.31
								end
								if not ok then
									local h2 = 0
									while h2 <= FAR and E(a, u - su * r, v - sv * (1 + h2)) do h2 += 1 end
									if h2 <= FAR and h2 > 0 then
										local r3 = run(a, u - su * r, v - sv * h2, -su, sv)
										local q = h2 / math.max(r3, 1) / k
										ok = r3 > 0 and r3 <= FAR and q < 3.2 and q > 0.31
									end
								end
								if not ok then r = 0 end
							end
							m = wall % 64
							if r == 0 then m = 0 end
						end
					end
					if cur and cur.m == m and cur.r == r and cur.h == h then cur.n += 1
					else
						if cur then table.insert(cand, cur) end
						cur = m ~= 0 and { A = A, U = U, V = V, a = a, u = u, v = v, su = su, sv = sv, r = r, h = h, m = m, n = 1 } or nil
					end
				end
			end end
		end end
	end
	table.sort(cand, function(p, q)
		local x, y = p.n * p.r * p.h, q.n * q.r * q.h
		if x ~= y then return x > y end
		if p.A ~= q.A then return p.A < q.A end
		if p.v ~= q.v then return p.v < q.v end
		if p.u ~= q.u then return p.u < q.u end
		if p.a ~= q.a then return p.a < q.a end
		return p.su * 2 + p.sv < q.su * 2 + q.sv
	end)
	local c = { 0, 0, 0 }
	for _, w in cand do
		if w.n < 2 then continue end
		local from = -1
		for k = 0, w.n do
			local free = k < w.n
			if free then
				for p = 0, w.r - 1 do for q = 0, w.h - 1 do
					c[w.A], c[w.U], c[w.V] = w.a + k, w.u - w.su * p, w.v + w.sv * q
					if r8(used, c[1] + s.nx * (c[3] + s.nz * c[2])) ~= 0 then free = false end
				end end
			end
			if free and from < 0 then from = k end
			if not free and from >= 0 then
				local lo, hi = { 0, 0, 0 }, { 0, 0, 0 }
				lo[w.A], hi[w.A] = w.a + from, w.a + k
				local u2, v2 = w.u - w.su * (w.r - 1), w.v + w.sv * (w.h - 1)
				lo[w.U], hi[w.U] = math.min(w.u, u2), math.max(w.u, u2) + 1
				lo[w.V], hi[w.V] = math.min(w.v, v2), math.max(w.v, v2) + 1
				for yy = lo[2], hi[2] - 1 do for zz = lo[3], hi[3] - 1 do for xx = lo[1], hi[1] - 1 do w8(used, xx + s.nx * (zz + s.nz * yy), 1) end end end
				local it: Item = { k = "wedge", x0 = lo[1], y0 = lo[2], z0 = lo[3], x1 = hi[1], y1 = hi[2], z1 = hi[3], m = w.m, raw = false, a = w.A, su = w.su, sv = w.sv }
				s.items[it] = true
				table.insert(out, it)
				from = -1
			end
		end
	end
end

-- ---------- круглое ----------
-- круг: a ось (1 x, 2 y, 3 z), c1 и c2 центр по двум другим осям (для x: y и z; для y: x и z; для z: x и y)
local AX = { { 2, 3 }, { 1, 3 }, { 1, 2 } }
local function disc(R: any, fn: (number, number) -> ())
	for p = math.floor(R.c1 - R.r), math.ceil(R.c1 + R.r) do for q = math.floor(R.c2 - R.r), math.ceil(R.c2 + R.r) do
		if (p + 0.5 - R.c1) ^ 2 + (q + 0.5 - R.c2) ^ 2 <= R.r * R.r then fn(p, q) end
	end end
end
local function cylItem(s: Skin, R: any, i: number, t0: number, t1: number, r: number, m: number, out: { Item }, cap: number?)
	local lo, hi = { 0, 0, 0 }, { 0, 0, 0 }
	local U, V = AX[R.a][1], AX[R.a][2]
	lo[R.a], hi[R.a] = t0, t1
	lo[U], hi[U], lo[V], hi[V] = R.c1 - r, R.c1 + r, R.c2 - r, R.c2 + r
	local it: Item = { k = "cyl", x0 = lo[1], y0 = lo[2], z0 = lo[3], x1 = hi[1], y1 = hi[2], z1 = hi[3], m = m, raw = false, a = R.a, r = r, c1 = R.c1, c2 = R.c2, wheel = R.wheel or cap, i = i }
	s.items[it] = true
	table.insert(out, it)
end
local function rounds(s: Skin, out: { Item })
	local v = s.b.v
	local c = { 0, 0, 0 }
	local N = { s.nx, s.ny, s.nz }
	local function idx(R: any, t: number, p: number, q: number): number
		c[R.a], c[AX[R.a][1]], c[AX[R.a][2]] = t, p, q
		for k = 1, 3 do if c[k] < 0 or c[k] >= N[k] then return -1 end end
		return c[1] + s.nx * (c[3] + s.nz * c[2])
	end
	for n, R in s.rounds do
		for t = R.t0, R.t1 do disc(R, function(p, q)
			local i = idx(R, t, p, q)
			if i >= 0 and r8(v, i) ~= 0 then w16(s.claim, i * 2, n) end
		end) end
	end
	for n, R in s.rounds do
		if R.wheel then
			for _, d in R.wheel do cylItem(s, R, n, d[1], d[2], d[3], d[4], out) end
			continue
		end
		local from, mat = R.t0, -1
		for t = R.t0, R.t1 + 1 do
			local best, bn = 0, 0
			if t <= R.t1 then
				local cnt, tot, got, paint = {}, 0, 0, 0
				disc(R, function(p, q)
					local i = idx(R, t, p, q)
					tot += 1
					if i >= 0 and r16(s.claim, i * 2) == n then
						local m = r8(v, i) % 64
						got += 1
						cnt[m] = (cnt[m] or 0) + 1
						if cnt[m] > bn or (cnt[m] == bn and m < best) then best, bn = m, cnt[m] end
						if PAINT[m] then paint += 1 end
					end
				end)
				local inner = 0 -- нутро не красим в чёрный: ищем цвет без него
				if best == 63 then best = 0 for m, k in cnt do if m ~= 63 and k > inner then best, inner = m, k end end end
				if got < tot * 0.6 then best = 0 end
				disc(R, function(p, q)
					local i = idx(R, t, p, q)
					if i < 0 or r16(s.claim, i * 2) ~= n then return end
					local m = r8(v, i) % 64
					local same = m == best or m == 63 or (PAINT[m] and PAINT[best])
					if best == 0 or not same then w16(s.claim, i * 2, 0) end
				end)
				-- дуло или другая точка в середине торца
				if best ~= 0 and (t == R.t0 or t == R.t1) then
					local i = idx(R, t, math.floor(R.c1), math.floor(R.c2))
					local m = i >= 0 and r8(v, i) % 64 or 0
					if m ~= 0 and m ~= 63 and m ~= best and not (PAINT[m] and PAINT[best]) then
						w16(s.claim, i * 2, n)
						if t == R.t0 then cylItem(s, R, n, t - 0.04, t + 0.5, math.max(0.62, R.r * 0.42), m, out, 1) else cylItem(s, R, n, t + 0.5, t + 1.04, math.max(0.62, R.r * 0.42), m, out, 1) end
					end
				end
			end
			if best ~= mat then
				if mat > 0 then
					-- над этим кругом такой же поменьше: значит, купол, скашиваем край
					local nxt
					for _, Q in s.rounds do if Q ~= R and Q.a == R.a and Q.t0 == t and Q.c1 == R.c1 and Q.c2 == R.c2 and Q.r < R.r and R.r - Q.r <= 1.3 then nxt = Q end end
					if nxt and t - from >= 1 then
						if t - from > 1 then cylItem(s, R, n, from, t - 1, R.r, mat, out) end
						for k = 0, 3 do cylItem(s, R, n, t - 1 + k / 4, t - 0.75 + k / 4, R.r + (nxt.r - R.r) * k / 4, mat, out) end
					else cylItem(s, R, n, from, t, R.r, mat, out) end
				end
				from, mat = t, best
			end
		end
	end
end

-- ---------- снаружи ----------
function Skin.new(b: any): (Skin, { Item })
	local n = b.nx * b.ny * b.nz
	local s: Skin = { b = b, nx = b.nx, ny = b.ny, nz = b.nz, own = buffer.create(n), claim = buffer.create(n * 2 + 2), raw = buffer.create(n), st = buffer.create(n * 2), items = {}, rounds = b.rounds or {} }
	local out: { Item } = {}
	if b.mesh then -- готовая модель: куски закрывают все кубики, своих блоков пока нет
		s.whole = {}
		for i = 0, n - 1 do if r8(b.v, i) ~= 0 then w8(s.own, i, 1) end end
		for _, it in b.mesh do s.items[it] = true s.whole[it.lab] = true table.insert(out, it) end
		return s, out
	end
	rounds(s, out)
	states(s, 0, 0, 0, s.nx - 1, s.ny - 1, s.nz - 1)
	mesh(s, 0, 0, 0, s.nx - 1, s.ny - 1, s.nz - 1, out)
	wedges(s, out)
	return s, out
end

local function hash(x: number, y: number, z: number, q: number): number
	local h = bit32.bxor(x * 73856093 % 4294967296, y * 19349663 % 4294967296, z * 83492791 % 4294967296, q * 2654435 % 4294967296)
	h = bit32.bxor(h, bit32.rshift(h, 13))
	return (h % 65536 * 24593 + bit32.rshift(h, 16) * 13) % 65536 / 65536
end

-- цел ли кусок модели там, куда попали: первый кубик на пути. Отдаёт кубик, если он закрыт целым куском
function Skin.first(s: Skin, p: Vector3, d: Vector3): Vector3?
	if not s.whole then return nil end
	for t = 0, 6, 0.5 do
		local c = p + d * t
		local x, y, z = math.floor(c.X), math.floor(c.Y), math.floor(c.Z)
		if at(s, x, y, z) ~= 0 then return s.whole[r8(s.b.lab, x + s.nx * (z + s.nz * y))] and c or nil end
	end
	return nil
end

-- Поверхность вокруг попадания: c кубик на пути, d куда летел снаряд, big радиус следа (всё в кубиках). Ступеньки кубиков сглаживаются в ровную
-- плоскость, как у самой модели. Отдаёт точку, нормаль и сколько следа поместится, не свисая с края (1 весь)
local FACE = { Vector3.xAxis, -Vector3.xAxis, Vector3.yAxis, -Vector3.yAxis, Vector3.zAxis, -Vector3.zAxis }
function Skin.plane(s: Skin, c: Vector3, d: Vector3, big: number): (Vector3, Vector3, number)
	local cx, cy, cz = math.floor(c.X), math.floor(c.Y), math.floor(c.Z)
	local n, mid, sum = Vector3.zero, Vector3.zero, 0
	for x = cx - 3, cx + 3 do for y = cy - 3, cy + 3 do for z = cz - 3, cz + 3 do
		if at(s, x, y, z) == 0 then continue end
		local o = Vector3.new(x + 0.5, y + 0.5, z + 0.5)
		for _, f in FACE do
			local k = -f:Dot(d)
			if k < 0.08 or at(s, x + f.X, y + f.Y, z + f.Z) ~= 0 then continue end
			local p = o + f * 0.5
			local g = (p - c).Magnitude
			local w = math.exp(-g * g / 6)
			n += f * w mid += p * w sum += w
		end
	end end end
	if sum < 1e-4 then return c, -d, 0.6 end
	n, mid = n.Unit, mid / sum
	local k = d:Dot(n)
	local p = math.abs(k) > 0.25 and c + d * ((mid - c):Dot(n) / k) or c - n * (c - mid):Dot(n)
	-- поместится ли: вокруг должна быть поверхность, а не воздух
	local u = (math.abs(n.Y) > 0.9 and Vector3.xAxis or Vector3.yAxis):Cross(n).Unit
	local v = n:Cross(u)
	local fit = 0.4
	for _, r in { 1, 0.8, 0.6 } do
		local ok = 0
		for i = 0, 7 do
			local a = i * math.pi / 4
			local q = p + (u * math.cos(a) + v * math.sin(a)) * big * r * 0.72
			local i1, i2, o1 = q - n * 0.7, q - n * 1.4, q + n * 1.6
			if (at(s, i1.X // 1, i1.Y // 1, i1.Z // 1) ~= 0 or at(s, i2.X // 1, i2.Y // 1, i2.Z // 1) ~= 0) and at(s, o1.X // 1, o1.Y // 1, o1.Z // 1) == 0 then ok += 1 end
		end
		if ok >= 7 then fit = r break end
	end
	return p, n, fit
end
function Skin.label(s: Skin, c: Vector3): number return s.whole and r8(s.b.lab, c.X // 1 + s.nx * (c.Z // 1 + s.nz * (c.Y // 1))) or 0 end

-- Пробоина: от точки p к точке q (в кубиках части), радиус r. Отдаёт, что убрать и что добавить, и сколько кубиков вылетело.
function Skin.hit(s: Skin, p: Vector3, q: Vector3, r: number, seed: number): ({ Item }, { Item }, number)
	local v = s.b.v
	local R = r * 1.55 + 1.6
	local lo = Vector3.new(math.floor(math.min(p.X, q.X) - R), math.floor(math.min(p.Y, q.Y) - R), math.floor(math.min(p.Z, q.Z) - R))
	local hi = Vector3.new(math.ceil(math.max(p.X, q.X) + R), math.ceil(math.max(p.Y, q.Y) + R), math.ceil(math.max(p.Z, q.Z) + R))
	local d = q - p
	local L = math.max(d:Dot(d), 1e-6)
	local cnt = 0
	local gone: { Item }, add: { Item } = {}, {}
	local X0, Y0, Z0, X1, Y1, Z1 = lo.X, lo.Y, lo.Z, hi.X, hi.Y, hi.Z
	local ax0, ay0, az0, ax1, ay1, az1 = X0, Y0, Z0, X1, Y1, Z1
	local function wide(it: Item)
		ax0, ay0, az0 = math.min(ax0, math.floor(it.x0)), math.min(ay0, math.floor(it.y0)), math.min(az0, math.floor(it.z0))
		ax1, ay1, az1 = math.max(ax1, math.ceil(it.x1)), math.max(ay1, math.ceil(it.y1)), math.max(az1, math.ceil(it.z1))
	end
	local lab, torn = s.whole and s.b.lab, {} -- какие куски готовой модели задеты
	-- 1) дырка, копоть и открытые кубики вокруг
	for y = math.max(Y0, 0), math.min(Y1, s.ny - 1) do for z = math.max(Z0, 0), math.min(Z1, s.nz - 1) do for x = math.max(X0, 0), math.min(X1, s.nx - 1) do
		local i = x + s.nx * (z + s.nz * y)
		local m = r8(v, i)
		if m == 0 then continue end
		local c = Vector3.new(x + 0.5, y + 0.5, z + 0.5)
		local k = math.clamp((c - p):Dot(d) / L, 0, 1)
		local g = (c - p - d * k).Magnitude
		local e = hash(x, y, z, seed)
		if g < r * (0.74 + 0.5 * e) then w8(v, i, 0) cnt += 1
		else
			if g < r * (1.05 + 0.5 * e) + 0.3 and m < 64 then w8(v, i, m + 64) end
			if g < R then w8(s.raw, i, 1) end
		end
		if lab and g < R then torn[r8(lab, i)] = true end
	end end end
	-- задетый кусок модели исчезает целиком, на его месте встают кубики
	if lab then
		for it in s.items do if it.k == "mesh" and torn[it.lab] then s.items[it] = nil table.insert(gone, it) end end
		for l in torn do
			local q = s.whole[l] and s.b.box[l]
			s.whole[l] = nil
			if q then
				for y = q[2], q[5] - 1 do for z = q[3], q[6] - 1 do for x = q[1], q[4] - 1 do
					local i = x + s.nx * (z + s.nz * y)
					if r8(lab, i) == l then w8(s.own, i, 0) end
				end end end
				ax0, ay0, az0, ax1, ay1, az1 = math.min(ax0, q[1]), math.min(ay0, q[2]), math.min(az0, q[3]), math.max(ax1, q[4]), math.max(ay1, q[5]), math.max(az1, q[6])
			end
		end
	end
	-- 2) что задето
	local hits = {}
	for it in s.items do
		if it.k ~= "mesh" and it.x0 < X1 + 1 and it.x1 > X0 and it.y0 < Y1 + 1 and it.y1 > Y0 and it.z0 < Z1 + 1 and it.z1 > Z0 then table.insert(hits, it) end
	end
	local broken = {}
	for _, it in hits do
		s.items[it] = nil
		table.insert(gone, it)
		if it.k == "box" then
			for y = it.y0, it.y1 - 1 do for z = it.z0, it.z1 - 1 do buffer.fill(s.own, it.x0 + s.nx * (z + s.nz * y), 0, it.x1 - it.x0) end end
			wide(it)
			continue
		end
		-- скос и круглое режем: остаётся то, что по краям от пробоины
		local A = it.a :: number
		local a0, a1 = A == 1 and it.x0 or A == 2 and it.y0 or it.z0, A == 1 and it.x1 or A == 2 and it.y1 or it.z1
		local z0, z1 = A == 1 and X0 or A == 2 and Y0 or Z0, (A == 1 and X1 or A == 2 and Y1 or Z1) + 1
		if it.wheel then z0, z1 = a0, a1 end
		local function keep(b0: number, b1: number)
			if b1 - b0 < 0.01 then return end
			local c = table.clone(it)
			if A == 1 then c.x0, c.x1 = b0, b1 elseif A == 2 then c.y0, c.y1 = b0, b1 else c.z0, c.z1 = b0, b1 end
			s.items[c] = true
			table.insert(add, c)
		end
		keep(a0, math.min(z0, a1)) keep(math.max(z1, a0), a1)
		if it.k == "cyl" then broken[it.i :: number] = { math.max(math.floor(a0), z0), math.min(math.ceil(a1), z1) } wide(it) end
	end
	if next(broken) then -- у круглого, что задели, теперь видны кубики
		for y = math.max(ay0, 0), math.min(ay1, s.ny - 1) do for z = math.max(az0, 0), math.min(az1, s.nz - 1) do for x = math.max(ax0, 0), math.min(ax1, s.nx - 1) do
			local i = x + s.nx * (z + s.nz * y)
			local n = r16(s.claim, i * 2)
			local b = n ~= 0 and broken[n]
			if b then
				local A = s.rounds[n].a
				local t = A == 1 and x or A == 2 and y or z
				if t >= b[1] and t < b[2] then w16(s.claim, i * 2, 0) w8(s.raw, i, 1) end
			end
		end end end
	end
	states(s, ax0 - 1, ay0 - 1, az0 - 1, ax1 + 1, ay1 + 1, az1 + 1)
	mesh(s, ax0 - 1, ay0 - 1, az0 - 1, ax1 + 1, ay1 + 1, az1 + 1, add)
	return gone, add, cnt
end

return Skin
