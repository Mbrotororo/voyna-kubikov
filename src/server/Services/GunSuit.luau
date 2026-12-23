-- Форма бойца: всем одинаковое блочное тело (попасть одинаково легко), своя кожа и выбранный костюм в признаке Suit.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Suits = require(RS.Shared.Suits)
local Profile = require(script.Parent.Profile)
local Suit = { order = 18 }

-- надеть на любого бойца, в том числе на бота: Suit.wear(модель, "army:les")
function Suit.wear(m: Model, key: string)
	local s, k = Suits.read(key)
	m:SetAttribute("Suit", s.id .. ":" .. k.id)
	m:SetAttribute("Armor", s.armor)
	m:SetAttribute("Speed", s.speed or 1)
end
function Suit.owns(p: Player, id: string): boolean
	local d = Profile.of(p)
	return Suits.By[id] ~= nil and (Suits.By[id].price == 0 or d ~= nil and d.own["suit_" .. id] == true)
end
-- блочное тело без формы, для ангара и ботов
function Suit.body(): Model
	local q = Instance.new("HumanoidDescription")
	local c = Color3.fromRGB(236, 180, 142)
	q.HeadColor, q.TorsoColor, q.LeftArmColor, q.RightArmColor, q.LeftLegColor, q.RightLegColor = c, c, c, c, c, c
	local m = Players:CreateHumanoidModelFromDescription(q, Enum.HumanoidRigType.R15)
	m.Humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	Suits.slim(m)
	return m
end
local skins: { [Player]: HumanoidDescription } = {}
local function skin(p: Player): HumanoidDescription -- лицо и кожа самого игрока, аксессуары снимаются
	if skins[p] then return skins[p] end
	local ok, d = pcall(function() return Players:GetHumanoidDescriptionFromUserId(math.max(p.UserId, 1)) end)
	if ok then skins[p] = Suits.bare(d) return skins[p] end
	local q, c = Instance.new("HumanoidDescription"), Color3.fromRGB(236, 180, 142)
	q.HeadColor, q.TorsoColor, q.LeftArmColor, q.RightArmColor, q.LeftLegColor, q.RightLegColor = c, c, c, c, c, c
	return q
end
local function born(p: Player, m: Model)
	local h = m:WaitForChild("Humanoid", 8)
	if not h or not m:IsDescendantOf(workspace) and not m.AncestryChanged:Wait() then return end
	local d = Profile.of(p)
	local want = d and d.suit or nil
	Suit.wear(m, want and Suit.owns(p, want:match("^%l+") or "") and want or "army:les")
	local q = skin(p)
	pcall(function() h:ApplyDescription(q) end)
	Suits.slim(m)
	m:SetAttribute("Dressed", true)
end
function Suit.start()
	pcall(function() game.StarterPlayer.LoadCharacterAppearance = false end)
	local ev = Instance.new("RemoteEvent") ev.Name = "Suit" ev.Parent = RS
	-- образец тела: в ангаре на нём показывается форма
	task.spawn(function()
		local b = Suit.body()
		b.Name = "Body" b.HumanoidRootPart.Anchored = true b.Parent = RS
	end)
	local function add(p: Player)
		p.CanLoadCharacterAppearance = false
		p.CharacterAdded:Connect(function(m) born(p, m) end)
		if p.Character then task.spawn(born, p, p.Character) end
	end
	Players.PlayerAdded:Connect(add)
	for _, p in Players:GetPlayers() do add(p) end
	Players.PlayerRemoving:Connect(function(p) skins[p] = nil end)
	local last: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(p) last[p] = nil end)
	ev.OnServerEvent:Connect(function(p, key)
		if type(key) ~= "string" or os.clock() - (last[p] or 0) < 0.25 then return end
		last[p] = os.clock()
		local d = Profile.of(p)
		local s, k = Suits.read(key)
		if not d or not (Suit.owns(p, s.id)) then return end
		d.suit = s.id .. ":" .. k.id
		p:SetAttribute("suit", d.suit)
		-- переодеться сразу можно только целым и не в бою: иначе броню надевали бы под огнём
		local m = p.Character
		local h = m and m:FindFirstChildOfClass("Humanoid")
		if h and h.Health >= h.MaxHealth and (Run:IsStudio() or not m:GetAttribute("by")) then Suit.wear(m, d.suit) end
	end)
	Profile.Ready:Connect(function(p) local d = Profile.of(p) if d then p:SetAttribute("suit", Suits.key(d.suit)) end end)
end
return Suit
