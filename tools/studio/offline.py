"""Мини-Roblox для проверок без Studio: дерево игры из src, математика, события, время, лучи по коробкам, один игрок.
python tools/studio/offline.py проверка.luau [server] [client]   выполнить проверку; server и client сначала запускают службы и контроллеры.
Картинки, моделей и физики тут нет: проверяется только логика. Последнее слово всё равно за Studio."""
import sys, os, math, threading, time as _t, glob as _g, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import luau; from luau import T, LF, LuaErr, one, ts, call, RT, lib, Kill
if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MISS = {}; LOG = []
# ---------- математика ----------
class Obj:
    TN = "userdata"; M = {}; P = {}
    def lget(s, k):
        m = s.M.get(k)
        if m: return m
        p = s.P.get(k)
        if p: return p(s)
        raise LuaErr("нет поля %s у %s" % (k, s.TN))
    def lset(s, k, v): raise LuaErr("%s: поле %s нельзя менять" % (s.TN, k))
class V3(Obj):
    TN = "Vector3"; __slots__ = ("x", "y", "z")
    def __init__(s, x=0, y=0, z=0): s.x, s.y, s.z = x or 0, y or 0, z or 0
    def __eq__(s, o): return type(o) is V3 and s.x == o.x and s.y == o.y and s.z == o.z
    def __hash__(s): return hash((s.x, s.y, s.z))
    def __str__(s): return ", ".join(ts(round(q, 3)) for q in (s.x, s.y, s.z))
    def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
    def mag(s): return math.sqrt(s.dot(s))
    def unit(s): m = s.mag(); return V3(s.x / m, s.y / m, s.z / m) if m > 0 else V3(math.nan, math.nan, math.nan)
    def cross(a, b): return V3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)
    def ar(s, op, o, rev):
        if type(o) is V3:
            a, b = (o, s) if rev else (s, o)
            if op == "+": return V3(a.x + b.x, a.y + b.y, a.z + b.z)
            if op == "-": return V3(a.x - b.x, a.y - b.y, a.z - b.z)
            if op == "*": return V3(a.x * b.x, a.y * b.y, a.z * b.z)
            if op == "/": return V3(luau.div(a.x, b.x), luau.div(a.y, b.y), luau.div(a.z, b.z))
            if op == "//": return V3(a.x // b.x, a.y // b.y, a.z // b.z)
        elif type(o) in (int, float):
            if op == "*": return V3(s.x * o, s.y * o, s.z * o)
            if op == "/": return V3(luau.div(s.x, o), luau.div(s.y, o), luau.div(s.z, o)) if not rev else V3(luau.div(o, s.x), luau.div(o, s.y), luau.div(o, s.z))
            if op == "//" and not rev: return V3(s.x // o, s.y // o, s.z // o)
        elif type(o) is CF: return None
        raise LuaErr("Vector3 %s %s" % (op, luau.tn(o)))
    P = dict(X=lambda s: s.x, Y=lambda s: s.y, Z=lambda s: s.z, x=lambda s: s.x, y=lambda s: s.y, z=lambda s: s.z, Magnitude=mag, Unit=unit)
    M = dict(Dot=dot, Cross=cross, Lerp=lambda a, b, t: V3(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t), Angle=lambda a, b, ax=None: math.atan2(a.cross(b).mag(), a.dot(b)), FuzzyEq=lambda a, b, e=1e-5: (a.ar("-", b, False)).mag() < e, Min=lambda a, b: V3(min(a.x, b.x), min(a.y, b.y), min(a.z, b.z)), Max=lambda a, b: V3(max(a.x, b.x), max(a.y, b.y), max(a.z, b.z)), Abs=lambda a: V3(abs(a.x), abs(a.y), abs(a.z)), Floor=lambda a: V3(math.floor(a.x), math.floor(a.y), math.floor(a.z)))
def mm(a, b): return tuple(a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j] for i in range(3) for j in range(3))
def mv(a, v): return V3(a[0] * v.x + a[1] * v.y + a[2] * v.z, a[3] * v.x + a[4] * v.y + a[5] * v.z, a[6] * v.x + a[7] * v.y + a[8] * v.z)
def tr(a): return (a[0], a[3], a[6], a[1], a[4], a[7], a[2], a[5], a[8])
ID = (1, 0, 0, 0, 1, 0, 0, 0, 1); RX = lambda a: (1, 0, 0, 0, math.cos(a), -math.sin(a), 0, math.sin(a), math.cos(a)); RY = lambda a: (math.cos(a), 0, math.sin(a), 0, 1, 0, -math.sin(a), 0, math.cos(a)); RZ = lambda a: (math.cos(a), -math.sin(a), 0, math.sin(a), math.cos(a), 0, 0, 0, 1)
class CF(Obj):
    TN = "CFrame"; __slots__ = ("p", "r")
    def __init__(s, p=None, r=ID): s.p, s.r = p or V3(), r
    def __eq__(s, o): return type(o) is CF and s.p == o.p and s.r == o.r
    def __hash__(s): return hash((s.p, s.r))
    def __str__(s): return str(s.p) + ", " + ", ".join(ts(round(q, 3)) for q in s.r)
    def inv(s): t = tr(s.r); q = mv(t, s.p); return CF(V3(-q.x, -q.y, -q.z), t)
    def mul(a, b): return CF(mv(a.r, b.p).ar("+", a.p, False), mm(a.r, b.r))
    def pt(s, v): return mv(s.r, v).ar("+", s.p, False)
    def ar(s, op, o, rev):
        if type(o) is CF and op == "*": return o.mul(s) if rev else s.mul(o)
        if type(o) is V3 and not rev:
            if op == "*": return s.pt(o)
            if op in "+-": return CF(s.p.ar(op, o, False), s.r)
        raise LuaErr("CFrame %s %s" % (op, luau.tn(o)))
    def ori(s): r = s.r; return [math.asin(max(-1, min(1, -r[5]))), math.atan2(r[2], r[8]), math.atan2(r[3], r[4])]
    def xyz(s): r = s.r; return [math.atan2(-r[5], r[8]), math.asin(max(-1, min(1, r[2]))), math.atan2(-r[1], r[0])]
    def axis(s): r = s.r; c = max(-1, min(1, (r[0] + r[4] + r[8] - 1) / 2)); a = math.acos(c); v = V3(r[7] - r[5], r[2] - r[6], r[3] - r[1]); return [v.unit() if v.mag() > 1e-9 else V3(0, 1, 0), a]
    def lerp(a, b, t): q = a.inv().mul(b); ax, an = q.axis(); return CF(a.p.M["Lerp"](a.p, b.p, t), mm(a.r, axang(ax, an * t).r))
    P = dict(Position=lambda s: s.p, p=lambda s: s.p, X=lambda s: s.p.x, Y=lambda s: s.p.y, Z=lambda s: s.p.z, x=lambda s: s.p.x, y=lambda s: s.p.y, z=lambda s: s.p.z, LookVector=lambda s: V3(-s.r[2], -s.r[5], -s.r[8]), RightVector=lambda s: V3(s.r[0], s.r[3], s.r[6]), UpVector=lambda s: V3(s.r[1], s.r[4], s.r[7]), XVector=lambda s: V3(s.r[0], s.r[3], s.r[6]), YVector=lambda s: V3(s.r[1], s.r[4], s.r[7]), ZVector=lambda s: V3(s.r[2], s.r[5], s.r[8]), Rotation=lambda s: CF(V3(), s.r))
    M = dict(Inverse=inv, ToWorldSpace=lambda s, o: s.mul(o), ToObjectSpace=lambda s, o: s.inv().mul(o), PointToWorldSpace=pt, PointToObjectSpace=lambda s, v: mv(tr(s.r), v.ar("-", s.p, False)), VectorToWorldSpace=lambda s, v: mv(s.r, v), VectorToObjectSpace=lambda s, v: mv(tr(s.r), v), Lerp=lerp, GetComponents=lambda s: [s.p.x, s.p.y, s.p.z, *s.r], components=lambda s: [s.p.x, s.p.y, s.p.z, *s.r], ToOrientation=ori, ToEulerAnglesYXZ=ori, ToEulerAnglesXYZ=xyz, ToEulerAngles=xyz, ToAxisAngle=axis, Orthonormalize=lambda s: s)
def axang(v, a): v = v.unit(); c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a); x, y, z = v.x, v.y, v.z; return CF(V3(), (t * x * x + c, t * x * y - s * z, t * x * z + s * y, t * x * y + s * z, t * y * y + c, t * y * z - s * x, t * x * z - s * y, t * y * z + s * x, t * z * z + c))
def look(a, b, up=None): z = a.ar("-", b, False).unit(); up = up or V3(0, 1, 0); x = up.cross(z); x = x.unit() if x.mag() > 1e-6 else V3(1, 0, 0); y = z.cross(x); return CF(a, (x.x, y.x, z.x, x.y, y.y, z.y, x.z, y.z, z.z))
def cfnew(*a):
    if not a: return CF()
    if type(a[0]) is V3: return look(a[0], a[1]) if len(a) > 1 else CF(a[0])
    if len(a) == 3: return CF(V3(*a))
    if len(a) == 12: return CF(V3(*a[:3]), tuple(a[3:]))
    x, y, z, w = a[3:]; return CF(V3(*a[:3]), (1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)))
class Rec(Obj):
    """Простые составные значения: Color3, UDim2, Vector2 и подобные."""
    def __init__(s, tn, f, v): s.TN, s.f, s.v = tn, f, tuple(v)
    def __eq__(s, o): return isinstance(o, Rec) and s.TN == o.TN and s.v == o.v
    def __hash__(s): return hash((s.TN, s.v))
    def __str__(s): return ", ".join(ts(q) for q in s.v)
    def lget(s, k):
        if k in s.f: return s.v[s.f.index(k)]
        if s.TN == "Vector2":
            if k == "Magnitude": return math.hypot(*s.v)
            if k == "Unit": m = math.hypot(*s.v) or 1; return v2(s.v[0] / m, s.v[1] / m)
            if k in ("x", "y"): return s.v["xy".index(k)]
            if k == "Dot": return lambda a, b: a.v[0] * b.v[0] + a.v[1] * b.v[1]
        if s.TN == "UDim2" and k in ("Width", "Height"): return s.v["XY".index("X" if k == "Width" else "Y")]
        if k == "Lerp": return lambda a, b, t: Rec(a.TN, a.f, [x + (y - x) * t if type(x) in (int, float) else x.lget("Lerp")(x, y, t) for x, y in zip(a.v, b.v)])
        if s.TN == "Color3" and k == "ToHSV": import colorsys; return lambda a: list(colorsys.rgb_to_hsv(*a.v))
        if s.TN == "Color3" and k == "ToHex": return lambda a: "%02x%02x%02x" % tuple(int(q * 255 + .5) for q in a.v)
        if k in ("Width", "Height") and s.TN == "Rect": return s.v[2] - s.v[0] if k == "Width" else s.v[3] - s.v[1]
        raise LuaErr("нет поля %s у %s" % (k, s.TN))
    def lset(s, k, v):
        if s.TN in ("RaycastParams", "OverlapParams", "PhysicalProperties"): return
        raise LuaErr(s.TN + " не меняется")
    def ar(s, op, o, rev):
        P = luau.OPS[op]
        if isinstance(o, Rec): a, b = (o, s) if rev else (s, o); return Rec(s.TN, s.f, [P(x, y) for x, y in zip(a.v, b.v)])
        if type(o) in (int, float): return Rec(s.TN, s.f, [P(o, x) if rev else P(x, o) for x in s.v])
        raise LuaErr("%s %s %s" % (s.TN, op, luau.tn(o)))
v2 = lambda x=0, y=0: Rec("Vector2", ("X", "Y"), (x or 0, y or 0)); c3 = lambda r=0, g=0, b=0: Rec("Color3", ("R", "G", "B"), (r or 0, g or 0, b or 0)); ud = lambda s=0, o=0: Rec("UDim", ("Scale", "Offset"), (s, o))
def ud2(*a): return Rec("UDim2", ("X", "Y"), a if len(a) == 2 else (ud(*a[:2]), ud(*a[2:])) if a else (ud(), ud()))
class Params(Obj):
    def __init__(s, tn): s.TN, s.d = tn, dict(FilterDescendantsInstances=T(), FilterType=None, MaxParts=0, IgnoreWater=False, RespectCanCollide=False, CollisionGroup="Default", BruteForceAllSlow=False)
    def lget(s, k):
        if k == "AddToFilter": return lambda q, x: q.d["FilterDescendantsInstances"].set(q.d["FilterDescendantsInstances"].ln() + 1, x)
        return s.d.get(k)
    def lset(s, k, v): s.d[k] = v
class EnumIt(Obj):
    TN = "EnumItem"
    def __init__(s, t, n): s.t, s.n = t, n
    def lget(s, k): return s.n if k == "Name" else s.t if k == "EnumType" else abs(hash(s.n)) % 1000 if k == "Value" else None
    def __str__(s): return "Enum.%s.%s" % (s.t, s.n)
class EnumT(Obj):
    TN = "Enum"
    def __init__(s, n): s.n, s.d = n, {}
    def lget(s, k):
        if k == "GetEnumItems": return lambda q: T(list(q.d.values()))
        if k not in s.d: s.d[k] = EnumIt(s.n, k)
        return s.d[k]
class Enums(Obj):
    d = {}
    def lget(s, k): return s.d.setdefault(k, EnumT(k))
ENUM = Enums(); E = lambda p: ENUM.lget(p.split(".")[0]).lget(p.split(".")[1])
# ---------- время и нити ----------
class Sch:
    now, frame, q, cur, dead = 0.0, 0, [], None, []
class Co(Obj):
    TN = "thread"; n = 0
    def __init__(s, f, a): s.f, s.a, s.go, s.back, s.done, s.kill, s.res = f, a, threading.Semaphore(0), threading.Semaphore(0), False, False, None; s.th = threading.Thread(target=s.main, daemon=True); s.th.start()
    def main(s):
        s.go.acquire()
        try:
            if not s.kill: s.res = call(s.f, s.a)
        except LuaErr as x: fail(x)
        except Kill: pass
        except lint_bad as x: LOG.append(str(x)); print("ОШИБКА", x)
        s.done = True; s.back.release()
    def resume(s, *v):
        if s.done: return
        old, Sch.cur, s.val = Sch.cur, s, list(v); f = RT.file, RT.line; s.go.release(); s.back.acquire(); Sch.cur = old; RT.file, RT.line = f
    def wait(s):
        f = RT.file, RT.line; s.back.release(); s.go.acquire(); RT.file, RT.line = f
        if s.kill: raise Kill()
        return s.val
lint_bad = luau.lint.Bad
def fail(x): m = "%s  [%s]" % (ts(x.v), x.where or "%s:%d" % (RT.file, RT.line)); LOG.append(m); print("ОШИБКА", m)
def spawn(f, *a):
    if isinstance(f, Co): f.resume(*a); return f
    c = Co(f, a); c.resume(); return c
def later(t, c, v=()): Sch.q.append((Sch.now + max(t, 0), len(Sch.q) + Co.n, c, v)); Co.n += 1
def wait(t=0): c = Sch.cur; t0 = Sch.now; later(max(t or 0, 1 / 60 - 1e-6), c); c.wait(); return Sch.now - t0
def delay(t, f, *a): c = f if isinstance(f, Co) else Co(f, a); later(t or 0, c, a if isinstance(f, Co) else ()); return c
def cancel(c): c.kill = True; Sch.q = [q for q in Sch.q if q[2] is not c]; c.done or c.th.is_alive() and (c.go.release())
class Sig(Obj):
    TN = "RBXScriptSignal"
    def __init__(s, n="?"): s.n, s.L, s.W = n, [], []
    def lget(s, k): return {"Connect": s.con, "connect": s.con, "Once": s.once, "Wait": s.wt, "ConnectParallel": s.con}[k]
    def con(s, _, f): c = Con(s, f); s.L.append(c); return c
    def once(s, _, f): c = Con(s, f); c.once = True; s.L.append(c); return c
    def wt(s, _): c = Sch.cur; s.W.append(c); return c.wait()
    def fire(s, *a):
        for c in list(s.L):
            if c.on:
                if c.once: c.off(None)
                spawn(c.f, *a)
        w, s.W = s.W, []; [c.resume(*a) for c in w]
class Con(Obj):
    TN = "RBXScriptConnection"; once = False
    def __init__(s, g, f): s.g, s.f, s.on = g, f, True
    def off(s, _): s.on = False; s.g.L = [c for c in s.g.L if c is not s]
    def lget(s, k): return s.on if k == "Connected" else s.off
# ---------- дерево ----------
EV = set("Touched TouchEnded Changed ChildAdded ChildRemoved DescendantAdded DescendantRemoving AncestryChanged AttributeChanged PlayerAdded PlayerRemoving CharacterAdded CharacterRemoving CharacterAppearanceLoaded Heartbeat Stepped RenderStepped PreRender PreSimulation PostSimulation PreAnimation OnServerEvent OnClientEvent Event Died HealthChanged StateChanged Running Jumping FreeFalling Activated MouseButton1Click MouseButton1Down MouseButton1Up MouseEnter MouseLeave MouseMoved MouseButton2Click InputBegan InputEnded InputChanged FocusLost Focused Completed Loaded Close MessageOut Ended PromptGamePassPurchaseFinished PromptProductPurchaseFinished PromptPurchaseFinished LastInputTypeChanged JumpRequest TouchTap TouchPan TouchPinch TouchLongPress Destroying Equipped Unequipped WindowFocused WindowFocusReleased Stopped DidLoop Triggered".split())
BASE = {"Part": "BasePart", "MeshPart": "BasePart", "WedgePart": "BasePart", "SpawnLocation": "BasePart", "Camera": "PVInstance", "Model": "PVInstance", "Workspace": "Model", "Frame": "GuiObject", "TextLabel": "GuiObject", "TextButton": "GuiObject", "ImageLabel": "GuiObject", "ImageButton": "GuiObject", "ScrollingFrame": "GuiObject", "ViewportFrame": "GuiObject", "CanvasGroup": "GuiObject", "TextBox": "GuiObject", "VideoFrame": "GuiObject", "ModuleScript": "LuaSourceContainer", "Script": "LuaSourceContainer", "LocalScript": "LuaSourceContainer", "ScreenGui": "LayerCollector", "BillboardGui": "LayerCollector", "SurfaceGui": "LayerCollector", "GuiObject": "GuiBase2d", "BasePart": "PVInstance"}
DEF = {"BasePart": dict(Size=V3(4, 1, 2), CFrame=CF(), Transparency=0, CanCollide=True, CanQuery=True, CanTouch=True, Anchored=False, Color=c3(.6, .6, .6), Material=E("Material.Plastic"), CastShadow=True, Reflectance=0, LocalTransparencyModifier=0, CollisionGroup="Default", Mass=1, AssemblyLinearVelocity=V3(), AssemblyAngularVelocity=V3(), AssemblyMass=1, MaterialVariant="", Shape=E("PartType.Block"), Massless=False), "GuiObject": dict(AbsoluteSize=v2(200, 40), AbsolutePosition=v2(), Visible=True, Size=ud2(), Position=ud2(), BackgroundTransparency=0, BackgroundColor3=c3(1, 1, 1), ZIndex=1, Text="", TextBounds=v2(80, 20), TextTransparency=0, ImageTransparency=0, Rotation=0, AnchorPoint=v2(), Image="", ImageColor3=c3(1, 1, 1), TextColor3=c3(), Active=False, ClipsDescendants=False, LayoutOrder=0, CanvasPosition=v2(), AbsoluteCanvasSize=v2(200, 40), GroupTransparency=0, MaxVisibleGraphemes=-1, TextSize=14),
       "LayerCollector": dict(Enabled=True, AbsoluteSize=v2(1280, 720)), "Camera": dict(CFrame=CF(V3(0, 10, 20)), FieldOfView=70, ViewportSize=v2(1280, 720), CameraType=E("CameraType.Custom"), Focus=CF(), NearPlaneZ=-.1), "Humanoid": dict(Health=100, MaxHealth=100, WalkSpeed=16, JumpPower=50, JumpHeight=7.2, Sit=False, MoveDirection=V3(), FloorMaterial=E("Material.Grass"), HipHeight=2, PlatformStand=False, AutoRotate=True, CameraOffset=V3(), RigType=E("HumanoidRigType.R15"), DisplayDistanceType=E("HumanoidDisplayDistanceType.Viewer"), NameDisplayDistance=100, BreakJointsOnDeath=True, RequiresNeck=True, UseJumpPower=True), "Players": dict(CharacterAutoLoads=True, RespawnTime=5, MaxPlayers=50), "Lighting": dict(ClockTime=16.1, Brightness=3, Ambient=c3(), OutdoorAmbient=c3(), ExposureCompensation=0, EnvironmentDiffuseScale=1, EnvironmentSpecularScale=1, FogEnd=1e5), "Player": dict(UserId=1, MembershipType=E("MembershipType.None"), AccountAge=100, FollowUserId=0), "UserInputService": dict(TouchEnabled=False, KeyboardEnabled=True, MouseEnabled=True, GamepadEnabled=False, MouseBehavior=E("MouseBehavior.Default"), MouseIconEnabled=True, MouseDeltaSensitivity=1), "Workspace": dict(Gravity=196.2, DistributedGameTime=0, StreamingEnabled=False), "Sound": dict(IsPlaying=False, TimeLength=1, Volume=.5, PlaybackSpeed=1, TimePosition=0, IsLoaded=True), "GuiService": dict(PreferredTransparency=1, TopbarInset=v2())}
class I(Obj):
    TN = "Instance"
    def __init__(s, cls, name=None, parent=None): s.c, s.d, s.k, s.p, s.at, s.sg, s.dead, s.src = cls, {"Name": name or cls}, [], None, {}, {}, False, None; parent and s.lset("Parent", parent)
    def __str__(s): return s.d["Name"]
    def isa(s, c):
        q = s.c
        while q:
            if q == c: return True
            q = BASE.get(q)
        return c == "Instance"
    def df(s, k):
        q = s.c
        while q:
            if k in DEF.get(q, ()): return DEF[q][k]
            q = BASE.get(q)
    def ch(s, n): return next((q for q in s.k if q.d["Name"] == n), None)
    def desc(s):
        for q in s.k: yield q; yield from q.desc()
    def sig(s, n):
        if n not in s.sg: s.sg[n] = Sig(n)
        return s.sg[n]
    def lget(s, k):
        if k == "Parent": return s.p
        if k == "ClassName": return s.c
        m = META.get(k)
        if m: return m
        if k in s.d: return s.d[k]
        if s.isa("BasePart"):
            cf = s.d.get("CFrame") or CF()
            if k == "Position": return cf.p
            if k in ("Orientation", "Rotation"): return V3(*[math.degrees(q) for q in cf.ori()])
            if k == "PivotOffset": return CF()
        if k in EV: return s.sig(k)
        v = s.df(k)
        if v is not None: return v
        q = s.ch(k)
        if q: return q
        if k in ("PrimaryPart", "Adornee", "Part0", "Part1", "Attachment0", "Attachment1", "Character", "LocalPlayer", "SeatPart", "Value", "OnServerInvoke", "OnInvoke", "RootPart", "Team", "CameraSubject", "OnClientInvoke", "ProcessReceipt", "RespawnLocation"): return None
        if s.c in ("DataModel", "Workspace", "Folder", "ReplicatedStorage", "ServerStorage") and k not in ("Name",): raise LuaErr("%s: нет %s" % (s, k))
        MISS[(s.c, k)] = MISS.get((s.c, k), 0) + 1; return 0 if k.startswith(("Absolute", "Text")) else None
    def lset(s, k, v):
        if k == "Parent":
            if v is s.p: return
            if s.dead and v is not None: raise LuaErr("%s уничтожен, Parent менять нельзя" % s)
            if v is not None and not isinstance(v, I): raise LuaErr("Parent = " + luau.tn(v))
            q = v
            while q: 
                if q is s: raise LuaErr("родитель сам в себе")
                q = q.p
            if s.p: s.p.k.remove(s); o = s.p; s.p = None; "ChildRemoved" in o.sg and o.sg["ChildRemoved"].fire(s)
            s.p = v
            if v:
                v.k.append(s); "ChildAdded" in v.sg and v.sg["ChildAdded"].fire(s); q = v
                while q:
                    if "DescendantAdded" in q.sg: q.sg["DescendantAdded"].fire(s); [q.sg["DescendantAdded"].fire(z) for z in list(s.desc())]
                    q = q.p
            if "AncestryChanged" in s.sg: s.sg["AncestryChanged"].fire(s, v)
            return
        if s.isa("BasePart"):
            cf = s.d.get("CFrame") or CF()
            if k == "Position": k, v = "CFrame", CF(v, cf.r)
            elif k == "Orientation": k, v = "CFrame", CF(cf.p, mm(mm(RY(math.radians(v.y)), RX(math.radians(v.x))), RZ(math.radians(v.z))))
            elif k == "CFrame" and type(v) is not CF: raise LuaErr("CFrame = " + luau.tn(v))
            elif k == "Size" and type(v) is not V3: raise LuaErr("Size = " + luau.tn(v))
        if k in ("ColorMapContent", "EmissiveMaskContent", "NormalMapContent", "RoughnessMapContent"): raise LuaErr("The current thread cannot write '%s' (lacking capability Plugin)" % k)
        if k in EV or k in META: raise LuaErr("нельзя писать " + k)
        old = s.d.get(k); s.d[k] = v
        if old is not v and not (type(old) is type(v) and old == v):
            q = s.sg.get("p:" + k); q and q.fire(); q = s.sg.get("Changed"); q and q.fire(k)
            if s.c == "Humanoid" and k == "Health":
                if v <= 0 and (old is None or old > 0): s.sig("Died").fire()
                s.sig("HealthChanged").fire(v)
    def clone(s):
        q = I(s.c); q.d = dict(s.d); q.at = dict(s.at); q.src = s.src
        for z in s.k: w = z.clone(); w.p = q; q.k.append(w)
        return q
def destroy(s):
    if s.dead: return
    "Destroying" in s.sg and s.sg["Destroying"].fire(); [destroy(q) for q in list(s.k)]; s.lset("Parent", None); s.dead = True; s.sg = {}
def wfc(s, n, t=None):
    t0 = Sch.now
    while True:
        q = s.ch(n)
        if q: return q
        if Sch.now - t0 > (t or 6):
            if t is None: raise LuaErr("WaitForChild(%s) у %s: не дождались" % (n, s))
            return None
        wait(.05)
def setat(s, k, v):
    if v is not None and type(v) not in (int, float, str, bool, V3, CF, Rec): raise LuaErr("атрибут %s = %s нельзя" % (k, luau.tn(v)))
    o = s.at.get(k)
    if v is None: s.at.pop(k, None)
    else: s.at[k] = v
    if o != v or type(o) is not type(v): q = s.sg.get("a:" + k); q and q.fire(); q = s.sg.get("AttributeChanged"); q and q.fire(k)
def pivot(s): return s.d.get("CFrame", CF()) if s.isa("BasePart") or s.c == "Camera" else pivot(pp(s)) if pp(s) else s.d.get("WorldPivot", CF())
def pp(s): return s.d.get("PrimaryPart") or s.ch("HumanoidRootPart") or next((q for q in s.desc() if q.isa("BasePart")), None)
def pivotto(s, cf):
    if type(cf) is not CF: raise LuaErr("PivotTo: " + luau.tn(cf))
    if s.isa("BasePart"): s.lset("CFrame", cf); L = [q for q in s.desc() if q.isa("BasePart")]
    else: L = [q for q in s.desc() if q.isa("BasePart")]; s.d["WorldPivot"] = cf
    if L and not s.isa("BasePart"): o = pivot(s).inv(); [q.lset("CFrame", cf.mul(o.mul(q.d.get("CFrame") or CF()))) for q in L]
def under(q, L):
    while q:
        if q in L: return True
        q = q.p
    return False
def allow(pr, q):
    if not pr: return True
    L = pr.d["FilterDescendantsInstances"].arr(); inc = pr.d["FilterType"] is E("RaycastFilterType.Include"); return under(q, L) == inc
def parts(root, pr):
    if pr and pr.d["FilterType"] is E("RaycastFilterType.Include"):
        for r in pr.d["FilterDescendantsInstances"].arr():
            if r and under(r, [root]): yield from (q for q in ([r] + list(r.desc())) if q.isa("BasePart"))
    else: yield from (q for q in root.desc() if q.isa("BasePart") and allow(pr, q))
def raycast(w, o, d, pr=None):
    best, L = None, d.mag()
    if L == 0: return None
    for q in parts(w, pr):
        if not q.lget("CanQuery"): continue
        cf, s = q.lget("CFrame"), q.lget("Size"); a = CF.M["PointToObjectSpace"](cf, o); b = mv(tr(cf.r), d); t0, t1, n = 0.0, 1.0, None; ok = True; ins = True
        for ax, (p, v, h) in enumerate(((a.x, b.x, s.x / 2), (a.y, b.y, s.y / 2), (a.z, b.z, s.z / 2))):
            if abs(p) > h: ins = False
            if abs(v) < 1e-9:
                if abs(p) > h: ok = False; break
                continue
            u, z = (-h - p) / v, (h - p) / v; sg = -1
            if u > z: u, z, sg = z, u, 1
            if u > t0: t0, n = u, (ax, sg)
            t1 = min(t1, z)
            if t0 > t1: ok = False; break
        if ok and not ins and n and (best is None or t0 < best[0]): v = [0, 0, 0]; v[n[0]] = n[1]; best = (t0, q, mv(cf.r, V3(*v)))
    if not best: return None
    return Rec("RaycastResult", ("Instance", "Position", "Normal", "Distance", "Material"), (best[1], o.ar("+", d.ar("*", best[0], False), False), best[2], best[0] * L, best[1].lget("Material")))
def inbox(w, cf, s, pr=None):
    r = s.mag() / 2; out = T()
    for q in parts(w, pr):
        c, z = q.lget("CFrame"), q.lget("Size")
        if c.p.ar("-", cf.p, False).mag() > r + z.mag() / 2 or not q.lget("CanQuery"): continue
        ax = [V3(m.r[i], m.r[3 + i], m.r[6 + i]) for m in (cf, c) for i in range(3)]; d = c.p.ar("-", cf.p, False); H = (s.x / 2, s.y / 2, s.z / 2, z.x / 2, z.y / 2, z.z / 2)
        if all(abs(d.dot(a)) <= sum(H[i] * abs(ax[i].dot(a)) for i in range(6)) for a in ax): out.set(out.n + 1, q)
    return out
def bbox(s):
    L = [q for q in ([s] if s.isa("BasePart") else s.desc()) if q.isa("BasePart")]; c = [q.lget("CFrame").p for q in L] or [V3()]; z = [q.lget("Size").mag() / 2 for q in L] or [0]; lo = V3(min(p.x - r for p, r in zip(c, z)), min(p.y - r for p, r in zip(c, z)), min(p.z - r for p, r in zip(c, z))); hi = V3(max(p.x + r for p, r in zip(c, z)), max(p.y + r for p, r in zip(c, z)), max(p.z + r for p, r in zip(c, z))); return [CF(lo.ar("+", hi, False).ar("*", .5, False)), hi.ar("-", lo, False)]
def dcopy(v):
    if type(v) is T: q = T(); [q.set(dcopy(a), dcopy(b)) for a, b in v.items()]; return q
    if type(v) is LF: raise LuaErr("функцию по сети не послать")
    return v
def me(): return SV["Players"].d.get("LocalPlayer")
NET = {}
def net(s, n): NET[(s.d["Name"], n)] = NET.get((s.d["Name"], n), 0) + 1
def inv(s, p, *a): f = s.d.get("OnServerInvoke"); net(s, "S"); r = call(f, [p, *map(dcopy, a)]) if f else None; return [dcopy(q) for q in r] if type(r) is list else dcopy(r)
TAG = {}
def tween(s, o, ti, goal):
    q = I("Tween"); q.d["PlaybackState"] = E("PlaybackState.Begin")
    def play(_): [o.lset(k, v) for k, v in goal.items()]; later(0.05, Co(lambda *a: q.sig("Completed").fire(E("PlaybackState.Completed")), ()))
    q.play = play; return q
class Track(Obj):
    TN = "Instance"
META = dict(FindFirstChild=lambda s, n, rec=None: s.ch(n) or (next((q for q in s.desc() if q.d["Name"] == n), None) if rec else None), WaitForChild=wfc, GetChildren=lambda s: T(s.k), GetDescendants=lambda s: T(list(s.desc())), FindFirstChildOfClass=lambda s, c: next((q for q in s.k if q.c == c), None), FindFirstChildWhichIsA=lambda s, c, rec=None: next((q for q in (s.desc() if rec else s.k) if q.isa(c)), None), FindFirstAncestorOfClass=lambda s, c: next((q for q in anc(s) if q.c == c), None), FindFirstAncestorWhichIsA=lambda s, c: next((q for q in anc(s) if q.isa(c)), None), FindFirstAncestor=lambda s, n: next((q for q in anc(s) if q.d["Name"] == n), None), IsA=I.isa, IsDescendantOf=lambda s, o: s is not o and under(s, [o]), IsAncestorOf=lambda s, o: s is not o and under(o, [s]), Clone=I.clone, Destroy=destroy, ClearAllChildren=lambda s: [destroy(q) for q in list(s.k)] and None, GetFullName=lambda s: ".".join([q.d["Name"] for q in anc(s)][::-1] + [s.d["Name"]]), SetAttribute=setat, GetAttribute=lambda s, k: s.at.get(k), GetAttributes=lambda s: (lambda t: ([t.set(a, b) for a, b in s.at.items()], t)[1])(T()), GetAttributeChangedSignal=lambda s, k: s.sig("a:" + k), GetPropertyChangedSignal=lambda s, k: s.sig("p:" + k), GetPivot=pivot, PivotTo=pivotto, GetBoundingBox=bbox, GetExtentsSize=lambda s: bbox(s)[1], ScaleTo=lambda s, k: None, GetScale=lambda s: 1, BreakJoints=lambda s: None, MoveTo=lambda s, v: pivotto(s, CF(v)) if s.c == "Model" else None,
    Raycast=raycast, Blockcast=lambda w, cf, sz, d, pr=None: raycast(w, cf.p, d, pr), Spherecast=lambda w, p, r, d, pr=None: raycast(w, p, d, pr), GetPartBoundsInBox=inbox, GetPartBoundsInRadius=lambda w, p, r, pr=None: inbox(w, CF(p), V3(r * 2, r * 2, r * 2), pr), GetPartsInPart=lambda w, q, pr=None: inbox(w, q.lget("CFrame"), q.lget("Size"), pr), BulkMoveTo=lambda w, P, C, m=None: [p.lset("CFrame", c) for p, c in zip(P.arr(), C.arr())] and None,
    FireServer=lambda s, *a: (net(s, "S"), s.sig("OnServerEvent").fire(me(), *map(dcopy, a)))[0], FireClient=lambda s, p, *a: (net(s, "C"), s.sig("OnClientEvent").fire(*map(dcopy, a)))[0], FireAllClients=lambda s, *a: (net(s, "C"), s.sig("OnClientEvent").fire(*map(dcopy, a)))[0], InvokeServer=lambda s, *a: inv(s, me(), *a), Fire=lambda s, *a: s.sig("Event").fire(*a), Invoke=lambda s, *a: call(s.d["OnInvoke"], a),
    GetService=lambda s, n: svc(n), FindService=lambda s, n: svc(n), BindToClose=lambda s, f: None, IsLoaded=lambda s: True, GetPlayers=lambda s: T([q for q in s.k if q.c == "Player"]), GetPlayerFromCharacter=lambda s, m: next((q for q in s.k if q.c == "Player" and q.d.get("Character") is m), None), GetPlayerByUserId=lambda s, u: next((q for q in s.k if q.c == "Player" and q.lget("UserId") == u), None), IsServer=lambda s: CTX.name == "server", IsClient=lambda s: CTX.name == "client", IsStudio=lambda s: True, IsRunning=lambda s: True, IsRunMode=lambda s: False, IsEdit=lambda s: False, BindToRenderStep=lambda s, n, p, f: BIND.__setitem__(n, f), UnbindFromRenderStep=lambda s, n: BIND.pop(n, None) and None,
    AddTag=lambda s, o, t=None: TAG.setdefault(t, []).append(o) if s.c == "CollectionService" else TAG.setdefault(o, []).append(s), RemoveTag=lambda s, o, t=None: o in TAG.get(t, []) and TAG[t].remove(o) or None, GetTagged=lambda s, t: T([o for o in TAG.get(t, []) if not o.dead and under(o, [GAME])]), HasTag=lambda s, o, t=None: o in TAG.get(t, []) if t else s in TAG.get(o, []), GetInstanceAddedSignal=lambda s, t: s.sig("t+" + t), GetInstanceRemovedSignal=lambda s, t: s.sig("t-" + t), AddItem=lambda s, o, t=10: later(t, Co(lambda *a: destroy(o), ())), Create=tween, Play=lambda s: s.play(s) if hasattr(s, "play") else s.d.__setitem__("IsPlaying", True), Stop=lambda s, *a: s.d.__setitem__("IsPlaying", False), Pause=lambda s: None, Cancel=lambda s: None, Resume=lambda s: None,
    PreloadAsync=lambda s, L, f=None: [f and call(f, ["x", E("AssetFetchStatus.Success")]) for _ in L.arr()] and None, SetCoreGuiEnabled=lambda s, *a: None, SetCore=lambda s, *a: None, GetCore=lambda s, *a: None, IsKeyDown=lambda s, k: k in KEYS, IsMouseButtonPressed=lambda s, k: k in KEYS, GetMouseLocation=lambda s: v2(640, 360), GetMouseDelta=lambda s: v2(), GetLastInputType=lambda s: E("UserInputType.Keyboard"), GetFocusedTextBox=lambda s: None, GetGuiInset=lambda s: [v2(0, 36), v2()], JSONEncode=lambda s, t: json.dumps(js(t), ensure_ascii=False), JSONDecode=lambda s, t: unjs(json.loads(t)), GenerateGUID=lambda s, b=True: "{0}", UrlEncode=lambda s, t: t, WorldToViewportPoint=lambda s, p: w2v(s, p), WorldToScreenPoint=lambda s, p: w2v(s, p), ViewportPointToRay=lambda s, x, y, d=0: Rec("Ray", ("Origin", "Direction"), (s.lget("CFrame").p, s.lget("CFrame").lget("LookVector"))), ScreenPointToRay=lambda s, x, y, d=0: Rec("Ray", ("Origin", "Direction"), (s.lget("CFrame").p, s.lget("CFrame").lget("LookVector"))),
    TakeDamage=lambda s, d: s.lset("Health", max(0, s.lget("Health") - d)), ChangeState=lambda s, q: None, GetState=lambda s: E("HumanoidStateType.Running"), SetStateEnabled=lambda s, *a: None, EquipTool=lambda s, *a: None, UnequipTools=lambda s: None, LoadAnimation=lambda s, a: I("AnimationTrack"), GetPlayingAnimationTracks=lambda s: T(), LoadCharacter=lambda s: char(s), LoadCharacterAsync=lambda s: char(s), Kick=lambda s, *a: None, GetMouse=lambda s: I("Mouse"), Emit=lambda s, n: None, Clear=lambda s: None, ApplyImpulse=lambda s, v: None, SetNetworkOwner=lambda s, *a: None, GetNetworkOwner=lambda s: None, ApplyDescription=lambda s, *a: None, AddAccessory=lambda s, a: a.lset("Parent", s), GetAccessories=lambda s: T([q for q in s.k if q.c == "Accessory"]), RemoveAccessories=lambda s: None, GetAppliedDescription=lambda s: I("HumanoidDescription"), CaptureFocus=lambda s: None, ReleaseFocus=lambda s: None, TweenSize=lambda s, *a: None,
    GetDataStore=lambda s, n, *a: DS.setdefault(n, Store(n)), GetOrderedDataStore=lambda s, n, *a: DS.setdefault("o" + n, Store(n)), UserOwnsGamePassAsync=lambda s, *a: False, PromptGamePassPurchase=lambda s, *a: None, PromptProductPurchase=lambda s, *a: None, GetProductInfo=lambda s, *a: T(), RegisterCollisionGroup=lambda s, *a: None, CollisionGroupSetCollidable=lambda s, *a: None, GetTextSize=lambda s, t, z, f, b: v2(len(t) * z * .5, z), GetHumanoidDescriptionFromUserId=lambda s, u: I("HumanoidDescription"), GetHumanoidDescriptionFromUserIdAsync=lambda s, u: I("HumanoidDescription"), CreateHumanoidModelFromUserId=lambda s, u: body("Скин"), CreateHumanoidModelFromDescription=lambda s, *a: body("Скин"), GetNameFromUserIdAsync=lambda s, u: "Боец", GetUserThumbnailAsync=lambda s, *a: ["", True], Teleport=lambda s, *a: None, GetLogHistory=lambda s: T(), RemoveDefaultLoadingScreen=lambda s: None, SetMinutesAfterMidnight=lambda s, m: None, GetMinutesAfterMidnight=lambda s: 966, GetSunDirection=lambda s: V3(.6, .4, .69), GetServerTimeNow=lambda s: Sch.now, GetAsync=None, WritePixelsBuffer=lambda s, *a: None, DrawRectangle=lambda s, *a: None)
META.pop("GetAsync")
def w2v(s, p): q = CF.M["PointToObjectSpace"](s.lget("CFrame"), p); h = 360 / math.tan(math.radians(s.lget("FieldOfView") / 2)); z = -q.z; return [V3(640 + q.x / (z or 1e-6) * h, 360 - q.y / (z or 1e-6) * h, z), z > 0]
def anc(s):
    q = s.p
    while q: yield q; q = q.p
def js(v): return [js(q) for q in v.arr()] if type(v) is T and v.ln() == len(v.items()) and v.ln() else {ts(a): js(b) for a, b in v.items()} if type(v) is T else v
def unjs(v): return T([unjs(q) for q in v]) if type(v) is list else (lambda t: ([t.set(a, unjs(b)) for a, b in v.items()], t)[1])(T()) if type(v) is dict else v
class Store(Obj):
    TN = "Instance"
    def __init__(s, n): s.d = {}
    def lget(s, k): return dict(GetAsync=lambda q, a, *z: dcopy(q.d.get(a)), SetAsync=lambda q, a, v, *z: q.d.__setitem__(a, dcopy(v)), UpdateAsync=lambda q, a, f: upd(q, a, f), RemoveAsync=lambda q, a: q.d.pop(a, None))[k]
def upd(q, a, f): v = one(call(f, [dcopy(q.d.get(a))])); q.d[a] = dcopy(v) if v is not None else q.d.get(a); return q.d[a]
DS, KEYS, BIND, SV = {}, set(), {}, {}
class Ctx: name = "server"
CTX = Ctx(); GAME = I("DataModel", "game")
def svc(n):
    if n not in SV: SV[n] = I(n, n); SV[n].p = GAME; GAME.k.append(SV[n])
    return SV[n]
WS = svc("Workspace"); WS.d["Name"] = "Workspace"; GAME.d["Workspace"] = WS; [svc(n) for n in ("Players", "ReplicatedStorage", "ServerStorage", "ServerScriptService", "StarterPlayer", "StarterGui", "ReplicatedFirst", "Lighting", "RunService", "SoundService", "Teams")]
for n in ("StarterPlayerScripts", "StarterCharacterScripts"): I(n, n, SV["StarterPlayer"])
CAM = I("Camera", "Camera", WS); WS.d["CurrentCamera"] = CAM
def tree():
    for top, base in dict(server="ServerScriptService", shared="ReplicatedStorage/Shared", client="StarterPlayer/StarterPlayerScripts", first="ReplicatedFirst").items():
        for f in sorted(_g.glob(ROOT + "/src/" + top + "/**/*.luau", recursive=True)):
            rel = os.path.relpath(f, ROOT + "/src/" + top).replace("\\", "/").split("/"); o = svc(base.split("/")[0])
            for q in base.split("/")[1:] + rel[:-1]: o = o.ch(q) or I("Folder", q, o)
            n = rel[-1][:-5]; c = "ModuleScript"
            for e, k in ((".server", "Script"), (".client", "LocalScript")):
                if n.endswith(e): n, c = n[:-7], k
            I(c, n, o).src = f
CACHE = {"server": {}, "client": {}}; FAST = {}
def require(m):
    if not isinstance(m, I) or m.src is None: raise LuaErr("require: это не модуль: " + ts(m))
    k = CACHE[CTX.name]
    if m in k:
        if k[m] is Ellipsis: raise LuaErr("круговой require: " + str(m))
        return k[m]
    k[m] = Ellipsis; q = one(execute(m)); k[m] = q; return q
def execute(m, src=None):
    g = T(); g.h = dict(GL.h); g.set("script", m); n = os.path.relpath(m.src, ROOT + "/src").replace("\\", "/") if m.src else m.d["Name"]; return luau.C(src or open(m.src, encoding="utf-8").read(), n, g).main()()
def newi(c, p=None):
    q = I(c, c)
    if p: q.lset("Parent", p)
    return q
def enumlib(name, ctors, **consts): t = lib(**ctors); [t.set(k, v) for k, v in consts.items()]; GL.set(name, t)
GL = luau.glob(); [GL.set(k, v) for k, v in dict(game=GAME, workspace=WS, Enum=ENUM, require=require, warn=lambda *a: (LOG.append("warn " + " ".join(map(ts, a))), print("ВНИМАНИЕ", *map(ts, a)))[0], time=lambda: Sch.now, tick=lambda: Sch.now + 1.7e9, wait=wait, spawn=spawn, delay=delay).items()]
GL.set("os", lib(clock=lambda: Sch.now, time=lambda *a: int(1.7e9 + Sch.now), date=lambda f="", t=0: "01.01.2026")); GL.set("task", lib(spawn=spawn, defer=lambda f, *a: delay(0, f, *a), delay=delay, wait=wait, cancel=cancel, synchronize=lambda: None, desynchronize=lambda: None)); GL.set("debug", lib(traceback=lambda *a: "", profilebegin=lambda *a: None, profileend=lambda: None, info=lambda *a: ""))
def cores(c, *a): c.resume(*a); return [True] + (c.res if c.done and type(c.res) is list else c.out if hasattr(c, "out") else [])
GL.set("coroutine", lib(create=lambda f: Co(f, ()), resume=cores, running=lambda: Sch.cur, status=lambda c: "dead" if c.done else "suspended", wrap=lambda f: (lambda c: lambda *a: cores(c, *a)[1:])(Co(f, ())), **{"yield": lambda *a: (setattr(Sch.cur, "out", list(a)), Sch.cur.wait())[1], "close": lambda c: cancel(c)}))
enumlib("Vector3", dict(new=V3, fromNormalId=lambda n: V3(0, 1, 0), fromAxis=lambda n: V3(1, 0, 0)), zero=V3(), one=V3(1, 1, 1), xAxis=V3(1, 0, 0), yAxis=V3(0, 1, 0), zAxis=V3(0, 0, 1)); GL.set("vector", lib(create=V3, dot=V3.dot, magnitude=V3.mag, normalize=V3.unit, cross=V3.cross)); enumlib("Vector2", dict(new=v2), zero=v2(), one=v2(1, 1), xAxis=v2(1, 0), yAxis=v2(0, 1))
enumlib("CFrame", dict(new=cfnew, Angles=lambda x, y, z: CF(V3(), mm(mm(RX(x), RY(y)), RZ(z))), fromEulerAnglesXYZ=lambda x, y, z: CF(V3(), mm(mm(RX(x), RY(y)), RZ(z))), fromOrientation=lambda x, y, z: CF(V3(), mm(mm(RY(y), RX(x)), RZ(z))), fromEulerAnglesYXZ=lambda x, y, z: CF(V3(), mm(mm(RY(y), RX(x)), RZ(z))), fromAxisAngle=axang, lookAt=look, lookAlong=lambda a, d, up=None: look(a, a.ar("+", d, False), up), fromMatrix=lambda p, x, y, z=None: (lambda z: CF(p, (x.x, y.x, z.x, x.y, y.y, z.y, x.z, y.z, z.z)))(z or x.cross(y))), identity=CF())
def hexc(s): s = s.lstrip("#"); return c3(*[int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
import colorsys
enumlib("Color3", dict(new=c3, fromRGB=lambda r=0, g=0, b=0: c3(r / 255, g / 255, b / 255), fromHSV=lambda h, s, v: c3(*colorsys.hsv_to_rgb(h, s, v)), fromHex=hexc)); enumlib("UDim2", dict(new=ud2, fromScale=lambda x=0, y=0: ud2(x, 0, y, 0), fromOffset=lambda x=0, y=0: ud2(0, x, 0, y))); enumlib("UDim", dict(new=ud)); enumlib("Instance", dict(new=newi)); enumlib("BrickColor", dict(new=lambda *a: Rec("BrickColor", ("Name",), ("x",)))); enumlib("RaycastParams", dict(new=lambda: Params("RaycastParams"))); enumlib("OverlapParams", dict(new=lambda: Params("OverlapParams")))
for n, f in dict(TweenInfo=("Time", "EasingStyle", "EasingDirection", "RepeatCount", "Reverses", "DelayTime"), NumberRange=("Min", "Max"), NumberSequence=("Keypoints", "b"), ColorSequence=("Keypoints", "b"), NumberSequenceKeypoint=("Time", "Value", "Envelope"), ColorSequenceKeypoint=("Time", "Value"), Rect=("Min", "Max", "c", "d"), PhysicalProperties=("Density", "Friction", "Elasticity"), Ray=("Origin", "Direction"), Font=("Family", "Weight", "Style"), Region3=("a", "b")).items(): enumlib(n, dict(new=lambda *a, n=n, f=f: Rec(n, f, list(a) + [None] * (len(f) - len(a))), fromEnum=lambda e: Rec("Font", ("Family", "Weight", "Style"), (ts(e), None, None)), fromName=lambda e, *a: Rec("Font", ("Family", "Weight", "Style"), (e, None, None)), fromId=lambda e, *a: Rec("Font", ("Family", "Weight", "Style"), (e, None, None))))
GL.set("Content", lib(fromUri=lambda u: u, fromObject=lambda o: o)); GL.set("DateTime", lib(now=lambda: Rec("DateTime", ("UnixTimestamp", "UnixTimestampMillis"), (int(1.7e9 + Sch.now), int(1.7e12 + Sch.now * 1000)))))
class Rnd(Obj):
    TN = "Random"
    def __init__(s, n=1): import random; s.r = random.Random(n)
    def lget(s, k): return dict(NextNumber=lambda q, a=0, b=1: q.r.uniform(a, b), NextInteger=lambda q, a, b: q.r.randint(int(a), int(b)), NextUnitVector=lambda q: V3(q.r.gauss(0, 1), q.r.gauss(0, 1), q.r.gauss(0, 1)).unit(), Shuffle=lambda q, t: None, Clone=lambda q: Rnd())[k]
GL.set("Random", lib(new=Rnd))
def body(n):
    m = I("Model", n); [I("Part", q, m) for q in ("HumanoidRootPart", "Head", "UpperTorso", "LowerTorso", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand", "LeftUpperLeg", "LeftLowerLeg", "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot")]; h = I("Humanoid", "Humanoid", m); I("Animator", "Animator", h); m.d["PrimaryPart"] = m.ch("HumanoidRootPart")
    for q in m.k:
        if q.c == "Part" and q.d["Name"] != "HumanoidRootPart": j = I("Motor6D", "J", q); j.d.update(C0=CF(), C1=CF(), Transform=CF(), Part0=m.ch("UpperTorso"), Part1=q)
    pivotto(m, CF(V3(0, 4, 0))); return m
def char(p):
    o = p.d.get("Character"); o and destroy(o); m = body(p.d["Name"]); p.d["Character"] = m; m.lset("Parent", WS); p.sig("CharacterAdded").fire(m)
def player(name="Игрок", uid=1, local=True):
    p = I("Player", name); p.d.update(UserId=uid, DisplayName=name); I("PlayerGui", "PlayerGui", p); I("PlayerScripts", "PlayerScripts", p); I("Backpack", "Backpack", p)
    if local: SV["Players"].d["LocalPlayer"] = p
    p.lset("Parent", SV["Players"]); SV["Players"].sig("PlayerAdded").fire(p); char(p); return p
def step(sec, dt=1 / 30):
    """Прожить sec секунд."""
    end = Sch.now + sec
    while Sch.now < end - 1e-9:
        Sch.now += dt; Sch.frame += 1; due = sorted((q for q in Sch.q if q[0] <= Sch.now + 1e-9), key=lambda q: q[:2]); Sch.q = [q for q in Sch.q if q[0] > Sch.now + 1e-9]; [q[2].resume(*q[3]) for q in due]
        rs = SV["RunService"]
        for n, a in (("PreRender", (dt,)), ("RenderStepped", (dt,)), ("Stepped", (Sch.now, dt)), ("PreSimulation", (dt,)), ("Heartbeat", (dt,)), ("PostSimulation", (dt,))):
            if n in rs.sg: rs.sg[n].fire(*a)
        for f in list(BIND.values()): spawn(f, dt)
def side(name, f):
    """Выполнить как сервер или как игрок: у каждого свой набор модулей."""
    old = CTX.name; CTX.name = name
    try: return f()
    finally: CTX.name = old
def boot(what):
    top = SV["ServerScriptService"].ch("Main") if what == "server" else SV["StarterPlayer"].ch("StarterPlayerScripts").ch("Main"); side(what, lambda: spawn(lambda *a: execute(top)))
def main(argv):
    t0 = _t.time(); tree(); src = open(argv[0], encoding="utf-8").read(); GL.set("step", lambda s, dt=1 / 30: later(s, Sch.cur) or Sch.cur.wait() and None); GL.set("player", lambda n="Второй", u=2: side("server", lambda: player(n, int(u), False))); GL.set("key", lambda k, on=True: (KEYS.add if on else KEYS.discard)(E("KeyCode." + k)))
    if "bases" in argv:
        f = I("Folder", "BaseArt", SV["ReplicatedStorage"])
        for n in ("wall", "watch", "gate", "jersey", "bags", "crates", "mast", "socket", "pole", "flag", "shelter", "canopy", "tower", "hut", "tanks", "radar", "radartop", "truck"): q = I("MeshPart", n, f); q.d["CanQuery"] = False; I("SurfaceAppearance", "SurfaceAppearance", q)
    if "server" in argv: boot("server"); step(.2); side("server", lambda: spawn(lambda *a: player())); step(.5)
    if "client" in argv: SV["ReplicatedStorage"].at["NoHangar"] = True; boot("client"); step(1)
    if "first" in argv: side("client", lambda: [spawn(lambda *a, m=m: execute(m)) for m in list(SV["ReplicatedFirst"].desc()) if m.src]); step(12)
    m = I("ModuleScript", "проверка", SV["ServerScriptService"]); m.src = None; q = side("client" if "asclient" in argv else "server", lambda: spawn(lambda *a: execute(m, src))); lim = 600
    CTX.name = "client" if "asclient" in argv else "server"
    while not q.done and lim > 0: step(1 / 30); lim -= 1 / 30
    print("время игры %.1f, счёт %.1f с, ошибок %d%s" % (Sch.now, _t.time() - t0, len([x for x in LOG if not x.startswith("warn")]), "" if q.done else ", ПРОВЕРКА НЕ ЗАКОНЧИЛАСЬ")); "miss" in argv and print("не описано:", sorted(MISS.items(), key=lambda q: -q[1])[:40]); sys.stdout.flush(); os._exit(1 if LOG and any(not x.startswith("warn") for x in LOG) else 0)
if __name__ == "__main__": threading.Thread(target=lambda: main(sys.argv[1:])).start()
