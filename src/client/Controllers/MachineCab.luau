-- Вид глазами лётчика: чистый экран без кабины и без своего корпуса, только зелёный прицел (MachineCabHud). Клавиша V меняет вид: снаружи или отсюда.
local Cab = { order = 57, on = false, mac = nil }
local changed = Instance.new("BindableEvent") Cab.Changed = changed.Event
local V = Vector3.new

-- глаза лётчика в стадах от точки под машиной
local EYE: { [string]: Vector3 } = {
	mig21 = V(0, 9.1, -12.6), mig23 = V(0, 10.4, -15.7), mig25 = V(0, 11, -18.6), mig27 = V(0, 10.4, -15.7), mig29 = V(0, 10.9, -13.4), mig31 = V(0, 11.3, -22.4), mig35 = V(0, 11, -13.4),
	su17 = V(0, 11.1, -18.4), su25 = V(0, 9.7, -13.6), su27 = V(0, 13.1, -19), su30 = V(0, 13.3, -18.2), su33 = V(0, 13.1, -19), su35 = V(0, 13.1, -19), su57 = V(0, 11.9, -20.4),
	f4 = V(0, 11.1, -17.6), sr71 = V(0, 11.9, -41.4), su24 = V(0, 11.8, -21.4), su34 = V(0, 11.6, -20), tu160 = V(0, 21, -65), m3 = V(0, 18.8, -67), b2 = V(0, 15.9, -25.4),
	mi24 = V(0, 9.1, -13.4), ah64 = V(0, 10.4, -6.6), uh60 = V(0, 8.4, -11.4),
	mi2 = V(-1.3, 5.7, -8.4), ah1 = V(0, 7.8, -6.6), oh58 = V(1.1, 4.9, -5), t129 = V(0, 7.6, -5.6), z10 = V(0, 10.3, -6), ka50 = V(0, 7, -9),
}
local hy, hp = 0, 0
local gone: { [BasePart]: boolean } = {}
local nextAt = 0

local function clear(m: any) -- своя машина не видна: ни корпус, ни винт, ни пробоины, что появились в полёте
	for _, p in m.view.model:GetDescendants() do if p:IsA("BasePart") and not gone[p] then gone[p] = true p.LocalTransparencyModifier = 1 end end
end
function Cab.has(m: any): boolean return m ~= nil and EYE[m.c.id] ~= nil end
function Cab.inside(): boolean return Cab.mac ~= nil end
function Cab.toggle() Cab.on = not Cab.on changed:Fire() end
function Cab.hide()
	if not Cab.mac then return end
	for p in gone do p.LocalTransparencyModifier = 0 end
	gone = {} Cab.mac = nil
	changed:Fire()
end

-- кадр глазами лётчика. want: куда ведёт мышь, free: оглядеться { вбок, вверх }. Отдаёт место глаз и поворот камеры
function Cab.view(m: any, want: Vector3, free: any?, dt: number): (Vector3, CFrame)
	local l = m.cf:VectorToObjectSpace(want)
	local y, p = math.atan2(-l.X, -l.Z), math.asin(math.clamp(l.Y, -1, 1))
	local heli = m.c.kind == "heli"
	-- у самолёта голова поворачивается не до конца: нос с прицелом остаётся на экране
	if heli then y, p = math.clamp(y, -1.7, 1.7), math.clamp(p, -1, 0.75) else y, p = math.clamp(y * 0.62, -1.5, 1.5), math.clamp(p * 0.62, -0.5, 0.95) end
	if free then y, p = math.clamp(free[1], -2.8, 2.8), math.clamp(free[2], -1.4, 1.4) end
	if Cab.mac ~= m then Cab.hide() Cab.mac = m hy, hp, nextAt = y, p, 0 changed:Fire() end
	if os.clock() > nextAt then nextAt = os.clock() + 0.25 clear(m) end
	local k = 1 - math.exp(-dt * (heli and 24 or 9))
	hy += (y - hy) * k hp += (p - hp) * k
	local eye = m.cf * CFrame.new(EYE[m.c.id])
	return eye.Position, (eye * CFrame.fromOrientation(hp, hy, 0)).Rotation
end
function Cab.start() end
return Cab
