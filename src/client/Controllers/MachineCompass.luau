-- Круглый компас справа вверху. Он на экране всегда: пешком, в любой технике, в прицеле и в кабине.
-- Верх круга это куда смотрит камера, синяя метка в середине это сам игрок, красные метки это враги, которых он видит или которых нашла разведка.
-- У разведчика (SR-71) по кругу бегает луч и круг достаёт дальше.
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
local Compass = { order = 74, SEE = 1200, FOOT = 300, HOLD = 3 } -- метры: до скольки видно технику и пехоту; секунды: сколько метка живёт, когда враг спрятался
local C3, V2, U = Color3.fromRGB, Vector2.new, UDim2.fromOffset
local MID = V2(0.5, 0.5)
local SIZE, R = 148, 74
local RED, BLUE, PALE, INK = C3(255, 66, 52), C3(74, 138, 255), C3(232, 236, 226), C3(12, 18, 20)
local LETTER = { [0] = "С", [90] = "В", [180] = "Ю", [270] = "З" }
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
	local aboard = {}
	for id, q in MW.All do
		for _, u in q.seats do aboard[u] = true end
		if q.side == side or q.dead or q == mine then list[id] = nil continue end
		local d = q.cf.Position + Vector3.new(0, q.c.mid or 4, 0) - from
		if Radar.Seen[id] or d.Magnitude < Compass.SEE * Cat.M * (q.c.stealth or 1) and Ray.hit(from, d, true) == nil then list[id] = { m = q, at = t } end
	end
	for _, p in Players:GetPlayers() do
		local ch = p ~= me and p.Character
		local r = ch and ch:FindFirstChild("HumanoidRootPart")
		local h = ch and ch:FindFirstChildOfClass("Humanoid")
		if not r or not h or h.Health <= 0 or not p:GetAttribute("Side") or p:GetAttribute("Side") == side or aboard[p.UserId] or ch:GetAttribute("Hall") or ch:GetAttribute("Hangar") then list[p] = nil continue end
		local d = r.Position + Vector3.new(0, 1.5, 0) - from
		-- пехоту замечаем, только когда смотрим в её сторону
		if d.Magnitude < Compass.FOOT * Cat.M and d.Unit:Dot(way) > 0.55 and Ray.hit(from, d, true) == nil then list[p] = { p = r.Position, at = t } end
	end
	for k, e in list do if t - e.at > Compass.HOLD or e.m and MW.All[k] ~= e.m or not e.m and k.Parent == nil then list[k] = nil end end
end
-- замеченные враги: у техники m, у пехоты только место p
function Compass.list(): { [any]: any }
	local t = os.clock()
	if t > nextAt then nextAt = t + 0.35 look() end
	return list
end

-- ---------- круг ----------
local function bar(p, x, y, w, h, a, col, z) return Ui.new("Frame", p, { AnchorPoint = MID, Position = UDim2.new(0.5, x, 0.5, y), Size = U(w, h), Rotation = a or 0, BackgroundColor3 = col, BorderSizePixel = 0, ZIndex = z or 1 }) end
local function round(f) Ui.new("UICorner", f, { CornerRadius = UDim.new(1, 0) }) return f end
-- значок сверху: танк с пушкой, самолёт крестиком, человек точкой. Нос вверх, рамка крутится целиком
local function sign(face, kind: string, col, z)
	local f = Ui.new("Frame", face, { AnchorPoint = MID, Size = U(1, 1), BackgroundTransparency = 1, ZIndex = z })
	if kind == "man" then
		round(bar(f, 0, 0, 9, 9, 0, INK, z)) round(bar(f, 0, 0, 7, 7, 0, col, z + 1))
	elseif kind == "air" then
		bar(f, 0, 0, 5, 17, 0, INK, z) bar(f, 0, 0, 17, 6, 0, INK, z)
		bar(f, 0, 0, 3, 15, 0, col, z + 1) bar(f, 0, 0, 15, 4, 0, col, z + 1) bar(f, 0, 6, 7, 3, 0, col, z + 1)
	else
		bar(f, 0, 1, 10, 14, 0, INK, z) bar(f, 0, 1, 8, 12, 0, col, z + 1) bar(f, 0, -8, 2, 8, 0, col, z + 1)
	end
	return f
end
local function kindOf(m): string return m == nil and "man" or m.c.air and "air" or "car" end

function Compass.start()
	local gui = Ui.gui("Компас", 6)
	local dock = Ui.hang(gui, 1, 0, -14, 12, SIZE, SIZE)
	local disc = round(Ui.new("Frame", dock, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = C3(20, 28, 32), BackgroundTransparency = 0.5, BorderSizePixel = 0 }))
	Ui.new("UIStroke", disc, { Thickness = 2, Color = C3(168, 182, 184), Transparency = 0.45 })
	local in_ = round(Ui.new("Frame", dock, { AnchorPoint = MID, Position = UDim2.fromScale(0.5, 0.5), Size = U(R * 2 - 34, R * 2 - 34), BackgroundTransparency = 1 }))
	Ui.new("UIStroke", in_, { Thickness = 1, Color = C3(168, 182, 184), Transparency = 0.6 })
	local face = Ui.new("Frame", dock, { AnchorPoint = MID, Position = UDim2.fromScale(0.5, 0.5), Size = U(1, 1), BackgroundTransparency = 1 })
	local cuts, words = {}, {}
	for i = 0, 23 do if i % 6 ~= 0 then cuts[i * 15] = bar(face, 0, 0, i % 3 == 0 and 2 or 1, i % 3 == 0 and 9 or 5, 0, PALE) cuts[i * 15].BackgroundTransparency = 0.3 end end
	for a, s in LETTER do words[a] = Ui.text(face, s, -11, -11, 22, 22, { max = 17, heavy = true, color = a == 0 and C3(150, 178, 255) or PALE, z = 2 }) end
	-- куда смотрим: две тонкие линии от игрока
	local rays = {} for i, s in { -1, 1 } do rays[i] = { s, bar(face, 0, 0, 1, R - 18, 0, PALE) } rays[i][2].BackgroundTransparency = 0.45 end
	-- луч разведчика с хвостом
	local beam = {} for i = 0, 7 do beam[i + 1] = bar(face, 0, 0, 2, R - 18, 0, C3(120, 214, 128)) beam[i + 1].BackgroundTransparency = 0.25 + i * 0.09 end
	local own, ownKind = nil, nil
	local pool: { [string]: { any } } = { man = {}, air = {}, car = {} }
	local sweep = 0
	local function arm(f, a: number, len: number) f.Position = UDim2.new(0.5, math.sin(a) * len / 2, 0.5, -math.cos(a) * len / 2) f.Rotation = math.deg(a) end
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
		for a, q in words do local z = math.rad(a) - head q.Position = U(math.sin(z) * (R - 11) - 11, -math.cos(z) * (R - 11) - 11) end
		for a, q in cuts do local z = math.rad(a) - head q.Position = UDim2.new(0.5, math.sin(z) * (R - 9), 0.5, -math.cos(z) * (R - 9)) q.Rotation = math.deg(z) end
		local half = math.atan(math.tan(math.rad(cam.FieldOfView / 2)) * cam.ViewportSize.X / cam.ViewportSize.Y)
		for _, q in rays do arm(q[2], q[1] * half, R - 18) end
		local scout = m ~= nil and m.c.radar or nil
		sweep = (sweep + dt * 150) % 360
		for i, q in beam do q.Visible = scout ~= nil if scout then arm(q, math.rad(sweep - (i - 1) * 2), R - 18) end end
		-- сам игрок
		local k = kindOf(m)
		if k ~= ownKind then if own then own:Destroy() end own = sign(face, k, BLUE, 6) own.Position = UDim2.fromScale(0.5, 0.5) ownKind = k end
		local from = m and m.cf or cam.CFrame
		if m then local f = m.cf.LookVector own.Rotation = math.deg(math.atan2(f.X, -f.Z) - head) end
		-- враги
		local far = (scout or m and 2000 or 600) * Cat.M
		local n = { man = 0, air = 0, car = 0 }
		for _, e in Compass.list() do
			local kind = kindOf(e.m)
			local p = e.m and e.m.cf.Position or e.p
			local dx, dz = p.X - from.X, p.Z - from.Z
			local a = math.atan2(dx, -dz) - head
			local r = 15 + math.sqrt(math.min(math.sqrt(dx * dx + dz * dz) / far, 1)) * (R - 39) -- ближние разнесены шире, чтобы не слипались у середины
			n[kind] += 1
			local s = pool[kind][n[kind]]
			if not s then s = sign(face, kind, RED, 4) pool[kind][n[kind]] = s end
			s.Visible = true
			s.Position = UDim2.new(0.5, math.sin(a) * r, 0.5, -math.cos(a) * r)
			if e.m then local f = e.m.cf.LookVector s.Rotation = math.deg(math.atan2(f.X, -f.Z) - head) end
		end
		for kind, q in pool do for i = n[kind] + 1, #q do q[i].Visible = false end end
	end)
end
return Compass
