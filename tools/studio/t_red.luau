local P=require(game.ReplicatedStorage.Shared.HallPlan)
local me=game.Players.LocalPlayer local q=P.rings.red
me.Character.HumanoidRootPart.CFrame=CFrame.new(P.at+Vector3.new(q[1],3.2,q[2])) task.wait(2.6)
return tostring(me:GetAttribute("Side"))
