-- Лента убийств справа вверху, кнопки бойца под ней: ник, снимок оружия или техники, ник. Ники цветом стороны, своя строка с яркой рамкой.
local RS = game:GetService("ReplicatedStorage")
local Tween = game:GetService("TweenService")
local TextS = game:GetService("TextService")
local me = game:GetService("Players").LocalPlayer
local Art = require(RS.Shared.HudArt) :: any
local Ui = require(script.Parent.Ui)
local Feed = { order = 71, MAX = 5, LIVE = 7 }
local COL = { red = Color3.fromRGB(236, 92, 74), blue = Color3.fromRGB(104, 168, 244) }
local WORD = { fall = "Разбился", blood = "Истёк кровью", crew = "Погиб в машине", nuke = "Ядерная бомба", tsar = "Царь-бомба" }
local H, SIZE = 38, 18

local function wide(s: string): number
	local q = Instance.new("GetTextBoundsParams") q.Text = s q.Font = Ui.HEAVY q.Size = SIZE q.Width = 1000
	local ok, v = pcall(TextS.GetTextBoundsAsync, TextS, q)
	return math.min(ok and v.X or #s * 9, 190) + 6
end
function Feed.start()
	local gui = Ui.gui("Лента", 6)
	local box = Ui.hang(gui, 1, 0, -14, 220, 560, Feed.MAX * (H + 4))
	local list = {}
	local function row(killer, ks, with, victim, vs, head, kid, vid)
		local mine = kid == me.UserId or vid == me.UserId
		local pic = Art["f_" .. with] and "f_" .. with or nil
		local a, b = killer and wide(killer) or 0, wide(victim)
		local iw = 0
		if pic then local q = Art[pic] iw = math.clamp(24 * q[4] / q[5], 24, 92) end
		local word = not pic and (WORD[with] or "Погиб") or nil
		local ww = word and wide(word) or 0
		local pad, gap = 20, 10
		local w = pad * 2 + a + (a > 0 and gap or 0) + iw + ww + gap + b + (head and 30 or 0)
		local f = Ui.box(box, 560 - w, 0, w, H)
		-- стальная плашка тянется серединой, края с заклёпками остаются ровными
		local bg = Ui.set(Ui.new("ImageLabel", f, { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(90, 70, 910, 147), SliceScale = 0.17 }), "feed")
		if mine then bg.ImageColor3 = Color3.fromRGB(255, 226, 160) end
		Ui.box(f, 7, 9, 3, H - 18, { BackgroundColor3 = COL[ks or ""] or Ui.C.dim, BackgroundTransparency = 0, ZIndex = 2 })
		Ui.box(f, w - 10, 9, 3, H - 18, { BackgroundColor3 = COL[vs or ""] or Ui.C.dim, BackgroundTransparency = 0, ZIndex = 2 })
		local x = pad
		local function put(s, n, color) Ui.text(f, s, x, 5, n, H - 10, { max = SIZE, low = true, heavy = true, color = color, z = 3 }) x += n + gap end
		if killer then put(killer, a, COL[ks or ""] or Ui.C.bone) end
		if pic then Ui.img(f, pic, x, 6, iw, 24, { ZIndex = 3 }) x += iw + gap else put(word, ww, Ui.C.dim) end
		if head then local q = Ui.img(f, "b_head", x - 3, 7, 24, 24, { ZIndex = 3, ImageColor3 = Ui.C.red }) q.ImageRectOffset, q.ImageRectSize = q.ImageRectOffset + Vector2.new(70, 0), Vector2.new(92, 92) x += 30 end -- в голову
		put(victim, b, COL[vs or ""] or Ui.C.bone)
		table.insert(list, 1, f)
		while #list > Feed.MAX do table.remove(list):Destroy() end
		for i, q in list do Tween:Create(q, TweenInfo.new(0.15), { Position = UDim2.fromOffset(q.Position.X.Offset, (i - 1) * (H + 4)) }):Play() end
		Ui.pop(f, 0.85)
		task.delay(Feed.LIVE, function() local i = table.find(list, f) if i then table.remove(list, i) f:Destroy() for j, q in list do Tween:Create(q, TweenInfo.new(0.15), { Position = UDim2.fromOffset(q.Position.X.Offset, (j - 1) * (H + 4)) }):Play() end end end)
	end
	RS:WaitForChild("Feed").OnClientEvent:Connect(row)
	Feed.row = row
	-- в ангаре ленту не показываем
	local function see() gui.Enabled = not me:GetAttribute("Hangar") and not (me.Character and (me.Character:GetAttribute("Hangar") or me.Character:GetAttribute("Hall"))) end
	local function hook(c) c:GetAttributeChangedSignal("Hangar"):Connect(see) c:GetAttributeChangedSignal("Hall"):Connect(see) see() end
	me.CharacterAdded:Connect(hook) if me.Character then hook(me.Character) end
end
return Feed
