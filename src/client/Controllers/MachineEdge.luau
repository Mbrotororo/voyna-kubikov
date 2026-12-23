-- Край карты: надпись и отсчёт. Считает сервер (Services/MachineEdge), атрибут игрока Edge: сколько секунд осталось.
local Ui = require(script.Parent.Ui)
local Edge = { order = 74 }
local me = game:GetService("Players").LocalPlayer

function Edge.start()
	local gui = Ui.gui("Край", 9)
	local dock = Ui.dock(gui, 0.5, 0, 0, 118, 430, 74)
	Ui.plate(dock, "feed", 0, 0, 430, 74)
	Ui.text(dock, "Вернись на поле боя", 26, 19, 300, 36, { max = 27, left = true, z = 2, color = Ui.C.red })
	local n = Ui.text(dock, "", 334, 17, 70, 40, { max = 34, right = true, z = 2, low = true })
	local function show()
		local v = me:GetAttribute("Edge")
		dock.Visible = v ~= nil
		if v then n.Text = v .. " с" end
	end
	me:GetAttributeChangedSignal("Edge"):Connect(show) show()
end
return Edge
