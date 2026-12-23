local C=require(game.ReplicatedStorage.Shared.Catalog) local r={}
for _,c in C.List do local s=C.spec(c.id) local l={} for _,q in c.mods do table.insert(l,string.format('["%s","%s",%.2f,%.2f,%.2f]',q.id,q.part,q.at.X*s.cell,q.at.Z*s.cell,q.r*s.cell)) end
local b=s.parts[1].b
table.insert(r,string.format('"%s":{"kind":"%s","cell":%.3f,"len":%.2f,"wing":%.2f,"nx":%d,"nz":%d,"tz":%.2f,"mods":[%s]}',c.id,c.kind,s.cell,c.len or 0,c.wing or 0,b.nx,b.nz,s.parts[2] and s.parts[2].pivot.Z*s.cell or 0,table.concat(l,","))) end
return "{"..table.concat(r,",").."}"
