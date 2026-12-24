--!native
--!optimize 2
--!strict
-- Ядро мира из кубиков. Только данные и счёт, никаких Instance.
-- Одинаково считается на сервере и у игрока: по сети идёт лишь «куда и чем попали».
-- Сетка: номер клетки = x + nx*(z + nz*y), всё от нуля. 0 = пусто, 1..63 материал, +64 опалённый.
local Vox = {}

Vox.CH = 16 -- сторона куска, который перерисовывается целиком
local CH = 16

export type Body = {
	nx: number, ny: number, nz: number,
	v: buffer,
	n: number, -- сколько кубиков цело
	ground: boolean, -- нижний слой стоит на земле
	hard: number?, -- во сколько раз крепче обычного (вышки, ангары)
}

-- soft: во сколько раз взрыв вырезает больше или меньше; str: сколько держит одна клетка опоры; w: вес
Vox.Mat = {
	{ id = "brick", soft = 1.0, str = 2.0, w = 1.0 },
	{ id = "brick2", soft = 1.0, str = 2.0, w = 1.0 },
	{ id = "concrete", soft = 0.8, str = 4.0, w = 1.2 },
	{ id = "plaster", soft = 1.15, str = 0.8, w = 0.6 },
	{ id = "wood", soft = 1.25, str = 1.0, w = 0.4 },
	{ id = "roof", soft = 1.2, str = 0.7, w = 0.6 },
	{ id = "glass", soft = 1.7, str = 0.05, w = 0.2 },
	{ id = "metal", soft = 0.55, str = 6.0, w = 1.6 },
	{ id = "trim", soft = 1.0, str = 1.5, w = 0.8 },
	{ id = "floor", soft = 1.1, str = 1.5, w = 0.7 },
	{ id = "door", soft = 1.3, str = 0.4, w = 0.3 },
	{ id = "rubble", soft = 1.2, str = 1.0, w = 0.8 },
	{ id = "snow", soft = 1.4, str = 0.8, w = 0.3 },
	{ id = "clay", soft = 1.15, str = 1.8, w = 0.9 },
	{ id = "log", soft = 1.1, str = 1.8, w = 0.5 },
	{ id = "leaf", soft = 1.5, str = 0.6, w = 0.12 },
	{ id = "lampR", soft = 1.6, str = 0.5, w = 0.1 },
	{ id = "lampY", soft = 1.6, str = 0.5, w = 0.1 },
	{ id = "lampB", soft = 1.6, str = 0.5, w = 0.1 },
	{ id = "hay", soft = 1.4, str = 0.6, w = 0.2 },
	{ id = "cloth", soft = 1.6, str = 0.3, w = 0.1 },
}
local SOFT, STR, W = table.create(128, 1), table.create(128, 1), table.create(128, 1)
for i, m in Vox.Mat do
	SOFT[i], STR[i], W[i] = m.soft, m.str, m.w
	SOFT[i + 64], STR[i + 64], W[i + 64] = m.soft * 1.1, m.str * 0.8, m.w
end
Vox.id = {} :: { [string]: number }
for i, m in Vox.Mat do Vox.id[m.id] = i end

local r8, w8 = buffer.readu8, buffer.writeu8
local r32, w32 = buffer.readu32, buffer.writeu32

local function hash(x: number, y: number, z: number, s: number): number
	local h = bit32.bxor(x * 73856093 % 4294967296, y * 19349663 % 4294967296, z * 83492791 % 4294967296, s * 2654435 % 4294967296)
	h = bit32.bxor(h, bit32.rshift(h, 13))
	h = (h % 65536 * 24593 + bit32.rshift(h, 16) * 13) % 65536
	return h / 65536
end
Vox.hash = hash

function Vox.new(nx: number, ny: number, nz: number, ground: boolean?): Body
	return { nx = nx, ny = ny, nz = nz, v = buffer.create(nx * ny * nz), n = 0, ground = ground ~= false }
end

-- своя копия общего тела (MapHomes.body). src: каким оно было целым
function Vox.own(b: Body): Body
	if not (b :: any).shared then return b end
	local o: any = { nx = b.nx, ny = b.ny, nz = b.nz, n = b.n, ground = b.ground, hard = b.hard, src = b, v = buffer.create(buffer.len(b.v)) }
	buffer.copy(o.v, 0, b.v)
	return o
end

function Vox.get(b: Body, x: number, y: number, z: number): number
	if x < 0 or y < 0 or z < 0 or x >= b.nx or y >= b.ny or z >= b.nz then return 0 end
	return r8(b.v, x + b.nx * (z + b.nz * y))
end

function Vox.fill(b: Body, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: number)
	local nx, nz, v, n = b.nx, b.nz, b.v, b.n
	x0, y0, z0 = math.max(x0, 0), math.max(y0, 0), math.max(z0, 0)
	x1, y1, z1 = math.min(x1, nx - 1), math.min(y1, b.ny - 1), math.min(z1, nz - 1)
	for y = y0, y1 do
		for z = z0, z1 do
			local row = nx * (z + nz * y)
			for i = row + x0, row + x1 do
				local o = r8(v, i)
				if o ~= m then
					if o == 0 then n += 1 elseif m == 0 then n -= 1 end
					w8(v, i, m)
				end
			end
		end
	end
	b.n = n
end

-- ---------- сборка кубиков в большие блоки ----------
local seen = buffer.create(CH * CH * CH)

-- отдаёт плоский список: x,y,z, ширина,высота,глубина, материал (в клетках тела)
function Vox.mesh(b: Body, cx: number, cy: number, cz: number, out: { number }): number
	return Vox.box(b, cx * CH, cy * CH, cz * CH, CH, CH, CH, out)
end
-- то же для любой коробки не больше 16 на 16 на 16
function Vox.box(b: Body, x0: number, y0: number, z0: number, lx: number, ly: number, lz: number, out: { number }): number
	table.clear(out)
	local nx, nz, v = b.nx, b.nz, b.v
	lx, ly, lz = math.min(lx, nx - x0), math.min(ly, b.ny - y0), math.min(lz, nz - z0)
	buffer.fill(seen, 0, 0)
	local n = 0
	for y = 0, ly - 1 do
		for z = 0, lz - 1 do
			local row = x0 + nx * (z0 + z + nz * (y0 + y))
			local sr = CH * (z + CH * y)
			local x = 0
			while x < lx do
				local m = r8(v, row + x)
				if m == 0 or r8(seen, sr + x) ~= 0 then
					x += 1
					continue
				end
				local w = 1
				while x + w < lx and r8(v, row + x + w) == m and r8(seen, sr + x + w) == 0 do w += 1 end
				-- вверх (стены выше, чем толще), потом вглубь
				local h = 1
				while y + h < ly do
					local ok = true
					local r2, s2 = row + nx * nz * h, sr + CH * CH * h
					for i = x, x + w - 1 do
						if r8(v, r2 + i) ~= m or r8(seen, s2 + i) ~= 0 then ok = false break end
					end
					if not ok then break end
					h += 1
				end
				local d = 1
				while z + d < lz do
					local ok = true
					for k = 0, h - 1 do
						local r2, s2 = row + nx * d + nx * nz * k, sr + CH * d + CH * CH * k
						for i = x, x + w - 1 do
							if r8(v, r2 + i) ~= m or r8(seen, s2 + i) ~= 0 then ok = false break end
						end
						if not ok then break end
					end
					if not ok then break end
					d += 1
				end
				for k = 0, h - 1 do
					for j = 0, d - 1 do
						buffer.fill(seen, sr + x + CH * j + CH * CH * k, 1, w)
					end
				end
				out[n + 1], out[n + 2], out[n + 3] = x0 + x, y0 + y, z0 + z
				out[n + 4], out[n + 5], out[n + 6], out[n + 7] = w, h, d, m
				n += 7
				x += w
			end
		end
	end
	return n
end

-- ---------- удар ----------
export type Hit = { n: number, mats: { [number]: number }, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, lo: number, hi: number } -- lo, hi: в каких слоях кубики правда выбиты

-- px,py,pz в клетках (дробные), r радиус в клетках. Край рваный, рядом остаётся копоть.
function Vox.blast(b: Body, px: number, py: number, pz: number, r: number, seed: number, burn: boolean?): Hit?
	local nx, nz, v = b.nx, b.nz, b.v
	local R = r * 1.95
	local x0, x1 = math.max(0, math.floor(px - R)), math.min(nx - 1, math.ceil(px + R))
	local y0, y1 = math.max(0, math.floor(py - R)), math.min(b.ny - 1, math.ceil(py + R))
	local z0, z1 = math.max(0, math.floor(pz - R)), math.min(nz - 1, math.ceil(pz + R))
	if x0 > x1 or y0 > y1 or z0 > z1 then return nil end
	local cnt, touched = 0, 0
	local lo, hi = b.ny, -1
	local mats: { [number]: number } = {}
	for y = y0, y1 do
		local dy = y + 0.5 - py
		for z = z0, z1 do
			local dz = z + 0.5 - pz
			local d2 = dy * dy + dz * dz
			if d2 > R * R then continue end
			local row = nx * (z + nz * y)
			for x = x0, x1 do
				local m = r8(v, row + x)
				if m == 0 then continue end
				local dx = x + 0.5 - px
				local d = math.sqrt(d2 + dx * dx)
				local lim = r * SOFT[m] * (0.78 + 0.4 * hash(x, y, z, seed))
				if d < lim then
					w8(v, row + x, 0)
					cnt += 1
					if y < lo then lo = y end
					hi = y
					local k = m % 64
					mats[k] = (mats[k] or 0) + 1
				elseif burn and m < 64 and d < lim * 1.28 + 0.6 then
					w8(v, row + x, m + 64)
					touched += 1
				end
			end
		end
	end
	if cnt + touched == 0 then return nil end
	b.n -= cnt
	return { n = cnt, mats = mats, x0 = x0, y0 = y0, z0 = z0, x1 = x1, y1 = y1, z1 = z1, lo = lo, hi = hi }
end

-- стоит ли над кругом (px, pz, радиус R) что-то не ниже y0: стена, пол этажа, крыша
function Vox.tall(b: Body, px: number, pz: number, R: number, y0: number): boolean
	local nx, nz, v = b.nx, b.nz, b.v
	local x0, x1 = math.max(0, math.floor(px - R)), math.min(nx - 1, math.ceil(px + R))
	for y = math.max(0, math.floor(y0)), b.ny - 1 do
		for z = math.max(0, math.floor(pz - R)), math.min(nz - 1, math.ceil(pz + R)) do
			local dz = z + 0.5 - pz
			local row = nx * (z + nz * y)
			for x = x0, x1 do
				if r8(v, row + x) ~= 0 and (x + 0.5 - px) ^ 2 + dz * dz < R * R then return true end
			end
		end
	end
	return false
end

-- под руинами выкопали воронку радиуса R: всё, что над ней стояло и лежало (фундамент, низ стен, куча), выбито. Край рваный
function Vox.scoop(b: Body, px: number, pz: number, R: number, seed: number): Hit?
	local nx, nz, v = b.nx, b.nz, b.v
	local x0, x1 = math.max(0, math.floor(px - R * 1.3)), math.min(nx - 1, math.ceil(px + R * 1.3))
	local z0, z1 = math.max(0, math.floor(pz - R * 1.3)), math.min(nz - 1, math.ceil(pz + R * 1.3))
	if x0 > x1 or z0 > z1 then return nil end
	local cnt, touched = 0, 0
	local lo, hi = b.ny, -1
	local mats: { [number]: number } = {}
	for y = 0, b.ny - 1 do
		for z = z0, z1 do
			local dz = z + 0.5 - pz
			local row = nx * (z + nz * y)
			for x = x0, x1 do
				local m = r8(v, row + x)
				if m == 0 then continue end
				local dx = x + 0.5 - px
				local d = math.sqrt(dx * dx + dz * dz)
				if d < R * (0.88 + 0.16 * hash(x, y, z, seed)) then
					w8(v, row + x, 0)
					cnt += 1
					if y < lo then lo = y end
					hi = y
					local k = m % 64
					mats[k] = (mats[k] or 0) + 1
				elseif m < 64 and d < R * (1.1 + 0.2 * hash(z, y, x, seed)) then
					w8(v, row + x, m + 64)
					touched += 1
				end
			end
		end
	end
	if cnt + touched == 0 then return nil end
	b.n -= cnt
	return { n = cnt, mats = mats, x0 = x0, y0 = 0, z0 = z0, x1 = x1, y1 = b.ny - 1, z1 = z1, lo = lo, hi = hi }
end

-- снести целиком (ядерный взрыв): остаются обгорелые низы стен рваной высоты, не выше left. Дёшево: верх стирается одним махом
function Vox.raze(b: Body, seed: number, left: number): Hit?
	local nx, nz, v = b.nx, b.nz, b.v
	local A = nx * nz
	local was, now = b.n, 0
	if was == 0 then return nil end
	left = math.min(left, b.ny)
	local mats: { [number]: number } = {}
	for i = 0, math.min(A * b.ny, 60000) - 1, 7 do local m = r8(v, i) % 64 if m ~= 0 then mats[m] = (mats[m] or 0) + 1 end end -- из чего был дом
	if A * left < buffer.len(v) then buffer.fill(v, A * left, 0) end
	for z = 0, nz - 1 do
		for x = 0, nx - 1 do
			local top = left * (0.15 + 0.6 * hash(x // 5, 1, z // 5, seed) + 0.4 * hash(x, 2, z, seed))
			local i = x + nx * z
			for y = 0, left - 1 do
				local m = r8(v, i)
				if m ~= 0 then
					if y >= top then w8(v, i, 0) else now += 1 if m < 64 then w8(v, i, m + 64) end end
				end
				i += A
			end
		end
	end
	b.n = now
	return { n = was - now, mats = mats, x0 = 0, y0 = 0, z0 = 0, x1 = nx, y1 = b.ny, z1 = nz, lo = 0, hi = b.ny - 1 }
end

-- ---------- что держится ----------
local mark = buffer.create(1) -- 0 не был, 1.. номер куска
local stack = buffer.create(4)
local function room(n: number)
	if buffer.len(mark) < n then mark = buffer.create(n) stack = buffer.create(n * 4) end
end

-- залить всё, что связано с клеткой i0, не ниже слоя yMin и не выше yMax. Найденные клетки остаются в stack, с нулевой по n-1:
-- по этому списку куски вырезаются и взвешиваются, весь дом заново просматривать не надо
local function flood(b: Body, i0: number, id: number, yMin: number, yMax: number): number
	local nx, nz, v = b.nx, b.nz, b.v
	local A = nx * nz
	local total, lo = A * (yMax + 1), A * yMin
	w8(mark, i0, id)
	w32(stack, 0, i0)
	local sp, n = 1, 0
	while n < sp do
		local i = r32(stack, n * 4)
		n += 1
		local q = i % A
		local x = q % nx
		local j = i - 1
		if x > 0 and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i + 1
		if x < nx - 1 and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i - nx
		if q >= nx and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i + nx
		if q < A - nx and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i - A
		if j >= lo and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i + A
		if j < total and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
	end
	return n
end

Vox.LIMIT = 60 -- сколько веса выдерживает клетка опоры прочностью 1

export type Piece = { x: number, y: number, z: number, body: Body, lean: { number } }

-- вырезать в отдельное тело только что залитый кусок: его n клеток лежат в stack. mass: вес слоёв дома, вырезанное вычитается
local function cut(b: Body, n: number, leanX: number, leanZ: number, mass: { number }?): Piece
	local nx, nz, ny, v = b.nx, b.nz, b.ny, b.v
	local A = nx * nz
	local x0, y0, z0, x1, y1, z1 = nx, ny, nz, -1, -1, -1
	for k = 0, n - 1 do
		local i = r32(stack, k * 4)
		local q = i % A
		local x, y, z = q % nx, i // A, q // nx
		if x < x0 then x0 = x end
		if x > x1 then x1 = x end
		if z < z0 then z0 = z end
		if z > z1 then z1 = z end
		if y < y0 then y0 = y end
		if y > y1 then y1 = y end
	end
	local p = Vox.new(x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1, false)
	local pv, px, pA = p.v, p.nx, p.nx * p.nz
	for k = 0, n - 1 do
		local i = r32(stack, k * 4)
		local q = i % A
		local y = i // A
		local m = r8(v, i)
		w8(pv, q % nx - x0 + px * (q // nx - z0) + pA * (y - y0), m)
		w8(v, i, 0)
		if mass then mass[y + 1] -= W[m] end
	end
	p.n = n
	b.n -= n
	return { x = x0, y = y0, z = z0, body = p, lean = { leanX, leanZ } }
end

-- Большой городской дом (общее тело src): весь его заново не заливаем, пока опора у дыры почти цела.
-- Тогда падают только мелкие куски, которые отрезало прямо у дыры. nil: дом может рухнуть, считать по-настоящему
Vox.BIG = 300000 -- клеток в коробке дома
local function steady(b: Body, src: any, yLo: number, yHi: number, lim: number, h: Hit): { Piece }?
	local nx, ny, nz, v, sv = b.nx, b.ny, b.nz, b.v, src.v
	local A = nx * nz
	local over = src.over
	if not over then -- вес всего, что выше слоя: один раз на все такие дома
		over = table.create(ny + 1, 0)
		for y = ny - 1, 0, -1 do
			local w = 0
			for i = A * y, A * y + A - 1 do local m = r8(sv, i) if m ~= 0 then w += W[m] end end
			over[y + 1] = (over[y + 2] or 0) + w
		end
		src.over, src.con = over, {}
	end
	for y = math.max(1, yLo), math.min(yHi + 1, ny - 1) do
		local con = 0
		for i = A * y, A * y + A - 1 do
			local m = r8(v, i)
			if m ~= 0 then local u = r8(v, i - A) if u ~= 0 then con += math.min(STR[m], STR[u]) end end
		end
		local full = src.con[y]
		if not full then
			full = 0
			for i = A * y, A * y + A - 1 do
				local m = r8(sv, i)
				if m ~= 0 then local u = r8(sv, i - A) if u ~= 0 then full += math.min(STR[m], STR[u]) end end
			end
			src.con[y] = full
		end
		if con < full * 0.6 or over[y + 1] / math.max(con, 0.01) > lim * 0.7 then return nil end
	end
	room(A * ny)
	buffer.fill(mark, 0, 0, A * ny)
	local res: { Piece } = {}
	local firm: { [number]: boolean } = {}
	local id = 1
	for y = math.max(0, h.y0 - 1), math.min(ny - 1, h.y1 + 1) do
		for z = math.max(0, h.z0 - 1), math.min(nz - 1, h.z1 + 1) do
			for x = math.max(0, h.x0 - 1), math.min(nx - 1, h.x1 + 1) do
				local i0 = x + nx * (z + nz * y)
				if r8(v, i0) == 0 or r8(mark, i0) ~= 0 then continue end
				w8(mark, i0, id) w32(stack, 0, i0)
				local sp, n, held = 1, 0, false
				while n < sp do
					local i = r32(stack, n * 4)
					n += 1
					if i < A or n > 5000 then held = true break end -- земля или большой кусок дома
					local q = i % A
					for k = 1, 6 do
						local j
						if k == 1 then if q % nx == 0 then continue end j = i - 1
						elseif k == 2 then if q % nx == nx - 1 then continue end j = i + 1
						elseif k == 3 then if q < nx then continue end j = i - nx
						elseif k == 4 then if q >= A - nx then continue end j = i + nx
						elseif k == 5 then j = i - A
						else j = i + A if j >= A * ny then continue end end
						if r8(v, j) == 0 then continue end
						local m = r8(mark, j)
						if m == 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1
						elseif firm[m] then held = true end
					end
					if held then break end
				end
				if held then firm[id] = true else table.insert(res, cut(b, sp, 0, 0, nil)) end
				if id == 250 then return res end -- такого не бывает: столько кусков у одной дыры
				id += 1
			end
		end
	end
	return res
end

-- После удара: что висит в воздухе, падает; где опора слишком тонкая или вес свесился, ломается слой.
-- yLo..yHi задетые слои. Отдаёт упавшие куски, из b они уже вырезаны.
-- limit: предел нагрузки для первого слома (меньше обычного, если ударила ракета), дальше обычный Vox.LIMIT
-- h: сам удар, нужен большим домам
function Vox.collapse(b: Body, yLo: number, yHi: number, limit: number?, h: Hit?): { Piece }
	local nx, ny, nz, v = b.nx, b.ny, b.nz, b.v
	local A = nx * nz
	local total = A * ny
	local res: { Piece } = {}
	if b.n == 0 then return res end
	local src = (b :: any).src
	if src and h and total > Vox.BIG then
		local few = steady(b, src, yLo, yHi, (limit or Vox.LIMIT) * (b.hard or 1), h)
		if few then return few end
	end
	room(total)
	local mass: { number }? = nil -- вес каждого слоя: считаем один раз, дальше только вычитаем упавшее
	for step = 1, 6 do -- один слом может тянуть за собой следующий
		local lim = (step == 1 and limit or Vox.LIMIT) * (b.hard or 1)
		-- 1) всё, что стоит на земле
		buffer.fill(mark, 0, 0, total)
		local held = 0
		if b.ground then
			for i = 0, A - 1 do
				if r8(v, i) ~= 0 and r8(mark, i) == 0 then held += flood(b, i, 1, 0, ny - 1) end
			end
		end
		if held < b.n then
			local id = 2
			for i = 0, total - 1 do
				if r8(v, i) ~= 0 and r8(mark, i) == 0 then
					table.insert(res, cut(b, flood(b, i, id, 0, ny - 1), 0, 0, mass))
					if b.n == held then break end
					id = id < 250 and id + 1 or 2
				end
			end
		end
		if b.n == 0 then return res end
		-- 2) самый тонкий из задетых слоёв
		local M: { number } = mass or table.create(ny, 0)
		if not mass then
			mass = M
			for y = 0, ny - 1 do
				local w = 0
				for i = A * y, A * y + A - 1 do
					local m = r8(v, i)
					if m ~= 0 then w += W[m] end
				end
				M[y + 1] = w
			end
		end
		local best, bestY = 0, -1
		local top = math.min(yHi + 1, ny - 1)
		local bot = math.max(1, yLo)
		local over = 0 -- вес всего, что выше
		for y = ny - 1, bot, -1 do
			over += M[y + 1]
			if y > top or over <= 1e-6 then continue end
			local con = 0
			for i = A * y, A * y + A - 1 do
				local m = r8(v, i)
				if m ~= 0 then
					local u = r8(v, i - A)
					if u ~= 0 then con += math.min(STR[m], STR[u]) end
				end
			end
			local q = over / math.max(con, 0.01)
			if q > best then best, bestY = q, y end
		end
		if bestY < 0 then return res end
		-- 3) каждый кусок над этим слоем отдельно: выдержит ли его опора и не свесился ли вес
		-- опорой считается только то, что ниже слома само стоит на земле (висящая лестница дом не держит)
		buffer.fill(mark, 0, 0, total)
		for i = 0, A - 1 do
			if r8(v, i) ~= 0 and r8(mark, i) == 0 then flood(b, i, 255, 0, bestY - 1) end
		end
		local fell = false
		local id = 1
		for i0 = A * bestY, A * (bestY + 1) - 1 do
			if r8(v, i0) == 0 or r8(mark, i0) ~= 0 then continue end
			local cells = flood(b, i0, id, bestY, ny - 1)
			local m, sx, sz, con = 0, 0, 0, 0
			local ax, bx, az, bz, cxs, czs, cn = nx, -1, nz, -1, 0, 0, 0
			for k = 0, cells - 1 do
				local i = r32(stack, k * 4)
				local q = i % A
				local w = W[r8(v, i)]
				local x, z = q % nx, q // nx
				m += w sx += w * x sz += w * z
				if i < A * (bestY + 1) then
					local u = r8(v, i - A)
					if u ~= 0 and r8(mark, i - A) == 255 then
						con += math.min(STR[r8(v, i)], STR[u])
						cn += 1 cxs += x czs += z
						if x < ax then ax = x end
						if x > bx then bx = x end
						if z < az then az = z end
						if z > bz then bz = z end
					end
				end
			end
			if cn == 0 then -- держалось только сбоку за то, что уже не стоит
				table.insert(res, cut(b, cells, 0, 0, mass))
				fell = true
			else
				local mx, mz = sx / m, sz / m
				local heavy = m / con > lim
				local tip = mx < ax - 0.5 or mx > bx + 0.5 or mz < az - 0.5 or mz > bz + 0.5
				if heavy or (tip and m > 20) then
					local lx, lz = mx - cxs / cn, mz - czs / cn
					local l = math.max(math.sqrt(lx * lx + lz * lz), 0.001)
					local k = math.min(l / 6, 1)
					table.insert(res, cut(b, cells, lx / l * k, lz / l * k, mass))
					fell = true
				end
			end
			id = id < 250 and id + 1 or 1
		end
		if not fell then return res end
		yLo, yHi = math.max(1, bestY - 2), bestY
	end
	return res
end

-- ---------- куча обломков ----------
-- Кусок упал: возвращает невысокую кучу (тело) и смещение её угла от угла куска, в клетках.
function Vox.rubble(p: Piece, seed: number): (Body, number, number)
	local b = p.body
	local nx, ny, nz = b.nx, b.ny, b.nz
	local pad = math.min(10, 2 + ny // 4)
	local lx, lz = p.lean[1], p.lean[2]
	-- куча тянется туда, куда падал дом
	local ex, ez = math.floor(math.abs(lx) * ny * 0.75), math.floor(math.abs(lz) * ny * 0.75)
	local px, pz = pad + (lx < 0 and ex or 0), pad + (lz < 0 and ez or 0)
	local gx, gz = nx + pad * 2 + ex, nz + pad * 2 + ez
	local h = buffer.create(gx * gz) -- высота столбика
	local cm = buffer.create(gx * gz)
	for y = 0, ny - 1 do
		for z = 0, nz - 1 do
			local row = nx * (z + nz * y)
			for x = 0, nx - 1 do
				local m = r8(b.v, row + x) % 64
				if m == 0 or m == 7 or (m >= 17 and m <= 19) then continue end -- стекло и огоньки в кучу не идут: куча не светится
				local q = hash(x, y, z, seed)
				if q > 0.42 then continue end
				local far = y * 0.75
				local jx = (hash(x, z, y, seed + 5) - 0.5) * (4 + y * 0.35)
				local jz = (hash(z, y, x, seed + 9) - 0.5) * (4 + y * 0.35)
				local tx = math.clamp(math.floor(x + px + lx * far + jx), 0, gx - 1)
				local tz = math.clamp(math.floor(z + pz + lz * far + jz), 0, gz - 1)
				local i = tx + gx * tz
				local hh = r8(h, i)
				if hh < 40 then w8(h, i, hh + 1) w8(cm, i, m) end
			end
		end
	end
	-- осыпание: соседние столбики не выше чем на 2
	local top = 0
	for _ = 1, 10 do
		local moved = false
		for z = 0, gz - 1 do
			for x = 0, gx - 1 do
				local i = x + gx * z
				local a = r8(h, i)
				if a < 3 then continue end
				local bi, bh = -1, a
				if x > 0 and r8(h, i - 1) < bh then bi, bh = i - 1, r8(h, i - 1) end
				if x < gx - 1 and r8(h, i + 1) < bh then bi, bh = i + 1, r8(h, i + 1) end
				if z > 0 and r8(h, i - gx) < bh then bi, bh = i - gx, r8(h, i - gx) end
				if z < gz - 1 and r8(h, i + gx) < bh then bi, bh = i + gx, r8(h, i + gx) end
				if bi >= 0 and a - bh > 2 then
					local t = (a - bh) // 2
					w8(h, i, a - t)
					w8(h, bi, bh + t)
					if r8(cm, bi) == 0 then w8(cm, bi, r8(cm, i)) end
					moved = true
				end
			end
		end
		if not moved then break end
	end
	for i = 0, gx * gz - 1 do top = math.max(top, r8(h, i)) end
	local o = Vox.new(gx, math.max(top, 1), gz, true)
	local n = 0
	for z = 0, gz - 1 do
		for x = 0, gx - 1 do
			local i = x + gx * z
			local a = r8(h, i)
			local m = r8(cm, i)
			for y = 0, a - 1 do
				-- внутри кучи один серый блок, сверху цвет того, что упало
				w8(o.v, x + gx * (z + gz * y), y >= a - 1 and m or 12)
				n += 1
			end
		end
	end
	o.n = n
	return o, -px, -pz
end

-- нагрузка по слоям (вес над слоем на единицу опоры): для настройки LIMIT
function Vox.load(b: Body): (number, number)
	local A, v = b.nx * b.nz, b.v
	local mass, best, by = 0, 0, 0
	for y = b.ny - 1, 1, -1 do
		local con = 0
		for i = A * y, A * (y + 1) - 1 do
			local m = r8(v, i)
			if m ~= 0 then
				mass += W[m]
				local u = r8(v, i - A)
				if u ~= 0 then con += math.min(STR[m], STR[u]) end
			end
		end
		if mass > 0 and mass / math.max(con, 0.01) > best then best, by = mass / math.max(con, 0.01), y end
	end
	return best, by
end

-- ---------- луч ----------
-- Первый кубик на пути: точка и направление в клетках, dir единичный. Отдаёт расстояние и материал.
function Vox.ray(b: Body, px: number, py: number, pz: number, dx: number, dy: number, dz: number, dist: number): (number?, number)
	local nx, ny, nz, v = b.nx, b.ny, b.nz, b.v
	-- вход в коробку тела
	local t0, t1 = 0, dist
	for _, q in { { px, dx, nx }, { py, dy, ny }, { pz, dz, nz } } do
		local p, d, n = q[1], q[2], q[3]
		if math.abs(d) < 1e-9 then
			if p < 0 or p >= n then return nil, 0 end
		else
			local a, c = -p / d, (n - p) / d
			if a > c then a, c = c, a end
			t0, t1 = math.max(t0, a), math.min(t1, c)
		end
	end
	if t0 > t1 then return nil, 0 end
	local s = t0 + 1e-4
	local x = math.clamp(math.floor(px + dx * s), 0, nx - 1)
	local y = math.clamp(math.floor(py + dy * s), 0, ny - 1)
	local z = math.clamp(math.floor(pz + dz * s), 0, nz - 1)
	local sx, sy, sz = dx > 0 and 1 or -1, dy > 0 and 1 or -1, dz > 0 and 1 or -1
	local big = math.huge
	local tx = math.abs(dx) > 1e-9 and (x + (dx > 0 and 1 or 0) - px) / dx or big
	local ty = math.abs(dy) > 1e-9 and (y + (dy > 0 and 1 or 0) - py) / dy or big
	local tz = math.abs(dz) > 1e-9 and (z + (dz > 0 and 1 or 0) - pz) / dz or big
	local ax = math.abs(dx) > 1e-9 and 1 / math.abs(dx) or big
	local ay = math.abs(dy) > 1e-9 and 1 / math.abs(dy) or big
	local az = math.abs(dz) > 1e-9 and 1 / math.abs(dz) or big
	local t = t0
	while t <= t1 do
		local m = r8(v, x + nx * (z + nz * y))
		if m ~= 0 then return t, m end
		if tx <= ty and tx <= tz then
			x += sx t = tx tx += ax
			if x < 0 or x >= nx then return nil, 0 end
		elseif ty <= tz then
			y += sy t = ty ty += ay
			if y < 0 or y >= ny then return nil, 0 end
		else
			z += sz t = tz tz += az
			if z < 0 or z >= nz then return nil, 0 end
		end
	end
	return nil, 0
end

-- ---------- то же тело из клеток крупнее в k раз (вид издалека) ----------
function Vox.coarse(b: Body, k: number): Body
	local nx, ny, nz, v = b.nx, b.ny, b.nz, b.v
	local o = Vox.new(math.ceil(nx / k), math.ceil(ny / k), math.ceil(nz / k), b.ground)
	local size = buffer.len(o.v)
	local cnt, vote = buffer.create(size * 2), buffer.create(size * 2)
	local r16, w16 = buffer.readu16, buffer.writeu16
	local ov, ox, oz = o.v, o.nx, o.nz
	for y = 0, ny - 1 do
		for z = 0, nz - 1 do
			local row = nx * (z + nz * y)
			local base = ox * (z // k + oz * (y // k))
			for x = 0, nx - 1 do
				local m = r8(v, row + x)
				if m == 0 then continue end
				local i = base + x // k
				w16(cnt, i * 2, r16(cnt, i * 2) + 1)
				local w = r16(vote, i * 2)
				if r8(ov, i) == m then w16(vote, i * 2, math.min(w + 1, 60000))
				elseif w == 0 then w8(ov, i, m) w16(vote, i * 2, 1)
				else w16(vote, i * 2, w - 1) end
			end
		end
	end
	local need = math.max(1, math.floor(k * k * k * (k >= 8 and 0.1 or 0.18)))
	local n = 0
	for i = 0, size - 1 do
		if r16(cnt, i * 2) < need then w8(ov, i, 0) else n += 1 end
	end
	o.n = n
	return o
end

-- поворот на четверть круга r раз (0..3)
function Vox.turn(b: Body, r: number): Body
	r %= 4
	if r == 0 then return b end
	local nx, ny, nz, v = b.nx, b.ny, b.nz, b.v
	local o = r == 2 and Vox.new(nx, ny, nz, b.ground) or Vox.new(nz, ny, nx, b.ground)
	local ox, oz = o.nx, o.nz
	for y = 0, ny - 1 do
		for z = 0, nz - 1 do
			for x = 0, nx - 1 do
				local m = r8(v, x + nx * (z + nz * y))
				if m == 0 then continue end
				local a, c
				if r == 1 then a, c = nz - 1 - z, x elseif r == 2 then a, c = nx - 1 - x, nz - 1 - z else a, c = z, nx - 1 - x end
				w8(o.v, a + ox * (c + oz * y), m)
			end
		end
	end
	o.n = b.n
	return o
end

-- тело в короткую запись (сколько подряд, какой материал) и обратно: снимок для того, кто зашёл посреди боя
function Vox.pack(b: Body): buffer
	local v, len = b.v, buffer.len(b.v)
	local out = buffer.create(len * 2 + 2)
	local i, n = 0, 0
	while i < len do
		local m = r8(v, i)
		local j = i + 1
		while j < len and j - i < 255 and r8(v, j) == m do j += 1 end
		w8(out, n, j - i) w8(out, n + 1, m)
		n += 2
		i = j
	end
	local res = buffer.create(n)
	buffer.copy(res, 0, out, 0, n)
	return res
end
function Vox.unpack(nx: number, ny: number, nz: number, s: buffer): Body
	local b = Vox.new(nx, ny, nz)
	local i, n = 0, 0
	for p = 0, buffer.len(s) - 2, 2 do
		local c, m = r8(s, p), r8(s, p + 1)
		if m ~= 0 then buffer.fill(b.v, i, m, c) n += c end
		i += c
	end
	b.n = n
	return b
end

-- отпечаток состояния: сверка сервера и игрока
function Vox.sum(b: Body): number
	local s = 0
	for i = 0, buffer.len(b.v) - 1 do s = (s * 31 + r8(b.v, i)) % 1000000007 end
	return s
end

return Vox
