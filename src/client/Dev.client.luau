--!strict
-- Только для проверки в Studio: камера для кадров. workspace атрибуты devPos, devLook (Vector3).
if not game:GetService("RunService"):IsStudio() then return end
local cam = workspace.CurrentCamera
game:GetService("RunService"):BindToRenderStep("dev", Enum.RenderPriority.Last.Value, function()
	local a, b = workspace:GetAttribute("devPos"), workspace:GetAttribute("devLook")
	if a and b then
		cam.FieldOfView = 62
		cam.CFrame = CFrame.lookAt(a, b)
		for _, m in cam:GetChildren() do if m:IsA("Model") then m:PivotTo(CFrame.new(0, -500, 0)) end end
	end
end)
-- отпечаток мира у игрока: сверяется с сервером
local f = Instance.new("BindableFunction") f.Name = "DevSum" f.Parent = game:GetService("ReplicatedStorage")
f.OnInvoke = function()
	local V = require(game.ReplicatedStorage.Shared.Vox)
	local View = require(script.Parent:WaitForChild("Controllers"):WaitForChild("VoxView")) :: any
	local r = {}
	for id, o in View.Objs do if o.changed and o.b then r[tostring(id)] = V.sum(o.b) end end
	return r
end
