-- Ходьба и прыжок бойца по клавишам из настроек. Обычное управление Roblox выключено: у него W, A, S, D и пробел поменять нельзя.
local Players = game:GetService("Players")
local Run = game:GetService("RunService")
local me = Players.LocalPlayer
local Keys = require(script.Parent.UiKeys)
local Ui = require(script.Parent.Ui)
local Walk = { order = 51 }

function Walk.start()
	if Ui.touch then return end
	task.spawn(function()
		local mod = me:WaitForChild("PlayerScripts"):WaitForChild("PlayerModule", 20)
		if not mod then return end
		(require :: any)(mod):GetControls():Disable()
		Run:BindToRenderStep("walk", Enum.RenderPriority.Input.Value + 1, function()
			local ch = me.Character
			local hum = ch and ch:FindFirstChildOfClass("Humanoid")
			if not hum or hum.Health <= 0 or ch:GetAttribute("In") then return end
			if me:GetAttribute("Shop") then me:Move(Vector3.zero, true) return end -- открыт магазин: боец стоит
			me:Move(Vector3.new(Keys.axis("g_right", "g_left"), 0, Keys.axis("g_back", "g_fwd")), true)
			if Keys.on("g_jump") then hum.Jump = true end
		end)
	end)
end
return Walk
