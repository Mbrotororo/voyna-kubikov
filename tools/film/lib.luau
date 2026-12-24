-- общее для сцен: места на карте и запуск
local V=Vector3.new local RS=game.ReplicatedStorage local F=RS:WaitForChild("Film")
local G=require(RS.Shared.Ground) local M=require(RS.Shared.Map) M.ready()
local function gh(x,z) return G.height(x,z) end
local function H(kind,n) local c=0 for _,q in M.Items do if q.kind..":"..q.var==kind or q.kind==kind then c+=1 if c==n then return q.at+q.size/2,q.size,q.at,q end end end error("нет дома "..kind.." "..n) end
local function near(x,z,r,kind) local l={} for _,q in M.Items do local m=q.at+q.size/2 local d=(V(m.X,0,m.Z)-V(x,0,z)).Magnitude if d<r and (not kind or q.kind==kind) then table.insert(l,{d=d,q=q,m=m}) end end table.sort(l,function(a,b) return a.d<b.d end) return l end
local function on(x,h,z) return V(x,gh(x,z)+(h or 0),z) end
-- камера: {t, откуда V, куда V, угол, наклон}
local function cam(l) local r={} for i,k in l do r[i]={k[1],k[2].X,k[2].Y,k[2].Z,k[3].X,k[3].Y,k[3].Z,k[4] or 60,k[5] or 0} end return r end
local function path(l) local r={} for i,k in l do local p=k[2] r[i]={k[1],p.X,p.Y,p.Z,k[3],k[4]} end return r end
-- spot: целый дом, который с расстояния D ничто не заслоняет, солнце за спиной камеры. Возвращает середину, размер, угол, камеру на высоте h, направление на дом, вбок
local function used(id) local s=workspace:GetAttribute("filmUsed") or "" if id then workspace:SetAttribute("filmUsed",s.." "..id.." ") end return s end
local function spot(kind,D,h,no,rad)
	local sun=game.Lighting:GetSunDirection() local sf=V(sun.X,0,sun.Z).Unit local best,bs={},nil
	for i,q in M.Items do if (q.kind==kind or q.kind..":"..q.var==kind) and not used():find(" "..i.." ",1,true) then
		local m=q.at+q.size/2 if math.abs(m.X)<2600 and math.abs(m.Z)<2600 then for a=0,330,30 do local f=V(math.sin(math.rad(a)),0,math.cos(math.rad(a))) local light=-f:Dot(sf) if light>.1 then
			local c=on(m.X-f.X*D,h,m.Z-f.Z*D) local ok,back=true,0
			if math.abs((c.Y-h)-q.at.Y)>7 then ok=false end
			for j,o in M.Items do if j~=i and ok then local w=o.at+o.size/2-c w=V(w.X,0,w.Z) local k=w:Dot(f) local s=math.abs(w:Dot(V(-f.Z,0,f.X))) local r=math.max(o.size.X,o.size.Z)/2
				if k>-r and k<D+10 and s<r+(rad or 9)+k*.3 and o.size.Y>9 then ok=false elseif k>D and k<D+170 and s<60 then back+=o.size.X*o.size.Y/900 end end end
			if ok then table.insert(best,{i=i,q=q,m=m,f=f,c=c,s=light+math.min(back,6)*.35}) end end end end end end
	table.sort(best,function(a,b) return a.s>b.s end) local seen,l={}, {} for _,b in best do if not seen[b.i] then seen[b.i]=true table.insert(l,b) end end
	local b=l[no or 1] or error("нет места "..kind.." "..#l) used(b.i) return b.m,b.q.size,b.q.at,b.c,b.f,V(-b.f.Z,0,b.f.X),#l
end
-- field: ровное чистое место. d смотрит на солнце с поворотом turn; вдоль d свободно от a до b, вбок w; за спиной (в сторону -d) видны дома
local function field(a,b,w,turn,no)
	local sun=game.Lighting:GetSunDirection() local ang=math.atan2(sun.X,sun.Z)+math.rad(turn or 0) local L={}
	local I={} for _,q in M.Items do local c=q.at+q.size/2 table.insert(I,{V(c.X,0,c.Z),math.max(q.size.X,q.size.Z)/2,q.kind}) end
	for x=-2200,2200,110 do for z=-2200,2200,110 do for _,k in {-25,0,25} do
		local g=ang+math.rad(k) local d=V(math.sin(g),0,math.cos(g)) local sd=V(-d.Z,0,d.X) local o=V(x,0,z) local ok,back=true,0
		local h0=gh(x,z) local dev=0 for t=a,b,(b-a)/6 do for _,s in {-w,0,w} do local p=o+d*t+sd*s dev=math.max(dev,math.abs(gh(p.X,p.Z)-h0)) end end
		if dev<5 then for _,q in I do local r=q[1]-o local u,v=r:Dot(d),math.abs(r:Dot(sd)) if u>a-q[2] and u<b+q[2] and v<w+q[2] then ok=false break end
			if (q[3]=="clay" or q[3]=="izba" or q[3]=="cabin" or q[3]=="house") and u<a-20 and u>a-420 and v<170 then back+=1 end end
		if ok and back>0 then table.insert(L,{o=o,d=d,sd=sd,s=math.min(back,6)-dev*.3}) end end end end end
	table.sort(L,function(p,q) return p.s>q.s end) local MP=require(RS.Shared.MapProps) local n=0 -- без камней, деревьев и кустов на дороге
	for i=1,math.min(#L,160) do local f=L[i] local ok=true local r=math.max(math.abs(a),math.abs(b)) MP.each(f.o.X-r,f.o.Z-r,f.o.X+r,f.o.Z+r,function(p) local v=V(p.x,0,p.z)-f.o local u=v:Dot(f.d) local big=MP.Kinds[p.kind].h*p.s>5 if u>a-(big and 14 or 6) and u<b+(big and 14 or 6) and math.abs(v:Dot(f.sd))<w*(big and 1.25 or .8) then ok=false end end)
		if ok then n+=1 if n==(no or 1) then return f.o,f.d,f.sd,#L end end end
	error("нет чистого места "..n)
end
