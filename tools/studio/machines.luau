-- Edit: собрать ReplicatedStorage.MachineArt (модели техники) из src/shared/MachineParts.luau. После sync.py: ./lua.sh machines.luau Edit, повторять, пока не напишет «готово».
-- Только некоторые: атрибут MachineOnly на ReplicatedStorage (имена через пробел) соберёт их заново.
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local T0 = os.clock()
local c = RS.Shared.MachineParts:Clone() c.Parent = RS local D = require(c) c:Destroy()
local N = function(x) return "rbxassetid://" .. string.format("%d", x) end
local art = RS:FindFirstChild("MachineArt") or Instance.new("Folder") art.Name = "MachineArt" art.Parent = RS
local only = RS:GetAttribute("MachineOnly") RS:SetAttribute("MachineOnly", nil)
if only then for _, k in only:split(" ") do if art:FindFirstChild(k) then art[k]:Destroy() end end end
local list, all, bad, left = {}, 0, {}, 0
for kind, d in D do
	local f = art:FindFirstChild(kind) or Instance.new("Folder") f.Name = kind f.Parent = art
	for name, q in d.parts do all += 1 if not f:FindFirstChild(name) then table.insert(list, { f, name, q }) end end
end
local i = 0
local function work()
	while i < #list and os.clock() - T0 < 60 do
		i += 1
		local f, name, q = table.unpack(list[i])
		local ok, p
		for _ = 1, 3 do ok, p = pcall(AS.CreateMeshPartAsync, AS, Content.fromUri(N(q[1])), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Automatic }) if ok then break end task.wait(1) end
		if ok then
			p.Name = name p.Size = Vector3.new(q[2], q[3], q[4]) p.CFrame = CFrame.new(q[5], q[6], q[7])
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = true, false, false, false, true
			p.Material = Enum.Material.SmoothPlastic p.Color = Color3.fromRGB(110, 114, 96) p:SetAttribute("Sheet", q[8])
			p.Parent = f
		else table.insert(bad, name .. " " .. tostring(p)) end
	end
	left -= 1
end
for _ = 1, 24 do left += 1 task.spawn(work) end
repeat task.wait(0.1) until left == 0
if #bad > 0 or i < #list then return "ещё раз: моделей " .. all - #list + i - #bad .. " из " .. all .. " " .. table.concat(bad, "; "):sub(1, 300) end
-- краска: один набор на лист. Studio сам упаковывает его и отправляет, за минуту можно лишь несколько десятков, поэтому пачками
local fails = 0
local con = game:GetService("LogService").MessageOut:Connect(function(m) if m:find("Failed to upload TexturePack") then fails += 1 end end)
local queue, sets = {}, 0
for kind, d in D do
	local by = {}
	for _, p in art[kind]:GetChildren() do local s = p:GetAttribute("Sheet") by[s] = by[s] or {} table.insert(by[s], p) end
	for s, ps in by do
		sets += 1
		local done = false for _, p in ps do if p:FindFirstChildOfClass("SurfaceAppearance") then done = true end end
		if not done then table.insert(queue, { ps, d.sheets[s] })
		else local src for _, p in ps do src = src or p:FindFirstChildOfClass("SurfaceAppearance") end for _, p in ps do if not p:FindFirstChildOfClass("SurfaceAppearance") then src:Clone().Parent = p end end end
	end
end
local n = 0
for k = 1, #queue, 4 do
	if os.clock() - T0 > 85 then break end
	local was = fails
	local made = {}
	for j = k, math.min(k + 3, #queue) do
		local ps, t = queue[j][1], queue[j][2]
		local s = Instance.new("SurfaceAppearance")
		s.ColorMap = N(t[1]) if t[2] ~= 0 then s.RoughnessMap = N(t[2]) end if t[3] ~= 0 then s.NormalMap = N(t[3]) end
		s.Parent = ps[1] table.insert(made, { s, ps })
	end
	task.wait(1.6)
	if fails > was then for _, q in made do q[1]:Destroy() end break end
	for _, q in made do n += 1 for _, p in q[2] do if p ~= q[1].Parent then q[1]:Clone().Parent = p end end end
end
con:Disconnect()
return (n == #queue and "готово" or "ещё раз") .. ": моделей " .. all .. ", красок " .. sets - #queue + n .. " из " .. sets .. ", отказов " .. fails .. ", " .. math.floor(os.clock() - T0) .. " с"
