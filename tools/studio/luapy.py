"""Запуск общих модулей игры (src/shared) без Studio: переводит Luau в Python. Для проверки логики карты и кубиков.
from luapy import Game; g = Game(); Map = g.shared("Map"); Map["load"]("forest", 1)"""
import re, os, math, random, bisect
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "..", "..", "src")
from check import TOK, KW

class MR(tuple): __slots__ = ()
def tr(x): return x is not None and x is not False
def f1(x): return x if x.__class__ is not MR else (x[0] if x else None)
class T:
    __slots__ = ("d", "mt")
    def __init__(s, d=None): s.d = d if d is not None else {}; s.mt = None
    def __getitem__(s, k):
        v = s.d.get(k)
        if v is None and s.mt is not None:
            h = s.mt.d.get("__index")
            if h is not None: return f1(h(s, k)) if callable(h) else h[k]
        return v
    def __setitem__(s, k, v):
        if v is None: s.d.pop(k, None)
        else: s.d[k] = v
    def n(s):
        d = s.d; n = len(d)
        if n and n in d and n + 1 not in d: return n
        n = 0
        while n + 1 in d: n += 1
        return n
    def arr(s): return [s.d[i] for i in range(1, s.n() + 1)]
def ix(o, k):
    if o.__class__ is T: return o[k]
    if o is None: raise TypeError(f"nil[{k!r}]")
    return getattr(o, k, None) if isinstance(k, str) else o[k]
def sx(o, k, v):
    if o.__class__ is T: o[k] = v
    else: setattr(o, k, v)
def mc(o, m, *a):
    if o.__class__ is T: return o[m](o, *a)
    return getattr(o, m)(*a)
def ln(o): return o.n() if o.__class__ is T else len(o)
def it(o):
    if o.__class__ is T:
        n = o.n(); d = o.d
        for i in range(1, n + 1):
            if i in d: yield i, d[i]
        for k in list(d):
            if not (isinstance(k, (int, float)) and 1 <= k <= n and k == int(k)) and k in d: yield k, d[k]
    else: yield from o
def fr(a, b, c=1):
    n = math.floor((b - a) / c + 1e-9)
    for i in range(n + 1): yield a + i * c
def cat(a, b): return st(a) + st(b)
def st(x):
    if isinstance(x, float) and x == int(x) and abs(x) < 1e15: return str(int(x))
    return "nil" if x is None else ("true" if x else "false") if isinstance(x, bool) else str(x)
def tb(items, tail=None):
    d = {}; i = 1
    for k, v in items:
        if k is None: d[i] = v; i += 1
        elif v is not None: d[k] = v
    if tail is not None:
        for v in (tail if tail.__class__ is MR else (tail,)): d[i] = v; i += 1
    return T({k: v for k, v in d.items() if v is not None})
def sp(x): return x if x.__class__ is MR else (x,)
def adj(x, n):
    x = tuple(x) if x.__class__ is MR else (x,)
    return (x + (None,) * n)[:n]

class V3:
    __slots__ = ("X", "Y", "Z")
    def __init__(s, x=0, y=0, z=0): s.X, s.Y, s.Z = x, y, z
    def __add__(s, o): return V3(s.X + o.X, s.Y + o.Y, s.Z + o.Z)
    def __sub__(s, o): return V3(s.X - o.X, s.Y - o.Y, s.Z - o.Z)
    def __mul__(s, o): return V3(s.X * o.X, s.Y * o.Y, s.Z * o.Z) if o.__class__ is V3 else V3(s.X * o, s.Y * o, s.Z * o)
    __rmul__ = __mul__
    def __truediv__(s, o): return V3(s.X / o, s.Y / o, s.Z / o)
    def __neg__(s): return V3(-s.X, -s.Y, -s.Z)
    def __eq__(s, o): return o.__class__ is V3 and (s.X, s.Y, s.Z) == (o.X, o.Y, o.Z)
    __hash__ = None
    @property
    def Magnitude(s): return math.sqrt(s.X ** 2 + s.Y ** 2 + s.Z ** 2)
    @property
    def Unit(s): m = s.Magnitude or 1; return V3(s.X / m, s.Y / m, s.Z / m)
    def Dot(s, o): return s.X * o.X + s.Y * o.Y + s.Z * o.Z
    def Cross(s, o): return V3(s.Y * o.Z - s.Z * o.Y, s.Z * o.X - s.X * o.Z, s.X * o.Y - s.Y * o.X)
    def Lerp(s, o, t): return s + (o - s) * t
    def __repr__(s): return f"({s.X:.1f}, {s.Y:.1f}, {s.Z:.1f})"
class CF:
    __slots__ = ("p", "m")
    def __init__(s, p, m=((1, 0, 0), (0, 1, 0), (0, 0, 1))): s.p, s.m = p, m
    def rot(s, v): m = s.m; return V3(*(m[i][0] * v.X + m[i][1] * v.Y + m[i][2] * v.Z for i in range(3)))
    def __mul__(s, o):
        if o.__class__ is V3: return s.p + s.rot(o)
        return CF(s.p + s.rot(o.p), tuple(tuple(sum(s.m[i][k] * o.m[k][j] for k in range(3)) for j in range(3)) for i in range(3)))
    Position = property(lambda s: s.p)
    @staticmethod
    def new(*a): return CF(a[0] if a and a[0].__class__ is V3 else V3(*(a or (0, 0, 0))))
    @staticmethod
    def Angles(x, y, z):
        cx, sx_, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
        R = lambda m: CF(V3(), m); return R(((1, 0, 0), (0, cx, -sx_), (0, sx_, cx))) * R(((cy, 0, sy), (0, 1, 0), (-sy, 0, cy))) * R(((cz, -sz, 0), (sz, cz, 0), (0, 0, 1)))
    @staticmethod
    def lookAt(a, b):
        z = (a - b).Unit; x = V3(0, 1, 0).Cross(z).Unit; y = z.Cross(x); return CF(a, ((x.X, y.X, z.X), (x.Y, y.Y, z.Y), (x.Z, y.Z, z.Z)))
class Ns:
    def __init__(s, **k): s.__dict__.update(k)
class Rnd:
    def __init__(s, q=None): s.r = random.Random(q)
    def NextInteger(s, a, b): return s.r.randint(int(a), int(b))
    def NextNumber(s, a=0, b=1): return s.r.uniform(a, b)
_P = list(range(256)); random.Random(3).shuffle(_P); _P += _P
def noise(x, y=0., z=0.):
    X, Y, Z = math.floor(x), math.floor(y), math.floor(z); x -= X; y -= Y; z -= Z; X &= 255; Y &= 255; Z &= 255
    u, v, w = x * x * x * (x * (x * 6 - 15) + 10), y * y * y * (y * (y * 6 - 15) + 10), z * z * z * (z * (z * 6 - 15) + 10); P = _P
    def g(h, x, y, z): h &= 15; a = x if h < 8 else y; b = y if h < 4 else x if h in (12, 14) else z; return (a if h & 1 == 0 else -a) + (b if h & 2 == 0 else -b)
    A = P[X] + Y; AA, AB = P[A] + Z, P[A + 1] + Z; B = P[X + 1] + Y; BA, BB = P[B] + Z, P[B + 1] + Z; L = lambda t, a, b: a + t * (b - a)
    return L(w, L(v, L(u, g(P[AA], x, y, z), g(P[BA], x - 1, y, z)), L(u, g(P[AB], x, y - 1, z), g(P[BB], x - 1, y - 1, z))), L(v, L(u, g(P[AA + 1], x, y, z - 1), g(P[BA + 1], x - 1, y, z - 1)), L(u, g(P[AB + 1], x, y - 1, z - 1), g(P[BB + 1], x - 1, y - 1, z - 1))))
def _ins(t, *a):
    n = t.n()
    if len(a) == 1: t.d[n + 1] = a[0]; return
    for i in range(n, int(a[0]) - 1, -1): t.d[i + 1] = t.d[i]
    t.d[int(a[0])] = a[1]
def _rem(t, i=None):
    n = t.n(); i = int(i or n)
    if not n: return None
    v = t.d.get(i)
    for k in range(i, n): t.d[k] = t.d[k + 1]
    t.d.pop(n, None); return v
def _sort(t, f=None):
    import functools
    a = t.arr(); a.sort(key=functools.cmp_to_key(lambda p, q: -1 if tr(f1(f(p, q))) else 1 if tr(f1(f(q, p))) else 0) if f else None)
    for i, v in enumerate(a): t.d[i + 1] = v
class Buf(bytearray): __hash__ = object.__hash__
def _copy(d, at, s, o=0, n=None): at, o = int(at), int(o); n = len(s) - o if n is None else int(n); d[at:at + n] = s[o:o + n]
def _w(k): 
    def f(b, i, v): i = int(i); b[i:i + k] = int(v).to_bytes(k, "little")
    return f
def _r(k): return lambda b, i: int.from_bytes(b[int(i):int(i) + k], "little")
def _fill(b, i, v, n=None): i = int(i); n = len(b) - i if n is None else int(n); b[i:i + n] = bytes((int(v),)) * n
def _fire(n):
    def f(*a): raise RuntimeError(" ".join(map(st, a[:1])))
    return f
class Any:  # Enum и всё, что для счёта не важно
    def __init__(s, n=""): s.n = n
    def __getattr__(s, k):
        if k.startswith("__"): raise AttributeError(k)
        return Any(s.n + "." + k)
    def __getitem__(s, k): return Any(f"{s.n}.{k}")
    def __call__(s, *a): return Any(s.n + "()")
    def __repr__(s): return s.n
class Enc:
    def Base64Decode(s, b): import base64; return Buf(base64.b64decode(bytes(b)))
    def DecompressBuffer(s, b, _):
        try: import zstandard; return Buf(zstandard.ZstdDecompressor().decompress(bytes(b), max_output_size=1 << 26))
        except ImportError: from compression import zstd; return Buf(zstd.decompress(bytes(b)))
def _pc(f, *a):
    try: return MR((True, *sp(f(*a))))
    except Exception as e: return MR((False, str(e)))

class P:
    """разбор Luau и перевод в Python"""
    def __init__(s, src, name):
        s.T = []; line = 1; s.name = name
        for m in TOK.finditer(src):
            t = m.group()
            if t == "\n": line += 1; continue
            if not t.startswith("--") and not t.isspace(): s.T.append((t, line, src[m.end():m.end() + 1] == "\n" or src[m.end():m.end() + 2] in (" -",)))
            line += t.count("\n")
        s.i = 0; s.id = 0; s.sc = [{}]; s.fn = [None]; s.out = []; s.ind = 0
    def t(s, k=0): return s.T[s.i + k][0] if s.i + k < len(s.T) else ""
    def ln(s): return s.T[min(s.i, len(s.T) - 1)][1]
    def eat(s, x=None):
        t = s.t()
        if x and t != x: raise SyntaxError(f"{s.name}:{s.ln()}: ждали {x}, а там {t}")
        s.i += 1; return t
    def opt(s, x):
        if s.t() == x: s.i += 1; return True
        return False
    def typ(s):
        while True:
            t = s.t()
            if t in ("(", "{"):
                d = 0
                while True:
                    q = s.eat()
                    if q in "({" and q: d += 1
                    if q in ")}" and q: d -= 1
                    if d == 0: break
            else:
                s.eat()
                if t == "typeof": continue
                while s.t() == ".": s.i += 2
                if s.t() == "<":
                    d = 0
                    while True:
                        q = s.eat(); d += (q == "<") - (q == ">")
                        if d == 0: break
            s.opt("?")
            if s.t() in ("->", "|", "&"): s.eat(); continue
            return
    # имена
    def new(s, n): s.id += 1; u = f"{n if n not in PY else n + '_'}_{s.id}"; s.sc[-1][n] = (u, s.fn[-1]); return u
    def look(s, n):
        for q in reversed(s.sc):
            if n in q: return q[n]
        return None
    def put(s, x): s.out.append("    " * s.ind + x)
    def block(s, *stop):
        s.sc.append({}); n0 = len(s.out)
        while s.t() not in stop: s.stat()
        if len(s.out) == n0: s.put("pass")
        s.sc.pop()
    def body(s, *stop): s.ind += 1; s.block(*stop); s.ind -= 1
    def func(s, name=None, me=False):
        s.id += 1; u = name or f"fn_{s.id}"; F = {"non": set(), "id": s.id}
        if s.t() == "<":
            while s.eat() != ">": pass
        s.eat("("); s.fn.append(F); s.sc.append({}); ps = [s.new("self")] if me else []; va = False
        while s.t() != ")":
            t = s.eat()
            if t == "...": va = True
            else: ps.append(s.new(t))
            if s.opt(":"): s.typ()
            s.opt(",")
        s.eat(")")
        if s.opt(":"): s.typ()
        s.put(f"def {u}({', '.join([p + '=None' for p in ps] + ['*va' if va else '*_'])}):"); at = len(s.out); s.ind += 1; s.block("end"); s.eat("end"); s.ind -= 1
        s.sc.pop(); s.fn.pop(); gl = [n for n, f in F["non"] if f is None]; nl = [n for n, f in F["non"] if f is not None]; pad = "    " * (s.ind + 1)
        if gl: s.out.insert(at, pad + "global " + ", ".join(sorted(gl)))
        if nl: s.out.insert(at, pad + "nonlocal " + ", ".join(sorted(nl)))
        return u
    def setname(s, n):
        q = s.look(n)
        if not q: raise NameError(f"{s.name}:{s.ln()}: присваивание неизвестному {n}")
        u, f = q
        if f is not s.fn[-1]:
            for g in reversed(s.fn):
                if g is f or g is None: break
                g["non"].add((u, f if f is None else 1))
        return u
    def exprs(s):
        r = [s.expr()]
        while s.opt(","): r.append(s.expr())
        return r
    def multi(s, E, n):
        """n значений из списка выражений"""
        if n == 1 and len(E) == 1: return s.one(E[0])
        if len(E) == n and not E[-1][1]: return ", ".join(s.one(e) for e in E)
        if len(E) < n and not E[-1][1]: return ", ".join([s.one(e) for e in E] + ["None"] * (n - len(E)))
        if len(E) >= n: return ", ".join(s.one(e) for e in E[:n])
        a = [s.one(e) for e in E[:-1]]; return ", ".join(a + [f"*adj({E[-1][0]}, {n - len(a)})"]) + ("" if a else ",")
    def one(s, e): return f"f1({e[0]})" if e[1] else e[0]
    def args(s, E):
        if not E: return ""
        return ", ".join([s.one(e) for e in E[:-1]] + [f"*sp({E[-1][0]})" if E[-1][1] else E[-1][0]])
    def cond(s): e = s.expr(); return f"tr({s.one(e)})" if not e[0].startswith("(@") else e[0]
    def stat(s):
        t = s.t()
        if t == ";": s.eat(); return
        if t in ("type", "export") and re.match(r"[A-Za-z_]", s.t(1)) and (t == "export" or s.t(2) in ("=", "<")):
            while s.eat() != "=": pass
            s.typ(); return
        if t == "local":
            s.eat()
            if s.opt("function"): u = s.new(s.eat()); s.func(u); return
            N = []
            while True:
                N.append(s.eat())
                if s.opt(":"): s.typ()
                if not s.opt(","): break
            r = s.multi(s.exprs(), len(N)) if s.opt("=") else ", ".join(["None"] * len(N)); s.put(", ".join([s.new(n) for n in N]) + " = " + r); return
        if t == "function":
            s.eat(); n = s.eat(); path = []
            while s.t() in (".", ":"): path.append((s.eat(), s.eat()))
            if not path: u = s.look(n); u = s.setname(n) if u else s.new(n); s.func(u); return
            f = s.func(None, path[-1][0] == ":"); o = s.look(n)[0]
            for _, k in path[:-1]: o = f"ix({o}, {k!r})"
            s.put(f"sx({o}, {path[-1][1]!r}, {f})"); return
        if t == "if":
            s.eat(); c = s.cond(); s.eat("then"); s.put(f"if {c}:"); s.body("end", "else", "elseif"); k = 0
            while s.t() == "elseif": s.eat(); s.put("else:"); s.ind += 1; k += 1; c = s.cond(); s.eat("then"); s.put(f"if {c}:"); s.body("end", "else", "elseif")
            if s.opt("else"): s.put("else:"); s.body("end")
            s.eat("end"); s.ind -= k; return
        if t == "while":
            s.eat(); s.put("while True:"); s.ind += 1; c = s.cond(); s.put(f"if not {c}: break"); s.eat("do"); s.block("end"); s.eat("end"); s.ind -= 1; return
        if t == "repeat":
            s.eat(); s.put("while True:"); s.ind += 1; s.sc.append({})
            while s.t() != "until": s.stat()
            s.eat(); c = s.cond(); s.put(f"if {c}: break"); s.sc.pop(); s.ind -= 1; return
        if t == "do": s.eat(); s.put("if True:"); s.body("end"); s.eat("end"); return
        if t == "for":
            s.eat(); N = []
            while True:
                N.append(s.eat())
                if s.opt(":"): s.typ()
                if not s.opt(","): break
            if s.eat() == "=": E = s.exprs(); src = f"fr({', '.join(s.one(e) for e in E)})"
            else: src = f"it({s.one(s.exprs()[0])})"; N = (N + ["_"])[:2]
            s.eat("do"); s.sc.append({}); s.put(f"for {', '.join(s.new(n) for n in N)} in {src}:"); s.body("end"); s.eat("end"); s.sc.pop(); return
        if t == "return":
            s.eat()
            if s.t() in ("end", "else", "elseif", "until", "", ";"): s.opt(";"); s.put("return MR()"); return
            E = s.exprs(); s.opt(";"); s.put("return " + (E[0][0] if len(E) == 1 else f"MR(({s.args(E)}{',' if E[-1][1] else ''}))")); return
        if t in ("break", "continue"): s.eat(); s.put(t); return
        L = [s.suffix(True)]
        while s.opt(","): L.append(s.suffix(True))
        if s.t() in ("+=", "-=", "*=", "/=", "%=", "^=", "..=", "//="):
            op = s.eat()[:-1]; e = s.one(s.expr()); k, a, b = L[0]; cur = a if k == "n" else f"ix({a}, {b})"; op = "**" if op == "^" else op
            s.assign(L[0], f"cat({cur}, {e})" if op == ".." else f"{cur} {op} ({e})"); return
        if s.opt("="):
            r = s.multi(s.exprs(), len(L))
            if len(L) == 1: s.assign(L[0], r)
            elif all(l[0] == "n" for l in L): s.put(", ".join(s.setname(l[2]) for l in L) + " = " + r)
            else:
                s.id += 1; v = [f"tm_{s.id}_{q}" for q in range(len(L))]; s.put(", ".join(v) + " = " + r); [s.assign(l, q) for l, q in zip(L, v)]
            return
        s.put(L[0][1])
    def assign(s, l, r):
        if l[0] == "n": s.put(f"{s.setname(l[2])} = {r}")
        else: s.put(f"sx({l[1]}, {l[2]}, {r})")
    def suffix(s, lhs=False):
        t = s.eat()
        if t == "(": e = s.one(s.expr()); s.eat(")"); cur = ("v", f"({e})", None)
        else:
            q = s.look(t)
            if not q and t not in ENV: raise NameError(f"{s.name}:{s.ln()}: неизвестно {t}")
            cur = ("n", q[0] if q else f"E_{t}", t)
        call = False
        def val(): return cur[1] if cur[0] in "nv" else (f"f1({cur[1]})" if cur[0] == "c" else f"ix({cur[1]}, {cur[2]})")
        while True:
            t = s.t()
            if t == ".": s.eat(); cur = ("i", val(), repr(s.eat()))
            elif t == "[": s.eat(); k = s.one(s.expr()); s.eat("]"); cur = ("i", val(), k)
            elif t == ":" and s.t(2) in ("(",) or t == ":" and s.t(2)[:1] in ('"', "{"): s.eat(); m = s.eat(); a = s.callargs(); cur = ("c", f"mc({val()}, {m!r}{', ' if a else ''}{a})", None)
            elif t in ("(", "{") or t[:1] in ('"', "'") : 
                if t == "(" and s.i and s.T[s.i - 1][1] != s.T[s.i][1]: break
                a = s.callargs(); cur = ("c", f"{val()}({a})", None)
            elif t == "::": s.eat(); s.typ(); cur = ("v", val(), None)
            else: break
        if lhs: return cur
        return (cur[1], True) if cur[0] == "c" else (val(), False)
    def callargs(s):
        if s.t() == "(":
            s.eat(); E = [] if s.t() == ")" else s.exprs(); s.eat(")"); return s.args(E)
        return s.one(s.prim())
    PR = {"or": 1, "and": 2, "<": 3, ">": 3, "<=": 3, ">=": 3, "~=": 3, "==": 3, "..": 4, "+": 5, "-": 5, "*": 6, "/": 6, "//": 6, "%": 6, "^": 8}
    def expr(s, lim=0):
        t = s.t()
        if t in ("not", "-", "#"):
            s.eat(); e = s.one(s.expr(7)); l = ({"not": f"(not tr({e}))", "-": f"(-({e}))", "#": f"ln({e})"}[t], False)
        else: l = s.prim()
        while s.t() in s.PR and s.PR[s.t()] > lim:
            op = s.eat(); p = s.PR[op]; r = s.expr(p - 1 if op in ("..", "^") else p); a, b = s.one(l), s.one(r)
            if op in ("and", "or"): s.id += 1; v = f"w_{s.id}"; l = (f"({b} if tr({v} := {a}) else {v})" if op == "and" else f"({v} if tr({v} := {a}) else {b})", False)
            elif op == "..": l = (f"cat({a}, {b})", False)
            else: l = (f"({a} {({'~=': '!=', '^': '**'}).get(op, op)} {b})", False)
        return l
    def prim(s):
        t = s.t()
        if t == "function": s.eat(); return s.func(), False
        if t == "{":
            s.eat(); I = []; tail = None
            while s.t() != "}":
                if s.t() == "[": s.eat(); k = s.one(s.expr()); s.eat("]"); s.eat("="); I.append(f"({k}, {s.one(s.expr())})")
                elif s.t(1) == "=" and re.match(r"[A-Za-z_]", s.t()): k = s.eat(); s.eat(); I.append(f"({k!r}, {s.one(s.expr())})")
                else:
                    e = s.expr()
                    if e[1] and s.t() in ("}",): tail = e[0]
                    else: I.append(f"(None, {s.one(e)})")
                if not (s.opt(",") or s.opt(";")): break
            s.eat("}"); r = (f"tb([{', '.join(I)}]{', ' + tail if tail else ''})", False)
        elif t[:1] in ('"', "'"): s.eat(); r = (repr(eval(t)), False)
        elif t[:1].isdigit() or (t[:1] == "." and t[1:2].isdigit()): s.eat(); return t.replace("_", ""), False
        elif t in ("nil", "true", "false"): s.eat(); r = ({"nil": "None", "true": "True", "false": "False"}[t], False)
        elif t == "...": s.eat(); return "MR(va)", True
        elif t == "if":
            s.eat(); c = s.cond(); s.eat("then"); a = s.one(s.expr()); s.eat("else"); return f"({a} if {c} else {s.one(s.expr())})", False
        else: return s.suffix()
        while s.t() == "::": s.eat(); s.typ()
        return r
PY = {"in", "is", "not", "def", "class", "from", "import", "with", "as", "pass", "del", "try", "raise", "yield", "lambda", "global", "assert", "None", "True", "False", "async", "await", "except", "finally", "nonlocal"}
ENV = {}

class Node:
    def __init__(s, g, path): s.g, s.path = g, path
    def WaitForChild(s, n, *_): return Node(s.g, s.path + "/" + n)
    def __getattr__(s, k):
        if k.startswith("__"): raise AttributeError(k)
        return Node(s.g, os.path.dirname(s.path)) if k == "Parent" else Node(s.g, s.path + "/" + k)
class Game:
    def __init__(s, src=SRC): s.src = os.path.abspath(src).replace("\\", "/"); s.mods = {}; s.time = 0
    def shared(s, n): return s.require(Node(s, s.src + "/shared/" + n))
    def GetService(s, n): return Enc() if n == "EncodingService" else Ns(Shared=Node(s, s.src + "/shared")) if n == "ReplicatedStorage" else Any(n)
    def require(s, node):
        p = node.path
        if p in s.mods: return s.mods[p]
        src = open(p + ".luau", encoding="utf-8").read(); q = P(src, os.path.basename(p)); q.ind = 0
        if "/Art/" in p and "Index" not in p and "Hard" not in p: r = T(dict(re.findall(r'\["([^"]+)"\] = "([^"]*)"', src)))
        else:
            ns = {k: v for k, v in globals().items() if k in "MR tr f1 T ix sx mc ln it fr cat tb sp adj".split()}
            ns.update({"E_" + k: v for k, v in ENV.items()}); ns["E_script"] = node; ns["E_require"] = s.require; ns["E_game"] = s
            while q.t(): q.stat()
            code = "\n".join(q.out); m = re.search(r"\nreturn (.*)$", "\n" + code); code = ("\n" + code)[:m.start()] + "\nRET = " + m.group(1)
            s.code = code
            try: exec(compile(code, os.path.basename(p) + ".py", "exec"), ns)
            except SyntaxError as e: L = code.split("\n"); raise SyntaxError(f"{p}: {e.msg}: {L[e.lineno - 1][:300]}")
            r = ns["RET"]
        s.mods[p] = r; return r
_num = lambda f: lambda *a: f(*a)
ENV.update(math=Ns(noise=noise, abs=abs, min=min, max=max, floor=math.floor, ceil=math.ceil, sqrt=lambda x: math.sqrt(x) if x >= 0 else math.nan, sin=math.sin, cos=math.cos, tan=math.tan, atan2=math.atan2, exp=math.exp, pi=math.pi, huge=math.inf, rad=math.radians, deg=math.degrees,
        clamp=lambda x, a, b: max(a, min(b, x)), random=lambda a=None, b=None: random.random() if a is None else random.randint(1, int(a)) if b is None else random.randint(int(a), int(b)), sign=lambda x: (x > 0) - (x < 0), round=lambda x: math.floor(x + .5)),
    table=Ns(insert=_ins, remove=_rem, sort=_sort, clone=lambda t: T(dict(t.d)), clear=lambda t: t.d.clear(), create=lambda n, v=None: T({i + 1: v for i in range(int(n))} if v is not None else {}), unpack=lambda t: MR(t.arr()), find=lambda t, v: next((i + 1 for i, q in enumerate(t.arr()) if q == v), None), concat=lambda t, c="": c.join(map(st, t.arr())), freeze=lambda t: t),
    bit32=Ns(bxor=lambda *a: __import__("functools").reduce(lambda p, q: int(p) ^ int(q), a) & 0xffffffff, band=lambda a, b: int(a) & int(b), bor=lambda a, b: int(a) | int(b), rshift=lambda a, b: (int(a) & 0xffffffff) >> int(b), lshift=lambda a, b: (int(a) << int(b)) & 0xffffffff, extract=lambda a, f, w=1: (int(a) >> int(f)) & ((1 << int(w)) - 1)),
    buffer=Ns(create=lambda n: Buf(int(n)), len=len, readu8=lambda b, i: b[int(i)], writeu8=lambda b, i, v: b.__setitem__(int(i), int(v) & 255), readu16=_r(2), readu32=_r(4), writeu16=_w(2), writeu32=_w(4), copy=_copy, fill=_fill, fromstring=lambda x: Buf(x.encode("latin1")), tostring=lambda b: bytes(b).decode("latin1")),
    string=Ns(format=lambda f, *a: f % a), os=Ns(clock=__import__("time").perf_counter), task=Ns(wait=lambda *a: 0, spawn=lambda f, *a: f(*a), delay=lambda t, f, *a: f(*a)), coroutine=Any("co"),
    Vector3=Ns(new=V3, zero=V3(), one=V3(1, 1, 1), yAxis=V3(0, 1, 0)), CFrame=Ns(new=CF.new, Angles=CF.Angles, lookAt=CF.lookAt, identity=CF.new()), Color3=Ns(fromRGB=lambda *a: a, new=lambda *a: a), Random=Ns(new=Rnd), Enum=Any("Enum"), Instance=Any("Instance"), Vector2=Any("V2"),
    next=lambda t, k=None: next(iter(it(t)), None) and MR(next(iter(it(t)))), pairs=lambda t: t, ipairs=lambda t: T(dict(enumerate(t.arr(), 1))), setmetatable=lambda t, m: (setattr(t, "mt", m), t)[1], rawset=lambda t, k, v: t.d.__setitem__(k, v), rawget=lambda t, k: t.d.get(k), type=lambda x: "table" if x.__class__ is T else "nil" if x is None else "number" if isinstance(x, (int, float)) else "string", tostring=st, tonumber=float, error=_fire("error"), warn=print, print=print, pcall=_pc, assert_=0,
    workspace=Any("workspace"), script=0, require=0, game=0, typeof=lambda x: "?", select=lambda n, *a: MR(a[int(n) - 1:]), unpack=0)
