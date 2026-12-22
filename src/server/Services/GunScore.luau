-- Кто кого убил и чем. Лента справа вверху (событие Feed) и счёт бойца: убийства, смерти, серия, рекорды, лучшее оружие, время по режимам.
-- Счёт лежит в профиле (Profile.of(игрок).st) и виден всем в признаке игрока st (строка JSON), его рисует вкладка «Профиль».
-- Режимам боя: Score.win(игрок) после победы, Score.round() в начале боя, название режима в признаке workspace "Mode".
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local Http = game:GetService("HttpService")
local Players = game:GetService("Players")
local Profile = require(script.Parent.Profile)
local Score = { order = 21, MEMORY = 40 } -- MEMORY: сколько секунд помним, кто ранил
local ev = Instance.new("RemoteEvent") ev.Name = "Feed" ev.Parent = RS
local last: { [Model]: any } = {}
local now: { [Player]: any } = {} -- счёт этого боя
local player = function(m) return m and Players:GetPlayerFromCharacter(m) end
local function name(m: Model): string local p = player(m) return p and p.DisplayName or m:GetAttribute("Nick") or m.Name end

local function stat(p: Player): any?
	local d = Profile.of(p)
	if not d then return nil end
	d.st = d.st or {}
	local s = d.st
	for _, k in { "k", "d", "head", "win", "mk", "mach", "best", "run", "sec" } do s[k] = s[k] or 0 end
	s.w = s.w or {} s.t = s.t or {}
	return s
end
Score.of = stat
local dirty: { [Player]: boolean } = {}
local function show(p: Player) dirty[p] = true end

-- запомнить обидчика. with: id оружия или техники, либо "fall", "blood"
function Score.mark(m: Model, by: Model?, with: string?, head: boolean?)
	if by == m and with ~= "fall" then local w = last[m] if w and w.by and w.by ~= m and os.clock() - w.t < 8 then return end end
	last[m] = { by = by, with = with, head = head, t = os.clock(), car = by and by:GetAttribute("In") ~= nil }
end
local function side(m: Model?) return m and m:GetAttribute("Side") or nil end
local function died(m: Model)
	local w = last[m] last[m] = nil
	local by = w and os.clock() - w.t < Score.MEMORY and w.by or nil
	if by and not by.Parent then by = nil end
	local kp, vp = by and by ~= m and player(by) or nil, player(m)
	local killer = by and by ~= m and by or nil
	ev:FireAllClients(killer and name(killer) or nil, side(killer), w and w.with or "blood", name(m), side(m), w and w.head or false, kp and kp.UserId or 0, vp and vp.UserId or 0)
	if vp then
		local s, n = stat(vp), now[vp]
		if s then s.d += 1 show(vp) end
		if n then n.run = 0 end
	end
	if kp and (not side(m) or side(m) ~= side(killer)) then
		local s, n = stat(kp), now[kp]
		if s and n then
			n.k += 1 n.run += 1
			s.k += 1 s.best = math.max(s.best, n.k) s.run = math.max(s.run, n.run)
			if w.head then s.head += 1 end
			if w.car then s.mk += 1 end
			if w.with then s.w[w.with] = (s.w[w.with] or 0) + 1 end
			show(kp)
		end
	end
end
-- подбита машина: отдельная строка в ленте
function Score.machine(kind: string, title: string, mside: string?, by: Model?, with: string?)
	local kp = player(by)
	ev:FireAllClients(by and name(by) or nil, side(by), with or "blood", title, mside, false, kp and kp.UserId or 0, 0, kind)
	local s = kp and mside ~= side(by) and stat(kp)
	if s then s.mach += 1 show(kp) end
end
function Score.win(p: Player) local s = stat(p) if s then s.win += 1 show(p) end end
function Score.round() for _, n in now do n.k = 0 n.run = 0 end end

function Score.start()
	require(script.Parent.GunHealth).mark = Score.mark
	local function man(m: Model)
		local h = m:FindFirstChildOfClass("Humanoid") or m:WaitForChild("Humanoid", 5)
		if not h then return end
		local gone = false
		h.Died:Connect(function() if not gone then gone = true died(m) end end)
		m.Destroying:Once(function() last[m] = nil end)
	end
	for _, m in CS:GetTagged("Man") do task.spawn(man, m) end
	CS:GetInstanceAddedSignal("Man"):Connect(man)
	local function add(p: Player) now[p] = { k = 0, run = 0 } if Profile.of(p) then stat(p) show(p) end end
	Players.PlayerAdded:Connect(add) for _, p in Players:GetPlayers() do add(p) end
	Profile.Ready:Connect(function(p) stat(p) show(p) end)
	Players.PlayerRemoving:Connect(function(p) now[p] = nil dirty[p] = nil end)
	task.spawn(function()
		local t = 0
		while true do
			task.wait(1) t += 1
			if t % 15 == 0 then
				local mode = workspace:GetAttribute("Mode") or "Полигон"
				for p in now do local s = stat(p) if s then s.sec += 15 s.t[mode] = (s.t[mode] or 0) + 15 if t % 60 == 0 then dirty[p] = true end end end
			end
			for p in dirty do local s = p.Parent and stat(p) if s then p:SetAttribute("st", Http:JSONEncode(s)) end end
			table.clear(dirty)
		end
	end)
end
return Score
