--!strict
-- Езда: разгон, поворот на месте, склон, прыжок и удар о землю, качка от выстрела. Считает водитель, для ботов считает сервер.
local Drive = {}
local V = Vector3.new
Drive.G = 35

export type State = { x: number, y: number, z: number, yaw: number, v: number, w: number, vy: number, air: boolean, n: Vector3, rx: number, rz: number, ox: number, oz: number }
export type Input = { thr: number, steer: number, brake: boolean?, left: boolean?, right: boolean?, dead: boolean? } -- left, right: сбита гусеница
export type World = { height: (number, number, number) -> number, block: ((CFrame, number) -> number)? } -- block: какую долю хода оставила преграда

-- какой толщины ствол машина валит: танк любой, БТР средний, броневик тонкий
function Drive.trunk(c: any): number return c.mass > 30 and 99 or c.mass > 10 and 2.6 or 1.5 end

function Drive.new(cf: CFrame): State
	local l = cf.LookVector
	return { x = cf.X, y = cf.Y, z = cf.Z, yaw = math.atan2(-l.X, -l.Z), v = 0, w = 0, vy = 0, air = false, n = Vector3.yAxis, rx = 0, rz = 0, ox = 0, oz = 0 }
end
function Drive.cf(s: State): CFrame
	local f = V(-math.sin(s.yaw), 0, -math.cos(s.yaw))
	local r = f:Cross(s.n).Unit
	return CFrame.fromMatrix(V(s.x, s.y, s.z), r, s.n) * CFrame.Angles(s.rx, 0, s.rz)
end
-- толчок качки: выстрел в сторону yaw относительно корпуса
function Drive.kick(s: State, yaw: number, k: number)
	s.ox += math.cos(yaw) * k s.oz -= math.sin(yaw) * k
end
-- шаг; len, wid: половина длины и ширины по земле. Возвращает силу удара о землю или 0
function Drive.step(s: State, c: any, i: Input, dt: number, q: World, len: number, wid: number): number
	if c.still then s.v, s.w = 0, 0 return 0 end -- зенитка на станке никуда не едет
	local tank = c.kind == "tank"
	local thr, steer = i.thr, i.steer
	local broken = i.left or i.right
	if i.dead then thr = 0 steer = 0 end
	if not s.air then
		local top = thr >= 0 and c.vmax or c.vback
		if broken and tank then top = 0 elseif broken then top *= 0.45 end
		local want = thr * top
		local a = c.acc
		if thr == 0 or i.brake then want = 0 a = i.brake and c.acc * 2.6 or c.acc * 0.55
		elseif s.v * thr < 0 then a = c.acc * 2.6 else a = c.acc * math.max(0.12, 1.15 - math.abs(s.v) / math.max(top, 1)) end
		-- склон тянет вниз
		local f = V(-math.sin(s.yaw), 0, -math.cos(s.yaw))
		local up = -(f:Dot(s.n)) / math.max(s.n.Y, 0.3) -- больше нуля: едем в гору
		if math.abs(up) > 0.06 then want -= want * math.clamp(up * 1.1 * math.sign(want), 0, 0.85) if up > 0.9 then want = math.min(want, 0) end end
		local was = s.v
		s.v += math.clamp(want - s.v, -a * dt, a * dt)
		s.ox += (s.v - was) * 0.05
		-- поворот
		local wt
		if tank then
			wt = math.rad(c.turn) * steer * (1 - 0.45 * math.min(math.abs(s.v) / c.vmax, 1)) * (s.v < -0.5 and thr < 0 and -1 or 1)
			if broken then wt = (thr ~= 0 or steer ~= 0) and math.rad(c.turn * 0.35) * ((i.left and 1 or 0) - (i.right and 1 or 0)) * (thr < 0 and -1 or 1) or 0 end
		else
			wt = steer * math.clamp(s.v / 14, -1, 1) * math.rad(c.turn) * (1 - 0.55 * math.min(math.abs(s.v) / c.vmax, 1))
			if broken then wt += math.clamp(s.v / 40, -1, 1) * math.rad(9) * ((i.left and 1 or 0) - (i.right and 1 or 0)) end
		end
		s.w += (wt - s.w) * math.min(dt * (tank and 5 or 7), 1)
		s.oz += s.w * s.v * 0.0016
	end
	local keep = 1
	if q.block and math.abs(s.v) > 0.3 then keep = q.block(Drive.cf(s), s.v) end
	if keep < 1 then local lost = s.v * (1 - keep) s.v *= keep s.ox -= lost * 0.02 end
	s.yaw += s.w * dt
	local f = V(-math.sin(s.yaw), 0, -math.cos(s.yaw))
	local r = V(-f.Z, 0, f.X)
	s.x += f.X * s.v * dt s.z += f.Z * s.v * dt
	-- опора: шесть точек под гусеницами
	local h = {}
	for k = -1, 1 do for _, e in { -1, 1 } do
		local p = f * (len * 0.8 * k) + r * (wid * e)
		h[#h + 1] = q.height(s.x + p.X, s.z + p.Z, s.y)
	end end
	local back, mid, front = (h[1] + h[2]) / 2, (h[3] + h[4]) / 2, (h[5] + h[6]) / 2
	local ground = math.max((front + back) / 2, mid)
	local sl, sr = (h[1] + h[3] + h[5]) / 3, (h[2] + h[4] + h[6]) / 3
	local n = V(0, 1, 0) - f * ((front - back) / (len * 1.6)) - r * ((sr - sl) / (wid * 2))
	local hit = 0
	if s.air or ground < s.y - 0.55 then
		s.air = true
		s.vy -= Drive.G * dt
		s.y += s.vy * dt
		s.n = s.n:Lerp((n.Unit + V(0, 1, 0) + f * math.clamp(s.vy * 0.004, -0.2, 0.2)).Unit, math.min(dt * 1.2, 1)).Unit
		if s.y <= ground then hit = -s.vy s.y = ground s.vy = 0 s.air = false s.ox += hit * 0.02 end
	else
		local was = s.y
		s.y += (ground - s.y) * math.min(dt * 14, 1)
		s.vy = math.clamp((s.y - was) / math.max(dt, 1e-3), -40, 26)
		if s.vy < 6 then s.vy = math.min(s.vy, 0) end -- вверх подбрасывает только на трамплине
		s.n = s.n:Lerp(n.Unit, math.min(dt * 9, 1)).Unit
	end
	-- качка на подвеске
	local st, damp = tank and 60 or 85, tank and 6.5 or 8
	s.ox += (-s.rx * st - s.ox * damp) * dt s.rx = math.clamp(s.rx + s.ox * dt, -0.14, 0.14)
	s.oz += (-s.rz * st - s.oz * damp) * dt s.rz = math.clamp(s.rz + s.oz * dt, -0.12, 0.12)
	return hit
end
return Drive
