-- Парашют: покинул самолёт или вертолёт в воздухе, купол раскрывается сам. Признак бойца Chute, снижение ведёт сам игрок (Controllers/MachineChute).
local RS = game:GetService("ReplicatedStorage")
local Run = game:GetService("RunService")
local Ground = require(RS.Shared.Ground)
local Machine = require(script.Parent.Machine)
local Chute = { order = 61 }
local V = Vector3.new
local function open(ch: Model, vel: Vector3)
	local r = ch:FindFirstChild("HumanoidRootPart") :: BasePart
	local h = ch:FindFirstChildOfClass("Humanoid")
	if not r or not h or ch:GetAttribute("Chute") then return end
	ch:SetAttribute("Chute", vel)
	task.spawn(function()
		local t = 0
		while ch.Parent and h.Health > 0 and t < 90 do
			t += task.wait(0.1)
			local p = r.Position
			if p.Y - Ground.height(p.X, p.Z) < 3.6 or t > 1.5 and h.FloorMaterial ~= Enum.Material.Air then break end
		end
		task.wait(0.15)
		ch:SetAttribute("Chute", nil)
	end)
end
function Chute.start() Machine.chute = open end
return Chute
