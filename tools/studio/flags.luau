-- Edit: собрать ReplicatedStorage.FlagArt, полотнища флажков с косточками (tools/hall/cloth.py), после sync.py: ./lua.sh flags.luau Edit
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
local c = RS.Shared.HallFlags:Clone() c.Parent = RS local D = require(c) c:Destroy()
local N = function(x) return "rbxassetid://" .. string.format("%d", x) end
local art = RS:FindFirstChild("FlagArt") if art then art:Destroy() end
art = Instance.new("Folder") art.Name = "FlagArt" art.Parent = RS
local p = AS:CreateMeshPartAsync(Content.fromUri(N(D.cloth)), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise })
p.Name = "cloth" p.Size = Vector3.new(2.7, 1.8, 0.024) p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false p.Material = Enum.Material.Fabric
local was = #p:GetChildren()
if was == 0 then for i = 0, 8 do local b = Instance.new("Bone") b.Name = "w" .. i b.CFrame = CFrame.new(-1.35 + 0.3375 * i, 0.9, 0) b.Parent = p end end
p.Parent = art
return "готово, косточек с моделью " .. was .. ", всего " .. #p:GetChildren()
