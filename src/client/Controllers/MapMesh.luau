--!native
-- Собирает из данных (MapHomes) настоящие сетки и раздаёт их копии: дома, деревья, листва, земля.
-- Каждая модель собирается один раз, дальше только копируется.
-- Черновик сразу превращается в готовое содержимое (CreateDataModelContentAsync) и удаляется: так сетка не занимает скудную
-- память под живые сетки (замер 24.12.2026: поверх всей карты влезло ещё 588 тысяч граней). Не вышло: работает старый путь,
-- там место считается, а модели, которых рядом нет, выгружаются. Места всё равно нет: Mesh.whole и Mesh.cells отдают nil.
local AS = game:GetService("AssetService")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local MH = require(RS.Shared.MapHomes)
local ART = require(RS.Shared.MapArt) :: { [string]: string } -- листы карты, залитые обычными картинками
local Mesh = {}

local V, V2 = Vector3.new, Vector2.new
local min, max, floor = math.min, math.max, math.floor
export type Bit = { p: MeshPart, at: Vector3 } -- деталь и место её середины в модели

-- ---------- бюджет ----------
-- Замер в Studio 22.12.2026: влезает 140 тысяч граней, точки, нормали, рисунок и цвета бесплатны, картинка 1024 на 1024 стоит как 8 тысяч граней
local phone = UIS.TouchEnabled and not UIS.MouseEnabled
Mesh.Free = not phone -- готовое содержимое вместо живых сеток: место почти не ограничено
local OLD = phone and 90000 or 137000
Mesh.LIMIT = Mesh.Free and 900000 or OLD -- граней во всех сетках вместе с картинками
local NEED = phone and 26000 or 56000 -- столько займут земля, дальний лес и виды издалека, когда загрузятся все
local HOLES = phone and 2000 or 5000 -- место, которое всегда остаётся под пробоины
Mesh.Base = 0 -- сколько из NEED уже занято
Mesh.Peak = 0 -- сколько занимали самое большее
local calm: number? = nil -- с этого времени всё дальнее уже загружено, и запас считаем по факту
Mesh.Used = 0
Mesh.Short = 0 -- сколько раз подробной модели не хватило места
Mesh.Users = {} :: { (set: { [string]: boolean }) -> () } -- кто добавляет в set имена моделей, которые сейчас стоят на карте
local keep: { [any]: any } = {} -- сетка живёт, пока на неё есть ссылка
local cost: { [any]: number } = {}
local base: { [any]: number } = {} -- детали, которые идут в счёт NEED
local once_: { [any]: number } = {} -- вырезанные куски: у каждой пробоины своя сетка, копий нет
Mesh.Cut = 0 -- граней в них
local CUTS = phone and 4000 or 150000
local drafts = 0

type Entry = { bits: any, n: number, t: number, pin: boolean }
local store: { [string]: Entry } = {} -- "имя" целая, "имя~" вид издалека, "имя#" разрезанная на куски
local busy: { [string]: boolean } = {}
local coat: { [any]: any } = {} -- своя картинка детали: краска квадрата земли
local function drop(p: any)
	local m = keep[p]
	keep[p] = nil
	Mesh.Used -= cost[p] or 0
	cost[p] = nil
	if base[p] then Mesh.Base -= base[p] base[p] = nil end
	if once_[p] then Mesh.Cut -= once_[p] once_[p] = nil end
	p:Destroy()
	if m and m ~= true then m:Destroy() end
	if coat[p] then if coat[p] ~= true then coat[p]:Destroy() end coat[p] = nil end
end
Mesh.free = drop
-- сколько места подробная модель обязана оставить другим: пока земля грузится, больше, потом только под пробоины
function Mesh.spare(): number
	if not calm and workspace:GetAttribute("landReady") then calm = os.clock() + 15 end
	local need = calm and os.clock() > calm and min(NEED, Mesh.Peak + 4000) or NEED
	return HOLES + max(0, need - Mesh.Base)
end
local function ground(p: any)
	base[p] = cost[p] or 0
	Mesh.Base += base[p]
	Mesh.Peak = max(Mesh.Peak, Mesh.Base)
end
function Mesh.toss(p: any) if keep[p] then drop(p) else p:Destroy() end end -- убрать деталь: копию или единственную
local function scrap(e: Entry)
	for _, b in e.bits do
		if b.p then drop(b.p) else for _, q in b do drop(q.p) end end
	end
end
-- освободить место под n граней: убрать модели, которых нет рядом, начиная с давно забытых
local function room(n: number, spare: number): boolean
	if Mesh.Used + n <= Mesh.LIMIT - spare then return true end
	local set: { [string]: boolean } = {}
	for _, f in Mesh.Users do f(set) end
	local list = {}
	for key, e in store do if not e.pin and not set[key] and os.clock() - e.t > 2 then table.insert(list, { key, e.t }) end end
	table.sort(list, function(a, b) return a[2] < b[2] end)
	for _, q in list do
		scrap(store[q[1]])
		store[q[1]] = nil
		if Mesh.Used + n <= Mesh.LIMIT - spare then return true end
	end
	return false
end

-- на что ушла память: для замеров, атрибут meshWhy
function Mesh.why(): string
	local set: { [string]: boolean } = {}
	for _, f in Mesh.Users do f(set) end
	local n = { pin = 0, near = 0, spare = 0, far = 0 }
	local list = {}
	for key, e in store do
		local c = 0
		for _, b in e.bits do if b.p then c += cost[b.p] or 0 else for _, q in b do c += cost[q.p] or 0 end end end
		local k = e.pin and "pin" or key:sub(-1) == "~" and "far" or set[key] and "near" or "spare"
		n[k] += c
		if k ~= "far" then table.insert(list, key .. " " .. c .. (k == "spare" and " лишняя" or "")) end
	end
	local all = 0
	for _, c in cost do all += c end
	table.sort(list)
	return ("всего %d, картинки %d, растения и мелочь %d, дома рядом %d, запас %d, вид издалека %d, дыры %d, земля и дальний лес %d | %s"):format(Mesh.Used, Mesh.Used - all, n.pin, n.near, n.spare, n.far, Mesh.Cut, all - n.pin - n.near - n.spare - n.far - Mesh.Cut, table.concat(list, ", "))
end

local OPT = { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise }
-- черновик: больше нескольких сразу Roblox не даёт
local function draft(): any
	for _ = 1, 200 do
		if drafts < 4 then
			local ok, m = pcall(AS.CreateEditableMesh, AS)
			if ok and m then drafts += 1 return m end
		end
		task.wait()
	end
	return nil
end
-- черновик в деталь. nil: в памяти нет места
local function part(m: any, n: number): MeshPart?
	local ok, r = pcall(function()
		if Mesh.Free then
			local good, res, content = pcall(AS.CreateDataModelContentAsync, AS, Content.fromObject(m))
			if good and res == Enum.CreateContentResult.Success then
				local p = AS:CreateMeshPartAsync(content, OPT)
				keep[p] = true
				return p
			end
			warn("[MapMesh] готовое содержимое не вышло: " .. tostring(res))
			Mesh.Free = false Mesh.LIMIT, CUTS = OLD, 15000
		end
		local solid = AS:CreateEditableMeshAsync(Content.fromObject(m), { FixedSize = true })
		if not solid then return nil end
		local p = AS:CreateMeshPartAsync(Content.fromObject(solid), OPT)
		keep[p] = solid
		return p
	end)
	m:Destroy()
	drafts -= 1
	if not ok or not r then
		Mesh.LIMIT = max(10000, min(Mesh.LIMIT, Mesh.Used - 1000)) -- память кончилась раньше, чем мы думали
		workspace:SetAttribute("meshFull", Mesh.Used)
		if not ok then warn("[MapMesh] " .. tostring(r)) end
		return nil
	end
	cost[r] = n
	Mesh.Used += n
	workspace:SetAttribute("meshUsed", Mesh.Used) -- для замеров
	r.Anchored = true r.CanCollide = false r.CanTouch = false r.CanQuery = false
	r.Color = Color3.new(1, 1, 1)
	return r
end

-- ---------- картинки ----------
local pics: { [string]: any } = {}
-- лист карты, залитый в Roblox: у него есть уменьшенные копии для дали (крыши и стены не рябят) и памяти он не просит.
-- Не загрузился: распаковываем свою копию
local web: { [string]: any } = {}
local function sheet(name: string): any
	while web[name] == 0 do task.wait() end
	if web[name] ~= nil then return web[name] end
	web[name] = 0
	local c: any = false
	if ART[name] then
		local ok = pcall(function()
			local st = nil
			local d = Instance.new("Decal") -- строкой номер картинки не принимается
			d.Texture = ART[name]
			game:GetService("ContentProvider"):PreloadAsync({ d }, function(_, s) st = s end)
			if st ~= Enum.AssetFetchStatus.Failure and st ~= Enum.AssetFetchStatus.TimedOut then c = Content.fromUri(ART[name]) end
		end)
		if not ok or not c then warn("[MapMesh] лист " .. name .. " не загрузился, беру свою копию") end
	end
	web[name] = c
	return c
end
local function picture(name: string, rest: () -> ()): any
	while pics[name] == 0 do task.wait() end -- уже распаковывается
	if pics[name] ~= nil then return pics[name] end
	pics[name] = 0
	local ok, r = pcall(function()
		local w, h, b = MH.image(name, rest)
		local im = AS:CreateEditableImage({ Size = V2(w, h) })
		im:WritePixelsBuffer(Vector2.zero, V2(w, h), b)
		Mesh.Used += w * h // 131
		return im
	end)
	if not ok then warn("[MapMesh] картинка " .. name .. ": " .. tostring(r)) end
	pics[name] = ok and r or false
	return pics[name]
end
local function none() end
Mesh.picture = picture
-- карточки листвы: видны с двух сторон, фон прозрачный. Прозрачность умеет только SurfaceAppearance, а он не видит цвет вершин,
-- поэтому оттенок один на деталь. RoughnessMap не ставить: с ней листва против солнца белеет (проверено 22.12.2026)
local skins: { [string]: any } = {}
local READY = RS:FindFirstChild("MapSkins") -- заготовки из tools/studio/mapskins.luau: залитые картинки с уменьшенными копиями для дали
local function foil(p: MeshPart, name: string, shade: number, rest: (() -> ())?)
	p.Material = Enum.Material.SmoothPlastic
	p.DoubleSided = true
	local tone = math.min(shade, 1)
	local made = READY and READY:FindFirstChild(name)
	if made and sheet(name) then
		local s = made:Clone()
		s.Color = Color3.new(tone, tone, tone)
		s.Parent = p
		return
	end
	local im = picture(name, rest or none)
	if not im then p.Color = Color3.fromRGB(70, 88, 48) return end
	local key = name .. math.floor(shade * 20 + 0.5)
	if not skins[key] then
		local ok, r = pcall(function()
			local s = (AS :: any):CreateSurfaceAppearanceAsync({ ColorMap = Content.fromObject(im) })
			s.AlphaMode = Enum.AlphaMode.Transparency
			s.Color = Color3.new(tone, tone, tone)
			return s
		end)
		if not ok then warn("[MapMesh] листва: " .. tostring(r)) p.TextureContent = Content.fromObject(im) return end
		skins[key] = r
	end
	skins[key]:Clone().Parent = p
end
Mesh.foil = foil

-- ---------- модель из групп ----------
-- чем красить, если картинок в памяти нет
local PLAIN = { tex0 = { "WoodPlanks", 150, 130, 108 }, tex1 = { "Concrete", 172, 166, 156 }, tex2 = { "Slate", 146, 126, 108 }, tex3 = { "Metal", 176, 172, 166 } }
-- от материала берётся только то, как лист отражает свет: гладкий пластик давал белые блики на камнях, стенах и крышах
local MATTE: { [string]: Enum.Material } = { tex0 = Enum.Material.Wood, tex1 = Enum.Material.Concrete, tex2 = Enum.Material.Slate, tex3 = Enum.Material.Concrete }
-- листы города (tools/city): стены, стекло навесных фасадов, земля, окна и вывески, снимки фасадов для дали
for _, s in { "cwall0", "cwall1", "cground0", "cground1", "cground2" } do MATTE[s] = Enum.Material.Concrete end
for i = 0, 27 do MATTE["cfar" .. i] = Enum.Material.Concrete end
local SHINE = { cglass = 0.16, cwin = 0.05 } -- в чём отражается небо
local NEON = { neonR = Color3.fromRGB(255, 84, 72), neonY = Color3.fromRGB(255, 206, 110), neonB = Color3.fromRGB(96, 168, 255) }
-- band: только грани с оттенком от band[1] до band[2] (для листвы)
local function assemble(list: { MH.Group }, slot: string, spare: number, rest: () -> (), band: { number }?): Bit?
	local x0, y0, z0, x1, y1, z1 = 1e9, 1e9, 1e9, -1e9, -1e9, -1e9
	local total = 0
	for _, g in list do
		if not band then total += g.nt end
		for i = 1, g.np do
			local x, y, z = g.x[i], g.y[i], g.z[i]
			x0, y0, z0, x1, y1, z1 = min(x0, x), min(y0, y), min(z0, z), max(x1, x), max(y1, y), max(z1, z)
		end
	end
	local shade = 0
	if band then
		for _, g in list do
			for t = 1, g.nt do
				local q = (g.s[g.a[t] + 1] + g.s[g.b[t] + 1] + g.s[g.c[t] + 1]) / 615
				if q >= band[1] and q < band[2] then total += 1 shade += q end
			end
		end
		if total == 0 then return { at = Vector3.zero } :: any end
		shade /= total
	end
	if not room(total, spare) then return nil end
	local mx, my, mz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
	local plain = slot:sub(1, 4) == "neon" or slot == "glass"
	local m = draft()
	if not m then return nil end
	local cols: { [number]: number }, nors: { [number]: number } = {}, {}
	local k = 0
	for _, g in list do
		local X, Y, Z = g.x, g.y, g.z
		local at = table.create(g.np)
		for i = 1, g.np do
			at[i] = m:AddVertex(V(X[i] - mx, Y[i] - my, Z[i] - mz))
			if i % 100 == 0 then rest() end
		end
		-- у травы и папоротника нормали глядят строго вверх, и против солнца куст ловил блик целиком и белел: разворачиваем их наружу
		local leafy = slot == "leaves"
		local vid, cid, nid, uid = table.create(g.nv), table.create(g.nv), table.create(g.nv), table.create(g.nv)
		for i = 1, g.nv do
			vid[i] = at[g.p[i] + 1]
			local key = plain and 0 or g.m[i] * 256 + g.s[i]
			local c = cols[key]
			if not c then
				local q = MH.Mat[g.m[i]]
				local s = g.s[i] / 205
				c = m:AddColor(plain and Color3.new(1, 1, 1) or Color3.new(min(1, q[7] * s), min(1, q[8] * s), min(1, q[9] * s)), 1)
				cols[key] = c
			end
			cid[i] = c
			local e = g.n[i]
			local n = nors[e]
			if leafy then
				local v = MH.normal(e)
				local ox, oz = X[g.p[i] + 1] - mx, Z[g.p[i] + 1] - mz
				local d = math.sqrt(ox * ox + oz * oz) + 0.01
				n = m:AddNormal(V(v.X + ox / d * 0.7, v.Y * 0.5, v.Z + oz / d * 0.7).Unit)
			elseif not n then n = m:AddNormal(MH.normal(e)) nors[e] = n end
			nid[i] = n
			uid[i] = m:AddUV(V2(g.u[i], g.v[i]))
			if i % 80 == 0 then rest() end
		end
		for t = 1, g.nt do
			local a, b, c = g.a[t] + 1, g.b[t] + 1, g.c[t] + 1
			if band then
				local q = (g.s[a] + g.s[b] + g.s[c]) / 615
				if q < band[1] or q >= band[2] then continue end
			end
			local f = m:AddTriangle(vid[a], vid[b], vid[c])
			if f then
				m:SetFaceNormals(f, { nid[a], nid[b], nid[c] })
				m:SetFaceColors(f, { cid[a], cid[b], cid[c] })
				m:SetFaceUVs(f, { uid[a], uid[b], uid[c] })
			end
			k += 1
			if k % 50 == 0 then rest() end
		end
	end
	local p = part(m, total)
	rest()
	if not p then return nil end
	if slot == "leaves" then foil(p, "leaves", shade, rest)
	elseif slot == "glass" then
		p.Material = Enum.Material.Glass
		p.Color = Color3.fromRGB(96, 116, 124)
		p.Transparency = 0.3 p.Reflectance = 0.18 p.CastShadow = false
	elseif slot == "cpaint" then p.Material = Enum.Material.SmoothPlastic -- гладкая краска: цвет только у вершин
	elseif NEON[slot] then
		p.Material = Enum.Material.Neon
		p.Color = NEON[slot]
		p.CastShadow = false
	else
		local im = sheet(slot)
		if not im then local q = picture(slot, rest) im = q and Content.fromObject(q) end
		local q = PLAIN[slot] or PLAIN.tex1
		p.Reflectance = SHINE[slot] or 0
		if im then
			p.Material = MATTE[slot] or Enum.Material.SmoothPlastic
			p.TextureContent = im
		else
			p.Material = (Enum.Material :: any)[q[1]]
			p.Color = Color3.fromRGB(q[2], q[3], q[4])
		end
	end
	return { p = p, at = V(mx, my, mz) }
end

-- какой материал у кубика этой модели: берём самый частый из сетки
local looks: { [string]: { [number]: number } } = {}
function Mesh.mats(name: string): { [number]: number }? return looks[name] end
local function count(name: string, list: { MH.Group })
	if looks[name] then return end
	local sum: { [number]: { [number]: number } } = {}
	for _, g in list do
		for i = 1, g.nv, 4 do
			local m = g.m[i]
			local k = MH.Mat[m][5]
			local s = sum[k] or {}
			sum[k] = s
			s[m] = (s[m] or 0) + 1
		end
	end
	local out = {}
	for k, s in sum do
		local best = 0
		for m, n in s do if n > best then best = n out[k] = m end end
	end
	looks[name] = out
end

-- листва тёмная в глубине кроны и светлая снаружи
local BANDS: { any }, ONE: { any }, WHOLE = { { 0, 0.72 }, { 0.72, 0.92 }, { 0.92, 9 } }, { false }, { 0, 9 }
local nope: { [string]: number } = {} -- не влезла: до этого времени не пробуем
local function once(key: string, make: (Entry) -> boolean): any
	while busy[key] do task.wait() end -- уже собирается в другом потоке
	local e = store[key]
	if e then e.t = os.clock() return e.bits end
	if (nope[key] or 0) > os.clock() then return nil end
	busy[key] = true
	local new: Entry = { bits = {}, n = 0, t = os.clock(), pin = false }
	local ok, r = pcall(make, new)
	busy[key] = nil
	if not ok or not r then
		if ok then Mesh.Short += 1 workspace:SetAttribute("meshWhy", "не влезла " .. key .. ": " .. Mesh.why()) end
		scrap(new)
		nope[key] = os.clock() + 4
		if not ok then error(r) end
		return nil
	end
	store[key] = new
	return new.bits
end

-- целая модель: по детали на лист текстур. low: вид издалека. pin: не выгружать никогда
function Mesh.whole(name: string, low: boolean, rest: (() -> ())?, pin: boolean?): { Bit }?
	local wait = rest or none
	return once(low and name .. "~" or name, function(e)
		e.pin = pin == true
		local list = MH.groups(name, low, wait)
		if not low then count(name, list) end
		local by: { [number]: { MH.Group } } = {}
		local order = {}
		for _, g in list do
			if not by[g.slot] then by[g.slot] = {} table.insert(order, g.slot) end
			table.insert(by[g.slot], g)
		end
		local spare = (low or pin) and 0 or Mesh.spare()
		for _, s in order do
			local slot = MH.SLOT[s]
			for _, band in slot == "leaves" and BANDS or ONE do
				local b = assemble(by[s], slot, spare, wait, band or nil)
				if not b then return false end
				if b.p then table.insert(e.bits, b) if low then ground(b.p) end end
			end
		end
		return true
	end)
end
-- она же, разрезанная на куски 16 на 16 на 16: у пробитого дома меняются только задетые
function Mesh.cells(name: string, rest: (() -> ())?): { [number]: { Bit } }?
	local wait = rest or none
	return once(name .. "#", function(e)
		local list = MH.groups(name, false, wait)
		count(name, list)
		for _, g in list do
			local k = g.cx + 64 * (g.cz + 64 * g.cy)
			local l = e.bits[k]
			if not l then l = {} e.bits[k] = l end
			local slot = MH.SLOT[g.slot]
			local b = assemble({ g }, slot, Mesh.spare(), wait, slot == "leaves" and WHOLE or nil)
			if not b then return false end
			if b.p then table.insert(l, b) end
		end
		return true
	end)
end
-- большой городской дом: секции по 64 стада (4 на 4 на 4 куска), у всех одинаковых домов они общие
function Mesh.sect(cx: number, cy: number, cz: number): number return cx // 4 + 64 * (cz // 4 + 64 * (cy // 4)) end
local function merge(list: { MH.Group }, spare: number, rest: () -> (), out: { Bit }): boolean
	local by: { [number]: { MH.Group } } = {}
	for _, g in list do
		if not by[g.slot] then by[g.slot] = {} end
		table.insert(by[g.slot], g)
	end
	for s, l in by do
		local slot = MH.SLOT[s]
		local b = assemble(l, slot, spare, rest, slot == "leaves" and WHOLE or nil)
		if not b then return false end
		if b.p then table.insert(out, b) end
	end
	return true
end
function Mesh.sects(name: string, rest: (() -> ())?): { [number]: { Bit } }?
	local wait = rest or none
	return once(name .. "@", function(e)
		local list = MH.groups(name, false, wait)
		count(name, list)
		local by: { [number]: { MH.Group } } = {}
		for _, g in list do
			local k = Mesh.sect(g.cx, g.cy, g.cz)
			if not by[k] then by[k] = {} end
			table.insert(by[k], g)
		end
		for k, l in by do
			local out = {}
			e.bits[k] = out
			if not merge(l, Mesh.spare(), wait, out) then return false end
		end
		return true
	end)
end
-- ---------- пробоины ----------
local raw: { [string]: { l: { MH.Group }, t: number } } = {} -- разобранные модели домов, которые сейчас ломают
local function groups(name: string, rest: () -> ()): { MH.Group }
	local r = raw[name]
	if not r then
		local n, old, key = 0, math.huge, nil :: string?
		for k, q in raw do n += 1 if q.t < old then old, key = q.t, k end end
		if n >= (MH.City and 12 or 4) and key then raw[key] = nil end
		r = { l = MH.groups(name, false, rest), t = 0 }
		raw[name] = r
	end
	r.t = os.clock()
	return r.l
end
-- near: байт на клетку, не ноль там, где модель убрать. Номер клетки base + kx * x + ky * y + kz * z, клетки от x0 до x1 и так далее
export type Hole = { near: buffer, base: number, kx: number, ky: number, kz: number, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number }
local INSET = 0.35 -- грань относится к кубику, который под ней
local function trim(g: MH.Group, h: Hole, rest: () -> ()): MH.Group
	local X, Y, Z, P, N, S, Mt, U, W, A, B, C = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
	local nv, nt = 0, 0
	local near, base, kx, ky, kz = h.near, h.base, h.kx, h.ky, h.kz
	local x0, y0, z0, x1, y1, z1 = h.x0, h.y0, h.z0, h.x1, h.y1, h.z1
	-- многоугольник: по шесть чисел на точку: x, y, z, рисунок u, v, номер исходного угла
	local function emit(q: { number })
		local first = nv
		for i = 1, #q, 6 do
			nv += 1
			local e = q[i + 5]
			X[nv], Y[nv], Z[nv], P[nv], U[nv], W[nv] = q[i], q[i + 1], q[i + 2], nv - 1, q[i + 3], q[i + 4]
			N[nv], S[nv], Mt[nv] = g.n[e], g.s[e], g.m[e]
		end
		for i = 2, #q // 6 - 1 do
			nt += 1
			A[nt], B[nt], C[nt] = first, first + i - 1, first + i
		end
	end
	local function slice(q: { number }, axis: number, c: number): ({ number }, { number })
		local lo, hi = {}, {}
		local n = #q
		for i = 1, n, 6 do
			local j = i + 6 > n and 1 or i + 6
			local a, b = q[i + axis] - c, q[j + axis] - c
			if a <= 0 then for k = 0, 5 do table.insert(lo, q[i + k]) end end
			if a >= 0 then for k = 0, 5 do table.insert(hi, q[i + k]) end end
			if a * b < 0 then
				local t = a / (a - b)
				for k = 0, 5 do
					local w = k == 5 and (t < 0.5 and q[i + 5] or q[j + 5]) or q[i + k] + (q[j + k] - q[i + k]) * t
					table.insert(lo, w)
					table.insert(hi, w)
				end
			end
		end
		return lo, hi
	end
	local function cut(q: { number }, ox: number, oy: number, oz: number)
		local ax, ay, az, bx, by, bz = 1e9, 1e9, 1e9, -1e9, -1e9, -1e9
		for i = 1, #q, 6 do
			local x, y, z = q[i], q[i + 1], q[i + 2]
			ax, ay, az, bx, by, bz = min(ax, x), min(ay, y), min(az, z), max(bx, x), max(by, y), max(bz, z)
		end
		local i0, j0, k0 = floor(ax - ox + 0.02), floor(ay - oy + 0.02), floor(az - oz + 0.02)
		local i1, j1, k1 = max(i0, floor(bx - ox - 0.02)), max(j0, floor(by - oy - 0.02)), max(k0, floor(bz - oz - 0.02))
		if i0 > x1 or i1 < x0 or j0 > y1 or j1 < y0 or k0 > z1 or k1 < z0 then emit(q) return end
		local all, any = true, false
		for y = j0, j1 do
			for z = k0, k1 do
				for x = i0, i1 do
					if x >= x0 and x <= x1 and y >= y0 and y <= y1 and z >= z0 and z <= z1 and buffer.readu8(near, base + kx * x + ky * y + kz * z) ~= 0 then any = true else all = false end
				end
				if any and not all then break end
			end
			if any and not all then break end
		end
		if not any then emit(q) return end
		if all then return end
		local dx, dy, dz = i1 - i0, j1 - j0, k1 - k0
		local lo, hi
		if dx >= dy and dx >= dz then lo, hi = slice(q, 0, i0 + (dx + 1) // 2 + ox)
		elseif dy >= dz then lo, hi = slice(q, 1, j0 + (dy + 1) // 2 + oy)
		else lo, hi = slice(q, 2, k0 + (dz + 1) // 2 + oz) end
		if #lo >= 18 then cut(lo, ox, oy, oz) end
		if #hi >= 18 then cut(hi, ox, oy, oz) end
	end
	for t = 1, g.nt do
		local q = table.create(18)
		for k, e in { g.a[t] + 1, g.b[t] + 1, g.c[t] + 1 } do
			local p, i = g.p[e] + 1, k * 6 - 6
			q[i + 1], q[i + 2], q[i + 3], q[i + 4], q[i + 5], q[i + 6] = g.x[p], g.y[p], g.z[p], g.u[e], g.v[e], e
		end
		local n = MH.normal(g.n[g.a[t] + 1]) * INSET
		cut(q, n.X, n.Y, n.Z)
		if t % 12 == 0 then rest() end
	end
	return { slot = g.slot, cx = g.cx, cy = g.cy, cz = g.cz, np = nv, nv = nv, nt = nt, x = X, y = Y, z = Z, p = P, n = N, s = S, m = Mt, u = U, v = W, a = A, b = B, c = C }
end
-- кусок модели с пробоиной. nil: нет места в памяти
function Mesh.carve(name: string, key: number, h: Hole, rest: (() -> ())?): { Bit }?
	local wait = rest or none
	local out: { Bit } = {}
	for _, g in groups(name, wait) do
		if g.cx + 64 * (g.cz + 64 * g.cy) ~= key then continue end
		local t = trim(g, h, wait)
		if t.nt == 0 then continue end
		local slot = MH.SLOT[g.slot]
		local b = Mesh.Cut + t.nt <= CUTS and assemble({ t }, slot, 1000, wait, slot == "leaves" and WHOLE or nil) or nil
		if not b then
			for _, q in out do drop(q.p) end
			workspace:SetAttribute("meshWhy", Mesh.why())
			return nil
		end
		if b.p then
			once_[b.p] = t.nt
			Mesh.Cut += t.nt
			table.insert(out, b)
		end
	end
	return out
end
-- секция большого дома без кусков skip (их рисует carve). Своя у каждого пробитого дома. nil: нет места
function Mesh.left(name: string, sect: number, skip: { [number]: boolean }, rest: (() -> ())?): { Bit }?
	local wait = rest or none
	local l, n = {}, 0
	for _, g in groups(name, wait) do
		if Mesh.sect(g.cx, g.cy, g.cz) == sect and not skip[g.cx + 64 * (g.cz + 64 * g.cy)] then table.insert(l, g) n += g.nt end
	end
	local out: { Bit } = {}
	if n == 0 then return out end
	if Mesh.Cut + n > CUTS * 2 or not merge(l, 1000, wait, out) then
		for _, q in out do drop(q.p) end
		return nil
	end
	for _, b in out do once_[b.p] = cost[b.p] or 0 Mesh.Cut += once_[b.p] end
	return out
end
-- поставить вырезанный кусок: он один, копий не делаем
function Mesh.set(list: { Bit }, cf: CFrame, parent: Instance, out: { BasePart })
	for _, b in list do
		b.p.CFrame = cf * CFrame.new(b.at)
		b.p.Parent = parent
		table.insert(out, b.p)
	end
end
function Mesh.has(name: string): boolean return store[name .. "#"] ~= nil or (nope[name .. "#"] or 0) > os.clock() end

-- поставить копии: cf место угла модели, s размер
function Mesh.put(list: { Bit }?, cf: CFrame, s: number, parent: Instance?, out: { BasePart }, shadow: boolean)
	if not list then return end
	for _, b in list do
		local p = b.p:Clone()
		if s ~= 1 then p.Size *= s end
		p.CFrame = cf * CFrame.new(b.at * s)
		if not shadow then p.CastShadow = false end
		p.Parent = parent
		table.insert(out, p)
	end
end

-- ---------- сетка из точек карты: земля, карточки дальнего леса ----------
-- P места, N нормали, C цвета, U рисунок, T тройки номеров. Деталь стоит на своём месте. nil: нет памяти
function Mesh.solid(P: { Vector3 }, N: { Vector3 }, C: { Color3 }, U: { Vector2 }, T: { number }, rest: () -> ()): MeshPart?
	if not room(#T // 3, 0) then return nil end
	local lo, hi = P[1], P[1]
	for _, q in P do lo, hi = lo:Min(q), hi:Max(q) end
	local mid = (lo + hi) / 2
	local m = draft()
	if not m then return nil end
	local v, n, c, u = table.create(#P), table.create(#P), table.create(#P), table.create(#P)
	for i, q in P do
		v[i], n[i], c[i], u[i] = m:AddVertex(q - mid), m:AddNormal(N[i]), m:AddColor(C[i], 1), m:AddUV(U[i])
		if i % 60 == 0 then rest() end
	end
	for t = 1, #T, 3 do
		local a, b, d = T[t], T[t + 1], T[t + 2]
		local f = m:AddTriangle(v[a], v[b], v[d])
		if f then
			m:SetFaceNormals(f, { n[a], n[b], n[d] })
			m:SetFaceColors(f, { c[a], c[b], c[d] })
			m:SetFaceUVs(f, { u[a], u[b], u[d] })
		end
		if t % 120 == 1 then rest() end
	end
	local p = part(m, #T // 3)
	if p then p.Position = mid ground(p) end
	return p
end
-- своя картинка на деталь: w на h точек, по четыре байта. false: не вышло, остаётся цвет вершин
function Mesh.coat(p: any, w: number, h: number, b: buffer): boolean
	local ok, im = pcall(function()
		local q = AS:CreateEditableImage({ Size = V2(w, h) })
		q:WritePixelsBuffer(Vector2.zero, V2(w, h), b)
		if Mesh.Free then
			local res, c = AS:CreateDataModelContentAsync(Content.fromObject(q))
			q:Destroy()
			if res ~= Enum.CreateContentResult.Success then error(tostring(res)) end
			p.TextureContent = c
			return true
		end
		p.TextureContent = Content.fromObject(q)
		return q
	end)
	if not ok then return false end
	coat[p] = im
	if im == true then return true end
	local n = w * h // 131
	Mesh.Used += n Mesh.Base += n
	cost[p] = (cost[p] or 0) + n
	base[p] = (base[p] or 0) + n
	Mesh.Peak = max(Mesh.Peak, Mesh.Base)
	return true
end

return Mesh
