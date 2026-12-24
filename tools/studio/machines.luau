-- Edit: собрать ReplicatedStorage.MachineArt (модели техники) из src/shared/Parts. После sync.py: ./lua.sh machines.luau Edit, повторять, пока не напишет «готово».
-- Только некоторые: атрибут MachineOnly на ReplicatedStorage (имена через пробел) соберёт их заново.
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local T0 = os.clock()
local D = {} for _, q in RS.Shared.Parts:GetChildren() do local c = q:Clone() c.Parent = RS for k, v in require(c) do D[k] = v end c:Destroy() end
-- один трак гусеницы (Links.luau): краска та же, что у ленты этой машины
for k, q in require(RS.Shared.Links:Clone()) do if D[k] then for n, t in D[k].parts do if n:match("^trkL") then D[k].parts.link = { q.mesh[1], q.mesh[2], q.mesh[3], q.mesh[4], 0, 0, 0, t[8] } break end end end end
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
-- краска: обычная картинка листа (скачивается быстро и есть всегда; SurfaceAppearance Roblox упаковывает сам и часть так и оставляет белой).
-- Для обгоревших остовов лежит тёмная SurfaceAppearance, одна на лист, в папке paint.
local paint = art:FindFirstChild("paint") or Instance.new("Folder") paint.Name = "paint" paint.Parent = art
local sets = 0
for kind, d in D do
	for _, p in art[kind]:GetChildren() do
		local s = p:GetAttribute("Sheet") local t, name = d.sheets[s], kind .. "_" .. s
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if not paint:FindFirstChild(name) then
			sets += 1
			local q = sa or Instance.new("SurfaceAppearance") if not sa then q.ColorMap = N(t[1]) end
			q.Name = name q.Color = Color3.fromRGB(58, 52, 48) q.Parent = paint sa = nil
		end
		if sa then sa:Destroy() end
		p.TextureID = t[1] ~= 0 and N(t[1]) or "" p.Material = Enum.Material.Metal p.Color = Color3.fromRGB(t[4], t[5], t[6]) p:SetAttribute("Paint", name)
	end
end
return "готово: моделей " .. all .. ", новых листов " .. sets .. ", " .. math.floor(os.clock() - T0) .. " с"
