--!native
-- Модели карты из Blender (tools/map). Каждая хранится дважды: сеткой, как выглядит целой, и кубиками, на что рассыпается.
-- Сервер берёт только кубики, сетки рисует игрок (MapMesh). Данные сжаты и лежат в Shared.Art.
local Enc = game:GetService("EncodingService")
local Vox = require(script.Parent.Vox)
local Art = script.Parent:WaitForChild("Art")
local Index = require(Art:WaitForChild("Index")) :: any
local MH = {}

local r8, r16, r32 = buffer.readu8, buffer.readu16, buffer.readu32
MH.DECK = 28 -- высота настила моста над его низом
MH.Mat = Index.mat -- { материал Roblox, r, g, b, номер кубика, имя, оттенок поверх текстуры r, g, b }
MH.Nat = Index.nat -- растения и камни
MH.Smoke = Index.smoke :: { [string]: { number } } -- "дом_вариант" = верх трубы в координатах модели
MH.Hard = require(Art:WaitForChild("Hard")) :: any -- прочность, без которой постройка не стоит сама
MH.Size = {} :: { [string]: Vector3 }
MH.Count = {} :: { [string]: number } -- сколько вариантов
for k, s in Index.size do MH.Size[k] = Vector3.new(s[1], s[2], s[3]) MH.Count[k] = s[4] end

-- город лежит своей папкой (tools/city/cpack.py): модели добавляются, только когда выбрана эта карта
local place: { [string]: any } = {} -- у какой модели какая папка
MH.Flat = {} :: { [string]: number } -- плитки улиц: высота проезжей части над низом
MH.City = false
function MH.join(art: any)
	if MH.City then return end
	MH.City = true
	local X = require(art:WaitForChild("Index")) :: any
	if #MH.Mat ~= X.base then error("город собран под другой набор материалов: заново tools/city/cpack.py") end
	for _, m in X.mat do table.insert(MH.Mat, m) end
	for _, s in X.slot do table.insert(MH.SLOT, s) end
	for k, s in X.size do MH.Size[k] = Vector3.new(s[1], s[2], s[3]) MH.Count[k] = s[4] end
	for k, h in require(art:WaitForChild("Hard")) :: any do MH.Hard[k] = h end
	for k, q in X.nat do MH.Nat[k] = q end
	for k, s in X.smoke do MH.Smoke[k] = s end
	for k, y in X.flat do MH.Flat[k] = y end
	for n, w in X.where do Index.where[n] = w place[n] = art end
end

-- имя записи: зимой у части моделей свой вариант со снегом
function MH.name(kind: string, var: number, white: boolean): string
	local plain, snow = kind .. "_" .. var, kind .. "_s_" .. var
	if Index.where[snow] and (white or not Index.where[plain]) then return snow end
	return plain
end

local function open(name: string): buffer
	local where = Index.where[name]
	if not where then error("нет модели " .. name) end
	local s = ""
	for i, no in where do s ..= (require((place[name] or Art):WaitForChild("A" .. no)) :: any)[i == 1 and name or name .. "+" .. (i - 1)] end
	return Enc:DecompressBuffer(Enc:Base64Decode(buffer.fromstring(s)), Enum.CompressionAlgorithm.Zstd)
end

-- ---------- кубики ----------
local bodies: { [string]: Vox.Body } = {}
local function whole(name: string): Vox.Body
	local b = bodies[name]
	if b then return b end
	local f = open(name)
	local at, len = 18 + r32(f, 6) + r32(f, 10), r32(f, 14)
	local rle = buffer.create(len)
	buffer.copy(rle, 0, f, at, len)
	b = Vox.unpack(r16(f, 0), r16(f, 2), r16(f, 4), rle)
	bodies[name] = b
	return b
end
-- новое тело, повёрнутое на rot четвертей
function MH.make(kind: string, var: number, rot: number, white: boolean): Vox.Body
	local src = whole(MH.name(kind, var, white))
	local b = src
	if rot % 4 ~= 0 then b = Vox.turn(src, rot)
	else
		b = Vox.new(src.nx, src.ny, src.nz, src.ground)
		buffer.copy(b.v, 0, src.v, 0)
		b.n = src.n
	end
	b.hard = MH.Hard[kind]
	return b
end

-- то же тело без копии: один буфер на все одинаковые целые дома. Прежде чем ломать, взять своё через Vox.own
local turned: { [string]: Vox.Body } = {}
function MH.body(kind: string, var: number, rot: number, white: boolean): Vox.Body
	local name = MH.name(kind, var, white)
	local key = name .. "@" .. rot % 4
	local b = turned[key]
	if not b then
		local src = whole(name)
		b = rot % 4 == 0 and src or Vox.turn(src, rot)
		b.hard = MH.Hard[kind];
		(b :: any).shared = true
		turned[key] = b
	end
	return b
end

-- ---------- сетки ----------
-- одна группа: одна деталь (слот: лист текстур, листва, стекло, огонёк) в одном куске 16 на 16 на 16.
-- x, y, z точки в стадах; у каждого угла граней номер точки p, нормаль n, оттенок s (205 обычный), материал m, место на картинке u, v; a, b, c тройки углов
MH.SLOT = { "tex0", "tex1", "tex2", "tex3", "leaves", "glass", "neonR", "neonY", "neonB" }
export type Group = { slot: number, cx: number, cy: number, cz: number, np: number, nv: number, nt: number, x: { number }, y: { number }, z: { number }, p: { number }, n: { number }, s: { number }, m: { number }, u: { number }, v: { number }, a: { number }, b: { number }, c: { number } }
local function plane(f: buffer, at: number, n: number, k: number): { number }
	local o = table.create(n)
	local v = 0
	for i = 0, n - 1 do
		local d = r8(f, at + i) + r8(f, at + n + i) * 256
		if d % 2 == 0 then v += d / 2 else v -= (d + 1) / 2 end
		o[i + 1] = v * k
	end
	return o
end
-- low: вид издалека. rest: вызывается после каждой группы, чтобы не занимать весь кадр
function MH.groups(name: string, low: boolean, rest: (() -> ())?): { Group }
	local f = open(name)
	local hi = r32(f, 6)
	local at = 18
	if low and r32(f, 10) > 0 then at += hi end
	local n = r16(f, at)
	at += 2
	local out = table.create(n)
	for g = 1, n do
		local np, nv, nt = r16(f, at + 4), r16(f, at + 6), r16(f, at + 8)
		local q = { slot = r8(f, at) + 1, cx = r8(f, at + 1), cy = r8(f, at + 2), cz = r8(f, at + 3), np = np, nv = nv, nt = nt } :: any
		at += 10
		q.x = plane(f, at, np, 1 / 32) at += np * 2
		q.y = plane(f, at, np, 1 / 32) at += np * 2
		q.z = plane(f, at, np, 1 / 32) at += np * 2
		q.p = plane(f, at, nv, 1) at += nv * 2
		local no, s, m = table.create(nv), table.create(nv), table.create(nv)
		for i = 0, nv - 1 do
			no[i + 1] = r8(f, at + i) * 256 + r8(f, at + nv + i)
			s[i + 1] = r8(f, at + nv * 2 + i)
			m[i + 1] = r8(f, at + nv * 3 + i) + 1
		end
		q.n, q.s, q.m = no, s, m
		at += nv * 4
		q.u = plane(f, at, nv, 1 / 1024) at += nv * 2
		q.v = plane(f, at, nv, 1 / 1024) at += nv * 2
		q.a = plane(f, at, nt, 1) at += nt * 2
		q.b = plane(f, at, nt, 1) at += nt * 2
		q.c = plane(f, at, nt, 1) at += nt * 2
		out[g] = q
		if rest then rest() end
	end
	return out
end
-- нормаль из двух байт
function MH.normal(k: number): Vector3
	local x, z = (k // 256) / 127 - 1, (k % 256) / 127 - 1
	local y = 1 - math.abs(x) - math.abs(z)
	if y < 0 then
		local a, b = x, z
		x = (1 - math.abs(b)) * (a >= 0 and 1 or -1)
		z = (1 - math.abs(a)) * (b >= 0 and 1 or -1)
	end
	return Vector3.new(x, y, z).Unit
end

-- картинка: ширина, высота и точки r, g, b, прозрачность по байту. Яркость хранится у каждой точки, цвет у квадрата 4 на 4
function MH.image(name: string, rest: (() -> ())?): (number, number, buffer)
	local f = open("img_" .. name)
	local w, h, clear = r16(f, 0), r16(f, 2), r8(f, 4)
	local n = w * h
	local cw = w // 4
	local cb, cr, al = 5 + n, 5 + n + n // 16, 5 + n + n // 8
	local o = buffer.create(n * 4)
	local clamp = math.clamp
	for y = 0, h - 1 do
		local v, row, from = 0, y * w, (y // 4) * cw
		for x = 0, w - 1 do
			v = bit32.band(v + r8(f, 5 + row + x), 63)
			local c = from + x // 4
			local l, b, r = v * 4 + 1, (r8(f, cb + c) - 128) * 2, (r8(f, cr + c) - 128) * 2
			local i = row + x
			local a = 255
			if clear == 1 then if bit32.extract(r8(f, al + i // 8), i % 8) == 0 then a = 0 end
			elseif clear == 2 then a = bit32.extract(r8(f, al + i // 2), i % 2 * 4, 4) * 17 end
			buffer.writeu32(o, i * 4, clamp(l + r, 0, 255) // 1 + clamp(l - 0.194 * b - 0.509 * r, 0, 255) // 1 * 256 + clamp(l + b, 0, 255) // 1 * 65536 + a * 16777216)
		end
		if rest and y % 16 == 15 then rest() end
	end
	return w, h, o
end

return MH
