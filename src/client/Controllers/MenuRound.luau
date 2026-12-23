-- Ход боя на экране: отсчёт до начала, счёт и время боя, итог. И табло в начальной комнате над окном (HallPlan.clock). Считает сервер (LobbyRound).
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Ui = require(script.Parent.Ui)
local Round = { order = 75 }
local me = Players.LocalPlayer
local C, C3 = Ui.C, Color3.fromRGB
local RED, BLUE = C3(236, 92, 74), C3(104, 168, 244)

local function left(): number return math.max(0, (workspace:GetAttribute("PhaseAt") or 0) - workspace:GetServerTimeNow()) end
local function clock(s: number): string s = math.ceil(s) return string.format("%d:%02d", s // 60, s % 60) end
-- табло в комнате: слева слова, справа время. g: SurfaceGui 632 на 140
function Round.board(g: Instance)
	local word = Ui.text(g, "", 34, 34, 330, 72, { max = 60, left = true, heavy = true, color = C.bone, line = 0 })
	local time_ = Ui.text(g, "", 372, 10, 230, 120, { max = 112, right = true, heavy = true, color = C.amber, line = 0 })
	local wide = Ui.text(g, "", 24, 28, 584, 84, { max = 66, heavy = true, color = C.amber, line = 0 })
	return function()
		local p = workspace:GetAttribute("Phase")
		local t = left()
		local on = (p == "count" or p == "fight") and t < 36000
		wide.Text = on and "" or p == "end" and "БОЙ ОКОНЧЕН" or p == "fight" and "ИДЁТ БОЙ" or "ЖДЁМ ИГРОКОВ"
		word.Text = on and (p == "count" and "ДО БОЯ" or "ИДЁТ БОЙ") or ""
		time_.Text = on and clock(t) or ""
		time_.TextColor3 = p == "count" and t < 10 and (t % 1 > 0.5 and C.red or C.amber) or C.amber
	end
end
function Round.start()
	local gui = Ui.gui("Ход боя", 8)
	-- до боя: сколько осталось и сколько людей собралось
	local wait_ = Ui.dock(gui, 0.5, 0, 0, 14, 400, 84)
	Ui.plate(wait_, "feed", 0, 0, 400, 84)
	Ui.text(wait_, "До боя", 28, 15, 150, 30, { max = 26, left = true, heavy = true, z = 2 })
	local wt = Ui.text(wait_, "", 222, 10, 150, 42, { max = 38, right = true, heavy = true, z = 2, color = C.amber, low = true })
	local wr = Ui.text(wait_, "", 28, 49, 170, 22, { max = 18, left = true, z = 2, color = RED, low = true })
	local wb = Ui.text(wait_, "", 202, 49, 170, 22, { max = 18, right = true, z = 2, color = BLUE, low = true })
	-- бой: счёт и время
	local top = Ui.dock(gui, 0.5, 0, 0, 10, 330, 46)
	Ui.plate(top, "feed", 0, 0, 330, 46)
	local tr = Ui.text(top, "", 24, 7, 80, 32, { max = 27, left = true, heavy = true, z = 2, color = RED, low = true })
	local tt = Ui.text(top, "", 110, 8, 110, 30, { max = 24, z = 2, low = true })
	local tb = Ui.text(top, "", 226, 7, 80, 32, { max = 27, right = true, heavy = true, z = 2, color = BLUE, low = true })
	-- середина экрана: бой начался, кто победил
	local mid = Ui.dock(gui, 0.5, 0, 0, 150, 560, 120)
	Ui.plate(mid, "feed", 0, 0, 560, 120)
	local mt = Ui.text(mid, "", 34, 20, 492, 48, { max = 42, heavy = true, z = 2 })
	local ms = Ui.text(mid, "", 34, 70, 492, 28, { max = 22, z = 2, color = C.dim, low = true })
	mid.Visible = false
	local midAt = -99
	local function say(a: string, b: string, col: Color3?, sec: number) mt.Text, ms.Text, mt.TextColor3 = Ui.up(a), b, col or C.bone midAt = os.clock() + sec mid.Visible = true Ui.pop(mid, 0.85) end
	local was
	local function change()
		local p = workspace:GetAttribute("Phase")
		if p == was then return end
		local mine = me:GetAttribute("Side")
		if mine and p == "fight" and was == "count" then say("Бой начался", mine == "red" and "Ты за Красных" or "Ты за Синих", mine == "red" and RED or BLUE, 3.5) end
		if mine and p == "end" then
			local w = workspace:GetAttribute("Won")
			say(w == "none" and "Ничья" or w == mine and "Победа" or "Поражение", string.format("Красные %d, Синие %d", workspace:GetAttribute("Red") or 0, workspace:GetAttribute("Blue") or 0), w == "none" and C.bone or w == mine and C.amber or C.red, 60)
		end
		if p == "idle" then midAt = 0 end
		was = p
	end
	workspace:GetAttributeChangedSignal("Phase"):Connect(function() task.defer(change) end) was = workspace:GetAttribute("Phase")
	local function count(side: string): number local n = 0 for _, p in Players:GetPlayers() do if p:GetAttribute("Side") == side then n += 1 end end return n end
	local acc = 0
	Run.Heartbeat:Connect(function(dt)
		acc += dt
		if acc < 0.1 then return end
		acc = 0
		local ch = me.Character
		local out = ch ~= nil and me:GetAttribute("Side") ~= nil and not ch:GetAttribute("Hall") and not ch:GetAttribute("Hangar")
		local p, t = workspace:GetAttribute("Phase"), left()
		wait_.Visible = out and p == "count"
		top.Visible = out and p == "fight" and t < 36000
		mid.Visible = out and os.clock() < midAt
		if wait_.Visible then wt.Text = clock(t) wr.Text = "Красные " .. count("red") wb.Text = "Синие " .. count("blue") end
		if top.Visible then tr.Text, tb.Text, tt.Text = tostring(workspace:GetAttribute("Red") or 0), tostring(workspace:GetAttribute("Blue") or 0), clock(t) tt.TextColor3 = t < 60 and C.red or C.bone end
	end)
end
return Round
