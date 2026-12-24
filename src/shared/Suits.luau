--!strict
-- Форма бойцов: список костюмов и расцветок. Модели лепит tools/suits, номера в SuitParts. На бойце признак Suit = "костюм:расцветка".
-- armor: "power" держит пистолеты, автоматы и падения; "heavy" держит пистолеты и автоматы. speed множитель шага. price серебро, 0 даётся сразу.
local C = Color3.fromRGB
local FOREST, SAND, SNOW, CITY = C(82, 92, 58), C(182, 152, 108), C(214, 218, 222), C(92, 97, 104)
local S = { By = {} :: { [string]: any } }
S.List = {
	{ id = "army", name = "Пехотинец", text = "Каска, бронежилет с подсумками, наколенники", price = 0, fp = "hcamo", kinds = {
		{ id = "les", name = "Лес", tone = FOREST }, { id = "pesok", name = "Песок", tone = SAND }, { id = "sneg", name = "Снег", tone = SNOW }, { id = "gorod", name = "Город", tone = CITY } } },
	{ id = "sniper", name = "Снайпер", text = "Лохматая накидка: в траве, снегу и песке почти не видно", price = 18000, fp = "hsniper", kinds = {
		{ id = "trava", name = "Трава", tone = FOREST }, { id = "sneg", name = "Снег", tone = SNOW }, { id = "pesok", name = "Песок", tone = SAND } } },
	{ id = "marine", name = "Морпех", text = "Каска с ночными очками, маска, наушники, перчатки", price = 26000, fp = "hcamo", glove = C(44, 45, 48), kinds = {
		{ id = "more", name = "Море", tone = C(76, 92, 110) }, { id = "noch", name = "Ночь", tone = C(46, 48, 52) } } },
	{ id = "ohota", name = "Охотник", text = "Маска, сетка и плиты на одном плече. Лёгкая: бегает быстрее всех", price = 90000, fp = "hohota", speed = 1.14, kinds = {
		{ id = "stal", name = "Сталь", tone = C(104, 110, 116) }, { id = "bronza", name = "Бронза", tone = C(134, 96, 56) } } },
	{ id = "jugg", name = "Джаггернаут", text = "Пистолет и автомат не пробивают. Боится снайперки и гранатомёта, ходит медленно", price = 140000, fp = "hjugg", armor = "heavy", speed = 0.7, kinds = {
		{ id = "olive", name = "Олива", tone = C(74, 80, 58) }, { id = "pesok", name = "Песок", tone = C(168, 142, 102) } } },
	{ id = "power", name = "Силовая броня", text = "Пули автомата не берут, падения не страшны. Боится снайперки и ракет", price = 220000, fp = "hpower", armor = "power", speed = 0.85, kinds = {
		{ id = "stal", name = "Сталь", tone = C(104, 110, 112) }, { id = "les", name = "Лес", tone = C(92, 100, 72) } } },
	{ id = "titan", name = "Космическая броня", text = "Пули автомата не берут, падения не страшны. Боится винтовки М82 и ракет", price = 260000, fp = "htitan", armor = "power", speed = 0.92, kinds = {
		{ id = "noch", name = "Ночь", tone = C(62, 66, 73) }, { id = "belyi", name = "Кость", tone = C(196, 194, 186) } } },
}
-- часть тела Roblox -> деталь костюма
S.LIMB = { Head = "head", UpperTorso = "chest", LowerTorso = "belt", LeftUpperArm = "uarm", RightUpperArm = "uarm", LeftLowerArm = "larm", RightLowerArm = "larm", LeftHand = "hand", RightHand = "hand", LeftUpperLeg = "uleg", RightUpperLeg = "uleg", LeftLowerLeg = "lleg", RightLowerLeg = "lleg", LeftFoot = "foot", RightFoot = "foot" }
S.SHUT = { jugg = true, power = true, titan = true, ohota = true } -- глухой шлем: лица не видно
for _, s in S.List do S.By[s.id] = s end
-- руки тоньше, чем у Roblox (решение 1DEX1): часть тела и её суставы сужаются к плечу. Тяжёлой броне рукава сужаем меньше
S.ARM = 0.7
S.HAND = 0.54
S.SLEEVE = { jugg = 0.84, power = 0.84, titan = 0.84 } :: { [string]: number }
local ARMS = { "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand" }
function S.slim(m: Model)
	for _, n in ARMS do
		local w = n:find("Hand") and S.HAND or S.ARM
		local k = Vector3.new(w, 1, w)
		local p = m:FindFirstChild(n) :: BasePart?
		if not p or p:GetAttribute("thin") then continue end
		p:SetAttribute("thin", true)
		for _, a in p:GetChildren() do
			if a:IsA("Attachment") then a.Position *= k
			elseif a:IsA("Motor6D") then
				a.C1 = CFrame.new(a.C1.Position * k) * a.C1.Rotation
				if a.Part0 and table.find(ARMS, a.Part0.Name) then a.C0 = CFrame.new(a.C0.Position * Vector3.new(S.ARM, 1, S.ARM)) * a.C0.Rotation end
			end
		end
		p.Size *= k
	end
end
-- "army:les" -> костюм, расцветка; неизвестное превращается в первое подходящее
function S.read(key: any): (any, any)
	local a, b = "army", "les"
	if type(key) == "string" and #key < 40 then a, b = key:match("^(%l+):(%l+)$") end
	local s = S.By[a or "army"] or S.List[1]
	for _, k in s.kinds do if k.id == b then return s, k end end
	return s, s.kinds[1]
end
function S.key(key: any): string local s, k = S.read(key) return s.id .. ":" .. k.id end
-- обычная кожа остаётся как есть, зелёных, синих и серых бойцов нет
function S.skin(c: Color3): Color3
	local h, sat, v = c:ToHSV()
	if h > 0.13 and h < 0.97 or sat < 0.08 or sat > 0.8 or v < 0.16 then return Color3.fromRGB(236, 180, 142) end
	return c
end
-- из облика игрока берём только лицо и цвет кожи: блочное тело под форму, без аксессуаров и одежды
function S.bare(d: HumanoidDescription): HumanoidDescription
	local q = Instance.new("HumanoidDescription")
	q.Face = d.Face
	for _, k in { "HeadColor", "TorsoColor", "LeftArmColor", "RightArmColor", "LeftLegColor", "RightLegColor" } do (q :: any)[k] = S.skin((d :: any)[k]) end
	return q
end
return S
