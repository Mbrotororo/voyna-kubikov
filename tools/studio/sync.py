"""Push changed src scripts into the open Studio place (Edit). Keeps a hash cache. --all to push everything.
Layout: src/server/X.server.luau -> ServerScriptService.X (Script); src/server/Services/Y.luau -> ServerScriptService.Services.Y (ModuleScript)
        src/shared/Z.luau -> ReplicatedStorage.Shared.Z; src/client/W.client.luau -> StarterPlayer.StarterPlayerScripts.W; src/client/Controllers/V.luau -> ...StarterPlayerScripts.Controllers.V"""
import json, hashlib, os, subprocess, sys, re
sys.stdout.reconfigure(encoding="utf-8")
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
SRC=os.path.join(ROOT,"src")
ROOTS={"server":["ServerScriptService"],"shared":["ReplicatedStorage","Shared"],"client":["StarterPlayer","StarterPlayerScripts"],"first":["ReplicatedFirst"]}
def scripts():
    res={}
    for top,base in ROOTS.items():
        d=os.path.join(SRC,top)
        for dp,_,fs in os.walk(d):
            for f in fs:
                if not f.endswith(".luau"): continue
                rel=os.path.relpath(os.path.join(dp,f),d).replace("\\","/").split("/")
                name=rel[-1][:-5]; cls="ModuleScript"
                if name.endswith(".server"): name=name[:-7]; cls="Script"
                elif name.endswith(".client"): name=name[:-7]; cls="LocalScript"
                res["/".join(base+rel[:-1]+[name])]=(cls,open(os.path.join(dp,f),encoding="utf-8").read())
    return res
def main():
    sc=scripts()
    cf=os.path.join(HERE,"sync_cache.json")
    cache=json.load(open(cf)) if os.path.exists(cf) and "--all" not in sys.argv else {}
    sys.path.insert(0,HERE); import find_studio; sid=find_studio.get()
    env=dict(os.environ,STUDIO=sid,PYTHONIOENCODING="utf-8")
    todo=[(p,c,src,hashlib.sha1((c+src).encode()).hexdigest()) for p,(c,src) in sorted(sc.items())]
    todo=[t for t in todo if cache.get(t[0])!=t[3]]
    def push(t):
        path,cls,src,h=t
        eq="="*8
        while ("]"+eq+"]") in src: eq+="="
        parts=path.split("/")
        code=f'''local parts={json.dumps(parts,ensure_ascii=False).replace("[","{").replace("]","}")}
local o=game:GetService(parts[1])
for i=2,#parts-1 do local c=o:FindFirstChild(parts[i]) if not c then c=Instance.new("Folder") c.Name=parts[i] c.Parent=o end o=c end
local s=o:FindFirstChild(parts[#parts])
if s and s.ClassName~="{cls}" then s:Destroy() s=nil end
if not s then s=Instance.new("{cls}") s.Name=parts[#parts] s.Parent=o end
s.Source=[{eq}[{src}]{eq}]
return "ok "..s:GetFullName()'''
        a=os.path.join(HERE,"args_"+h[:12]+".json")
        json.dump({"code":code,"datamodel_type":"Edit"},open(a,"w",encoding="utf-8"),ensure_ascii=False)
        out=subprocess.run([sys.executable,"-I","mcp.py","call","execute_luau","@"+a],cwd=HERE,env=env,capture_output=True,text=True,encoding="utf-8").stdout
        os.remove(a)
        return path,h,"ok " in out,out
    n=0
    # по одному файлу на поток: первый отдельно, чтобы папки не создались дважды
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        for path,h,ok,out in [push(t) for t in todo[:1]]+list(ex.map(push,todo[1:])):
            print(("✔ " if ok else "✘ ")+path+("" if ok else " -> "+out.strip()[-300:]))
            if ok: cache[path]=h; n+=1
    json.dump(cache,open(cf,"w"))
    print("synced",n)
main()
