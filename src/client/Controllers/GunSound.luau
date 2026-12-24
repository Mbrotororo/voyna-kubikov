--!nocheck
-- Звуки боя: выстрелы, перезарядка, взрывы, ракеты, бомбы, ловушки, моторы, попадания.
-- Записи из бесплатной официальной библиотеки Roblox (Pro Sound Effects). У каждой: номер, откуда и докуда играть, как громко записана.
-- Snd.at(точка, имя) звук в мире, долетает со скоростью звука и вдали глохнет; Snd.here(имя) у самого игрока; Snd.loop(деталь, имя) постоянный.
local CP = game:GetService("ContentProvider")
local SS = game:GetService("SoundService")
local Snd = { order = 40, on = true, n = 0, log = nil } -- log: таблица для проверки, туда пишется каждый сыгранный звук
local cam = workspace.CurrentCamera
local SPEED = 343 * 3.57 -- звук в воздухе, стадов в секунду
local MAX = 46 -- столько голосов сразу, дальше тихие и далёкие пропускаем

-- { номер, с какой секунды, до какой, громкость записи }
local C = {
	-- выстрелы
	rifle = { { 9113193315, 0, 0.62, 525 }, { 9113193653, 0, 0.62, 525 }, { 9113193651, 0, 0.62, 522 } },
	rifle2 = { { 9113190373, 0, 0.5, 612 }, { 9113191791, 0, 0.55, 513 }, { 9113189405, 0, 0.55, 518 } },
	smg = { { 9117399029, 0, 0.42, 221 }, { 9117399536, 0, 0.45, 292 } },
	pistol = { { 9117402631, 0, 0.4, 242 } },
	pistol2 = { { 9117399569, 0, 0.4, 124 } },
	mg = { { 9116335036, 0, 0.42, 389 }, { 9116335175, 0, 0.42, 372 } },
	hmg = { { 9116335315, 0, 0.42, 366 } },
	sniper = { { 9119297480, 0, 1.2, 359 }, { 9119297472, 0, 1.2, 325 } },
	shotgun = { { 9112912168, 0, 0.95, 252 }, { 9112910526, 0, 0.75, 262 } },
	tank = { { 9114725473, 0.75, 2.6, 668 } },
	cannon = { { 9114725471, 0.54, 0.95, 347 } },
	-- эхо выстрела и взрыва издалека
	deep = { { 9125484743, 0, 2, 548 }, { 9125484511, 0, 2, 513 } },
	-- пуск и полёт ракет
	launch = { { 9118592231, 0.66, 2.3, 403 } },
	launch2 = { { 9118593261, 0.32, 1.9, 212 } },
	thrust = { { 9120009189, 0.3, 1.0, 381 } },
	jetby = { { 9117089697, 0.6, 2.6, 90 } },
	-- взрывы
	boom = { { 9114362251, 0, 3.4, 260 }, { 9114362266, 0, 3.4, 246 }, { 9114362264, 0, 3.6, 217 } },
	pop = { { 9116973593, 0, 2.2, 333 }, { 9116973611, 0, 2.2, 269 }, { 9116973607, 0, 2.2, 265 } },
	bigboom = { { 9117876774, 0.3, 4.6, 431 }, { 9117876720, 0.24, 6.5, 425 } },
	crack = { { 9114363398, 0, 4.4, 195 }, { 9114363424, 0, 4.4, 213 } },
	wave = { { 9119382815, 0.3, 4.2, 521 } },
	-- ловушки, дым, огонь, сирена
	flare = { { 9118884046, 0.88, 2.2, 241 }, { 9118883047, 0.32, 1.6, 112 } },
	hiss = { { 9116495722, 0, 4.8, 51 } },
	burst = { { 9114430090, 1.3, 3, 371 } },
	fire = { { 9112780193, 1, 34, 16 } },
	siren = { { 9113073796, 1, 29, 252 } },
	-- попадания
	ricochet = { { 9118169272, 0.09, 1.1, 180 }, { 9118169505, 0.15, 1.2, 170 }, { 9118169263, 0.09, 1.1, 180 } },
	metal = { { 9113634061, 0.15, 0.8, 541 }, { 9113632382, 0.02, 0.7, 336 } },
	stone = { { 9113632067, 0.17, 0.8, 300 }, { 9113632523, 0.13, 0.8, 300 } },
	whiz = { { 9113634444, 0.24, 0.9, 425 }, { 9113634361, 0, 0.4, 173 } },
	armor = { { 9119915230, 0, 1.3, 370 }, { 9116887596, 0.25, 1.6, 765 } },
	clank = { { 9116644054, 0.17, 1.2, 502 } },
	bang = { { 9116521880, 0, 1.4, 219 } },
	crash = { { 9114795278, 0, 3.4, 519 } },
	fall = { { 9114221729, 0.9, 8, 320 } }, -- рушится дом
	crumb = { { 9114221795, 3.1, 8, 211 }, { 9114220676, 0.7, 4, 227 }, { 9114220669, 0, 3.6, 170 }, { 9114220835, 0, 3, 133 } }, -- осыпается стена
	glass = { { 9114590297, 0.75, 2, 168 } },
	sledge = { { 9125672562, 0, 0.8, 245 }, { 9125672551, 0, 0.8, 239 } },
	rock = { { 9118612665, 0.11, 0.9, 566 } },
	-- руки: магазин, затвор, помпа, снаряд
	magout = { { 9113104337, 0, 0.45, 259 }, { 9113104208, 0, 0.45, 199 } },
	magin = { { 9113104176, 0, 0.5, 362 } },
	bolt = { { 9116357621, 0.09, 0.66, 321 }, { 9116357355, 0.09, 0.66, 255 } },
	click = { { 9117396156, 0.04, 0.3, 120 } },
	pump = { { 9112910245, 0.07, 0.95, 92 } },
	handle = { { 9114704338, 1, 1.9, 42 } },
	load = { { 9116973855, 0.02, 1.7, 213 } },
	eject = { { 9114840785, 0, 2.4, 165 } },
	cloth = { { 9113827650, 0.07, 1.1, 148 }, { 9113836270, 0.07, 1.1, 57 } },
	case = { { 9113105140, 0, 0.7, 70 }, { 9113105142, 0, 0.7, 70 } },
	-- моторы
	diesel = { { 9112736261, 40, 57, 222 } },
	truck = { { 9112736109, 25, 38, 124 } },
	jet = { { 9112773279, 2, 34, 165 } },
	rotor = { { 9113417561, 3.5, 14.5, 160 } },
	saw = { { 9113764732, 32, 38.5, 142 } },
	sawidle = { { 9113764732, 13, 17.4, 61 } },
	whistle = { { 9114447178, 0.7, 6.1, 171 } }, -- тон падает с 3800 до 2150 Гц, на половинной скорости это свист бомбы
}
Snd.Clips = C

-- чем стреляет каждое ружьё: { запись, громкость, высота, слышно вокруг, добавка басов }
local GUN = {
	ak12 = { "rifle", 330, 0.97, 70 }, ak74m = { "rifle", 330, 0.9, 70 }, m4 = { "rifle2", 310, 1.05, 70 },
	pkm = { "mg", 360, 0.88, 85 }, m249 = { "mg", 330, 1.06, 78 }, pp19 = { "smg", 240, 0.95, 48 },
	svd = { "sniper", 420, 0.95, 120, 160 }, m82 = { "sniper", 520, 0.72, 170, 380 }, shotgun = { "shotgun", 420, 0.92, 80, 120 },
	pm = { "pistol2", 230, 1.02, 45 }, m9 = { "pistol", 240, 1, 45 },
	scar = { "rifle", 350, 0.8, 78 }, famas = { "rifle2", 310, 1.16, 70 }, m16 = { "rifle2", 320, 0.96, 74 },
	mp7 = { "smg", 230, 1.12, 46 }, p90 = { "smg", 230, 1.06, 46 }, uzi = { "smg", 250, 0.82, 48 }, ppsh = { "smg", 250, 0.9, 50 },
	pkp = { "mg", 360, 0.94, 85 }, rpk74 = { "rifle", 350, 0.84, 78 }, awm = { "sniper", 470, 0.82, 150, 260 }, mosin = { "sniper", 420, 1.04, 125, 160 },
	obrez = { "shotgun", 460, 0.82, 80, 160 }, glock = { "pistol", 235, 1.08, 45 }, deagle = { "pistol", 320, 0.74, 60, 60 },
	rpg26 = { "launch", 400, 1.08, 90, 160 }, gustaf = { "launch", 460, 0.84, 110, 260 },
	rpg7 = { "launch", 420, 1, 90, 160 }, javelin = { "launch2", 330, 1.05, 80 }, igla = { "launch", 380, 1.15, 90 }, stinger = { "launch", 380, 1.22, 90 },
}
Snd.Gun = GUN

local group, spot, homeS
local pool = {}
local busy = {} -- играют сейчас: звук -> когда кончится
local rnd = Random.new()

local function id(n) return "rbxassetid://" .. string.format("%d", n) end
local function make(c, world)
	local s = Instance.new("Sound")
	s.SoundId = id(c[1]) s.SoundGroup = group
	s.PlaybackRegionsEnabled = true s.PlaybackRegion = NumberRange.new(c[2], c[3])
	if world then
		local a = Instance.new("Attachment") a.Name = "Звук" a.Parent = spot
		s.RollOffMode = Enum.RollOffMode.InverseTapered
		local e = Instance.new("EqualizerSoundEffect") e.LowGain, e.MidGain, e.HighGain = 0, 0, 0 e.Parent = s
		s.Parent = a
	else s.Parent = homeS end
	return s
end
local function take(c, world)
	local key = world and c[1] or -c[1]
	local l = pool[key]
	if not l then l = {} pool[key] = l end
	local old
	for _, s in l do
		local t = busy[s]
		if not t then return s end
		if not old or t < busy[old] then old = s end
	end
	if #l < 7 then local s = make(c, world) table.insert(l, s) return s end
	old:Stop()
	return old
end
local function count() local t, n = os.clock(), 0 for s, e in busy do if e < t then busy[s] = nil else n += 1 end end Snd.n = n return n end
local function pick(name) local l = C[name] return l and l[rnd:NextInteger(1, #l)] end
local function run(s, c, level, pitch)
	s.Volume = math.clamp(level / c[4], 0, 6)
	s.PlaybackSpeed = pitch
	s.TimePosition = c[2]
	s:Play()
	busy[s] = os.clock() + (c[3] - c[2]) / pitch
end

-- у самого игрока: своё оружие и руки
function Snd.here(name, level, pitch, wait)
	if not Snd.on or not group then return end
	local c = pick(name)
	if not c then return end
	local function go()
		run(take(c, false), c, level or 250, (pitch or 1) * rnd:NextNumber(0.97, 1.03))
		if Snd.log then table.insert(Snd.log, { name, "тут", os.clock() }) end
	end
	if wait and wait > 0 then task.delay(wait, go) else go() end
end
-- в точке мира. near: стадов, на которых звук ещё полный
function Snd.at(pos, name, level, pitch, near, wait)
	if not Snd.on or not group then return end
	local c = pick(name)
	if not c then return end
	level, near = level or 250, near or 40
	local d = (pos - cam.CFrame.Position).Magnitude
	local loud = level * math.min(1, near / math.max(d, 1))
	if loud < 3.5 then return end
	local n = count()
	if n > MAX and loud < 60 or n > MAX * 1.6 then return end
	local function go()
		local s = take(c, true)
		s.Parent.WorldPosition = pos
		s.RollOffMinDistance, s.RollOffMaxDistance = near, near * 90
		-- вдали верхов не слышно, остаётся глухой удар
		local e = s:FindFirstChildOfClass("EqualizerSoundEffect")
		e.HighGain = -math.clamp((d - 120) / 1100, 0, 1) * 34 e.MidGain = -math.clamp((d - 500) / 2600, 0, 1) * 16 e.LowGain = math.clamp(d / 1600, 0, 1) * 4
		run(s, c, level, (pitch or 1) * rnd:NextNumber(0.96, 1.04))
		if Snd.log then table.insert(Snd.log, { name, math.floor(d), os.clock() }) end
	end
	local late = math.min(d / SPEED, 2.6) + (wait or 0)
	if late > 0.03 then task.delay(late, go) else go() end
end
-- постоянный звук на детали; громкость и высоту потом ставит Snd.tune
function Snd.loop(part, name, level, pitch, near)
	if not group then return nil end
	local c = C[name][1]
	local s = make(c, false)
	s.Looped = true s.LoopRegion = NumberRange.new(c[2], c[3])
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance, s.RollOffMaxDistance = near or 40, (near or 40) * 70
	s.Volume = math.clamp((level or 200) / c[4], 0, 6) s.PlaybackSpeed = pitch or 1
	s:SetAttribute("p", c[4])
	s.Parent = part or homeS
	s.TimePosition = rnd:NextNumber(c[2], c[3])
	s:Play()
	return s
end
-- свист падающей бомбы: тон идёт вниз и кончается у земли, T секунд лететь
function Snd.whistle(part, T)
	local s = Snd.loop(part, "whistle", 230, math.clamp(5.4 / math.max(T, 1), 0.34, 0.95), 70)
	if not s then return nil end
	s.Looped = false s.TimePosition = C.whistle[1][2]
	s:Play()
	return s
end
-- свист летящей ракеты: тот же вой, но выше и громче, тянется весь полёт (T секунд). Высоту дальше ведёт GunFx
function Snd.scream(part, T)
	local v = math.clamp(5.4 / math.max(T, 1), 0.42, 0.85)
	local s = Snd.loop(part, "whistle", 250, v, 80)
	if not s then return nil end
	s.Looped = false s.TimePosition = C.whistle[1][2] s:SetAttribute("v", v)
	s:Play()
	return s
end
function Snd.tune(s, level, pitch) s.Volume = math.clamp(level / s:GetAttribute("p"), 0, 6) s.PlaybackSpeed = pitch end

-- ---------- оружие в руках ----------
function Snd.shot(gun, pos, mine)
	local g = GUN[gun]
	if not g then return end
	if mine then
		Snd.here(g[1], g[2], g[3])
		if g[5] then Snd.here("deep", g[5], 1.15) end
	else
		Snd.at(pos, g[1], g[2] * 1.15, g[3], g[4])
		if g[5] then Snd.at(pos, "deep", g[5], 1, g[4] * 1.6) end
	end
end
-- движения рук по долям перезарядки: { доля, запись, громкость, высота, только пустой }
local HAND = {
	ak = { { 0.15, "magout", 120, 0.95 }, { 0.6, "magin", 170, 0.95 }, { 0.79, "bolt", 190, 1, true } },
	m4 = { { 0.15, "magout", 110, 1.08 }, { 0.56, "magin", 160, 1.08 }, { 0.78, "bolt", 170, 1.15, true } },
	box = { { 0.09, "click", 130, 0.8 }, { 0.22, "magout", 130, 0.8 }, { 0.6, "magin", 180, 0.8 }, { 0.72, "click", 150, 0.75 }, { 0.82, "bolt", 210, 0.85 } },
	pistol = { { 0.12, "magout", 90, 1.2 }, { 0.55, "magin", 130, 1.2 }, { 0.74, "bolt", 150, 1.25 } },
	pump = { { 0.86, "click", 170, 0.9 } },
	rocket = { { 0.1, "handle", 70, 1 }, { 0.5, "click", 120, 0.7 }, { 0.72, "magin", 170, 0.75 }, { 0.85, "click", 140, 0.85 } },
	tube = { { 0.08, "handle", 90, 0.9 }, { 0.5, "magin", 150, 0.7 }, { 0.8, "click", 130, 0.8 } },
	bolt = { { 0.15, "magout", 120, 0.85 }, { 0.6, "magin", 170, 0.85 }, { 0.78, "bolt", 180, 0.92, true }, { 0.87, "bolt", 160, 1.08, true } },
	clip = { { 0.14, "bolt", 180, 0.92 }, { 0.52, "click", 130, 0.9 }, { 0.6, "magin", 170, 1.1 }, { 0.78, "bolt", 170, 1.08 } },
	double = { { 0.13, "click", 150, 0.8 }, { 0.16, "eject", 90, 1.3 }, { 0.62, "magin", 130, 1.2 }, { 0.78, "bolt", 190, 0.8 } },
	flame = { { 0.12, "handle", 90, 0.8 }, { 0.35, "click", 130, 0.7 }, { 0.55, "magin", 150, 0.6 }, { 0.62, "hiss", 60, 1.5 } },
}
-- зовётся каждый кадр, пока руки заняты: act = { kind, t, T, empty }
function Snd.hands(act, style, gun)
	local l = act.kind == "reload" and HAND[style]
	if not l then return end
	local k, i = act.t / act.T, act.snd or 0
	while l[i + 1] and k >= l[i + 1][1] do
		i += 1
		local q = l[i]
		if not q[5] or act.empty then Snd.here(q[2], q[3], gun == "m82" and q[4] * 0.8 or q[4]) end
	end
	act.snd = i
end

-- ---------- попадания ----------
local lastHit = 0
function Snd.hit(pos, metal, big, earth)
	local t = os.clock()
	if t - lastHit < 0.025 or (pos - cam.CFrame.Position).Magnitude > (big and 1000 or 420) then return end
	lastHit = t
	Snd.at(pos, metal and "metal" or earth and "rock" or "stone", (big and 260 or 150) * (earth and 0.8 or 1), earth and (big and 0.62 or 0.85) or big and 0.8 or 1, big and 40 or 16)
	if metal and rnd:NextNumber() < 0.35 then Snd.at(pos, "ricochet", 110, 1, 20) end
end
function Snd.armor(pos, big)
	Snd.at(pos, big and "armor" or "metal", big and 380 or 170, big and 0.8 or 0.9, big and 60 or 22)
	if big or rnd:NextNumber() < 0.4 then Snd.at(pos, "ricochet", big and 190 or 120, big and 0.75 or 1, big and 50 or 24) end
end
-- r: радиус взрыва в стадах
function Snd.boom(pos, r)
	if r < 3 then Snd.at(pos, "pop", 300, 1.15, 60) return end
	local near = math.clamp(16 * r, 90, 420)
	local d = (pos - cam.CFrame.Position).Magnitude
	if r >= 10 then
		Snd.at(pos, "bigboom", 640, r > 20 and 0.8 or 0.95, near)
		if d > 500 then Snd.at(pos, "crack", 300, 0.8, near) end
	else
		Snd.at(pos, r >= 5.5 and "boom" or "pop", 520, r >= 5.5 and 1 or 0.9, near)
	end
	if d < near * 3 then Snd.at(pos, "deep", 300, 0.85, near) end
end

-- ---------- техника ----------
-- выстрел машины: w запись пушки из каталога
function Snd.gun(m, w, pos, mine, rocket)
	local t = os.clock()
	if rocket then
		Snd.at(pos, "launch", mine and 420 or 460, rocket == "small" and 1.25 or 0.9, 110)
	elseif not w.mg then
		Snd.at(pos, "tank", 760, 1, 210)
		Snd.at(pos, "deep", 420, 0.9, 260)
		if mine then Snd.here("eject", 90, 0.95, 0.9) end
	else
		-- скорострельные пушки: не чаще 14 голосов в секунду
		m.sndT = m.sndT or {}
		if t - (m.sndT[w] or 0) < 0.068 then return end
		m.sndT[w] = t
		local cal = tonumber((w.name:gsub(",", "."):match("^%d+%.?%d*"))) or 7.62
		if cal >= 20 then Snd.at(pos, "cannon", 480, (w.rpm or 0) > 1200 and 1.45 or 1.15, 130)
		elseif cal >= 12 then Snd.at(pos, "hmg", 420, 0.76, 110)
		else Snd.at(pos, "mg", 330, 0.95, 80) end
	end
end
-- мотор, винты, турбина: одна петля на машину
local MOTOR = { tank = { "diesel", 45 }, apc = { "truck", 40 }, car = { "truck", 32 }, plane = { "jet", 95 }, heli = { "rotor", 95 } }
function Snd.motor(m, dt, thr)
	if not group then return end
	local kind = MOTOR[m.c.kind] or MOTOR.apc
	local d = (m.cf.Position - cam.CFrame.Position).Magnitude
	local crew = (m.seats and m.seats[1] or 0) ~= 0 and not m.dead
	local level, pitch = 0, 1
	if m.c.kind == "heli" then
		local s = m.dead and 0 or m.spin or 0
		level, pitch = 300 * s, 0.45 + 0.55 * s
	elseif m.c.kind == "plane" then
		if crew then level, pitch = 70 + 330 * thr, 0.72 + 0.4 * thr end
	elseif crew then
		local k = math.clamp(math.abs(m.v or 0) / math.max((m.c.vmax or 50) / 4, 6), 0, 1)
		level, pitch = (m.c.kind == "tank" and 105 or 75) * (1 + k * 0.9), 0.78 + 0.5 * k
	end
	local q = m.motor
	if (level <= 0 or d > kind[2] * 55) and not q then return end
	if not q then
		local b = m.box[1]
		if not b then return end
		q = { s = Snd.loop(b.p, kind[1], 0, pitch, kind[2]), l = 0, p = pitch, d = d }
		m.motor = q
	end
	local a = math.min(dt * 3, 1)
	q.l += (level - q.l) * a q.p += (pitch - q.p) * a
	-- пролетает мимо: приближается выше, удаляется ниже
	local v = math.clamp((d - q.d) / math.max(dt, 1 / 240), -900, 900) q.d = d
	q.dop = (q.dop or 0) + (v - (q.dop or 0)) * math.min(dt * 6, 1)
	Snd.tune(q.s, q.l, q.p * math.clamp(SPEED / (SPEED + q.dop), 0.62, 1.7))
	if level <= 0 and q.l < 3 or d > kind[2] * 65 then q.s:Destroy() m.motor = nil end
end
function Snd.quiet(m) if m.motor then m.motor.s:Destroy() m.motor = nil end end

function Snd.start()
	group = Instance.new("SoundGroup") group.Name = "Бой" group.Volume = 1 group.Parent = SS
	-- много взрывов сразу: сжимаем, чтобы не хрипело
	local z = Instance.new("CompressorSoundEffect") z.Threshold = -14 z.Ratio = 5 z.Attack = 0.004 z.Release = 0.12 z.GainMakeup = 2 z.Parent = group
	spot = Instance.new("Part") spot.Name = "Звуки" spot.Anchored, spot.CanCollide, spot.CanQuery, spot.CanTouch, spot.Transparency = true, false, false, false, 1
	spot.Size = Vector3.one spot.CFrame = CFrame.new(0, -400, 0) spot.Parent = workspace
	homeS = Instance.new("Folder") homeS.Name = "Звуки рук" homeS.Parent = SS
	Snd.group = group
	-- обвал: гул большого дома и осыпь отдельных глыб
	local last = 0
	require(script.Parent:WaitForChild("Fall")).heard = function(pos, k)
		if k >= 0.3 then Snd.at(pos, "fall", 250 + 270 * k, 1.12 - k * 0.34, 60 + 130 * k) last = os.clock() return end
		if os.clock() - last < 0.24 then return end
		last = os.clock()
		Snd.at(pos, "crumb", 90 + 420 * k, 1.05 - k * 0.5, 28)
	end
	-- заранее: по одной штуке каждой записи, чтобы первый выстрел не молчал
	task.spawn(function()
		local l = {}
		for _, set in C do for _, c in set do local s = make(c, false) pool[-c[1]] = pool[-c[1]] or {} table.insert(pool[-c[1]], s) table.insert(l, s) end end
		pcall(function() CP:PreloadAsync(l) end)
		Snd.ready = true
	end)
	if game:GetService("RunService"):IsStudio() then -- проверка: что и когда прозвучало
		local f = Instance.new("BindableFunction") f.Name = "SoundTest" f.Parent = game:GetService("ReplicatedStorage")
		f.OnInvoke = function(cmd, a, ...)
			if cmd == "log" then local l = Snd.log or {} Snd.log = {} local o = {} for _, q in l do table.insert(o, q[1] .. "@" .. tostring(q[2])) end return table.concat(o, " ") end
			if cmd == "n" then count() return Snd.n end
			return (Snd[cmd] :: any)(a, ...)
		end
	end
end
return Snd
