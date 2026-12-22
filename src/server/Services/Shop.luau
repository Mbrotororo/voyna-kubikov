-- Покупки за робуксы: кто чем владеет (признак own_<товар> у игрока) и свой прицел (признак sight, видит и рисует его только сам игрок).
local Players = game:GetService("Players")
local MP = game:GetService("MarketplaceService")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Goods = require(RS.Shared.Goods) :: any
local Sight = require(RS.Shared.Sight)
local Profile = require(script.Parent.Profile)
local Shop = { order = 30 }

function Shop.owns(p: Player, id: string): boolean return p:GetAttribute("own_" .. id) == true end
local function give(p: Player, id: string)
	local d = Profile.of(p)
	if not d then return end
	d.own[id] = true
	p:SetAttribute("own_" .. id, true)
end
local function join(p: Player, d: any)
	for id, g in Goods do
		local has = d.own[id] == true
		if not has and g.pass > 0 then local ok, r = pcall(function() return MP:UserOwnsGamePassAsync(p.UserId, g.pass) end) has = ok and r end
		if has then give(p, id) else p:SetAttribute("own_" .. id, false) end
	end
	if d.sight and Sight.read(d.sight) then p:SetAttribute("sight", d.sight) end
	p:SetAttribute("shop", true)
end
function Shop.start()
	local ev = Instance.new("RemoteEvent") ev.Name = "Shop" ev.Parent = RS
	Profile.Ready:Connect(join)
	for _, p in Players:GetPlayers() do local d = Profile.of(p) if d then task.spawn(join, p, d) end end
	MP.PromptGamePassPurchaseFinished:Connect(function(p, pass, bought)
		if not bought then return end
		for id, g in Goods do if g.pass == pass then give(p, id) Profile.save(p) end end
	end)
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(p) last[p] = nil end)
	ev.OnServerEvent:Connect(function(p, what, a)
		if os.clock() - (last[p] or 0) < 0.4 then return end
		last[p] = os.clock()
		local d = Profile.of(p)
		if not d then return end
		if what == "try" and Run:IsStudio() and Goods[a] then give(p, a) -- только проверка в Studio
		elseif what == "sight" then
			if a == nil then d.sight = nil p:SetAttribute("sight", nil) return end -- вернуть обычный
			if Shop.owns(p, "sight") and Sight.read(a) then d.sight = a p:SetAttribute("sight", a) end
		end
	end)
end
return Shop
