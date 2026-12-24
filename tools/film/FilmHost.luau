-- Только для съёмки: выполняет на сервере взрывы по часам съёмочного модуля
local r = Instance.new("RemoteEvent") r.Name = "FilmAsk" r.Parent = game.ReplicatedStorage
local SS = game.ServerStorage
r.OnServerEvent:Connect(function(_, cmd, a, b, c, d)
	if cmd == "blast" then SS.MachineDev:Invoke("blast", a, b, c or 60)
	elseif cmd == "world" then SS.DevCmd:Invoke("blast", a, b, c)
	elseif cmd == "fell" then SS.DevCmd:Invoke("fell", a, b)
	elseif cmd == "nuke" then SS.MachineDev:Invoke("nuke", a, b, c) end
end)
