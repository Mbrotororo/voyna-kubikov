# hang.py out.jpg "machine:t90m" "gun:m82" "suit:suit_titan;belyi" — снимки ангара одним листом (игра уже запущена)
import subprocess,sys,os
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__)); bash=r'C:\Program Files\Git\bin\bash.exe'
out,items=sys.argv[1],sys.argv[2:]; ims=[]
for i,it in enumerate(items):
    tab,_,id=it.partition(':'); id,_,kind=id.partition(';')
    code='local T=game.ReplicatedStorage.MenuTest T:Invoke("show",true) T:Invoke("pick","%s","%s") %s task.wait(1.6) return "ok"'%(tab,id,'T:Invoke("kind","%s","%s")'%(id,kind) if kind else '')
    open(os.path.join(here,'_h.luau'),'w',encoding='utf-8').write(code)
    r=subprocess.run([bash,'-c','./lua.sh _h.luau Client | tail -2; ./cap.sh _h%d.jpg'%i],cwd=here,capture_output=True,text=True,encoding='utf-8'); print(it,r.stdout.strip()[-120:])
    ims.append(Image.open(os.path.join(here,'_h%d.jpg'%i)).convert('RGB'))
w=950; h=int(ims[0].height*w/ims[0].width); c=1 if len(ims)<3 else 2
o=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c)))
for i,m in enumerate(ims): o.paste(m.resize((w,h)),(w*(i%c),h*(i//c)))
o.save(out)
