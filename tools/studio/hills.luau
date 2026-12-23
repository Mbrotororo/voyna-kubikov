-- Edit: собрать ReplicatedStorage.HillsArt (горы и лес за базой в меню) из src/shared/HillsPlan.luau. После sync.py: ./lua.sh hills.luau Edit, повторять, пока не напишет «готово».
-- Закатный свет уже запечён в краске, поэтому горы немного светятся сами (EmissiveMask).
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local c = RS.Shared.HillsPlan:Clone() c.Parent = RS local D = require(c) c:Destroy()
local N = function(x) return "rbxassetid://" .. string.format("%d", x) end
if RS:GetAttribute("HillsNew") then RS:SetAttribute("HillsNew", nil) if RS:FindFirstChild("HillsArt") then RS.HillsArt:Destroy() end end
local art = RS:FindFirstChild("HillsArt") or Instance.new("Folder") art.Name = "HillsArt" art.Parent = RS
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
			p.Material = Enum.Material.SmoothPlastic p.CFrame = CFrame.new(q[3], q[4], q[5]) * CFrame.Angles(0, math.rad(q[9]), 0)
			local s = Instance.new("SurfaceAppearance") s.ColorMapContent = Content.fromUri(N(q[2])) s.RoughnessMapContent = Content.fromUri(N(115008652366685)) s.EmissiveMaskContent = Content.fromUri(N(115008652366685)) s.EmissiveStrength = name:match("^wood") and 0.35 or name:match("^near") and 0.45 or 0.7 s.Parent = p
			p.Parent = art
		else table.insert(bad, name .. " " .. tostring(p)) end
		left -= 1
	end)
end
local t = os.clock() repeat task.wait(0.1) until left == 0 or os.clock() - t > 40
return (#art:GetChildren() == n and "готово " or "ещё раз ") .. #art:GetChildren() .. " из " .. n .. " " .. table.concat(bad, "; "):sub(1, 300)
