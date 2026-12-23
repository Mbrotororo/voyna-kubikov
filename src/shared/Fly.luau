--!strict
-- Полёт: самолёт летит туда, куда смотрит мышь (сам кренится и тянет нос), вертолёт держит высоту сам.
-- Считает лётчик у себя, сервер проверяет скорость. Скорость v в стадах в секунду, c.vmax и c.stall в км/ч.
local Fly = {}
local V = Vector3.new
local KMH = (require(script.Parent.Air) :: any).KMH
local G = 20
Fly.KMH = KMH
export type State = { cf: CFrame, v: number, thr: number, ground: boolean, wp: number, wr: number, wy: number, vel: Vector3, yaw: number, spin: number, tp: number, tr: number, g: number, cobra: any? }
-- engine: доля живых двигателей 0..1; wl, wr: целы ли крылья (у вертолёта rotor и trotor), tail: цел ли хвост
export type Input = { want: Vector3, thr: number, roll: number, up: number, brake: boolean?, engine: number, wl: boolean, wr: boolean, tail: boolean, height: (number, number, number) -> number }

local function clamp(x: number, a: number, b: number): number return math.max(a, math.min(b, x)) end
function Fly.new(cf: CFrame, v: number?, ground: boolean?): State
	local l = cf.LookVector
	return { cf = cf, v = v or 0, thr = v and v > 30 and 0.8 or 0, ground = ground ~= false, wp = 0, wr = 0, wy = 0, vel = l * (v or 0), yaw = math.atan2(-l.X, -l.Z), spin = ground == false and 1 or 0, tp = 0, tr = 0, g = 1 }
end

-- кобра: нос встаёт за вертикаль, а самолёт по инерции летит вперёд и быстро тормозит, потом нос возвращается. Умеют все «Сушки» (c.cobra)
Fly.COBRA = { up = 0.75, hold = 0.35, down = 0.95, deg = 112 }
-- можно ли начать: "fast" слишком быстро, "slow" мало скорости, "no" не умеет, nil можно
function Fly.canCobra(s: State, c: any): string?
	local ks = s.v / (c.stall / KMH)
	if not c.cobra or s.ground or s.cobra then return "no" end
	if ks < 1.15 then return "slow" elseif s.v > c.vmax / KMH * 0.72 then return "fast" end
	return nil
end
function Fly.cobra(s: State, long: boolean?)
	local l = s.cf.LookVector
	s.cobra = { t = 0, rot = s.cf.Rotation, dir = l, v0 = s.v }
end
local function smooth(x: number): number x = clamp(x, 0, 1) return x * x * (3 - 2 * x) end
local function snake(s: State, c: any, i: Input, dt: number): string?
	local q, B = s.cobra, Fly.COBRA
	q.t += dt
	local k = q.t < B.up and smooth(q.t / B.up) or q.t < B.up + B.hold and 1 or 1 - smooth((q.t - B.up - B.hold) / B.down)
	-- поперёк потока машина тормозит всем брюхом
	s.v = math.max(s.v - s.v * (0.12 + 0.62 * k) * dt, 12)
	s.g = 1 + 6 * (q.t < B.up and math.sin(q.t / B.up * math.pi) or 0)
	q.dir = (q.dir + V(0, (0.16 * k - 0.05) * dt, 0)).Unit
	local p = s.cf.Position + q.dir * s.v * dt
	s.cf = (CFrame.new(p) * q.rot * CFrame.Angles(math.rad(B.deg) * k, 0, 0)):Orthonormalize()
	s.wp, s.wr, s.wy = 0, 0, 0
	if p.Y <= i.height(p.X, p.Z, p.Y) + 1 then s.cobra = nil return "crash" end
	if q.t >= B.up + B.hold + B.down then
		local r = CFrame.lookAt(Vector3.zero, q.dir, q.rot.UpVector)
		s.cf = CFrame.new(p) * r.Rotation
		s.cobra = nil
	end
	return nil
end
-- куда на самом деле летит самолёт: в кобре не туда, куда смотрит нос
function Fly.dir(s: State): Vector3 return s.cobra and s.cobra.dir or s.cf.LookVector end

-- шаг самолёта. Ответ: "crash" разбился, "land" сел, "up" оторвался или nil
function Fly.plane(s: State, c: any, i: Input, dt: number): string?
	if s.cobra then return snake(s, c, i, dt) end
	local vm, st = c.vmax / KMH, c.stall / KMH
	local cf = s.cf
	local f, r = cf.LookVector, cf.RightVector
	local p = cf.Position
	local ks = s.v / st
	s.thr = clamp(s.thr + i.thr * dt * 0.75, 0, 1)
	local a = c.acc * s.thr * i.engine - c.acc * (s.v / vm) * math.abs(s.v / vm) * (i.brake and 2.6 or 1)
	local h = i.height(p.X, p.Z, p.Y)
	if s.ground then
		-- по земле: поворот носовым колесом, разбег, отрыв
		a -= (s.thr < 0.04 and 6 or 1) * (s.v > 0 and 1 or 0) + (i.brake and 24 or 0) * (s.v > 0 and 1 or 0)
		s.v = math.max(s.v + a * dt, 0)
		if i.thr < 0 and s.thr <= 0 and s.v < 1 then (s :: any).back = math.min(((s :: any).back or 0) + dt * 5, 7) else (s :: any).back = 0 end
		local speed = s.v - ((s :: any).back or 0)
		local l = cf:VectorToObjectSpace(i.want)
		local want = clamp(-l.X * 2.2 + (l.Z > 0 and -math.sign(l.X) or 0), -1, 1) + i.roll
		s.wy += (clamp(want, -1, 1) * math.rad(42) * clamp(math.abs(speed) / 14, 0, 1) * (1 - 0.8 * clamp(ks, 0, 1)) - s.wy) * math.min(dt * 5, 1)
		local _, yaw = cf:ToOrientation()
		yaw += s.wy * dt * (speed < 0 and -1 or 1)
		-- нос поднимается перед отрывом
		local up = ks > 0.85 and clamp(i.want.Y * 2.4, 0, 0.21) or 0
		s.tp += (up - s.tp) * math.min(dt * 2.4, 1)
		local dir = V(-math.sin(yaw), 0, -math.cos(yaw))
		p += dir * speed * dt
		local rise = (i.height(p.X + dir.X * 8, p.Z + dir.Z * 8, p.Y) - h) / 8 -- склон впереди
		if rise > 0.42 and speed > 14 then return "crash" end
		local sl = ((s :: any).slope or 0)
		sl += (clamp(math.atan(rise), -0.4, 0.4) - sl) * math.min(dt * 5, 1)
		;(s :: any).slope = sl
		s.cf = CFrame.new(p.X, h, p.Z) * CFrame.fromOrientation(s.tp + sl, yaw, 0)
		s.wp, s.wr = 0, 0
		if ks > 1.02 and s.tp > 0.045 then s.ground = false s.cf += V(0, 0.6, 0) return "up" end
		return nil
	end
	-- в воздухе; без газа щитки и шасси тормозят, иначе у земли самолёт висит и не садится
	if s.thr < 0.06 then a -= 4 + 5 * clamp(1.6 - ks, 0, 1) end
	local wings = (i.wl and 1 or 0) + (i.wr and 1 or 0)
	local hold = clamp((ks - 0.5) / 0.55, 0, 1) * (i.tail and 1 or 0.22) * (wings == 2 and 1 or 0.12)
	local l = cf:VectorToObjectSpace(i.want)
	local off = math.acos(clamp(-l.Z, -1, 1))
	local behind = l.Z > 0
	local x, y = clamp(l.X * 5, -1, 1), clamp(l.Y * 5, -1, 1)
	if behind then local q = math.sqrt(l.X * l.X + l.Y * l.Y) + 1e-3 x, y = l.X / q, math.max(l.Y / q, 0.35) end
	local bank = clamp(off / 0.2, 0, 1)
	local level = clamp(-r.Y * 1.6, -1, 1)
	local wantR = level + (-x - level) * bank
	if i.roll ~= 0 then wantR = i.roll end
	local rate = math.rad(c.turn)
	local pull = y * (y < 0 and 0.5 or 1) * (1 - 0.55 * math.abs(x) * bank * (y > 0 and 0.4 or 1))
	s.wp += (pull * rate * hold - s.wp) * math.min(dt * 4.5, 1)
	s.wr += (wantR * math.rad(c.rollK) * hold - s.wr) * math.min(dt * 5, 1)
	s.wy += (-x * rate * 0.3 * hold - s.wy) * math.min(dt * 4, 1)
	if wings == 1 then s.wr += (i.wl and -1 or 1) * dt * 7 elseif wings == 0 then s.wp -= dt * 1.2 end
	if not i.tail then s.wp -= dt * 0.5 end
	local rot = cf.Rotation * CFrame.Angles(s.wp * dt, s.wy * dt, s.wr * dt)
	-- мало скорости или крыльев: нос опускается, машина проваливается
	local weak = math.max(clamp(1.08 - ks, 0, 1), wings < 2 and 0.75 or 0)
	local low = clamp((p.Y - h) / 18, 0.2, 1) -- у земли машину держит подушка воздуха: посадка мягче
	if weak > 0 then
		local down = rot.LookVector:Lerp(V(0, -1, 0), math.min(weak * low * dt * 0.9, 0.5))
		local axis = rot.LookVector:Cross(down)
		if axis.Magnitude > 1e-5 then rot = CFrame.fromAxisAngle(axis.Unit, math.asin(math.min(axis.Magnitude, 1))) * rot end
	end
	f = rot.LookVector
	a -= f.Y * G + c.acc * 0.5 * (math.abs(s.wp) / rate) ^ 2
	s.v = clamp(s.v + a * dt, 0, vm * 1.35)
	s.g = 1 + s.wp * s.v / G
	local sink = weak * 28 * low
	p += f * s.v * dt - V(0, sink * dt, 0)
	s.cf = (CFrame.new(p) * rot):Orthonormalize()
	h = i.height(p.X, p.Z, p.Y)
	if p.Y <= h + 0.25 then
		local rise = (i.height(p.X + f.X * 8, p.Z + f.Z * 8, p.Y) - h) / 8
		local fall = -f.Y * s.v + sink + math.max(rise, 0) * s.v -- в склон на скорости не садятся
		local side = s.cf.RightVector.Y
		if fall < 24 and math.abs(side) < 0.36 and f.Y > -0.4 and s.v < st * 1.9 and wings == 2 then
			local _, yaw = s.cf:ToOrientation()
			s.ground = true s.tp = math.max(math.asin(f.Y), 0) s.v *= 0.97
			s.cf = CFrame.new(p.X, h, p.Z) * CFrame.fromOrientation(s.tp, yaw, 0)
			return "land"
		end
		s.cf = CFrame.new(p.X, h, p.Z) * rot
		return "crash"
	end
	return nil
end

-- шаг вертолёта: want куда смотрит мышь (нос идёт туда), thr вперёд и назад, roll вбок (плюс: влево), up вверх и вниз
function Fly.heli(s: State, c: any, i: Input, dt: number): string?
	local vm = c.vmax / KMH
	local live = i.engine > 0 and i.wl -- wl: несущий винт
	s.spin = clamp(s.spin + (live and dt / 2.2 or -dt / 5), 0, 1)
	local k = live and s.spin * (0.45 + 0.55 * i.engine) or 0
	local p = s.cf.Position
	-- поворот
	local wy = 0
	if not s.ground or s.spin > 0.95 and i.up > 0 then
		local want = math.atan2(-i.want.X, -i.want.Z)
		local d = (want - s.yaw + math.pi) % (2 * math.pi) - math.pi
		wy = clamp(d * 2.6, -1, 1) * math.rad(c.turn) * k
	end
	if not i.wr and not s.ground then wy = 3.6 * s.spin end -- wr: хвостовой винт
	s.wy += (wy - s.wy) * math.min(dt * 4, 1)
	s.yaw += s.wy * dt
	local f = V(-math.sin(s.yaw), 0, -math.cos(s.yaw))
	local r = V(-f.Z, 0, f.X)
	local flat = V(s.vel.X, 0, s.vel.Z)
	local want = s.ground and Vector3.zero or f * (i.thr > 0 and i.thr * vm or i.thr * vm * 0.35) - r * i.roll * vm * 0.32
	want *= k
	local d = want - flat
	local step = c.acc * dt * (i.thr == 0 and i.roll == 0 and 1.15 or 1)
	flat += d.Magnitude > step and d.Unit * step or d
	-- у самой земли спуск мягче
	local over = p.Y - i.height(p.X, p.Z, p.Y)
	local vy = i.up > 0 and 22 * i.up or i.up < 0 and clamp(over * 0.9, 5, 20) * i.up or 0
	if k < 0.4 then vy = -58 + 40 * k end
	local nvy = s.vel.Y + clamp(vy - s.vel.Y, -34 * dt, (s.ground and 16 or 34) * dt)
	if s.ground then flat = Vector3.zero nvy = s.spin > 0.95 and i.up > 0 and k > 0.4 and math.max(nvy, 2) or 0 end
	s.vel = V(flat.X, nvy, flat.Z)
	p += s.vel * dt
	s.v = flat.Magnitude * (flat:Dot(f) < 0 and -1 or 1)
	-- наклон: куда разгоняемся, туда и клонит
	local ax = d.Magnitude > 1 and d.Unit * math.min(d.Magnitude / 60, 1) or Vector3.zero
	local tp = s.ground and 0 or -(ax:Dot(f) * 0.2 + flat:Dot(f) / vm * 0.17)
	local tr = s.ground and 0 or -(ax:Dot(r) * 0.2 + flat:Dot(r) / vm * 0.2) + s.wy * s.v / vm * 0.24
	s.tp += (tp - s.tp) * math.min(dt * 2.6, 1) s.tr += (tr - s.tr) * math.min(dt * 2.6, 1)
	local h = i.height(p.X, p.Z, p.Y)
	local res = nil
	if p.Y <= h then
		if not s.ground and (s.vel.Y < -25 or flat.Magnitude > 30) then res = "crash" elseif not s.ground then res = "land" end
		p = V(p.X, h, p.Z) s.vel = V(0, 0, 0) s.ground = true
	elseif s.ground and p.Y > h + 0.3 then s.ground = false res = "up" end
	s.cf = CFrame.new(p) * CFrame.fromOrientation(s.tp, s.yaw, s.tr)
	return res
end
return Fly
