local t=os.clock() repeat task.wait(0.2) until workspace:GetAttribute("hangar") or os.clock()-t>25
task.wait(2)
local c=game.Players.LocalPlayer.Character
return tostring(c and c:GetAttribute("Hall")).." "..tostring(c and c.HumanoidRootPart.Position).." зал "..tostring(workspace:FindFirstChild("Зал выбора")~=nil).." "..tostring(workspace.CurrentCamera.CFrame.Position)
