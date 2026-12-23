-- Ход боя на экране: отсчёт до начала, счёт и время боя, итог. И табло в начальной комнате над окном (HallPlan.clock). Считает сервер (LobbyRound).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Tween = game:GetService("TweenService")
local Ui = require(script.Parent.Ui)
local Goods = require(RS.Shared.Goods) :: any
local Round = { order = 75 }
local me = Players.LocalPlayer
local C, C3 = Ui.C, Color3.fromRGB

local function left(): number return math.max(0, (workspace:GetAttribute("PhaseAt") or 0) - workspace:GetServerTimeNow()) end
local function clock(s: number): string s = math.ceil(s) return string.format("%d:%02d", s // 60, s % 60) end
-- табло в комнате: слева слова, справа время. g: SurfaceGui 632 на 140
function Round.board(g: Instance)
	local word = Ui.text(g, "", 34, 14, 330, 66, { max = 56, left = true, heavy = true, color = C.bone, line = 0 })
	local name = Ui.text(g, "", 34, 82, 330, 42, { max = 34, left = true, color = C.dim, line = 0 })
	local time_ = Ui.text(g, "", 372, 10, 230, 120, { max = 112, right = true, heavy = true, color = C.amber, line = 0 })
	local wide = Ui.text(g, "", 24, 28, 584, 84, { max = 66, heavy = true, color = C.amber, line = 0 })
	return function()
		local p = workspace:GetAttribute("Phase")
		local t = left()
		local on = (p == "count" or p == "fight") and t < 36000
		wide.Text = on and "" or p == "end" and "БОЙ ОКОНЧЕН" or p == "fight" and "ИДЁТ БОЙ" or "ЖДЁМ ИГРОКОВ"
		word.Text = on and (p == "count" and "ДО БОЯ" or "ИДЁТ БОЙ") or ""
		time_.Text = on and clock(t) or ""
		name.Text = on and workspace:GetAttribute("Mode") or ""
		time_.TextColor3 = p == "count" and t < 10 and (t % 1 > 0.5 and C.red or C.amber) or C.amber
	end
end
-- блик, что пробегает по эмали: окно x, y, w, h внутри плашки
local function gloss(f: Instance, x: number, y: number, w: number, h: number): (number) -> ()
	local win = Instance.new("Frame") win.BackgroundTransparency, win.BorderSizePixel, win.ClipsDescendants, win.ZIndex = 1, 0, true, 3
	win.Position, win.Size, win.Parent = UDim2.fromOffset(x, y), UDim2.fromOffset(w, h), f
	local r = Instance.new("Frame") r.BackgroundColor3, r.BorderSizePixel, r.Rotation, r.AnchorPoint, r.ZIndex = C3(255, 246, 224), 0, 24, Vector2.new(0.5, 0.5), 3
	r.Size, r.Parent = UDim2.fromOffset(h * 0.9, h * 3), win
	local g = Instance.new("UIGradient") g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.5, 0.55), NumberSequenceKeypoint.new(1, 1) }) g.Parent = r
	return function(t: number) r.Position = UDim2.fromOffset(-h * 1.2 + (w + h * 2.4) * t, h / 2) r.Visible = t > 0 and t < 1 end
end
-- половина плашки счёта: число и полоска. s = -1 красные слева, 1 синие справа
local function half(top: Instance, s: number, col: Color3)
	local x = s < 0 and 80 or 318
	local num = Ui.text(top, "0", x, 36, 102, 26, { max = 26, heavy = true, z = 4, low = true, color = C3(255, 244, 224), fade = 0.15, line = 1.6 })
	local flash = Instance.new("Frame") flash.BackgroundColor3, flash.BorderSizePixel, flash.BackgroundTransparency, flash.ZIndex = C3(255, 236, 190), 0, 1, 2
	flash.Position, flash.Size, flash.Parent = UDim2.fromOffset(x, 38), UDim2.fromOffset(102, 22), top
	local bar = Instance.new("Frame") bar.BackgroundColor3, bar.BorderSizePixel, bar.ZIndex = col, 0, 3
	bar.AnchorPoint, bar.Position, bar.Size, bar.Parent = Vector2.new(s < 0 and 0 or 1, 0), UDim2.fromOffset(s < 0 and 76 or 424, 63), UDim2.fromOffset(0, 5), top
	local hi = Instance.new("Frame") hi.BackgroundColor3, hi.BackgroundTransparency, hi.BorderSizePixel, hi.ZIndex = Color3.new(1, 1, 1), 0.45, 0, 4
	hi.Size, hi.Parent = UDim2.new(1, 0, 0, 1), bar
	local was, shown, wide, last = -1, 0, -1, 0
	-- n: число, k: доля полоски, id: режим боя. Хп базы сбегает плавно, вспышка не чаще двух раз в секунду
	return function(n: number, k: number, id: string?)
		local w = math.floor(100 * math.clamp(k, 0, 1) + 0.5)
		if w ~= wide then wide = w Tween:Create(bar, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromOffset(w, 5) }):Play() end
		if n ~= was then
			local calm = id == "flag" or id == "points" -- там число растёт каждую секунду
			if was >= 0 and not calm and os.clock() - last > 0.5 then last = os.clock() Ui.pop(num, 1.35) flash.BackgroundTransparency = 0.35 Tween:Create(flash, TweenInfo.new(0.6), { BackgroundTransparency = 1 }):Play() end
			if was < 0 or id ~= "base" then shown = n end
			was = n
		end
		if shown ~= n then shown = math.abs(shown - n) < 12 and n or shown + (n - shown) * 0.35 end
		num.Text = id == "flag" and math.floor(shown) .. "%" or Goods.num(shown)
	end
end
function Round.start()
	local gui = Ui.gui("Ход боя", 8)
	-- сверху: гербы сторон, счёт, полоски и часы. До боя вместо счёта число собравшихся
	local top = Ui.dock(gui, 0.5, 0, 0, 2, 500, 100)
	Ui.img(top, "score", 0, 0, 500, 100)
	local red, blue = half(top, -1, C3(255, 96, 74)), half(top, 1, C3(98, 170, 255))
	local tt = Ui.text(top, "", 196, 27, 108, 46, { max = 38, heavy = true, z = 4, low = true })
	local tw = Ui.text(top, "До боя", 200, 24, 100, 18, { max = 15, z = 4, color = C.dim })
	local shine = { gloss(top, 80, 38, 102, 22), gloss(top, 318, 38, 102, 22) }
	-- большая плашка: бой начался, кто победил. Пока она видна, счёт под неё не лезет
	local mid = Ui.dock(gui, 0.5, 0, 0, 4, 680, 184)
	local pic = Ui.img(mid, "banner_n", 0, 0, 680, 184)
	local mt = Ui.text(mid, "", 128, 98, 424, 42, { max = 38, heavy = true, z = 4, color = C3(255, 246, 228), fade = 0.1, line = 2 })
	local ms = Ui.text(mid, "", 128, 138, 424, 23, { max = 20, z = 4, color = C3(255, 218, 140), low = true, fade = 0.2, line = 1.4 })
	local sweep = gloss(mid, 134, 102, 412, 58)
	mid.Visible = false
	local midAt, midFrom = -99, -99
	local function say(a: string, b: string, art: string, sec: number)
		mt.Text, ms.Text = Ui.up(a), b
		Ui.set(pic, art)
		midFrom, midAt = os.clock(), os.clock() + sec
		mid.Visible = true
		mid.Position = UDim2.new(0.5, 0, 0, -220)
		Tween:Create(mid, TweenInfo.new(0.55, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Position = UDim2.new(0.5, 0, 0, 4) }):Play()
		task.delay(0.35, Ui.pop, mt, 1.6)
		task.delay(sec - 0.35, function() if os.clock() >= midAt - 0.5 then Tween:Create(mid, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = UDim2.new(0.5, 0, 0, -240) }):Play() end end)
	end
	local function mode(): string? return workspace:GetAttribute("ModeId") end
	-- что делать в этом бою
	local function goal(): string
		local id = mode()
		return id == "base" and (me:GetAttribute("Side") == "red" and "Снеси базу Синих" or "Снеси базу Красных") or id == "flag" and "Подними свой флаг в центре карты" or id == "points" and "Захвати точки A, B, C" or ""
	end
	local function brief() -- вошёл в бой: какой сегодня режим
		local p = workspace:GetAttribute("Phase")
		if me:GetAttribute("Side") and mode() and (p == "count" or p == "fight") then say(workspace:GetAttribute("Mode") or "", goal(), me:GetAttribute("Side") == "red" and "banner_r" or "banner_b", 5) end
	end
	me:GetAttributeChangedSignal("Side"):Connect(function() task.delay(1.2, brief) end)
	local function result(): string
		local r, b, id = workspace:GetAttribute("Red") or 0, workspace:GetAttribute("Blue") or 0, mode()
		if id == "flag" then return string.format("Красные %d%%, Синие %d%%", r, b) end
		return (id == "base" and "У баз осталось: Красные " or "Красные ") .. Goods.num(r) .. ", Синие " .. Goods.num(b)
	end
	local was
	local function change()
		local p = workspace:GetAttribute("Phase")
		if p == was then return end
		local mine = me:GetAttribute("Side")
		local art = mine == "red" and "banner_r" or "banner_b"
		if mine and p == "fight" and was == "count" then say("Бой начался", goal(), art, 4.5) end
		if mine and p == "end" then
			local w = workspace:GetAttribute("Won")
			say(w == "none" and "Ничья" or w == mine and "Победа" or "Поражение", result(), w == mine and art or "banner_n", 8)
		end
		if p == "idle" then midAt = 0 end
		was = p
	end
	workspace:GetAttributeChangedSignal("Phase"):Connect(function() task.defer(change) end) was = workspace:GetAttribute("Phase")
	local function count(side: string): number local n = 0 for _, p in Players:GetPlayers() do if p:GetAttribute("Side") == side then n += 1 end end return n end
	local acc, last = 0, -1
	Run.Heartbeat:Connect(function(dt)
		local now = os.clock()
		if mid.Visible then sweep((now - midFrom - 0.7) / 0.9) end
		if top.Visible then local k = now % 7 shine[1](k / 0.8) shine[2]((k - 0.35) / 0.8) end
		acc += dt
		if acc < 0.1 then return end
		acc = 0
		local ch = me.Character
		local out = ch ~= nil and me:GetAttribute("Side") ~= nil and not ch:GetAttribute("Hall") and (not ch:GetAttribute("Hangar") or me:GetAttribute("Shop") == true)
		local p, t = workspace:GetAttribute("Phase"), left()
		mid.Visible = out and now < midAt
		top.Visible = out and not mid.Visible and (p == "count" or p == "fight" and t < 36000)
		if not top.Visible then return end
		local wait_ = p == "count"
		tw.Visible = wait_
		tt.Position = UDim2.fromOffset(196, wait_ and 35 or 27)
		tt.Text = clock(t)
		tt.TextColor3 = wait_ and C.amber or t < 60 and C.red or C.bone
		if t < 10 and math.ceil(t) ~= last then last = math.ceil(t) Ui.pop(tt, 1.25) end
		local r, b = workspace:GetAttribute("Red") or 0, workspace:GetAttribute("Blue") or 0
		if wait_ then r, b = count("red"), count("blue") end
		local m = math.max(wait_ and 25 or workspace:GetAttribute("Full") or 10, 1) -- полоска: до боя сколько мест занято, в бою сколько осталось до победы
		local id = not wait_ and mode() or nil
		red(r, r / m, id) blue(b, b / m, id)
	end)
end
return Round
