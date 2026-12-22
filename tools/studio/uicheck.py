# uicheck.py: проверка экрана в запущенной игре. Ищет текст, который обрезан, вылез за внутреннее поле плашки или лёг на другой текст.
import re,subprocess,os
here=os.path.dirname(os.path.abspath(__file__)); s=open(here+'/../../src/client/Controllers/Ui.luau',encoding='utf-8').read(); t=re.search(r'Ui\.INNER = (\{.*\})',s).group(1)
code='local I='+t+"""
local GI=game:GetService("GuiService"):GetGuiInset() local out={} local pg=game.Players.LocalPlayer.PlayerGui local n=0
local function shown(o) while o and o~=pg do if o:IsA("GuiObject") and not o.Visible then return false end if o:IsA("ScreenGui") and not o.Enabled then return false end o=o.Parent end return true end
local function ink(t) local p,s,b=t.AbsolutePosition+GI,t.AbsoluteSize,t.TextBounds local x=t.TextXAlignment==Enum.TextXAlignment.Left and p.X or t.TextXAlignment==Enum.TextXAlignment.Right and p.X+s.X-b.X or p.X+(s.X-b.X)/2 local y=t.TextYAlignment==Enum.TextYAlignment.Top and p.Y or p.Y+(s.Y-b.Y)/2 return x,y,x+b.X,y+b.Y end
local all={}
for _,t in pg:GetDescendants() do if t:IsA("TextLabel") and t.Text~="" and t.TextTransparency<1 and shown(t) then
 n+=1 local a,b,c,d=ink(t) local s=t.Text:sub(1,40)
 if not t.TextFits then table.insert(out,"НЕ ВЛЕЗ: "..s) end
 if t.TextBounds.Y<9 then table.insert(out,"МЕЛКО "..math.floor(t.TextBounds.Y)..": "..s) end
 local v=workspace.CurrentCamera.ViewportSize if a<0 or b<0 or c>v.X or d>v.Y then table.insert(out,"ЗА ЭКРАНОМ: "..s) end
 local q=t.Parent while q and q~=pg and not(q:IsA("GuiObject") and I[q:GetAttribute("art") or ""]) do
  local hit=nil for _,k in q:GetChildren() do if k~=t and k:IsA("GuiObject") and k.Visible and I[k:GetAttribute("art") or ""] then local p,z=k.AbsolutePosition+GI,k.AbsoluteSize local mx,my=(a+c)/2,(b+d)/2 if mx>p.X and mx<p.X+z.X and my>p.Y and my<p.Y+z.Y then hit=k end end end
  if hit then q=hit break end q=q.Parent end
 if q and q~=pg and q:IsA("GuiObject") then local i=I[q:GetAttribute("art")] local p,z=q.AbsolutePosition+GI,q.AbsoluteSize
  local l=math.max(p.X+z.X*i[1]-a,p.Y+z.Y*i[2]-b-d*0+ (d-b)*-0.14,c-p.X-z.X*i[3],d-(d-b)*0.14-p.Y-z.Y*i[4]) if l>1 then table.insert(out,string.format("ВЫЛЕЗ на %.0f из %s: %s",l,q:GetAttribute("art"),s)) end end
 table.insert(all,{a,b,c,d,s,t}) end end
for i=1,#all do for j=i+1,#all do local p,q=all[i],all[j] local w,h=math.min(p[3],q[3])-math.max(p[1],q[1]),math.min(p[4],q[4])-math.max(p[2],q[2]) if w>2 and h>(p[4]-p[2])*0.3 and p[6]:FindFirstAncestorOfClass("ScreenGui")==q[6]:FindFirstAncestorOfClass("ScreenGui") then table.insert(out,"НАЛОЖЕНИЕ: "..p[5].." / "..q[5]) end end end
return "надписей "..n..", замечаний "..#out.."\\n"..table.concat(out,"\\n")"""
open(here+'/_u.luau','w',encoding='utf-8').write(code.replace('\\\\n','\\n'))
r=subprocess.run([r'C:\Program Files\Git\bin\bash.exe','-c','./lua.sh _u.luau Client'],cwd=here,capture_output=True,text=True,encoding='utf-8'); import sys; sys.stdout.reconfigure(encoding='utf-8'); o=r.stdout; i=o.find('надписей'); print(o[i:] if i>=0 else o[-800:])
