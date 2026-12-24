"""Быстрая связь со Studio для съёмки: один постоянный процесс, снимки и команды подряд."""
import json, subprocess, os, base64, threading, queue, re, shutil
H = os.path.dirname(os.path.abspath(__file__)); SID = open(H + "/../studio/studio.id").read().strip()
class MC:
    def __init__(s):
        s.p = subprocess.Popen(["cmd.exe", "/d", "/c", "call", os.path.expandvars(r"%LOCALAPPDATA%\Roblox\mcp.bat")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); s.q = queue.Queue(); s.n = 0
        threading.Thread(target=lambda: [s.q.put(l) for l in s.p.stdout], daemon=True).start()
        s.send("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "film", "version": "1"}}); s.send("notifications/initialized", {}, False)
    def send(s, m, a, wait=True):
        d = {"jsonrpc": "2.0", "method": m, "params": a}
        if wait: s.n += 1; d["id"] = s.n
        s.p.stdin.write((json.dumps(d) + "\n").encode()); s.p.stdin.flush()
        while wait:
            r = json.loads(s.q.get(timeout=60))
            if r.get("id") == s.n: return r
    def call(s, tool, **a):
        r = s.send("tools/call", {"name": tool, "arguments": dict(a, studio_id=SID)}); return r.get("result") or r
    def lua(s, code, dm="Client"):
        r = s.call("execute_luau", code=code, datamodel_type=dm); t = "\n".join(c.get("text", "") for c in r.get("content", []))
        if r.get("isError"): raise RuntimeError(t[:600])
        return t
    def shot(s, out, dm="Client"):
        r = s.call("screen_capture", datamodel_type=dm, capture_id="f%d" % s.n)
        for c in r.get("content", []):
            if c.get("type") == "image": open(out, "wb").write(base64.b64decode(c["data"])); return True
        t = " ".join(c.get("text", "") for c in r.get("content", [])); f = re.search(r"C:.*?\.(?:jpg|png)", t)
        if not f: raise RuntimeError(t[:300])
        shutil.move(f.group(), out); return True
