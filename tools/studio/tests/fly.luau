-- полёт без Studio: разбег, взлёт, разворот на 180, посадка; вертолёт: взлёт, ход, посадка
local RS = game:GetService("ReplicatedStorage")
local Fly = require(RS.Shared.Fly)
local Air = require(RS.Shared.Air)
local function ground() return 0 end
local function run(id, dt)
	local c for _, q in Air.List do if q.id == id then c = q end end
	local s = Fly.new(CFrame.new(0, 0, 0), 0, true)
	local i = { want = Vector3.new(0, 0.25, -1).Unit, thr = 1, roll = 0, up = 0, engine = 1, wl = true, wr = true, tail = true, height = ground }
	local t, took = 0, nil
	while t < 12 do local e = Fly.plane(s, c, i, dt) t += dt if e == "up" then took = string.format("отрыв %.1f с, %.0f стадов", t, -s.cf.Z) end if e == "crash" then return id .. " разбился на взлёте " .. t end end
	local y1, v1 = s.cf.Y, s.v
	i.want = Vector3.new(0, 0, 1) local t2 = 0
	while t2 < 20 and s.cf.LookVector:Dot(i.want) < 0.98 do Fly.plane(s, c, i, dt) t2 += dt end
	local r = s.cf.RightVector.Y
	for _ = 1, 3 / dt do Fly.plane(s, c, i, dt) end
	print(id, took, string.format("через 12 с высота %.0f скорость %.0f км/ч, разворот %.1f с, высота после %.0f, крен после выравнивания %.2f, макс %.0f км/ч", y1, v1 * Fly.KMH, t2, s.cf.Y, s.cf.RightVector.Y, s.v * Fly.KMH))
	-- посадка: спуск с убранной тягой
	s = Fly.new(CFrame.new(0, 60, 0), c.stall / Fly.KMH * 1.45, false) s.thr = 0.25
	i.want = Vector3.new(0, -0.13, -1).Unit i.thr = 0 local e local t3 = 0
	while t3 < 20 and not e do e = Fly.plane(s, c, i, dt) t3 += dt if s.cf.Y < 9 then i.want = Vector3.new(0, 0.02, -1).Unit i.thr = -1 end end
	print("  посадка", e, string.format("%.1f с, скорость %.0f км/ч", t3, s.v * Fly.KMH))
end
for _, id in { "mig21", "su25", "su27", "su57", "tu160", "b2" } do run(id, 1 / 30) end
local c for _, q in Air.List do if q.id == "mi24" then c = q end end
local s = Fly.new(CFrame.new(0, 0, 0), 0, true)
local i = { want = Vector3.new(0, 0, -1), thr = 0, roll = 0, up = 1, engine = 1, wl = true, wr = true, tail = true, height = ground }
for _ = 1, 150 do Fly.heli(s, c, i, 1 / 30) end print("ми24 через 5 с высота", s.cf.Y)
i.up = 0 i.thr = 1 for _ = 1, 210 do Fly.heli(s, c, i, 1 / 30) end print("ход", s.v * Fly.KMH, "высота", s.cf.Y, "наклон", s.tp)
i.thr = 0 i.up = -1 local e for _ = 1, 400 do e = Fly.heli(s, c, i, 1 / 30) if e then break end end print("посадка", e)
