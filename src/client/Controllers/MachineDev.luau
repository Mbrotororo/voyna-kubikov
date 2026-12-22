-- Только в Studio: проверка техники командами (ReplicatedStorage.MachineTest).
local RS = game:GetService("ReplicatedStorage")
local Dev = { order = 97 }
function Dev.start()
	if not game:GetService("RunService"):IsStudio() then return end
	local D, MW = require(script.Parent.MachineDrive), require(script.Parent.MachineWorld)
	local f = Instance.new("BindableFunction") f.Name = "MachineTest" f.Parent = RS
	f.OnInvoke = function(cmd, a, b)
		if cmd == "key" then D.key(Enum.KeyCode[a], b)
		elseif cmd == "look" then return D.look(a, b)
		elseif cmd == "at" then local m = D.mac local f = D.sight and workspace.CurrentCamera.CFrame.Position or m.cf.Position + Vector3.new(0, m.c.kind == "tank" and 10.5 or 11.5, 0) local d = (a - f).Unit D.look(math.atan2(-d.X, -d.Z), math.asin(d.Y))
		elseif cmd == "free" then D.free = a and CFrame.lookAt(a, b) or nil
		elseif cmd == "swap" then RS.Machine:FireServer("swap")
		elseif cmd == "sight" then D.sight = a
		elseif cmd == "fire" then D.fire(a)
		elseif cmd == "shell" then D.shell = a
		elseif cmd == "list" then local r = {} for id, m in MW.All do r[tostring(id)] = { kind = m.kind, cf = m.cf, parts = m.view.count, driver = m.driver } end return r
		elseif cmd == "state" then local m = D.mac return m and { id = m.id, cf = m.cf, yaw = m.yaw, pitch = m.pitch, v = m.v, mods = m.mods, ammo = m.ammo, seat = D.seat, hold = D.hold, myaw = m.myaw, mpitch = m.mpitch, aim = D.aim, gun = D.gun, off = D.off, res = D.result } end
		return true
	end
end
return Dev
