-- Надевает форму на бойцов: детали костюма поверх частей тела, картинки по расцветке, нашивка стороны. Себе ещё и рукава в кадр.
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local me = game:GetService("Players").LocalPlayer
local Suits = require(RS.Shared.Suits)
local Guns = require(RS.Shared.Guns)
local View = require(script.Parent.GunView)
local Gun = require(script.Parent.Gun)
local Suit = { order = 53 }
local V = Vector3.new
local TEAM = { red = Color3.fromRGB(176, 38, 34), blue = Color3.fromRGB(42, 88, 168) }
-- нашивка стороны: на какой детали, вынос наружу, высота, ширина
local PATCH = { army = { "uarm", 0.59, -0.02, 0.34 }, sniper = { "uarm", 0.62, -0.02, 0.34 }, marine = { "uarm", 0.59, -0.02, 0.34 }, jugg = { "uarm", 0.755, -0.02, 0.34 }, power = { "larm", 0.795, 0.26, 0.5 }, ohota = { "uarm", 0.735, -0.02, 0.34 }, titan = { "larm", 0.81, 0.27, 0.56 } }

function Suit.art(id: string) local a = RS:FindFirstChild("SuitArt") return a and a:FindFirstChild(id) end
-- одеть модель с обычными частями тела. local_: признак «это я, от первого лица»
function Suit.wear(m: Model, key: string, side: string?, hide: boolean?)
	local s, k = Suits.read(key)
	local art = Suit.art(s.id)
	if not art then return false end
	for limb, piece in Suits.LIMB do
		local p = m:FindFirstChild(limb)
		if not p or not p:IsA("BasePart") then continue end
		for _, d in p:GetChildren() do if d.Name == "Форма" then d:Destroy() end end
		local left = limb:sub(1, 4) == "Left"
		local t = left and art:FindFirstChild(piece .. "l") or art:FindFirstChild(piece) -- у тяжёлой брони левая сторона своя
		if (m:GetAttribute("w_" .. (Guns.Limb[limb] or "")) or 0) >= 3 then continue end -- оторванное не одеваем
		local thin = p:GetAttribute("thin") and V(1, 1, 1):Lerp(V(0, 1, 0), 1 - (Suits.SLEEVE[s.id] or Suits.ARM)) or nil -- рукава по тонкой руке
		if t then
			local c = t:Clone()
			c.Name = "Форма" c.Anchored = false
			local paint = art.Paint:FindFirstChild(t:GetAttribute("sheet") .. "_" .. k.id)
			if paint then paint:Clone().Parent = c end
			c.LocalTransparencyModifier = hide and 1 or 0
			c.CastShadow = piece ~= "foot"
			local off = t:GetAttribute("off")
			if thin then off *= thin c.Size *= thin end
			local w = Instance.new("Weld") w.Part0 = p w.Part1 = c w.C0 = CFrame.new(off) w.Parent = c
			c.CFrame = p.CFrame * w.C0
			c.Parent = p
		end
		local cover = t ~= nil and (limb ~= "Head" or Suits.SHUT[s.id] == true)
		p.Transparency = cover and 1 or 0
		if limb == "Head" then
			for _, d in p:GetDescendants() do if d:IsA("Decal") and d.Parent == p then d.Transparency = cover and 1 or 0 end end
		elseif not t and limb:find("Hand") and s.glove then p.Color = s.glove end
		local at = PATCH[s.id]
		if at and piece == at[1] and side and TEAM[side] then
			local q = Instance.new("Part") q.Name = "Форма" q.Size = V(0.035, 0.2, at[4] * (thin and thin.Z or 1)) q.Color = TEAM[side] q.Material = Enum.Material.Fabric
			q.CanCollide, q.CanQuery, q.CanTouch, q.Massless, q.CastShadow = false, false, false, true, false
			q.LocalTransparencyModifier = hide and 1 or 0
			local w = Instance.new("Weld") w.Part0 = p w.Part1 = q w.C0 = CFrame.new((left and -1 or 1) * at[2] * (thin and thin.X or 1), at[3], 0) w.Parent = q
			q.CFrame = p.CFrame * w.C0
			q.Parent = p
		end
	end
	m:SetAttribute("Worn", key)
	return true
end
-- рукава от первого лица
local function sleeves(key: string)
	local s, k = Suits.read(key)
	local L = View.look
	L.sleeve, L.pants, L.glove, L.art, L.kind = k.tone, k.tone, s.glove, Suit.art(s.fp), k.id
	View.dress(me.Character)
end
local function join(m)
	if not m:WaitForChild("Humanoid", 8) or not m:WaitForChild("RightFoot", 8) then return end
	local function put()
		local key = m:GetAttribute("Suit")
		if not key or not m.Parent then return end
		local mine = m == me.Character
		Suit.wear(m, key, m:GetAttribute("Side"), mine and not Gun.third)
		if mine then sleeves(key) end
	end
	put()
	m:GetAttributeChangedSignal("Suit"):Connect(put)
	m:GetAttributeChangedSignal("Side"):Connect(put)
	m:GetAttributeChangedSignal("Dressed"):Connect(function() task.wait() put() end)
	-- после возрождения голову и руки сервер заменяет позже формы: без этого боец оставался без каски
	local soon = false
	m.ChildAdded:Connect(function(p)
		if soon or not Suits.LIMB[p.Name] then return end
		soon = true
		task.delay(0.1, function() soon = false put() end)
	end)
end
function Suit.start()
	RS:WaitForChild("SuitArt", 10)
	CS:GetInstanceAddedSignal("Man"):Connect(join)
	for _, m in CS:GetTagged("Man") do task.spawn(join, m) end
end
return Suit
