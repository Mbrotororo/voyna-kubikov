-- Edit: собрать ReplicatedStorage.HangarArt из номеров в src/shared/HangarParts.luau. После sync.py: ./lua.sh hangar.luau Edit, повторять, пока не напишет «готово».
-- Свет и тени уже нарисованы в листах, поэтому картинка светится сама (EmissiveMask), лампы ангару не нужны.
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local c = RS.Shared.HangarParts:Clone() c.Parent = RS local D = require(c) c:Destroy()
local N = function(x) return "rbxassetid://" .. string.format("%d", x) end
if RS:GetAttribute("HangarNew") then RS:SetAttribute("HangarNew", nil) if RS:FindFirstChild("HangarArt") then RS.HangarArt:Destroy() end end
local art = RS:FindFirstChild("HangarArt") or Instance.new("Folder") art.Name = "HangarArt" art.Parent = RS
local left, bad, n = 0, {}, 0
for name, q in D do
	n += 1
	if art:FindFirstChild(name) then continue end
	left += 1
	task.spawn(function()
		local ok, p
		for _ = 1, 4 do ok, p = pcall(AS.CreateMeshPartAsync, AS, Content.fromUri(N(q[1])), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise }) if ok then break end task.wait(1) end
		if ok then
			p.Name = name p.Size = Vector3.new(q[6], q[7], q[8]) p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.Material = Enum.Material.SmoothPlastic p.Color = Color3.new() p.CFrame = CFrame.new(q[3], q[4], q[5]) * CFrame.Angles(0, math.pi, 0)
			p:SetAttribute("sheet", q[2]) p.Parent = art
		else table.insert(bad, name .. " " .. tostring(p)) end
		left -= 1
	end)
end
local t = os.clock() repeat task.wait(0.1) until left == 0 or os.clock() - t > 40
return (#art:GetChildren() == n and "готово " or "ещё раз ") .. #art:GetChildren() .. " из " .. n .. " " .. table.concat(bad, "; "):sub(1, 300)
