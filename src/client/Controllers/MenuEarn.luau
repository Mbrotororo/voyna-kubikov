-- Награды в бою: строчка «+130 выстрел в голову» под прицелом и плашка нового звания.
local RS = game:GetService("ReplicatedStorage")
local Tween = game:GetService("TweenService")
local Goods = require(RS.Shared.Goods) :: any
local Ui = require(script.Parent.Ui)
local Earn = { order = 72 }
local WHY = { base = "База врага", point = "Точка взята", flag = "Флаг наш", fix = "Машина починена", win = "Победа", loss = "Бой окончен", man = "Боец", head = "В голову", module = "Модуль выбит", heal = "Помощь своему", spot = "Самолёт обнаружен", spotkill = "Сбит по твоей наводке", atom = "Сбит самолёт с ядеркой" }
function Earn.start()
	local gui = Ui.gui("Награды", 7)
	local box = Ui.dock(gui, 0.5, 0.5, 0, 150, 420, 96)
	local list = {}
	local me = game:GetService("Players").LocalPlayer
	local function row(coin, why)
		-- в машине строки итога попадания стоят сразу под прицелом, награды уходят ниже
		box.Position = UDim2.new(0.5, 0, 0.5, me.Character and me.Character:GetAttribute("In") and 214 or 150)
		local f = Ui.box(box, 0, 0, 420, 30)
		local icon = Ui.img(f, "k_dog", 118, 1, 28, 28)
		local a = Ui.text(f, "+" .. Goods.num(coin), 150, 2, 66, 26, { max = 24, left = true, heavy = true, color = Ui.C.amber })
		if not WHY[why] then icon.Position += UDim2.fromOffset(44, 0) a.Position += UDim2.fromOffset(44, 0) end -- без слов: кто кого, видно в ленте
		local b = Ui.text(f, WHY[why] or "", 216, 3, 200, 24, { max = 19, left = true })
		table.insert(list, 1, f)
		if #list > 3 then table.remove(list):Destroy() end
		for i, q in list do Tween:Create(q, TweenInfo.new(0.16), { Position = UDim2.fromOffset(0, (i - 1) * 32) }):Play() end
		Ui.pop(f, 0.8)
		task.delay(2.4, function()
			for _, o in { a, b } do Tween:Create(o, TweenInfo.new(0.4), { TextTransparency = 1 }):Play() local s = o:FindFirstChildOfClass("UIStroke") if s then Tween:Create(s, TweenInfo.new(0.4), { Transparency = 1 }):Play() end end
			Tween:Create(icon, TweenInfo.new(0.4), { ImageTransparency = 1 }):Play()
			task.wait(0.45)
			local i = table.find(list, f) if i then table.remove(list, i) end
			f:Destroy()
		end)
	end
	local up = Ui.under(gui, 106, 456, 132) up.Visible = false
	Ui.plate(up, "wide", 0, 0, 456, 132)
	Ui.img(up, "k_rank", 34, 26, 80, 80, { ZIndex = 2 })
	Ui.text(up, "Новое звание", 126, 28, 296, 26, { max = 20, left = true, color = Ui.C.dim, z = 2 })
	local name = Ui.text(up, "", 126, 54, 296, 44, { max = 36, left = true, heavy = true, color = Ui.C.amber, z = 2 })
	local seen = 0
	RS:WaitForChild("Shop").OnClientEvent:Connect(function(what, coin, _, why, rank)
		if what ~= "earn" then return end
		row(coin, why)
		if rank then
			seen += 1 local n = seen
			name.Text = Ui.up(Goods.Ranks[rank][2]) up.Visible = true Ui.pop(up, 0.8)
			task.delay(4.5, function() if n == seen then up.Visible = false end end)
		end
	end)
end
return Earn
