-- Экран артиллерии: вид сверху, круг разброса, метры до точки и сколько лететь снаряду. Сколько ракет осталось в залпе, видно точками по кругу.
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Cat = require(RS.Shared.Catalog)
local Ui = require(script.Parent.Ui)
local D = require(script.Parent.MachineDrive)
local Aim = require(script.Parent.MachineAim)
local Hud = { order = 63 }
local C, U, V2 = Ui.C, UDim2.fromOffset, Vector2.new
local MID = V2(0.5, 0.5)
local cam = workspace.CurrentCamera

function Hud.start()
	local gui = Ui.gui("Артиллерия", 6)
	local all = Ui.new("Frame", gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
	-- круг: тёмная подложка, светлая линия и четыре зубца внутрь
	local ring = Ui.new("Frame", all, { AnchorPoint = MID, Position = UDim2.fromScale(0.5, 0.5), Size = U(100, 100), BackgroundTransparency = 1 })
	Ui.new("UICorner", ring, { CornerRadius = UDim.new(1, 0) })
	local under = Ui.new("Frame", ring, { AnchorPoint = MID, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 })
	Ui.new("UICorner", under, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", under, { Thickness = 4, Color = C.ink, Transparency = 0.55 })
	local line = Ui.new("UIStroke", ring, { Thickness = 2, Color = C.bone })
	local teeth = {}
	for i = 0, 3 do
		local a = i * math.pi / 2
		teeth[i + 1] = Ui.new("Frame", ring, { AnchorPoint = V2(0.5, 0), Position = UDim2.fromScale(0.5 + math.sin(a) * 0.5, 0.5 - math.cos(a) * 0.5), Size = U(3, 16), Rotation = i * 90, BackgroundColor3 = C.bone, BorderSizePixel = 0 })
		teeth[i + 1].AnchorPoint = MID
	end
	local dot = Ui.new("Frame", all, { AnchorPoint = MID, Position = UDim2.fromScale(0.5, 0.5), Size = U(5, 5), BackgroundColor3 = C.bone, BorderSizePixel = 0 }) Ui.new("UICorner", dot, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", dot, { Thickness = 1, Color = C.ink, Transparency = 0.3 })
	-- залп: по точке на каждую ракету вокруг круга
	local pips = {}
	local label = Ui.box(all, 0, 0, 260, 62, { AnchorPoint = V2(0.5, 0) }) Ui.fit(label)
	local meters = Ui.text(label, "", 0, 0, 260, 32, { max = 28, heavy = true, low = true })
	local time = Ui.text(label, "", 0, 32, 260, 26, { max = 20, low = true, color = C.amber })
	Run:BindToRenderStep("artyHud", Enum.RenderPriority.Camera.Value + 5, function()
		local m = D.mac
		local on = m ~= nil and not m.dead and D.sight and m.c.lob ~= nil and D.hold == "main" and Aim.at ~= nil
		all.Visible = on
		if not on then return end
		local w = m.c.guns[1]
		local sh = w.shells[D.shell or 1] or w.shells[1]
		local L = D.far or 100
		local view = cam.ViewportSize
		local dist = (cam.CFrame.Position - Aim.at).Magnitude
		local px = Aim.cep(sh, L) / dist / math.tan(math.rad(cam.FieldOfView / 2)) * view.Y
		px = math.clamp(px, 24, view.Y * 0.9)
		ring.Size = U(px, px)
		Aim.px = px
		local bad = Aim.banned(m, Aim.at)
		local still = (D.off or 0) < 0.03
		local color = bad and C.red or still and C.bone or C.amber
		line.Color = color
		for _, t in teeth do t.BackgroundColor3 = color t.Size = U(3, math.clamp(px * 0.09, 8, 22)) end
		local n = w.salvo or 0
		for i = 1, n do
			local p = pips[i]
			if not p then p = Ui.new("Frame", ring, { AnchorPoint = MID, Size = U(6, 6), BorderSizePixel = 0 }) Ui.new("UICorner", p, { CornerRadius = UDim.new(1, 0) }) Ui.new("UIStroke", p, { Thickness = 1, Color = C.ink, Transparency = 0.4 }) pips[i] = p end
			local a = (i - 0.5) / n * 2 * math.pi
			local r = 0.5 + 11 / px
			p.Position = UDim2.fromScale(0.5 + math.sin(a) * r, 0.5 - math.cos(a) * r)
			p.BackgroundColor3 = i <= (D.rack or n) and C.amber or C.dim
			p.BackgroundTransparency = i <= (D.rack or n) and 0 or 0.6
			p.Visible = true
		end
		for i = n + 1, #pips do pips[i].Visible = false end
		label.Position = U(view.X / 2, view.Y / 2 + px / 2 + (n > 0 and 20 or 8))
		meters.Text = bad and Ui.up("Близко к базе") or math.floor(L / Cat.M + 0.5) .. " м"
		meters.TextColor3 = bad and C.red or C.bone
		local _, T = Cat.arc(sh, -L)
		time.Text = "летит " .. math.floor(T + 0.5) .. " с"
	end)
end
return Hud
