-- Окно «Управление»: слева разделы, справа действия и их клавиши. Нажал на строку, нажал свою клавишу, готово.
local UIS = game:GetService("UserInputService")
local Run = game:GetService("RunService")
local me = game:GetService("Players").LocalPlayer
local Ui = require(script.Parent.Ui)
local Keys = require(script.Parent.UiKeys)
local Gun = require(script.Parent.Gun)
local Menu = { order = 72, open = false }
local C, U, C3 = Ui.C, UDim2.fromOffset, Color3.fromRGB
local W, H = 1120, 660
local ROW = 40

function Menu.start()
	local gui = Ui.gui("Управление", 30) gui.Enabled = false
	Ui.new("TextButton", gui, { Size = UDim2.fromScale(1, 1), BackgroundColor3 = C3(0, 0, 0), BackgroundTransparency = 0.4, Text = "", AutoButtonColor = false, Modal = true })
	local win = Ui.dock(gui, 0.5, 0.5, 0, 0, W, H)
	Ui.plate(win, "big", 0, 0, W, H, { button = true })
	Ui.text(win, "Управление", 58, 46, 300, 38, { max = 32, left = true, heavy = true, z = 2 })
	local note = Ui.text(win, "", 380, 50, 590, 30, { max = 21, left = true, z = 2, color = C.amber })
	local cx = Ui.plate(win, "tag", W - 104, 46, 46, 36, { button = true, ZIndex = 2 })
	Ui.text(cx, "X", 8, 6, 30, 24, { max = 20, line = 0, z = 3 })
	cx.Activated:Connect(function() Menu.show(false) end)

	local cur, wait, rows = Keys.Groups[1], nil, {}
	local again = false -- клавиша была занята, ждём другую
	local tabs = {}
	local body = Ui.box(win, 286, 98, 776, 446, { ZIndex = 2 })
	local function tip(s, bad) note.Text = Ui.up(s) note.TextColor3 = bad and C.red or C.amber end
	local function paint()
		for id, r in rows do
			local on = wait == id
			local k = Keys.get(id)
			r.t.Text = on and "?" or Ui.up(Keys.word(k))
			r.t.TextColor3 = on and C.ink or k == "" and C.red or C.bone
			Ui.set(r.b, on and "btnOn" or "btn")
			r.name.TextColor3 = on and C.amber or C.bone
		end
	end
	-- полоска чувствительности: тянуть мышью
	local pull = nil
	local function slider(g, x, y)
		Ui.text(body, "Мышь", x, y + 5, 70, 28, { max = 19, left = true, z = 3, color = C.dim })
		local b, set = Ui.bar(body, x + 78, y + 8, 200, 22, { ZIndex = 3 })
		local num = Ui.text(body, "", x + 286, y + 5, 46, 28, { max = 19, z = 3 })
		local function fresh() local v = Keys.sens(g.id) set((v - 0.2) / 2.8, C.amber) num.Text = string.format("%.1f", v) end
		fresh()
		local hit = Ui.new("TextButton", body, { Position = U(x + 70, y), Size = U(216, 38), BackgroundTransparency = 1, Text = "", ZIndex = 6 })
		local function at(px) local k = math.clamp((px - b.AbsolutePosition.X) / b.AbsoluteSize.X, 0, 1) Keys.tune(g.id .. "s", math.floor((0.2 + k * 2.8) * 10 + 0.5) / 10) fresh() end
		hit.InputBegan:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then pull = at at(i.Position.X) end end)
	end
	local function build()
		body:ClearAllChildren() rows = {} wait = nil
		for i, g in Keys.Groups do tabs[i](g == cur) end
		local per = 10
		for i, q in cur.list do
			local col, n = (i - 1) // per, (i - 1) % per
			local wide = #cur.list > per * 2 and 256 or 384
			local x, y = col * (wide + 6), n * ROW
			local f = Ui.new("TextButton", body, { Position = U(x, y), Size = U(wide, ROW - 4), BackgroundColor3 = C3(0, 0, 0), BackgroundTransparency = n % 2 == 0 and 0.74 or 0.84, BorderSizePixel = 0, Text = "", AutoButtonColor = false, ZIndex = 2 })
			local kw = wide > 300 and 124 or 96
			local name = Ui.text(f, q[2], 10, 4, wide - kw - 18, 28, { max = 18, left = true, z = 3 })
			local b = Ui.plate(f, "btn", wide - kw - 2, 1, kw, 34, { ZIndex = 3 })
			local t = Ui.text(b, "", kw * 0.12, 5, kw * 0.76, 24, { max = 18, z = 4, heavy = true })
			rows[q[1]] = { b = b, t = t, name = name }
			f.Activated:Connect(function() if wait then return end wait = q[1] tip("Нажми клавишу или кнопку мыши. Back: убрать") paint() end)
			f.MouseEnter:Connect(function() f.BackgroundColor3 = C3(70, 78, 52) end)
			f.MouseLeave:Connect(function() f.BackgroundColor3 = C3(0, 0, 0) end)
		end
		if cur.mouse then
			slider(cur, 0, 408)
			if cur.flip then
				local _, _, set
				_, _, set = Ui.button(body, "Мышь наоборот", 384, 406, 230, 38, function() Keys.tune(cur.id .. "f", Keys.flip(cur.id) == 1 and 1 or 0) set(Keys.flip(cur.id) == -1) end, Keys.flip(cur.id) == -1)
				for _, z in body:GetChildren() do if z:IsA("ImageButton") then z.ZIndex = 3 z:FindFirstChildOfClass("TextLabel").ZIndex = 4 end end
			end
		end
		tip("") paint()
	end
	for i, g in Keys.Groups do local _, _, set = Ui.button(win, g.name, 54, 102 + (i - 1) * 50, 214, 45, function() cur = g build() end) tabs[i] = set end
	Ui.button(win, "Сбросить раздел", 286, 560, 250, 45, function() Keys.reset(cur) build() end)
	Ui.button(win, "Готово", 812, 560, 250, 45, function() Menu.show(false) end, true)

	local freshAt = 0
	UIS.InputBegan:Connect(function(i, gp)
		local n = Keys.name(i)
		if Menu.open and wait then
			if i.UserInputType == Enum.UserInputType.Touch or i.UserInputType == Enum.UserInputType.MouseMovement or n == "Unknown" then return end
			local id, was = wait, again
			wait, again = nil, false
			-- после отказа щелчок мышью снова работает как щелчок: можно выбрать другую строку или закрыть окно
			if was and n == "MouseButton1" then tip("") paint() return end
			freshAt = os.clock()
			if n == "Escape" then tip("") paint() return end
			local ok, word = Keys.bind(id, n == "Backspace" and "" or n)
			if not ok then tip(word, true) wait, again = id, true else tip("") end -- занята: сказали чем и ждём другую
			task.defer(function() paint() end)
			return
		end
		if os.clock() - freshAt < 0.1 then return end
		if (Menu.open or not Keys.lost(i, gp)) and Keys.is(i, "keys") then Menu.show(not Menu.open) end
	end)
	UIS.InputChanged:Connect(function(i) if pull and (i.UserInputType == Enum.UserInputType.MouseMovement or i.UserInputType == Enum.UserInputType.Touch) then pull(i.Position.X) end end)
	UIS.InputEnded:Connect(function(i) if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch then pull = nil end end)
	function Menu.show(on)
		if on == Menu.open then return end
		Menu.open, Keys.open, gui.Enabled = on, on, on
		pull, wait, again = nil, nil, false
		Gun.press(false) Gun.setAim(false)
		if on then build() Ui.pop(win, 0.95) end
	end
	-- кнопка на экране бойца, под «Ангаром»
	if Ui.touch then return end
	local open = Ui.new("ScreenGui", me.PlayerGui, { Name = "Кнопка управления", ResetOnSpawn = false, DisplayOrder = 5, IgnoreGuiInset = true, ZIndexBehavior = Enum.ZIndexBehavior.Sibling })
	local ob = Ui.hang(open, 1, 0, -14, 534, 196, 44.6)
	local b = Ui.button(ob, "Управление", 0, 0, 196, 44.6, function() Menu.show(true) end)
	b:FindFirstChildOfClass("TextLabel").Size = U(120, 30) b:FindFirstChildOfClass("TextLabel").Position = U(56, 7)
	Ui.live(b, "keys", 24, 11, 22, { ZIndex = 2 })
	Run.Heartbeat:Connect(function() open.Enabled = not Menu.open and not Gun.away() end)
	Menu.test = function(cmd, a, b2) if cmd == "group" then cur = Keys.Groups[a] build() elseif cmd == "wait" then wait = a paint() elseif cmd == "bind" then local ok, w = Keys.bind(a, b2) if Menu.open then build() if w then tip(w, true) end end return ok, w end end
end
return Menu
