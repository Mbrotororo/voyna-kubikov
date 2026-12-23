-- Только в Studio: журнал ошибок без шума и проверка оружия командами (ReplicatedStorage.GunTest).
local RS = game:GetService("ReplicatedStorage")
local Dev = { order = -100 }
function Dev.start()
	if not game:GetService("RunService"):IsStudio() then return end
	local log = Instance.new("StringValue") log.Name = "Журнал" log.Parent = RS
	local function on(m, t) if (t == Enum.MessageType.MessageError or t == Enum.MessageType.MessageWarning) and not m:find("TexturePack") and not m:find("ContentId") and #log.Value < 6000 then log.Value ..= m:sub(1, 400) .. "\n" end end
	for _, l in game:GetService("LogService"):GetLogHistory() do on(l.message, l.messageType) end
	game:GetService("LogService").MessageOut:Connect(on)
	local f = Instance.new("BindableFunction") f.Name = "GunTest" f.Parent = RS
	f.OnInvoke = function(cmd, a, b, c, d)
		local Gun, View, Fx = require(script.Parent.Gun), require(script.Parent.GunView), require(script.Parent.GunFx)
		if cmd == "take" then Gun.take(a)
		elseif cmd == "press" then Gun.press(a)
		elseif cmd == "menu" then require(script.Parent.MenuSight).show(a)
		elseif cmd == "sight" then return require(script.Parent.MenuSight).test(a, b, c)
		elseif cmd == "aim" then Gun.setAim(a)
		elseif cmd == "reload" then Gun.reload()
		elseif cmd == "third" then Gun.setThird(a)
		elseif cmd == "slow" then require(RS.Shared.Guns).By[a].use = b
		elseif cmd == "ammo" then Gun.ammo[Gun.id] = a
		elseif cmd == "pose" then
			local g = require(RS.Shared.Guns).By[Gun.id]
			if not a then Gun.pose(nil) return true end
			local T = a == "reload" and g.reload or g.use or 1
			Gun.pose({ kind = a, t = b * T, T = T, frozen = true, empty = c ~= false, limb = type(c) == "string" and c or nil, next = true, var = d })
		elseif cmd == "state" then local q = Gun.state() local n = 0 for _ in Fx.bullets do n += 1 end return { id = Gun.id, ammo = Gun.ammo[Gun.id], spare = Gun.spare[Gun.id], count = Gun.count[Gun.id], act = q and q.kind, t = q and q.t / q.T, a = View.st.a, bullets = n } end
		return true
	end
end
return Dev
