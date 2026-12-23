--!nocheck
-- Писк в кабине, когда в тебя летит ракета: чем ближе, тем чаще и выше, у самого борта сливается в сплошной звук.
-- Звук из бесплатной библиотеки Roblox (Pro Sound Effects).
local Beep = {}
local ID, FROM, LONG = 9119144736, 0, 0.09
local pool, turn, nextT = {}, 0, 0
local function get()
	turn = turn % 3 + 1
	local s = pool[turn]
	if not s then
		s = Instance.new("Sound") s.Name = "Писк" s.SoundId = "rbxassetid://" .. ID s.Volume = 0.55 s.Parent = game:GetService("SoundService")
		pool[turn] = s
	end
	return s
end
function Beep.warm() for _ = 1, 3 do get() end game:GetService("ContentProvider"):PreloadAsync(pool) end
-- d: сколько стадов до ракеты, nil = тихо. Зовётся каждый кадр
function Beep.tick(d: number?)
	if not d then return end
	local t = os.clock()
	if t < nextT then return end
	local k = math.clamp(d / 3.57 / 1200, 0, 1) -- 1200 метров и дальше: редкий писк
	local gap = 0.075 + 0.42 * k
	nextT = t + gap
	local s = get()
	s.PlaybackSpeed = 1.45 - 0.3 * k
	s.TimePosition = FROM
	s:Play()
	Beep.n = (Beep.n or 0) + 1 Beep.gap = gap
	task.delay(math.min(gap * 0.6, LONG), function() if os.clock() >= t + 0.02 then s:Stop() end end)
end
return Beep
