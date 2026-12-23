-- Разведка: самолёт с радаром (radar в Air.luau, метры) сам находит вражескую авиацию в воздухе.
-- Найденных видит вся его сторона (рисует клиент, Controllers/MachineRadar). Разведчику платят за каждую находку и за каждого сбитого по его наводке.
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local Cat = require(RS.Shared.Catalog)
local Machine = require(script.Parent.Machine)
local Shop = require(script.Parent.Shop)
local Radar = { order = 62, TICK = 0.4, AGAIN = 90, TIP = 12 } -- AGAIN: через сколько секунд за ту же цель платят снова, TIP: сколько секунд после потери цели наводка ещё в счёт
local seen: { [any]: any } = {} -- цель -> кто нашёл, когда видел, когда платили

local function step(t: number)
	local found: { [string]: { [number]: boolean } } = {}
	for _, m in Machine.All do
		if not m.c.radar or m.dead or not m.player or m.c.air and Machine.up(m) < 12 then continue end -- самолёт ищет только в воздухе, наземная установка всегда
		for id, q in Machine.All do
			if not q.c.air or q.dead or q.side == m.side or Machine.up(q) < 12 then continue end
			if (q.cf.Position - m.cf.Position).Magnitude > m.c.radar * Cat.M * (q.c.stealth or 1) then continue end -- невидимку видно только вблизи
			local side = found[m.side] or {} found[m.side] = side
			side[id] = true
			local w = seen[q]
			if not w then w = { paid = -1e9 } seen[q] = w end
			w.p, w.ch, w.t = m.player, m.player.Character, t
			if t - w.paid > Radar.AGAIN then w.paid = t Shop.earn(m.player, "spot") end
		end
	end
	for q, w in seen do
		if q.dead then
			if q.last and q.last ~= w.ch and t - w.t < Radar.TIP and w.p.Parent then Shop.earn(w.p, "spotkill") end
			seen[q] = nil
		elseif Machine.All[q.id] ~= q then seen[q] = nil end
	end
	for _, p in Players:GetPlayers() do
		local f = found[p:GetAttribute("Side") or ""]
		if not f then continue end
		local l = {} for id in f do table.insert(l, id) end
		Radar.ev:FireClient(p, l)
	end
end
function Radar.start()
	Radar.ev = Instance.new("UnreliableRemoteEvent") Radar.ev.Name = "MachineSpot" Radar.ev.Parent = RS
	task.spawn(function() while task.wait(Radar.TICK) do step(os.clock()) end end)
end
return Radar
