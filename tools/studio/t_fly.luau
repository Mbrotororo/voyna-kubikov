-- общее для проверок полёта: _G.F
local RS=game.ReplicatedStorage local T=RS.MachineTest local me=game.Players.LocalPlayer
local F={} _G.F=F
function F.st() return T:Invoke("state") end
function F.key(k,on) T:Invoke("key",k,on) end
function F.tap(k,d) F.key(k,true) task.wait(d or 0.12) F.key(k,false) end
function F.to(p) local s=F.st() local d=(p-s.cf.Position).Unit T:Invoke("look",math.atan2(-d.X,-d.Z),math.asin(d.Y)) end
function F.fly(p,sec,stop) local t=os.clock() while os.clock()-t<sec do local s=F.st() if not s then return "нет" end F.to(p) if stop and stop(s) then return "ok" end task.wait(0.05) end return "время" end
function F.line(n) local s=F.st() if not s then return n..": не в машине" end return string.format("%s v=%d y=%.0f pos=%.0f,%.0f нос=%.2f мод=%s",n,s.v*4,s.cf.Y,s.cf.X,s.cf.Z,s.cf.LookVector.Y,(function() local r={} for k,v in s.mods do if v<=0 then table.insert(r,k) end end return table.concat(r,",") end)()) end
function F.up(kind) RS.Shop:FireServer("try",kind) task.wait(0.4) RS.Shop:FireServer("go",kind) task.wait(1.3) local s=F.st() if not s then return "не сел "..kind end
	local y0=s.cf.Y F.key("W",true) local y=T:Invoke("look") task.wait(1.2) T:Invoke("look",y,0.22) local t=os.clock() repeat task.wait(0.05) s=F.st() until not s or s.cf.Y>y0+45 or os.clock()-t>13 return F.line("взлёт "..kind) end
function F.enemy(kind) local l=T:Invoke("list") for id,m in l do if m.kind==kind then return tonumber(id),m end end end
return "ok"
