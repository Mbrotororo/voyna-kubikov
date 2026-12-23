-- Edit: временно обернуть RunService и task во всех модулях игрока, чтобы видеть, кто работает дольше 5 мс за раз. Итог пишет в атрибут TIMER_ по атрибуту TIMEQ (start, потом число кадров). Снять: удалить ReplicatedStorage.TimeRun и python sync.py --all
local RS=game.ReplicatedStorage local old=RS:FindFirstChild("TimeRun") if old then old:Destroy() end
local m=Instance.new("ModuleScript") m.Name="TimeRun" m.Source=[==[
local R=game:GetService("RunService") local L={} local T={} local K=getmetatable(newproxy(true)) and {} or {}
local LIM=0.005
local function log(tag,d) table.insert(L,string.format("%.2f %s %d",os.clock(),tag,d*1000)) if #L>900 then table.remove(L,1) end end
T.L=L T.sum={}
local since=setmetatable({}, {__mode="k"})
function T.run(name)
	local function w(f,tag) return function(...) local co=coroutine.running() since[co]=os.clock() f(...) local d=os.clock()-(since[co] or os.clock()) local k=name.." "..tag T.sum[k]=(T.sum[k] or 0)+d if d>LIM then log(k,d) end end end
	local function pause(tag) local co=coroutine.running() local d=os.clock()-(since[co] or os.clock()) local k=name.." "..tag T.sum[k]=(T.sum[k] or 0)+d if d>LIM then log(k,d) end return co end
	local function sig(s,tag) return {Connect=function(_,f) return s:Connect(w(f,tag..debug.info(2,"l"))) end,Once=function(_,f) return s:Once(f) end,Wait=function() local co=pause("Wait"..debug.info(2,"l")) local r=s:Wait() since[co]=os.clock() return r end} end
	local P={Heartbeat=sig(R.Heartbeat,"HB"),RenderStepped=sig(R.RenderStepped,"RS"),PreRender=sig(R.PreRender,"PR"),Stepped=sig(R.Stepped,"ST"),PreSimulation=sig(R.PreSimulation,"PS"),PostSimulation=sig(R.PostSimulation,"PO")}
	function P:BindToRenderStep(n,p,f) R:BindToRenderStep(n,p,w(f,"BR "..n)) end
	setmetatable(P,{__index=function(_,k) local v=(R::any)[k] if type(v)=="function" then return function(_,...) return v(R,...) end end return v end})
	local t=table.clone(task)
	t.wait=function(x) local co=pause("wait"..debug.info(2,"l")) local r=task.wait(x) since[co]=os.clock() return r end
	return P,t
end
workspace:GetAttributeChangedSignal("TIMEQ"):Connect(function() local q=workspace:GetAttribute("TIMEQ")
	if q=="start" then table.clear(L) table.clear(T.sum) return end
	local n=tonumber(q) if not n then return end
	local s={} for k,v in T.sum do table.insert(s,{k,v}) end table.sort(s,function(a,b) return a[2]>b[2] end)
	local o={} for i=1,24 do if s[i] then table.insert(o,string.format("%s %.2f",s[i][1],s[i][2]*1000/n)) end end
	local by={} for _,q in L do local tm,k,d=q:match("^(%S+) (.+) (%d+)$") local e=by[k] or {0,0} e[1]+=1 e[2]=math.max(e[2],tonumber(d)) by[k]=e end local b={} for k,e in by do table.insert(b,k.." x"..e[1].." до "..e[2]) end
	local big={} for _,q in L do if tonumber(q:match("(%d+)$"))>9 then table.insert(big,q) end end
	workspace:SetAttribute("TIMER_",table.concat(o,"\n").."\nдольше 5 мс: "..table.concat(b,"; ").."\nдольше 9 мс: "..table.concat(big,"; ")) end)
return T]==] m.Parent=RS
local n=0 for _,q in game.StarterPlayer.StarterPlayerScripts:GetDescendants() do if q:IsA("ModuleScript") then
	local s=q.Source local i=1 while s:sub(i,i+1)=="--" do i=(s:find("\n",i,true) or #s)+1 end
	local r=s:sub(i):gsub('game:GetService%("RunService"%)','_R')
	q.Source=s:sub(1,i-1)..'local _R,task=require(game.ReplicatedStorage.TimeRun).run("'..q.Name..'") '..r n+=1 end end
return n
