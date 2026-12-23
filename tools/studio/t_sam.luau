local RS=game.ReplicatedStorage local T=RS.MachineTest local o={}
local id=workspace:GetAttribute("en") local g=workspace:GetAttribute("tg") local kind=workspace:GetAttribute("tk")
RS.Machine:FireServer("leave") task.wait(1)
RS.Shop:FireServer("try",kind) task.wait(0.4) RS.Shop:FireServer("go",kind) task.wait(1.8)
local function mods() local e=T:Invoke("all")[tostring(id)] if not e then return "нет" end local r={} for k,v in e.mods do table.insert(r,k..math.floor(v)) end return (e.dead and "СБИТ " or "")..table.concat(r," ") end
local ev=RS.Machine.OnClientEvent:Connect(function(k,a,b,c) if k=="result" then task.wait(0.15) table.insert(o,string.format("%.1f попал %s | %s",os.clock()%100,tostring(a),mods())) elseif k=="decoy" then table.insert(o,"ловушка") end end)
local t0=os.clock() local last=0
while os.clock()-t0<30 do
 local e=T:Invoke("all")[tostring(id)]
 if not e or e.dead then table.insert(o,"конец: "..mods()) break end
 T:Invoke("at",e.cf.Position+Vector3.new(0,4,0))
 local a=T:Invoke("aim")
 if a.lock and a.lock.on and os.clock()-last>5 then last=os.clock() local b=_G.F.st().ammo[g][1] T:Invoke("fire",g) table.insert(o,string.format("%.1f пуск %d -> %d до цели %d м",last%100,b,_G.F.st().ammo[g][1],(e.cf.Position-_G.F.st().cf.Position).Magnitude/3.57)) end
 task.wait()
end
ev:Disconnect()
return kind.."\n"..table.concat(o,"\n")
