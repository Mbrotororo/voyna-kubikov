-- Только в Studio: проверка техники командами (ReplicatedStorage.MachineTest).
local RS = game:GetService("ReplicatedStorage")
local Dev = { order = 97 }
function Dev.start()
	if not game:GetService("RunService"):IsStudio() then return end
	local D, MW = require(script.Parent.MachineDrive), require(script.Parent.MachineWorld)
	local f = Instance.new("BindableFunction") f.Name = "MachineTest" f.Parent = RS
	f.OnInvoke = function(cmd, a, b)
		if cmd == "key" then D.key(a, b)
		elseif cmd == "keys" then local K = require(script.Parent.MenuKeys) if a == "show" then K.show(b) else return K.test(a, b[1], b[2]) end
		elseif cmd == "look" then return D.look(a, b)
		elseif cmd == "at" then local m = D.mac local f = D.sight and workspace.CurrentCamera.CFrame.Position or m.cf.Position + Vector3.new(0, m.c.kind == "tank" and 10.5 or 11.5, 0) local d = (a - f).Unit D.look(math.atan2(-d.X, -d.Z), math.asin(d.Y))
		elseif cmd == "free" then D.free = a and CFrame.lookAt(a, b) or nil
		elseif cmd == "dump" then -- все блоки машины: для съёмки иконок
			local list = {}
			for _, m in MW.All do
				if m.c.id == a and #list == 0 then
					local inv = m.cf:Inverse()
					for name, l in m.view.parts do
						for _, it in l do
							local p = it.p
							local sh = p:IsA("Part") and p.Shape.Name:sub(1, 2) or p.ClassName:sub(1, 2)
							local x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22 = (inv * p.CFrame):GetComponents()
							table.insert(list, string.format("%s %s %.3g %.3g %.3g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %.4g %s %s %g", name, sh, p.Size.X, p.Size.Y, p.Size.Z, x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22, p.Color:ToHex(), p.Material.Name, p.Transparency))
						end
					end
				end
			end
			return list
		elseif cmd == "result" then D.onResult(a, b, false) D.onResult("pen", { "engine", "trackL", "ammo" }, true) D.fixing = { t = os.clock() + 1, id = "engine", k = 0.6 }
		elseif cmd == "swap" then RS.Machine:FireServer("swap")
		elseif cmd == "sight" then D.sight = a
		elseif cmd == "cab" then require(script.Parent.MachineCab).on = a
		elseif cmd == "heat" then require(script.Parent.MachineHeat).on = a
		elseif cmd == "aim" then local A = require(script.Parent.MachineAim) return { lead = A.lead, near = A.near, at = A.at, far = D.far, off = D.off, rack = D.rack, lock = A.lock and { t = A.lock.t, on = A.lock.on, id = A.lock.id, pos = A.lock.b and A.lock.b.pos or A.lock.m.cf.Position + Vector3.new(0, A.lock.m.c.mid or 4, 0) } or nil }
		elseif cmd == "bind" then return require(script.Parent.UiKeys).bind(a, b)
		elseif cmd == "mapat" then require(script.Parent.MachineAim).at = a -- точка удара в виде сверху
		elseif cmd == "wheel" then D.wheel(a) return { D.back, D.zoom() }
		elseif cmd == "fire" then D.fire(a)
		elseif cmd == "shell" then D.shell = a
		elseif cmd == "list" then local r = {} for id, m in MW.All do r[tostring(id)] = { kind = m.kind, cf = m.cf, parts = m.view.count, driver = m.driver } end return r
		elseif cmd == "air" then -- что видит лётчик: захват, метка бомб, тревога, надпись
			local F = require(script.Parent.MachineFly)
			local l = F.lock
			local sd = {} for s, b in require(script.Parent.MachineAirFx).seeds do table.insert(sd, tostring(s) .. " цель " .. tostring(b.tg) .. " место " .. tostring(b.pos) .. " t=" .. b.t) end
			return { seeds = table.concat(sd, "; "), my = F.mac and F.mac.id, weapon = F.weapon, lock = l and { id = l.m.id, kind = l.m.kind, t = l.t, on = l.on or false, sees = l.sees, d = l.d }, mark = F.mark, threat = F.threat, warn = F.warn, say = F.say, st = F.st and { v = F.st.v, thr = F.st.thr, ground = F.st.ground, g = F.st.g, spin = F.st.spin, vel = F.st.vel }, fl = F.mac and F.mac.fl, gone = F.gone, cam = workspace.CurrentCamera.CFrame }
		elseif cmd == "all" then local r = {} for id, m in MW.All do r[tostring(id)] = { kind = m.kind, side = m.side, dead = m.dead or false, cf = m.cf, mods = m.mods, vel = m.vel } end return r
		elseif cmd == "pick" then D.pick(a)
		elseif cmd == "put" then require(script.Parent.MachineFly).back(a, b)
		elseif cmd == "use" then D.use()
		elseif cmd == "trigger" then D.trigger = a
		elseif cmd == "state" then local m = D.mac return m and { id = m.id, cf = m.cf, yaw = m.yaw, pitch = m.pitch, v = m.v, mods = m.mods, ammo = m.ammo, seat = D.seat, hold = D.hold, myaw = m.myaw, mpitch = m.mpitch, aim = D.aim, gun = D.gun, off = D.off, res = D.result } end
		return true
	end
end
return Dev
