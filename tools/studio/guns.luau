-- Edit: собрать ReplicatedStorage.GunArt из номеров в src/shared/GunParts.luau. Запускать после sync.py: ./lua.sh guns.luau Edit
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local c = RS.Shared.GunParts:Clone() c.Parent = RS local D = require(c) c:Destroy()
-- только одно: поставь атрибут GunOnly на ReplicatedStorage (имена моделей через пробел), остальные останутся как есть
local only = RS:GetAttribute("GunOnly") RS:SetAttribute("GunOnly", nil)
local art = RS:FindFirstChild("GunArt")
if only and art then
	local want = {} for _, id in only:split(" ") do want[id] = true if art:FindFirstChild(id) then art[id]:Destroy() end end
	for id in D.guns do if not want[id] then D.guns[id] = nil end end
else
	if art then art:Destroy() end
	art = Instance.new("Folder") art.Name = "GunArt"
end
local bad, n, left = {}, 0, 0
local U = "rbxassetid://"
for id, g in D.guns do
	local m = Instance.new("Model") m.Name = id m.Parent = art
	for name, q in g.parts do
		left += 1
		task.spawn(function()
			local ok, p
			for _ = 1, 4 do
				ok, p = pcall(AS.CreateMeshPartAsync, AS, Content.fromUri(U .. string.format("%d", q[1])), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Automatic })
				if ok then break end
				task.wait(1)
			end
			if ok then
				n += 1
				p.Name = name p.Size = Vector3.new(q[5], q[6], q[7]) p.CFrame = CFrame.new(q[2], q[3], q[4])
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = true, false, false, false, true
				p.Material = Enum.Material.SmoothPlastic p.Color = Color3.fromRGB(table.unpack(g.avg))
				p.Parent = m
			else table.insert(bad, id .. "_" .. name .. " " .. tostring(p)) end
			left -= 1
		end)
	end
end
local t = os.clock() repeat task.wait(0.1) until left == 0 or os.clock() - t > 50
art.Parent = RS
-- картинки: на каждое оружие один набор. Studio сам упаковывает его и отправляет, а это можно делать лишь несколько десятков раз в минуту,
-- поэтому делаем один SurfaceAppearance, ждём упаковку и копируем его на остальные детали
local fails = 0
local con = game:GetService("LogService").MessageOut:Connect(function(m) if m:find("Failed to upload TexturePack") then fails += 1 end end)
local one, queue = {}, {}
for id in D.guns do if art[id]:FindFirstChildWhichIsA("MeshPart") then table.insert(queue, id) end end
local function pack(id)
	local p, x = art[id]:FindFirstChildWhichIsA("MeshPart"), D.guns[id].tex
	if one[id] then one[id]:Destroy() end
	local s = Instance.new("SurfaceAppearance")
	s.ColorMap, s.NormalMap, s.MetalnessMap, s.RoughnessMap = U .. string.format("%d", x[1]), U .. string.format("%d", x[2]), U .. string.format("%d", x[3]), U .. string.format("%d", x[4])
	s.Parent = p one[id] = s
end
local t1 = os.clock()
for i = 1, #queue, 4 do
	for _ = 1, 5 do
		local was = fails
		for k = i, math.min(i + 3, #queue) do pack(queue[k]) end
		task.wait(1.6)
		if fails == was or os.clock() - t1 > 75 then break end
		fails = was
		task.wait(9)
	end
end
con:Disconnect()
for id, s in one do for _, p in art[id]:GetChildren() do if p ~= s.Parent then s:Clone().Parent = p end end end
return "деталей " .. n .. ", не вышло " .. #bad .. " " .. table.concat(bad, "; "):sub(1, 400) .. ", отказов картинок " .. fails
