-- Edit: собрать ReplicatedStorage.NukeArt (ядерный гриб: cap шляпка, stem ножка, skirt юбка) из tools/base/gribs.py.
-- ./lua.sh nuke.luau Edit, повторять, пока не напишет «готово». Жар лежит в карте свечения, силу ставит игра (Controllers/MachineNuke).
local RS, AS = game:GetService("ReplicatedStorage"), game:GetService("AssetService")
-- модель, краска, свечение, размер, высота середины над началом части
local D = {
	cap = { 85222498057456, 133793025051522, 83106790469289, 535.96, 309.25, 516.41, 20.1 },
	stem = { 133748763779556, 108282010396322, 94696317188488, 239.45, 634.13, 227.16, 308.2 },
	skirt = { 112723625564092, 75341523530129, 87323894469724, 626.45, 133.52, 636.44, 54.3 },
}
local N = function(x) return "rbxassetid://" .. string.format("%d", x) end
if RS:FindFirstChild("NukeArt") then RS.NukeArt:Destroy() end
local art = Instance.new("Folder") art.Name = "NukeArt"
local bad = {}
for name, q in D do
	local ok, p
	for _ = 1, 4 do ok, p = pcall(AS.CreateMeshPartAsync, AS, Content.fromUri(N(q[1])), { CollisionFidelity = Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise }) if ok then break end task.wait(1) end
	if not ok then table.insert(bad, name .. " " .. tostring(p)) continue end
	p.Name = name p.Size = Vector3.new(q[4], q[5], q[6]) p.CFrame = CFrame.new(0, q[7], 0)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, name ~= "skirt"
	p.Material = Enum.Material.SmoothPlastic
	local s = Instance.new("SurfaceAppearance")
	s.ColorMapContent = Content.fromUri(N(q[2])) s.EmissiveMaskContent = Content.fromUri(N(q[3])) s.EmissiveTint = Color3.fromRGB(255, 112, 28) s.EmissiveStrength = 0
	s.Parent = p p.Parent = art
end
if #bad > 0 then return "ещё раз: " .. table.concat(bad, "; "):sub(1, 300) end
art.Parent = RS
return "готово"
