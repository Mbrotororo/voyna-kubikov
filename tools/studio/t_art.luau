local RS=game.ReplicatedStorage local T=RS.MachineTest local o={}
local kind=workspace:GetAttribute("tk") local n=workspace:GetAttribute("tn") or 1 local dist=workspace:GetAttribute("td") or 900
RS.Machine:FireServer("leave") task.wait(1)
RS.Shop:FireServer("try",kind) task.wait(0.4) RS.Shop:FireServer("go",kind) task.wait(1.8)
local s=_G.F.st() if not s then return "не сел "..kind end
T:Invoke("sight",true) task.wait(0.3)
local a=T:Invoke("aim")
table.insert(o,"точка "..tostring(a.at).." далеко "..tostring(a.far and a.far/3.57))
T:Invoke("mapat",s.cf.Position+Vector3.new(dist*3.57,0,60))
local t0=os.clock()
repeat task.wait(0.1) a=T:Invoke("aim") until (a.off or 1)<0.02 and os.clock()-t0>1 or os.clock()-t0>12
table.insert(o,string.format("навёл за %.1f off %.3f далеко %.0f м",os.clock()-t0,a.off or -1,(a.far or 0)/3.57))
workspace:SetAttribute("aimed",true)
local at=a.at
local ev=RS.GunFx.OnClientEvent:Connect(function(l) for _,e in l do if e[1]=="boom" then local d=e[2]-at table.insert(o,string.format("%.1f взрыв в %.0f м от точки r=%s",os.clock()-t0,(d*Vector3.new(1,0,1)).Magnitude/3.57,tostring(e[3]))) end end end)
t0=os.clock()
for i=1,n do T:Invoke("fire",1) if i<n then task.wait(0.12) end end
table.insert(o,"стрелял до "..math.floor((os.clock()-t0)*10)/10 .." осталось "..tostring(_G.F.st() and _G.F.st().ammo[1][1]))
task.wait(workspace:GetAttribute("tw") or 14)
ev:Disconnect()
return kind.."\n"..table.concat(o,"\n")
