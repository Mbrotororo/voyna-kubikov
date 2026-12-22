-- Сохранение игрока: покупки, свой прицел, потом прокачка. Профиль это таблица Profile.of(игрок). Не загрузился: играем, но поверх ничего не пишем.
local Players = game:GetService("Players")
local DS = game:GetService("DataStoreService")
local Run = game:GetService("RunService")
local Profile = { order = 5 }
local data: { [Player]: any } = {}
local good: { [Player]: boolean } = {}
local ready = Instance.new("BindableEvent")
Profile.Ready = ready.Event -- (игрок). Профиль брать через Profile.of: события Roblox отдают копию таблицы
local store = nil

function Profile.of(p: Player): any return data[p] end
function Profile.save(p: Player): boolean
	local d = data[p]
	if not d or not good[p] or not store then return false end
	local ok, e = pcall(function() store:UpdateAsync("u" .. p.UserId, function() return d end) end)
	if not ok then warn("[Profile] не сохранилось: " .. tostring(e)) end
	return ok
end
local function load(p: Player)
	local d = nil
	if store then
		for i = 1, 4 do
			local ok, r = pcall(function() return store:GetAsync("u" .. p.UserId) end)
			if ok then d = r good[p] = true break end
			task.wait(i * 1.5)
		end
	end
	if not p.Parent then good[p] = nil return end
	d = type(d) == "table" and d or {}
	d.own = d.own or {}
	data[p] = d
	ready:Fire(p)
end
function Profile.start()
	local ok, s = pcall(function() return DS:GetDataStore("players_v1") end)
	store = ok and game.GameId ~= 0 and s or nil -- место с компьютера без номера игры: хранить негде
	Players.PlayerAdded:Connect(load)
	for _, p in Players:GetPlayers() do task.spawn(load, p) end
	Players.PlayerRemoving:Connect(function(p) Profile.save(p) data[p] = nil good[p] = nil end)
	task.spawn(function() while true do task.wait(150) for _, p in Players:GetPlayers() do Profile.save(p) task.wait(0.5) end end end)
	if not Run:IsStudio() then
		game:BindToClose(function()
			local n = 0
			for _, p in Players:GetPlayers() do n += 1 task.spawn(function() Profile.save(p) n -= 1 end) end
			local t = os.clock() while n > 0 and os.clock() - t < 25 do task.wait(0.1) end
		end)
	end
end
return Profile
