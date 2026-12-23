--!strict
-- Краска техники. Модели и картинки скачиваются заранее, пока идёт загрузка. Если машина понадобилась раньше, она стоит в своём среднем цвете, а не белая,
-- и получает картинку сразу, как та скачалась.
local RS, CP = game:GetService("ReplicatedStorage"), game:GetService("ContentProvider")
local Guns = (require(RS.Shared.GunParts) :: any).guns
local Paint = { order = 5 }
local warm: { [string]: boolean } = {}
local busy: { [string]: boolean } = {}
local wait_: { [string]: { any } } = {}

function Paint.load(kind: string)
	while busy[kind] do task.wait(0.05) end
	if warm[kind] then return end
	busy[kind] = true
	local art = (RS :: any).MachineArt:FindFirstChild(kind)
	if art then pcall(function() CP:PreloadAsync(art:GetChildren()) end) end
	warm[kind] = true busy[kind] = nil
	for _, q in wait_[kind] or {} do if q[1].Parent then q[1].TextureID = q[2] end end
	wait_[kind] = nil
end

-- p: только что скопированная часть машины
function Paint.on(p: MeshPart, kind: string)
	if warm[kind] or p.TextureID == "" then return end
	local l = wait_[kind]
	if not l then l = {} wait_[kind] = l task.spawn(Paint.load, kind) end
	table.insert(l, { p, p.TextureID }) p.TextureID = ""
end

-- обгорела
function Paint.burn(p: MeshPart)
	local s = (RS :: any).MachineArt:FindFirstChild("paint") s = s and s:FindFirstChild(p:GetAttribute("Paint") or "")
	if s then s:Clone().Parent = p else p.TextureID = "" p.Color = Color3.fromRGB(40, 36, 34) end
end

-- вдали и на стене: обычная картинка вместо сложной краски, она не бывает белой
function Paint.flat(p: BasePart, gun: string)
	local s, g = p:FindFirstChildOfClass("SurfaceAppearance"), Guns[gun]
	if not s or not g or not p:IsA("MeshPart") then return end
	p.TextureID = "rbxassetid://" .. string.format("%d", g.tex[1]) p.Material = Enum.Material.Metal p.Color = Color3.fromRGB(g.avg[1], g.avg[2], g.avg[3]) s:Destroy()
end

local function all()
	-- сначала экран загрузки прогревает оружие, техника следом: вместе они только мешают друг другу
	local t = os.clock() while not workspace:GetAttribute("loaded") and os.clock() - t < 30 do task.wait(0.05) end
	local art = RS:WaitForChild("MachineArt", 20)
	if not art then return end
	local list = {}
	for _, f in art:GetChildren() do if f.Name ~= "paint" and f.Name ~= "jet" and f.Name ~= "arms" then table.insert(list, f.Name) end end
	table.sort(list)
	Paint.load("jet") Paint.load("arms")
	local left = 4
	for _ = 1, 4 do task.spawn(function() while #list > 0 do Paint.load(table.remove(list, 1) :: string) end left -= 1 end) end
	while left > 0 do task.wait(0.1) end
	workspace:SetAttribute("painted", true)
end
function Paint.start() task.spawn(all) end -- запуск никого не ждёт: экран загрузки сам ждёт, пока запустятся все
return Paint
