local RS=game.ReplicatedStorage local T,G=RS.MachineTest,RS.GunTest local o={}
local cam=workspace.CurrentCamera
local gun,id=workspace:GetAttribute("gg"),workspace:GetAttribute("gt")
RS.Machine:FireServer("leave") task.wait(1.2)
G:Invoke("take",gun) task.wait(1.4) G:Invoke("aim",true)
local ev=RS.Machine.OnClientEvent:Connect(function(k,a,b) if k=="note" or k=="dead" then table.insert(o,k.." "..tostring(a).." "..tostring(b)) end end)
local function mods() local e=T:Invoke("all")[tostring(id)] if not e then return "нет" end local r={} for k,v in e.mods do if v<60 then table.insert(r,k..math.floor(v)) end end return (e.dead and "СБИТ " or "")..table.concat(r," ") end
local t0,last=os.clock(),0
G:Invoke("press",true) G:Invoke("press",false) table.insert(o,"сразу без захвата: патронов "..tostring(G:Invoke("state").ammo))
local con=game:GetService("RunService").RenderStepped:Connect(function() end)
game:GetService("RunService"):BindToRenderStep("_look",Enum.RenderPriority.Camera.Value+1,function() local e=T:Invoke("all")[tostring(id)] if e then cam.CFrame=CFrame.lookAt(cam.CFrame.Position,e.cf.Position+Vector3.new(0,4,0)) end end)
while os.clock()-t0<(workspace:GetAttribute("gw") or 16) do
 local s=G:Invoke("state")
 if os.clock()-t0>2.6 and os.clock()-last>5.5 and (s.ammo or 0)>0 then last=os.clock() G:Invoke("press",true) task.wait(0.1) G:Invoke("press",false) table.insert(o,string.format("%.1f пуск %d->%s",last-t0,s.ammo,tostring(G:Invoke("state").ammo))) task.wait(3.5) table.insert(o,"после: "..mods()) if (G:Invoke("state").ammo or 0)==0 then G:Invoke("reload") end end
 task.wait()
end
game:GetService("RunService"):UnbindFromRenderStep("_look") ev:Disconnect() con:Disconnect()
return gun.."\n"..table.concat(o,"\n")
