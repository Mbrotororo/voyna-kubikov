--!strict
-- Только для проверки из Studio: команды tools/studio/blast.sh и сверка мира.
local RS = game:GetService("ReplicatedStorage")
local World = require(script.Parent.World)
local Dev = { order = 90 }

function Dev.start()
	if game:GetService("RunService"):IsStudio() then
		local dev = Instance.new("BindableFunction") dev.Name = "DevCmd" dev.Parent = game.ServerStorage
		dev.OnInvoke = function(cmd, a, b, c)
			if cmd == "blast" then local t = os.clock() local n = World.blast(a, b, c) return n, (os.clock() - t) * 1000 end
			if cmd == "sum" then local V = require(RS.Shared.Vox) local r = {} for id, o in World.Objs do r[tostring(id)] = V.sum(o.b) end return r end
			return nil
		end
	end
end

return Dev
