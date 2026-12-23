-- Круглый радар с компасом справа вверху. Он на экране всегда: пешком, в любой технике, в прицеле и в кабине.
-- Верх круга это куда смотрит камера, светлая метка в середине это сам игрок, красные силуэты это враги, которых он видит или которых нашла разведка, синие свои.
-- По кругу бежит луч: метка вспыхивает, когда он по ней прошёл, и понемногу гаснет.
-- Край круга у каждого свой (Catalog.eye): пехота 300 метров, самолёт 2 км, SR-71 4 км. Дальше своего радара никто врага на круге не видит. У разведчика луч быстрее.
-- Картинки рисует tools/icons/radar.py.
local RS = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local Run = game:GetService("RunService")
local me = Players.LocalPlayer
local Cat = require(RS.Shared.Catalog)
local Ui = require(script.Parent.Ui)
local MW = require(script.Parent.MachineWorld)
local D = require(script.Parent.MachineDrive)
local Ray = require(script.Parent.GunRay)
local Radar = require(script.Parent.MachineRadar)
local Atom = require(script.Parent.MachineAtom)
local Points = require(script.Parent.MenuPoints)
local Compass = { order = 74, FOOT = 300, HOLD = 3 } -- метры: до скольки видно пехоту; секунды: сколько метка живёт, когда враг спрятался
local C3, V2, U = Color3.fromRGB, Vector2.new, UDim2.fromOffset
local MID = V2(0.5, 0.5)
local W = 200 -- размер прибора
local NEAR, EDGE = 12, 57 -- от середины до края экрана
local RED, BLUE, PALE, WHITE = C3(255, 70, 54), C3(112, 170, 255), C3(236, 240, 228), C3(255, 255, 255)
local Marks = require(RS.Shared.HudMarks)
local cam = workspace.CurrentCamera

-- ---------- кого видно ----------
local list: { [any]: any } = {} -- номер машины или игрок: { m = машина, p = место, at = когда видели }
local nextAt = 0
local function look()
	local mine = D.mac
	local side = mine and mine.side or me:GetAttribute("Side")
	local t = os.clock()
	local from = mine and mine.cf.Position + Vector3.new(0, (mine.c.mid or 4) + 6, 0) or cam.CFrame.Position
	local way = cam.CFrame.LookVector
	local far = Cat.eye(mine and mine.c) * Cat.M
	local aboard = {}
	for id, q in MW.All do
		for _, u in q.seats do aboard[u] = true end
		if q.side == side or q.dead or q == mine then list[id] = nil continue end
		local d = q.cf.Position + Vector3.new(0, q.c.mid or 4, 0) - from
		if d.Magnitude < far and (Radar.Seen[id] or d.Magnitude < far * (q.c.stealth or 1) and Ray.hit(from, d, true) == nil) then list[id] = { m = q, at = t } end
	end
	for _, p in Players:GetPlayers() do
		local ch = p ~= me and p.Character
		local r = ch and ch:FindFirstChild("HumanoidRootPart")
		local h = ch and ch:FindFirstChildOfClass("Humanoid")
		if not r or not h or h.Health <= 0 or not p:GetAttribute("Side") or p:GetAttribute("Side") == side or aboard[p.UserId] or ch:GetAttribute("Hall") or ch:GetAttribute("Hangar") then list[p] = nil continue end
		local d = r.Position + Vector3.new(0, 1.5, 0) - from
		-- пехоту замечаем, только когда смотрим в её сторону
		if d.Magnitude < math.min(Compass.FOOT * Cat.M, far) and d.Unit:Dot(way) > 0.55 and Ray.hit(from, d, true) == nil then list[p] = { p = r.Position, at = t } end
	end
	for k, e in list do if t - e.at > Compass.HOLD or e.m and MW.All[k] ~= e.m or not e.m and k.Parent == nil then list[k] = nil end end
end
-- замеченные враги: у техники m, у пехоты только место p
function Compass.list(): { [any]: any }
	local t = os.clock()
	if t > nextAt then nextAt = t + 0.35 look() end
	return list
end

-- свои: техника с людьми и пехота
local function friends(): { any }
	local r, mine = {}, D.mac
	local side = me:GetAttribute("Side")
	local aboard = {}
	for _, q in MW.All do
		if #q.seats > 0 then for _, u in q.seats do aboard[u] = true end if q.side == side and not q.dead and q ~= mine then table.insert(r, { m = q }) end end
	end
	for _, p in Players:GetPlayers() do
		local ch = p ~= me and p:GetAttribute("Side") == side and not aboard[p.UserId] and p.Character
		local h = ch and ch:FindFirstChildOfClass("Humanoid")
		if h and h.Health > 0 and h.RootPart and not ch:GetAttribute("Hall") and not ch:GetAttribute("Hangar") then table.insert(r, { p = h.RootPart.Position }) end
	end
	return r
end

-- ---------- прибор ----------
local function layer(dock, name, z) return Ui.img(dock, name, 0, 0, W, W, { ZIndex = z, ScaleType = Enum.ScaleType.Stretch }) end
-- силуэт из листа: у каждой машины свой, нос вверх
local function sign(dock, z)
	return Ui.img(dock, "d_marks", 0, 0, 24, 24, { AnchorPoint = MID, ZIndex = z, Visible = false })
end
local function shape(s, id: string)
	local k = Marks.at[id] or Marks.at.man
	s.ImageRectSize = V2(Marks.cell, Marks.cell) s.ImageRectOffset = V2(k % Marks.cols * Marks.cell, k // Marks.cols * Marks.cell)
end
local function span(m): number return m == nil and 13 or m.c.air and (m.c.big and 34 or 29) or m.c.kind == "tank" and 27 or 23 end

function Compass.start()
	local gui = Ui.gui("Компас", 6)
	local dock = Ui.hang(gui, 1, 0, -14, 12, W, W)
	layer(dock, "d_face", 1)
	-- куда смотрим: светлый сектор из двух половин, угол вырезает переход прозрачности
	local fans = {}
	for i, s in { 1, -1 } do
		local half = Ui.new("Frame", dock, { Position = U(s > 0 and W / 2 or 0, 0), Size = U(W / 2, W), BackgroundTransparency = 1, ClipsDescendants = true, ZIndex = 2 })
		local q = Ui.img(half, "d_view", s > 0 and -W / 2 or 0, 0, W, W, { ScaleType = Enum.ScaleType.Stretch })
		local cut = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.495, 0), NumberSequenceKeypoint.new(0.505, 1), NumberSequenceKeypoint.new(1, 1) })
		fans[i] = Ui.new("UIGradient", q, { Transparency = cut })
	end
	local rose = layer(dock, "d_rose", 3)
	local beam = layer(dock, "d_beam", 4)
	layer(dock, "d_case", 20)
	local own = sign(dock, 12) own.Position = U(W / 2, W / 2) own.ImageColor3 = PALE own.Visible = true
	local pool, sweep = {}, 0
	local mates, matesAt = {}, 0
	local signs, goals = {}, {}
	Run:BindToRenderStep("compass", Enum.RenderPriority.Camera.Value + 6, function(dt)
		local ch = me.Character
		local on = ch ~= nil and me:GetAttribute("Side") ~= nil and not me:GetAttribute("Hangar") and not ch:GetAttribute("Hangar") and not ch:GetAttribute("Hall")
		dock.Visible = on
		if not on then return end
		local m = D.mac
		if m and m.dead then m = nil end
		local l = cam.CFrame.LookVector
		if l.X * l.X + l.Z * l.Z < 1e-6 then l = cam.CFrame.UpVector end
		local head = math.atan2(l.X, -l.Z)
		rose.Rotation = -math.deg(head) % 360
		local half = math.deg(math.atan(math.tan(math.rad(cam.FieldOfView / 2)) * cam.ViewportSize.X / cam.ViewportSize.Y))
		fans[1].Rotation = half fans[2].Rotation = 180 - half
		local scout = m ~= nil and m.c.radar or nil
		sweep = (sweep + dt * (scout and 210 or 120)) % 360
		beam.Rotation = sweep
		-- сам игрок
		shape(own, m and m.c.id or "me")
		local z = m and span(m) or 17 own.Size = U(z, z)
		local from = m and m.cf or cam.CFrame
		if m then local f = m.cf.LookVector own.Rotation = math.deg(math.atan2(f.X, -f.Z) - head) else own.Rotation = 0 end
		-- кто вокруг
		local far = Cat.eye(m and m.c)
		local n = 0
		local function mark(e, col, foe: boolean)
			local p = e.m and e.m.cf.Position or e.p
			local dx, dz = p.X - from.X, p.Z - from.Z
			local d = math.sqrt(dx * dx + dz * dz) / Cat.M / far
			if d > 1 then return end
			local a = math.atan2(dx, -dz) - head
			local r = NEAR + math.sqrt(d) * (EDGE - NEAR) -- ближние разнесены шире, чтобы не слипались у середины
			n += 1
			local s = pool[n] if not s then s = sign(dock, 6) pool[n] = s end
			s.Visible = true
			s.ZIndex = foe and 8 or 6
			shape(s, e.m and e.m.c.id or "man")
			s.Position = U(W / 2 + math.sin(a) * r, W / 2 - math.cos(a) * r)
			-- луч прошёл: вспышка, потом метка понемногу гаснет
			local since = (sweep - math.deg(a)) % 360
			local ping = math.max(1 - since / 40, 0)
			s.ImageColor3 = col:Lerp(WHITE, ping * 0.55)
			s.ImageTransparency = (foe and 0 or 0.12) + since / 360 * (foe and 0.3 or 0.38)
			local k = span(e.m) * (foe and 1 or 0.86) * (1 + ping * 0.12) s.Size = U(k, k)
			if e.m then local f = e.m.cf.LookVector s.Rotation = math.deg(math.atan2(f.X, -f.Z) - head) else s.Rotation = 0 end
		end
		if os.clock() > matesAt then matesAt = os.clock() + 0.3 mates = friends() end
		for _, e in mates do if not e.m or not e.m.dead then mark(e, BLUE, false) end end
		for _, e in Compass.list() do if not e.m or not Atom.foe(e.m) then mark(e, RED, true) end end
		-- цели боя: маленькие щиты, дальние у края
		local seen = {}
		for _, q in Points.List do
			local b = goals[q.id]
			if not b then b = Points.badge(dock, 23, q.id) b.f.ZIndex = 5 goals[q.id] = b end
			seen[q.id] = true
			b.set(q)
			local dx, dz = q.at.X - from.X, q.at.Z - from.Z
			local a = math.atan2(dx, -dz) - head
			local r = NEAR + math.sqrt(math.min(math.sqrt(dx * dx + dz * dz) / Cat.M / far, 1)) * (EDGE + 2 - NEAR)
			b.f.Position = U(W / 2 + math.sin(a) * r, W / 2 - math.cos(a) * r)
		end
		for id, b in goals do if not seen[id] then b.f:Destroy() goals[id] = nil end end
		-- самолёты с ядерной бомбой: знак виден с любого расстояния
		local bombs = 0
		for _, q in MW.All do
			if not Atom.foe(q) then continue end
			local dx, dz = q.cf.X - from.X, q.cf.Z - from.Z
			local a = math.atan2(dx, -dz) - head
			local r = NEAR + math.sqrt(math.min(math.sqrt(dx * dx + dz * dz) / Cat.M / far, 1)) * (EDGE - NEAR)
			bombs += 1
			local s = signs[bombs] if not s then s = Ui.img(dock, "k_atom", 0, 0, 26, 26, { AnchorPoint = MID, ZIndex = 10 }) signs[bombs] = s end
			s.Visible = true s.Position = U(W / 2 + math.sin(a) * r, W / 2 - math.cos(a) * r)
			local z = 26 + 3 * math.sin(os.clock() * 6) s.Size = U(z, z)
		end
		for i = bombs + 1, #signs do signs[i].Visible = false end
		for i = n + 1, #pool do pool[i].Visible = false end
	end)
end
return Compass
