"""search.py Type "query" ["query" ...] — Creator Store search, free only, short table."""
import json,subprocess,sys,os,re
sys.stdout.reconfigure(encoding="utf-8")
here=os.path.dirname(os.path.abspath(__file__))
env=dict(os.environ,PYTHONIOENCODING="utf-8")
typ=sys.argv[1]
for q in sys.argv[2:]:
    args={"query":q,"assetType":typ,"scope":"creator_store","maxResults":int(os.environ.get("N","12"))}
    if typ=="Audio": args["audioMaxDuration"]=float(os.environ.get("MAXD","10"))

    out=subprocess.run(["C:/Program Files/Git/bin/bash.exe","./st.sh","search_asset",json.dumps(args)],cwd=here,env=env,capture_output=True,text=True,encoding="utf-8").stdout
    try: d=json.loads(out)
    except Exception: print(q,"ERR",out[-400:]); continue
    print("==",q)
    for r in d.get("results",[]):
        if not r.get("isFree",True): continue
        extra=""
        if os.environ.get("V"): extra=" | "+r.get("description","")[:120].replace("\n"," ")
        print(f'  {r["assetId"]:>16} {str(r.get("creatorName"))[:18]:18} {"✔" if r.get("creatorVerified") or r.get("hasVerifiedBadge") else " "} {r["name"][:60]}{extra}')
