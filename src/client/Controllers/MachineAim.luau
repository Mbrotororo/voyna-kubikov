-- Наведение наземных установок. ПВО: упреждение для пушек, захват самолёта тепловой или радарной ракетой, перехват чужих снарядов.
-- Артиллерия: вид сверху (клавиша прицела), круг разброса, стрельба навесом. Считает для MachineDrive, рисуют MachineAirHud и MachineAimHud.
local RS = game:GetService("ReplicatedStorage")
local Cat = require(RS.Shared.Catalog)
local Mech = require(RS.Shared.Mech)
local Ground = require(RS.Shared.Ground)
local Fx = require(script.Parent.GunFx)
local MW = require(script.Parent.MachineWorld)
local Ray = require(script.Parent.GunRay)
local Groza = require(RS.Shared.Groza)
local Aim = { lock = nil, locks = {}, cone = nil, lead = nil, near = false, at = nil, h = 300, bloom = 0, HMIN = 75, HMAX = 900 }
local V, M, G = Vector3.new, Cat.M, 9.81 * Cat.M
local D -- MachineDrive

function Aim.init(drive) D = drive end
function Aim.reset() Aim.lock, Aim.locks, Aim.cone, Aim.lead, Aim.at, Aim.eyeY, Aim.bloom = nil, {}, nil, nil, nil, nil, 0 end
local function mid(q) return q.cf.Position + V(0, q.c.mid or 4, 0) end
local function vel(q) return q.vel or q.cf.LookVector * (q.v or 0) end
local function up(q) return q.cf.Y - Ground.height(q.cf.X, q.cf.Z) end

-- ---------- ПВО ----------
-- точка упреждения: куда целиться пушкой, чтобы снаряд и самолёт встретились
local function lead(m, sh, from, look)
	local best, bk = nil, 0.8
	local far = (sh.max or 1000) * M
	for _, q in MW.All do
		if not q.c.air or q.side == m.side or q.dead or up(q) < 9 then continue end
		local d = mid(q) - from
		local k = d.Unit:Dot(look)
		if d.Magnitude < far * 1.6 and k > bk then best, bk = q, k end
	end
	if not best then return nil, false end
	local p, v, s = mid(best) - from, vel(best), sh.v * M
	local t = p.Magnitude / s
	for _ = 1, 4 do t = (p + v * t).Magnitude / s end
	return from + p + v * t + V(0, G * t * t / 2, 0), (p + v * t).Magnitude < far, best
end
Aim.leadTo = lead

-- снаряды врага, которые можно сбить: навесные, реактивные, ракеты и бомбы. Ядерную не берёт
local function shells(m)
	local r = {}
	for seed, b in MW.Seeds do
		if not Fx.bullets[b] then continue end
		local o = MW.All[b.own]
		if o and o.side ~= m.side and (b.lob or b.sh and not b.sh.nuke) then table.insert(r, { seed = seed, b = b }) end
	end
	return r
end
local see = {}
local function seek(m, g, w, from, look, dt)
	local sh = w.shells[1]
	local old = Aim.locks[g]
	if (m.ammo[g][1] or 0) <= 0 then Aim.locks[g] = nil return nil end
	local cone = w.dome and 0.86 or sh.seek == "ir" and 0.978 or 0.955
	local best, bs, bd = nil, 0, 0
	local function try(key, p, reach)
		local d = p - from
		local L = d.Magnitude
		if L > reach or L < 45 then return end
		local k = d.Unit:Dot(look)
		local same = old and old.key == key
		if k < (same and cone - 0.025 or cone) then return end
		local s = k + (same and 0.03 or 0)
		if s > bs then best, bs, bd = key, s, L end
	end
	if w.dome then
		for _, e in shells(m) do try(e.b, e.b.pos, sh.reach) end
	else
		for _, q in MW.All do if q.c.air and q.side ~= m.side and not q.dead and up(q) > 9 then try(q, mid(q), sh.reach * (q.c.stealth or 1)) end end
	end
	if not best then Aim.locks[g] = nil return nil end
	if not old or old.key ~= best then
		old = { key = best, t = 0, T = w.dome and 0.3 or sh.seek == "ir" and 1.2 or 1.7, sees = true, g = g }
		if w.dome then old.b = best old.id = best.seed else old.m = best old.id = best.id end
		Aim.locks[g] = old
	end
	old.d = bd
	local t = os.clock()
	if t > (see[g] or 0) then
		see[g] = t + 0.2
		local p = old.b and old.b.pos or mid(old.m)
		old.sees = Ray.hit(from, p - from, true) == nil
	end
	old.t = old.sees and old.t + dt or math.max(old.t - dt * 2, 0)
	old.on = old.t >= old.T
	return old
end
-- каждый кадр, пока игрок держит башню
function Aim.step(m, from, look, dt)
	local c = m.c
	Aim.lead, Aim.near, Aim.lock, Aim.cone, Aim.prey = nil, false, nil, nil, nil
	local w = c.guns[1]
	if w.air and (m.ammo[1][D.shell or 1] or 0) > 0 then Aim.lead, Aim.near, Aim.prey = lead(m, w.shells[D.shell or 1] or w.shells[1], from, look) end
	for g = 1, 2 do
		local q = c.guns[g]
		if q and q.sam then
			local l = seek(m, g, q, from, look, dt)
			if l and not Aim.lock then Aim.lock = l end
			if (m.ammo[g][1] or 0) > 0 and not Aim.cone and not q.dome then Aim.cone = q.shells[1].seek == "ir" and 0.978 or 0.955 end
		end
	end
	Aim.bloom = math.max(Aim.bloom * math.exp(-1.1 * dt), math.min((D.off or 0) * 7, 1))
end
-- захват готов? Отдаёт номер цели (машины или снаряда)
function Aim.ready(g)
	local l = Aim.locks[g]
	return l and l.on and l.id or nil
end

-- ---------- артиллерия ----------
function Aim.lobbed(m) return m.c.lob ~= nil and (m.c.guns[1].lob or D.sight) end
-- сюда бить нельзя: «Гроза» и база ближе 150 метров
function Aim.banned(m, at) return m.c.guns[1].groza == true and at ~= nil and Groza.near(at, 45) end
-- радиус круга разброса в стадах на дальности L
function Aim.cep(sh, L) return (sh.cep or 10) * M * (0.4 + 0.6 * math.min(L / ((sh.max or 1500) * M), 1)) * (1 + Aim.bloom * 1.4) end
-- наклон камеры к земле: вблизи положе, чтобы видеть бойцов и стены домов, издалека круче
local function slope(h) return math.rad(36 + 20 * math.clamp((h - 75) / 525, 0, 1)) end
-- кадр вида сверху: мышь двигает точку удара по земле, камера висит сзади наискосок. Отдаёт камеру и точку
function Aim.view(m, dm, dt)
	local sh = m.c.guns[1].shells[D.shell or 1] or m.c.guns[1].shells[1]
	local o = m.cf.Position
	local at = Aim.at
	if not at then
		at = D.aim or o + m.cf.LookVector * 600 * M
		if ((at - o) * V(1, 0, 1)).Magnitude > (sh.max or 1500) * M then at = o + ((at - o) * V(1, 0, 1)).Unit * 700 * M end
	end
	local d = (at - o) * V(1, 0, 1)
	local f = d.Magnitude > 1 and d.Unit or m.cf.LookVector
	local r = f:Cross(Vector3.yAxis)
	local k = Aim.h * 0.0013
	d += r * dm.X * k - f * dm.Y * k / math.sin(slope(Aim.h))
	d = d.Unit * math.clamp(d.Magnitude, (sh.min or 130) * M, (sh.max or 1500) * M * 0.985)
	local x, z = o.X + d.X, o.Z + d.Z
	local half = Ground.HALF or 8928
	x, z = math.clamp(x, -half, half), math.clamp(z, -half, half)
	at = V(x, Ground.height(x, z), z)
	Aim.at = at
	Aim.eyeH = (Aim.eyeH or Aim.h) + (Aim.h - (Aim.eyeH or Aim.h)) * math.min(dt * 8, 1)
	Aim.eyeY = Aim.eyeY and math.abs(Aim.eyeY - at.Y) < 300 and Aim.eyeY + (at.Y - Aim.eyeY) * math.min(dt * 7, 1) or at.Y -- на бугре камера не дёргается
	local a = slope(Aim.eyeH)
	local to = V(x, Aim.eyeY, z)
	local from = to + V(0, math.sin(a), 0) * Aim.eyeH - f * math.cos(a) * Aim.eyeH
	local low = Ground.height(from.X, from.Z) + 16 -- холм за спиной не закрывает вид
	if from.Y < low then from = V(from.X, low, from.Z) end
	return CFrame.lookAt(from, to), at
end
function Aim.wheel(n)
	local top = D.mac and D.mac.c.guns[1].groza and 2600 or Aim.HMAX
	Aim.h = math.clamp(Aim.h * 0.84 ^ n, Aim.HMIN, top)
end
-- случайная точка внутри круга: поворот вбок и поправка дальности в стадах
function Aim.spread(sh, L)
	local r, a = Aim.cep(sh, L) * math.random() ^ 0.8, math.random() * 2 * math.pi
	return math.sin(a) * r / L, math.cos(a) * r
end
return Aim
