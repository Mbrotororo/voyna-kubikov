-- Захват цели переносными ракетами. Игла и Стингер ловят тепло самолёта, без захвата не стреляют. Джавелин ловит наземную технику и бьёт сверху.
-- Рисует захват MachineAirHud, полёт ведёт здесь же Lock.fly.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Cat = require(RS.Shared.Catalog)
local Guns = require(RS.Shared.Guns)
local Ground = require(RS.Shared.Ground)
local Gun = require(script.Parent.Gun)
local Fx = require(script.Parent.GunFx)
local Ray = require(script.Parent.GunRay)
local MW = require(script.Parent.MachineWorld)
local A = require(script.Parent.MachineAirFx)
local Lock = { order = 58, lock = nil, cone = nil }
local V, M = Vector3.new, Cat.M
local cam = workspace.CurrentCamera
local function mid(q) return q.cf.Position + V(0, q.c.mid or 4, 0) end
local seeT = 0

local function step(dt)
	local g = Guns.By[Gun.id]
	local k = g and g.seek
	Lock.cone = nil
	if not k or not Gun.aim or Gun.away() or (Gun.ammo[g.id] or 0) <= 0 then Lock.lock = nil return end
	Lock.cone = k.cone
	local from, look = cam.CFrame.Position, cam.CFrame.LookVector
	local side = me:GetAttribute("Side")
	local old = Lock.lock
	local best, bs, bd = nil, 0, 0
	for _, q in MW.All do
		if q.dead or q.side == side or (q.c.air == true) ~= (k.air == true) then continue end
		if k.air and q.cf.Y - Ground.height(q.cf.X, q.cf.Z) < 9 then continue end -- на стоянке мотор холодный
		local d = mid(q) - from
		local L = d.Magnitude
		if L > g.reach * M * (k.air and q.c.stealth or 1) or L < 60 then continue end
		local c = d.Unit:Dot(look)
		local same = old and old.m == q
		if c < (same and k.cone - 0.012 or k.cone) then continue end
		if c + (same and 0.02 or 0) > bs then best, bs, bd = q, c + (same and 0.02 or 0), L end
	end
	if not best then Lock.lock = nil return end
	if not old or old.m ~= best then old = { m = best, t = 0, T = k.T, sees = true } Lock.lock = old end
	old.d = bd
	if os.clock() > seeT then
		seeT = os.clock() + 0.2
		local p = mid(best) - from
		old.sees = Ray.hit(from, p * (1 - math.min(12 / p.Magnitude, 0.5)), true) == nil
	end
	old.t = old.sees and old.t + dt or math.max(old.t - dt * 2, 0)
	old.on = old.t >= old.T
end
-- ракета летит за целью: Джавелин сначала поднимается, потом падает на крышу
function Lock.fly(b, g, tg, seed)
	local k = g.seek
	local top = k.v * M
	b.tg, b.seed, b.life = tg, seed, g.reach * M / top + 4
	b.vel = b.vel.Unit * 60
	b.guide = function(q, dt)
		local v = math.min(q.vel.Magnitude + top * 1.6 * dt, top)
		local d = q.vel.Unit
		local want = nil
		local t = q.tg and MW.All[q.tg]
		if q.decoy then want = q.decoy - q.pos
		elseif t and not t.dead then
			local p = mid(t)
			local far = (p - q.pos).Magnitude
			local lead = p + (t.vel or t.cf.LookVector * (t.v or 0)) * far / v * 0.95
			if k.air then want = lead - q.pos
			else
				local flat = ((lead - q.pos) * V(1, 0, 1)).Magnitude
				local start = ((lead - q.from) * V(1, 0, 1)).Magnitude
				if not q.dive and (flat < math.max(start * 0.3, 55) or q.pos.Y - lead.Y > flat * 1.1) then q.dive = true end
				want = (q.dive and lead or V(lead.X, lead.Y + math.clamp(start * 0.45, 45, 480), lead.Z)) - q.pos
			end
		end
		if want and q.t > 0.25 and want.Magnitude > 1 then
			local ang = math.acos(math.clamp(d:Dot(want.Unit), -1, 1))
			if k.air and ang > 1.9 then q.tg = nil elseif ang > 1e-4 then d = d:Lerp(want.Unit, math.min(math.rad(k.turn) * dt / ang, 1)).Unit end
		end
		return d * v
	end
	if k.air then
		b.fuse = function(q, d)
			if q.decoy then return (q.decoy - q.pos).Magnitude < 9 + d.Magnitude end
			local t = q.tg and MW.All[q.tg]
			if not t then return false end
			local p = mid(t)
			local s = math.clamp((p - q.pos):Dot(d) / math.max(d:Dot(d), 1e-6), 0, 1)
			if (q.pos + d * s - p).Magnitude < g.r * 0.8 + 3 + (t.c.big and 10 or 0) then q.pos += d * s return true end
			return false
		end
	end
	A.seeds[seed] = b -- писк у цели и ловушки
end
function Lock.start()
	-- что в руках готово к пуску: номер цели, false: без захвата не стреляет, nil: летит прямо
	Gun.lockOn = function(q)
		if not q.seek then return nil end
		local l = Lock.lock
		if l and l.on then return l.m.id end
		if q.seek.air then return false end
		return nil
	end
	Gun.homing = Lock.fly
	Run:BindToRenderStep("gunLock", Enum.RenderPriority.Camera.Value + 3, step)
end
return Lock
