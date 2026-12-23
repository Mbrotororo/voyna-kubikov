-- вражеский самолёт летает кругом над точкой впереди базы. Прежние убираются
local dev=game.ServerStorage.MachineDev
local old=workspace:GetAttribute("en") if old then workspace:SetAttribute("en",nil) task.wait(0.2) dev:Invoke("kill",old,"crew") end
local c=Vector3.new(workspace:GetAttribute("ex") or -6300,workspace:GetAttribute("ey") or 260,-90)
local id=dev:Invoke("spawn","su25",CFrame.new(c),"blue") workspace:SetAttribute("en",id)
task.spawn(function() local t0=os.clock() while os.clock()-t0<240 and workspace:GetAttribute("en")==id do local a=(os.clock()-t0)*0.35 local p=c+Vector3.new(math.cos(a)*350,0,math.sin(a)*350) local st=dev:Invoke("state",id) if not st or st.dead then break end dev:Invoke("move",id,CFrame.lookAlong(p,Vector3.new(-math.sin(a),0,math.cos(a)))) task.wait(0.05) end end)
return id
