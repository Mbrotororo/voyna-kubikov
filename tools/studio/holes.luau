-- Рваный металл вокруг пробоины: кольцо отогнутых наружу кусочков, склеенное в одну деталь. Запускать в режиме правки. Кладёт в RS.HoleArt: auto1..3, ap1..3
local RS=game:GetService("ReplicatedStorage") local G=game:GetService("GeometryService")
local old=RS:FindFirstChild("HoleArt") if old then old:Destroy() end
local F=Instance.new("Folder") F.Name="HoleArt" F.Parent=RS
local out={}
for name,q in {auto={r=.32,w=.17,h=.17,n=9,c=Color3.fromRGB(74,71,67)},ap={r=.66,w=.27,h=.34,n=13,c=Color3.fromRGB(66,63,60)}} do for v=1,3 do
 local R=Random.new(#name*100+v) local ps={}
 for i=1,q.n do
  local a=(i+R:NextNumber(-.25,.25))/q.n*math.pi*2 local up=q.h*R:NextNumber(.45,1.15) local w=q.w*R:NextNumber(.85,1.35)
  local p=Instance.new(R:NextNumber()<.55 and "WedgePart" or "Part") p.Anchored=true p.Size=Vector3.new(w,up,q.w*R:NextNumber(.3,.5)) p.Material=Enum.Material.Metal
  -- основание на кольце, верх отогнут наружу; наружу из брони это -Z
  local ring=CFrame.Angles(0,0,a)*CFrame.new(0,q.r*R:NextNumber(.94,1.1),0)*CFrame.Angles(-math.pi/2,0,0)
  p.CFrame=ring*CFrame.Angles(math.rad(R:NextNumber(14,48)),R:NextNumber(-.25,.25),R:NextNumber(-.2,.2))*CFrame.new(0,up/2-.05,0)
  table.insert(ps,p)
 end
 local first=table.remove(ps,1)
 local ok,res=pcall(function() return G:UnionAsync(first,ps,{CollisionFidelity=Enum.CollisionFidelity.Box,RenderFidelity=Enum.RenderFidelity.Performance,SplitApart=false}) end)
 local u=ok and res and res[1]
 if not u then table.insert(out,name..v.." нет: "..tostring(res)) continue end
 u.Name=name..v u.UsePartColor=true u.Color=q.c u.Material=Enum.Material.Metal u.Anchored=true u.CanCollide=false u.CanQuery=false u.CanTouch=false u.CastShadow=false
 u.PivotOffset=u.CFrame:Inverse() u.Parent=F table.insert(out,name..v.." "..tostring(u.Size))
end end
return "готово "..table.concat(out,"; ")
