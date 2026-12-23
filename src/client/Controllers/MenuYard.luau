-- Магазин в бою: вещь стоит на рулёжке своей базы, под настоящим небом карты. Ангара тут нет, игрок никуда не улетает (решение 1DEX1).
-- Устроен как MenuRoom и MenuField: at, top, light, turn, focus, key. face: куда смотрит камера, вдоль базы к середине карты.
local RS = game:GetService("ReplicatedStorage")
local Map = require(RS.Shared.Map) :: any
local Ground = require(RS.Shared.Ground)
local me = game:GetService("Players").LocalPlayer
local Yard = { at = Vector3.zero, top = 0, face = 0, real = true }
local V = Vector3.new
local Z = 78 -- сбоку от въезда на полосу: там дорога и земля неровная
local dof: DepthOfFieldEffect? = nil

local function base() return Map.Bases and Map.Bases[me:GetAttribute("Side") or "red"] end
-- на своей ли базе игрок: только тут работает магазин
function Yard.near(): boolean
	local b, c = base(), me.Character
	local r = c and c:FindFirstChild("HumanoidRootPart")
	if not b then return true end -- карта без баз
	if not r or c:GetAttribute("Hall") then return false end
	local d = r.Position - b.at
	return math.abs(d.X) < 420 and math.abs(d.Z) < 430
end
function Yard.set()
	local b = base()
	if not b then return end
	local x = b.runway.from.X
	Yard.at = V(x, Ground.height(x, Z) + 0.25, Z)
	Yard.face = b.at.X < 0 and -math.pi / 2 or math.pi / 2 -- камера за полосой, за вещью видны ангары и штаб
end
function Yard.light(on: boolean)
	if on == (dof ~= nil) then return end
	if on then
		local d = Instance.new("DepthOfFieldEffect") d.NearIntensity, d.FarIntensity = 0, 0.1 d.Parent = game:GetService("Lighting") dof = d
	else (dof :: any):Destroy() dof = nil end
end
function Yard.key() end
function Yard.focus(dist: number, r: number) if dof then dof.FocusDistance, dof.InFocusRadius = dist, r * 2 + 90 end end
function Yard.turn() end
return Yard
