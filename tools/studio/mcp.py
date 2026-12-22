"""Minimal stdio MCP client for Roblox StudioMCP.exe.
Usage: python mcp.py list | python mcp.py call <tool> <json-args or @file>"""
import json, subprocess, sys, threading, queue, os
EXE = os.path.expandvars(r"%LOCALAPPDATA%\Roblox\mcp.bat")
def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = subprocess.Popen(["cmd.exe", "/d", "/c", "call", EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    q = queue.Queue()
    def rd():
        for line in p.stdout:
            q.put(line)
    threading.Thread(target=rd, daemon=True).start()
    n = [0]
    def send(method, params=None, notify=False):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None: msg["params"] = params
        if not notify:
            n[0] += 1; msg["id"] = n[0]
        p.stdin.write((json.dumps(msg) + "\n").encode()); p.stdin.flush()
        if notify: return None
        while True:
            line = q.get(timeout=float(os.environ.get("MCP_TIMEOUT", "180")))
            try: r = json.loads(line)
            except Exception: continue
            if r.get("id") == n[0]: return r
    send("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "claude-cli", "version": "1"}})
    send("notifications/initialized", {}, notify=True)
    if sys.argv[1] == "list":
        r = send("tools/list", {})
        for t in r["result"]["tools"]:
            print("##", t["name"], "-", t.get("description", "")[:300].replace("\n", " "))
            print("   ", json.dumps(t.get("inputSchema", {}).get("properties", {}), ensure_ascii=False)[:400])
    else:
        args = sys.argv[3] if len(sys.argv) > 3 else "{}"
        if args.startswith("@"): args = open(args[1:], encoding="utf-8").read()
        a = json.loads(args)
        if os.environ.get("STUDIO") and "studio_id" not in a: a["studio_id"] = os.environ["STUDIO"]
        r = send("tools/call", {"name": sys.argv[2], "arguments": a})
        res = r.get("result") or r
        for c in res.get("content", []) if isinstance(res, dict) else []:
            if c.get("type") == "text": print(c["text"])
            elif c.get("type") == "image":
                import base64, time
                fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shot_%d.%s" % (int(time.time()*1000), "png" if "png" in c.get("mimeType","png") else "jpg"))
                open(fn, "wb").write(base64.b64decode(c["data"])); print("IMAGE", fn)
            else: print("[", c.get("type"), "]")
        if "error" in r: print("ERROR", r["error"])
        if isinstance(res, dict) and res.get("isError"): print("(isError)")
    p.kill()
main()
