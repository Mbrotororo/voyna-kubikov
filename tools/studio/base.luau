-- Edit: собрать ReplicatedStorage.BaseArt (постройки баз) из номеров в src/shared/BasePlan.luau. После sync.py: ./lua.sh base.luau Edit, повторять, пока не напишет «готово».
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local c = RS.Shared.BasePlan:Clone() c.Parent = RS local D = require(c).art c:Destroy()
local N = function(x) return "rbxassetid://" .. string.format("%d", x) end
if RS:GetAttribute("BaseNew") then RS:SetAttribute("BaseNew", nil) if RS:FindFirstChild("BaseArt") then RS.BaseArt:Destroy() end end
local art = RS:FindFirstChild("BaseArt") or Instance.new("Folder") art.Name = "BaseArt" art.Parent = RS
local left, bad, n = 0, {}, 0
for name, q in D do
	n += 1
	if art:FindFirstChild(name) then continue end
	left += 1
	task.spawn(function()
		local ok, p
		for _ = 1, 4 do ok, p = pcall(AS.CreateMeshPartAsync, AS, Content.fromUri(N(q[1])), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Automatic }) if ok then break end task.wait(1) end
		if ok then
			p.Name = name p.Size = Vector3.new(q[6], q[7], q[8]) p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, name ~= "flag"
			p.Material = Enum.Material.SmoothPlastic p.CFrame = CFrame.new(q[3], q[4], q[5])
			local s = Instance.new("SurfaceAppearance") s.ColorMapContent = Content.fromUri(N(q[2])) s.Parent = p
			p.Parent = art
		else table.insert(bad, name .. " " .. tostring(p)) end
		left -= 1
	end)
end
local t = os.clock() repeat task.wait(0.1) until left == 0 or os.clock() - t > 40
return (#art:GetChildren() == n and "готово " or "ещё раз ") .. #art:GetChildren() .. " из " .. n .. " " .. table.concat(bad, "; "):sub(1, 300)
