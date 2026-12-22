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
	table.clear(out)
	local nx, nz, v = b.nx, b.nz, b.v
	local x0, y0, z0 = cx * CH, cy * CH, cz * CH
	local lx, ly, lz = math.min(CH, nx - x0), math.min(CH, b.ny - y0), math.min(CH, nz - z0)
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
export type Hit = { n: number, mats: { [number]: number }, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number }

-- px,py,pz в клетках (дробные), r радиус в клетках. Край рваный, рядом остаётся копоть.
function Vox.blast(b: Body, px: number, py: number, pz: number, r: number, seed: number, burn: boolean?): Hit?
	local nx, nz, v = b.nx, b.nz, b.v
	local R = r * 1.95
	local x0, x1 = math.max(0, math.floor(px - R)), math.min(nx - 1, math.ceil(px + R))
	local y0, y1 = math.max(0, math.floor(py - R)), math.min(b.ny - 1, math.ceil(py + R))
	local z0, z1 = math.max(0, math.floor(pz - R)), math.min(nz - 1, math.ceil(pz + R))
	if x0 > x1 or y0 > y1 or z0 > z1 then return nil end
	local cnt, touched = 0, 0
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
	return { n = cnt, mats = mats, x0 = x0, y0 = y0, z0 = z0, x1 = x1, y1 = y1, z1 = z1 }
end

-- ---------- что держится ----------
local mark = buffer.create(1) -- 0 не был, 1.. номер куска
local stack = buffer.create(4)
local function room(n: number)
	if buffer.len(mark) < n then mark = buffer.create(n) stack = buffer.create(n * 4) end
end

-- залить всё, что связано с клеткой i0, начиная со слоя yMin
local function flood(b: Body, i0: number, id: number, yMin: number, yMax: number): number
	local nx, nz, v = b.nx, b.nz, b.v
	local A = nx * nz
	local total, lo = A * (yMax + 1), A * yMin
	w8(mark, i0, id)
	w32(stack, 0, i0)
	local sp, n = 1, 0
	while sp > 0 do
		sp -= 1
		local i = r32(stack, sp * 4)
		n += 1
		local x = i % nx
		local z = (i // nx) % nz
		local j = i - 1
		if x > 0 and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i + 1
		if x < nx - 1 and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i - nx
		if z > 0 and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i + nx
		if z < nz - 1 and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i - A
		if j >= lo and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
		j = i + A
		if j < total and r8(mark, j) == 0 and r8(v, j) ~= 0 then w8(mark, j, id) w32(stack, sp * 4, j) sp += 1 end
	end
	return n
end

Vox.LIMIT = 60 -- сколько веса выдерживает клетка опоры прочностью 1

export type Piece = { x: number, y: number, z: number, body: Body, lean: { number } }

-- вырезать кусок с номером id в отдельное тело
local function cut(b: Body, id: number, yMin: number, leanX: number, leanZ: number): Piece
	local nx, nz, ny, v = b.nx, b.nz, b.ny, b.v
	local x0, y0, z0, x1, y1, z1 = nx, ny, nz, -1, -1, -1
	for y = yMin, ny - 1 do
		for z = 0, nz - 1 do
			local row = nx * (z + nz * y)
			for x = 0, nx - 1 do
				if r8(mark, row + x) == id then
					if x < x0 then x0 = x end
					if x > x1 then x1 = x end
					if z < z0 then z0 = z end
					if z > z1 then z1 = z end
					if y < y0 then y0 = y end
					y1 = y
				end
			end
		end
	end
	local p = Vox.new(x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1, false)
	local n = 0
	for y = y0, y1 do
		for z = z0, z1 do
			local row = nx * (z + nz * y)
			local pr = p.nx * (z - z0 + p.nz * (y - y0)) - x0
			for x = x0, x1 do
				if r8(mark, row + x) == id then
					w8(p.v, pr + x, r8(v, row + x))
					w8(v, row + x, 0)
					n += 1
				end
			end
		end
	end
	p.n = n
	b.n -= n
	return { x = x0, y = y0, z = z0, body = p, lean = { leanX, leanZ } }
end

-- После удара: что висит в воздухе, падает; где опора слишком тонкая или вес свесился, ломается слой.
-- yLo..yHi задетые слои. Отдаёт упавшие куски, из b они уже вырезаны.
function Vox.collapse(b: Body, yLo: number, yHi: number): { Piece }
	local nx, ny, nz, v = b.nx, b.ny, b.nz, b.v
	local A = nx * nz
	local total = A * ny
	local res: { Piece } = {}
	if b.n == 0 then return res end
	room(total)
	for _ = 1, 6 do -- один слом может тянуть за собой следующий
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
					flood(b, i, id, 0, ny - 1)
					table.insert(res, cut(b, id, i // A, 0, 0))
					if b.n == held then break end
					id = id < 250 and id + 1 or 2
				end
			end
		end
		if b.n == 0 then return res end
		-- 2) самый тонкий из задетых слоёв
		local mass = 0
		local best, bestY = 0, -1
		local top = math.min(yHi + 1, ny - 1)
		local bot = math.max(1, yLo)
		for y = ny - 1, bot, -1 do
			local con = 0
			local base = A * y
			local chk = y <= top
			for i = base, base + A - 1 do
				local m = r8(v, i)
				if m ~= 0 then
					mass += W[m]
					if chk then
						local u = r8(v, i - A)
						if u ~= 0 then con += math.min(STR[m], STR[u]) end
					end
				end
			end
			if chk and mass > 0 then
				local q = mass / math.max(con, 0.01)
				if q > best then best, bestY = q, y end
			end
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
			flood(b, i0, id, bestY, ny - 1)
			local m, sx, sz, con = 0, 0, 0, 0
			local ax, bx, az, bz, cxs, czs, cn = nx, -1, nz, -1, 0, 0, 0
			for i = A * bestY, total - 1 do
				if r8(mark, i) == id then
					local w = W[r8(v, i)]
					local x, z = i % nx, (i // nx) % nz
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
			end
			if cn == 0 then -- держалось только сбоку за то, что уже не стоит
				table.insert(res, cut(b, id, bestY, 0, 0))
				fell = true
			else
				local mx, mz = sx / m, sz / m
				local over = m / con > Vox.LIMIT
				local tip = mx < ax - 0.5 or mx > bx + 0.5 or mz < az - 0.5 or mz > bz + 0.5
				if over or (tip and m > 20) then
					local lx, lz = mx - cxs / cn, mz - czs / cn
					local l = math.max(math.sqrt(lx * lx + lz * lz), 0.001)
					local k = math.min(l / 6, 1)
					table.insert(res, cut(b, id, bestY, lx / l * k, lz / l * k))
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
				if m == 0 or m == 7 then continue end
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

-- отпечаток состояния: сверка сервера и игрока
function Vox.sum(b: Body): number
	local s = 0
	for i = 0, buffer.len(b.v) - 1 do s = (s * 31 + r8(b.v, i)) % 1000000007 end
	return s
end

return Vox
