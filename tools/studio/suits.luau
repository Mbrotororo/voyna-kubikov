-- Edit: собрать ReplicatedStorage.SuitArt из номеров в src/shared/SuitParts.luau. После sync.py: ./lua.sh suits.luau Edit
-- Картинки Studio принимает понемногу, поэтому за один запуск делается столько, сколько успеет; повторять, пока не напишет «готово».
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local c = RS.Shared.SuitParts:Clone() c.Parent = RS local D = require(c) c:Destroy()
local U = "rbxassetid://"
local N = function(x) return U .. string.format("%d", x) end
if RS:GetAttribute("SuitNew") then RS:SetAttribute("SuitNew", nil) if RS:FindFirstChild("SuitArt") then RS.SuitArt:Destroy() end end
local art = RS:FindFirstChild("SuitArt") or Instance.new("Folder") art.Name = "SuitArt" art.Parent = RS
local bad, left = {}, 0
for id, g in D do
	if art:FindFirstChild(id) then continue end
	local m = Instance.new("Model") m.Name = id m.Parent = art
	local f = Instance.new("Folder") f.Name = "Paint" f.Parent = m
	for name, q in g.parts do
		left += 1
		task.spawn(function()
			local ok, p
			for _ = 1, 4 do ok, p = pcall(AS.CreateMeshPartAsync, AS, Content.fromUri(N(q[1])), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Automatic }) if ok then break end task.wait(1) end
			if ok then
				p.Name = name p.Size = Vector3.new(q[6], q[7], q[8])
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = true, false, false, false, true
				p.Material = Enum.Material.SmoothPlastic p.Color = Color3.fromRGB(120, 122, 112) p.CFrame = CFrame.new(0, -500, 0)
				p:SetAttribute("sheet", q[2]) p:SetAttribute("off", Vector3.new(q[3], q[4], q[5])) p.Parent = m
			else table.insert(bad, id .. "_" .. name .. " " .. tostring(p)) end
			left -= 1
		end)
	end
end
local t = os.clock() repeat task.wait(0.1) until left == 0 or os.clock() - t > 40
local fails = 0
local con = game:GetService("LogService").MessageOut:Connect(function(m) if m:find("Failed to upload TexturePack") then fails += 1 end end)
local queue = {}
for id, g in D do for s, q in g.sheets do for v, col in q.col do if not art[id].Paint:FindFirstChild(s .. "_" .. v) then table.insert(queue, { id, s, v, col, q }) end end end end
table.sort(queue, function(a, b) return a[1] .. a[2] .. a[3] < b[1] .. b[2] .. b[3] end)
local done = 0
for i = 1, #queue, 4 do
	if os.clock() - t > 62 then break end
	local was, made = fails, {}
	for k = i, math.min(i + 3, #queue) do
		local q = queue[k]
		local s = Instance.new("SurfaceAppearance") s.Name = q[2] .. "_" .. q[3]
		s.ColorMap, s.NormalMap, s.MetalnessMap, s.RoughnessMap = N(q[4]), N(q[5].nrm), N(q[5].met), N(q[5].rgh)
		-- упаковка начинается, только когда краска лежит на детали
		s.Parent = art[q[1]]:FindFirstChildWhichIsA("MeshPart") table.insert(made, { s, q[1] })
		task.wait(0.05)
	end
	task.wait(1.7)
	if fails > was then for _, x in made do x[1]:Destroy() end task.wait(9) else for _, x in made do x[1].Parent = art[x[2]].Paint done += 1 end end
end
con:Disconnect()
return (#queue - done == 0 and "готово" or "ещё раз: осталось " .. #queue - done) .. ", красок сейчас " .. done .. ", не вышло деталей " .. #bad .. " " .. table.concat(bad, "; "):sub(1, 300) .. ", отказов " .. fails
