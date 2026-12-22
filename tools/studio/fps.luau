local R=game:GetService("RunService") local n,w,t=0,0,os.clock() local l=t
while os.clock()-t<4.5 do R.RenderStepped:Wait() local a=os.clock() w=math.max(w,a-l) l=a n+=1 end
local parts=0 for _,d in workspace:GetDescendants() do if d:IsA("BasePart") then parts+=1 end end
return "кадров в секунду "..math.floor(n/4.5)..", самый долгий кадр "..math.floor(w*1000).." мс, блоков "..parts