"""Исполнитель Luau на Python: чтобы проверять логику игры, когда Studio недоступна. Используется из offline.py."""
import re, math, threading, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_a, sys.argv = sys.argv, ["lint", os.devnull]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()) as _o:
    _o.reconfigure = lambda **k: None
    import lint
sys.argv = _a; sys.setrecursionlimit(20000); threading.stack_size(64 * 1024 * 1024)
class LuaErr(Exception):
    def __init__(s, v, where=""): super().__init__(str(v)); s.v, s.where = v, where
class Kill(BaseException): pass
class RT: file, line = "?", 0
TRUE, FALSE = ("true",), ("false",)
class T:
    __slots__ = ("h", "n", "mt", "ro")
    def __init__(s, a=()):
        s.h, s.n, s.mt, s.ro = {}, 0, None, False
        for v in a: s.n += 1; s.h[s.n] = v
    def get(s, k): return s.h.get(k if k is not True and k is not False else TRUE if k else FALSE)
    def set(s, k, v):
        if s.ro: raise LuaErr("таблица только для чтения")
        if k is True or k is False: k = TRUE if k else FALSE
        elif k is None: raise LuaErr("ключ nil")
        elif k != k: raise LuaErr("ключ NaN")
        if v is None:
            if k in s.h:
                if s.n and k == s.n:
                    del s.h[k]; s.n -= 1
                    return
                if type(k) in (int, float) and 0 < k < s.n: s.h[k] = None; return
                del s.h[k]
            return
        s.h[k] = v
        if k == s.n + 1:
            n = s.n + 1
            while s.h.get(n + 1) is not None: n += 1
            s.n = n
    def ln(s):
        while s.n and s.h.get(s.n) is None: s.h.pop(s.n, None); s.n -= 1
        return s.n
    def arr(s): return [s.h.get(i) for i in range(1, s.ln() + 1)]
    def items(s):
        n = s.ln(); out = [(i, s.h[i]) for i in range(1, n + 1) if s.h.get(i) is not None]
        for k, v in list(s.h.items()):
            if v is not None and not (type(k) in (int, float) and 1 <= k <= n and k == int(k)): out.append((True if k is TRUE else False if k is FALSE else k, v))
        return out
class LF:
    __slots__ = ("p", "ups", "name")
    def __init__(s, p, ups): s.p, s.ups, s.name = p, ups, p.name
    def __call__(s, *a):
        p = s.p; fr = [None] * p.n
        for (k, _), c in zip(p.ups, s.ups): fr[k] = c
        for i in range(p.np): fr[i] = [a[i] if i < len(a) else None]
        va = list(a[p.np:]) if p.va else (); fr.append(va); old = RT.file, RT.line; RT.file = p.file
        r = run(p.code, fr); RT.file, RT.line = old
        return r if type(r) is list else []
BRK, CNT = ("brk",), ("cnt",)
def run(code, fr):
    for ln, f in code:
        RT.line = ln
        r = f(fr)
        if r is not None: return r
    return None
def one(r): return (r[0] if r else None) if type(r) is list else r
def tn(v):
    if v is None: return "nil"
    if v is True or v is False: return "boolean"
    if type(v) in (int, float): return "number"
    if type(v) is str: return "string"
    if type(v) is T: return "table"
    if callable(v) and not hasattr(v, "TN"): return "function"
    return getattr(v, "TN", "userdata")
def num(v):
    if type(v) in (int, float): return v
    if type(v) is str:
        try: return float(v) if not re.fullmatch(r"\s*-?\d+\s*", v) else int(v)
        except ValueError: pass
    raise LuaErr("арифметика с " + tn(v))
def ts(v):
    if v is None: return "nil"
    if v is True: return "true"
    if v is False: return "false"
    if type(v) is int: return str(v)
    if type(v) is float:
        if v != v: return "nan"
        if v in (math.inf, -math.inf): return "inf" if v > 0 else "-inf"
        return str(int(v)) if v == int(v) and abs(v) < 1e15 else repr(v)
    if type(v) is str: return v
    if type(v) is T:
        if v.mt and v.mt.get("__tostring"): return one(v.mt.get("__tostring")(v))
        return "table: 0x%x" % id(v)
    return str(v)
STR = {}
def idx(o, k):
    if type(o) is T:
        v = o.h.get(k) if k is not True and k is not False else o.get(k)
        if v is None and o.mt is not None:
            m = o.mt.get("__index")
            if m is not None: return one(m(o, k)) if type(m) is not T else idx(m, k)
        return v
    if type(o) is str: return STR.get(k)
    if o is None: raise LuaErr("берём поле %r у nil" % (k,))
    g = getattr(o, "lget", None)
    if g: return g(k)
    raise LuaErr("берём поле %r у %s" % (k, tn(o)))
def sidx(o, k, v):
    if type(o) is T:
        if o.mt is not None and o.get(k) is None:
            m = o.mt.get("__newindex")
            if m is not None: return sidx(m, k, v) if type(m) is T else m(o, k, v)
        return o.set(k, v)
    g = getattr(o, "lset", None)
    if g: return g(k, v)
    raise LuaErr("пишем поле %r у %s" % (k, tn(o)))
def meta(a, b, n):
    for q in (a, b):
        if type(q) is T and q.mt and q.mt.get(n) is not None: return q.mt.get(n)
def arith(op, py):
    nm = {"+": "__add", "-": "__sub", "*": "__mul", "/": "__div", "%": "__mod", "^": "__pow", "//": "__idiv"}[op]
    def f(a, b):
        ta, tb = type(a), type(b)
        if (ta is int or ta is float) and (tb is int or tb is float): return py(a, b)
        m = meta(a, b, nm)
        if m: return one(m(a, b))
        for q, w, r in ((a, b, False), (b, a, True)):
            h = getattr(q, "ar", None)
            if h:
                v = h(op, w, r)
                if v is not None: return v
        return py(num(a), num(b))
    return f
def div(a, b): 
    try: return a / b
    except ZeroDivisionError: return math.nan if a == 0 or a != a else math.copysign(math.inf, a) * math.copysign(1, b)
def mod(a, b):
    try: return a % b if abs(b) != math.inf else (a if a * b >= 0 else b)
    except ZeroDivisionError: return math.nan
def pw(a, b):
    try: r = a ** b if type(b) is int and b >= 0 and abs(b) < 9 else float(a) ** b
    except ZeroDivisionError: return math.inf
    except OverflowError: return math.inf
    return r if type(r) is not complex else math.nan
def idv(a, b):
    try: return a // b
    except ZeroDivisionError: return div(a, b)
def eq(a, b):
    if a is b: return True
    if a is None or b is None or type(a) is bool or type(b) is bool: return False
    if type(a) is T or type(b) is T:
        if type(a) is T and type(b) is T and a.mt and a.mt.get("__eq"): return bool(one(a.mt.get("__eq")(a, b)))
        return False
    if type(a) is str or type(b) is str: return type(a) is type(b) and a == b
    return a == b
def lt(a, b):
    if type(a) is str and type(b) is str: return a < b
    if type(a) in (int, float) and type(b) in (int, float): return a < b
    m = meta(a, b, "__lt")
    if m: return bool(one(m(a, b)))
    raise LuaErr("сравнение %s и %s" % (tn(a), tn(b)))
def le(a, b): return a <= b if type(a) in (int, float) and type(b) in (int, float) else not lt(b, a)
def cat(a, b):
    if type(a) is T or type(b) is T:
        m = meta(a, b, "__concat")
        if m: return one(m(a, b))
    for q in (a, b):
        if type(q) not in (str, int, float): raise LuaErr("склейка .. с " + tn(q))
    return ts(a) + ts(b)
def length(v):
    if type(v) is T:
        if v.mt and v.mt.get("__len"): return one(v.mt.get("__len")(v))
        return v.ln()
    if type(v) is str: return len(v.encode("utf-8")) if not v.isascii() else len(v)
    raise LuaErr("длина у " + tn(v))
OPS = {"+": arith("+", lambda a, b: a + b), "-": arith("-", lambda a, b: a - b), "*": arith("*", lambda a, b: a * b), "/": arith("/", div), "%": arith("%", mod), "^": arith("^", pw), "//": arith("//", idv), "..": cat, "==": eq, "~=": lambda a, b: not eq(a, b), "<": lt, ">": lambda a, b: lt(b, a), "<=": le, ">=": lambda a, b: le(b, a)}
def call(f, a):
    if type(f) is LF: return f(*a)
    if f is None: raise LuaErr("вызов nil")
    if type(f) is T:
        m = f.mt and f.mt.get("__call")
        if not m: raise LuaErr("вызов таблицы")
        return m(f, *a)
    if not callable(f): raise LuaErr("вызов " + tn(f))
    return f(*a)
class FS:
    def __init__(s, par, file): s.par, s.file, s.sc, s.n, s.ups, s.va, s.name, s.np, s.code = par, file, [{}], 0, [], False, "?", 0, None
    def dec(s, n): k = s.n; s.n += 1; s.sc[-1][n] = k; return k
    def find(s, n):
        for q in reversed(s.sc):
            if n in q: return q[n]
        if s.par:
            p = s.par.find(n)
            if p is not None: k = s.n; s.n += 1; s.ups.append((k, p)); s.sc[0][n] = k; return k
        return None
class N:
    __slots__ = ("ev", "mv", "set", "call")
    def __init__(s, ev, mv=None, set_=None): s.ev, s.mv, s.set = ev, mv, set_
def unq(v):
    if v[0] == "[": s = re.sub(r"^\[=*\[\n?|\]=*\]$", "", v); return s
    s = v[1:-1]; E = {"n": "\n", "t": "\t", "r": "\r", "a": "\a", "b": "\b", "f": "\f", "v": "\v", "\n": "\n"}
    def f(m):
        q = m.group(1)
        if q[0] == "x": return chr(int(q[1:], 16))
        if q[0] == "u": return chr(int(q[2:-1], 16))
        if q[0] == "z": return ""
        return chr(int(q)) if q[0].isdigit() else E.get(q, q)
    return re.sub(r"\\(x[\da-fA-F]{2}|u\{[\da-fA-F]+\}|z\s*|\d{1,3}|[\s\S])", f, s)
class C(lint.P):
    """Тот же разбор, что в lint.py, но на выходе готовые функции Python."""
    def __init__(s, src, file, G): super().__init__(src); s.G, s.file = G, file; s.fs = FS(None, file); s.fs.va = True
    def main(s): code = s.blk(("eof",)); s.fs.code = code; s.fs.name = s.file; return LF(s.fs, [])
    def var(s, n):
        k = s.fs.find(n)
        if k is not None:
            def st(fr, v): fr[k][0] = v
            return N(lambda fr: fr[k][0], None, st)
        G = s.G
        def g(fr):
            v = G.h.get(n)
            if v is None and n not in G.h: raise LuaErr("неизвестное имя " + n)
            return v
        return N(g, None, lambda fr, v: G.set(n, v))
    def exp(s, lim=0):
        if s.at("not") or s.at("-") or s.at("#"):
            o = s.cur()[1]; s.i += 1; e = s.exp(8).ev
            if o == "not": a = N(lambda fr: (lambda v: v is None or v is False)(e(fr)))
            elif o == "#": a = N(lambda fr: length(e(fr)))
            else:
                def neg(fr):
                    v = e(fr)
                    if type(v) in (int, float): return -v
                    if type(v) is T: return one(v.mt.get("__unm")(v))
                    h = getattr(v, "ar", None); return h("*", -1, False) if h else -num(v)
                a = N(neg)
        else: a = s.simple()
        while s.eat("::"): s.typ(); a = N(a.ev)
        while s.cur()[0] in ("op", "kw") and s.cur()[1] in s.PR and s.PR[s.cur()[1]][0] > lim:
            o = s.cur()[1]; s.i += 1; b = s.exp(s.PR[o][1])
            while s.eat("::"): s.typ()
            a = s.bin(o, a.ev, b.ev)
        return a
    def bin(s, o, a, b):
        if o == "and":
            def f(fr): v = a(fr); return b(fr) if v is not None and v is not False else v
        elif o == "or":
            def f(fr): v = a(fr); return v if v is not None and v is not False else b(fr)
        else:
            q = OPS[o]
            def f(fr): return q(a(fr), b(fr))
        return N(f)
    def simple(s):
        k, v, ln = s.cur()
        if k == "num":
            s.i += 1; q = v.replace("_", ""); x = int(q, 16) if q[:2] in ("0x", "0X") else int(q, 2) if q[:2] in ("0b", "0B") else int(q) if q.isdigit() else float(q); return N(lambda fr: x)
        if k == "str":
            s.i += 1
            if v[0] == "`":
                P_ = []
                for a, e in re.findall(r"((?:\\.|[^{\\])*)(?:\{((?:[^{}]|\{[^{}]*\})*)\})?", v[1:-1]):
                    if a: P_.append(unq('"' + a + '"'))
                    if e: c = C(e, s.file, s.G); c.fs = s.fs; P_.append(c.exp().ev)
                return N(lambda fr: "".join(q if type(q) is str else ts(q(fr)) for q in P_))
            x = unq(v); return N(lambda fr: x)
        if v in ("nil", "true", "false") and k == "kw": s.i += 1; x = {"nil": None, "true": True, "false": False}[v]; return N(lambda fr: x)
        if v == "..." and k == "op": s.i += 1; return N(lambda fr: fr[-1][0] if fr[-1] else None, lambda fr: list(fr[-1]))
        if s.at("{"): return s.tab()
        if s.eat("function"): return s.body()
        if s.eat("if"):
            L = [(s.exp().ev, (s.need("then"), s.exp().ev)[1])]
            while s.eat("elseif"): c = s.exp().ev; s.need("then"); L.append((c, s.exp().ev))
            s.need("else"); z = s.exp().ev
            def f(fr):
                for c, e in L:
                    q = c(fr)
                    if q is not None and q is not False: return e(fr)
                return z(fr)
            return N(f)
        return s.suf()
    def tab(s):
        s.need("{"); L = []
        while not s.eat("}"):
            if s.eat("["): k = s.exp().ev; s.need("]"); s.need("="); L.append((k, s.exp()))
            elif s.cur()[0] == "id" and s.t[s.i + 1][1] == "=" and s.t[s.i + 1][0] == "op": n = s.cur()[1]; s.i += 2; L.append((lambda fr, n=n: n, s.exp()))
            else: L.append((None, s.exp()))
            if not (s.eat(",") or s.eat(";")): s.need("}"); break
        last = L[-1][1] if L and L[-1][0] is None and L[-1][1].mv else None; L2 = [(k, e.ev) for k, e in (L[:-1] if last else L)]
        def f(fr):
            t = T(); n = 0
            for k, e in L2:
                if k is None:
                    n += 1; v = e(fr)
                    if v is not None: t.h[n] = v
                else: t.set(k(fr), e(fr))
            if last:
                for v in last.mv(fr):
                    n += 1
                    if v is not None: t.h[n] = v
            t.n = n; t.ln(); return t
        return N(f)
    def suf(s):
        k, v, ln = s.cur()
        if s.eat("("): e = s.exp(); s.need(")"); a = N(e.ev)
        elif k == "id": s.i += 1; a = s.var(v)
        else: s.need("выражение")
        a.call = False
        while True:
            if s.eat("."): n = s.name(); a = s.ix(a.ev, lambda fr, n=n: n)
            elif s.eat("["): e = s.exp().ev; s.need("]"); a = s.ix(a.ev, e)
            elif s.eat(":"): n = s.name(); a = s.cl(a.ev, s.args(), n, ln)
            elif s.at("(") or s.at("{") or s.cur()[0] == "str": a = s.cl(a.ev, s.args(), None, s.cur()[2])
            else: return a
    def ix(s, o, k):
        def st(fr, v): sidx(o(fr), k(fr), v)
        a = N(lambda fr: idx(o(fr), k(fr)), None, st); a.call = False; return a
    def cl(s, f, ar, n, ln):
        ev, last = [e.ev for e in (ar[:-1] if ar and ar[-1].mv else ar)], ar[-1].mv if ar and ar[-1].mv else None
        def go(fr):
            if n is None: q = f(fr); a = []
            else: o = f(fr); RT.line = ln; q = idx(o, n); a = [o]
            for e in ev: a.append(e(fr))
            if last: a += last(fr)
            RT.line = ln
            try: return q(*a) if type(q) is LF else call(q, a)
            except LuaErr as x:
                if not x.where: x.where = "%s:%d" % (s.file, RT.line if RT.file == s.file else ln)
                x.where += " < %s:%d%s" % (s.file, ln, " " + n if n else "") if x.where.count("<") < 6 else ""
                raise
            except (TypeError, AttributeError, ValueError, IndexError, KeyError, OverflowError) as x: 
                import traceback; tb = traceback.extract_tb(x.__traceback__)[-1]; raise LuaErr("%s: %s (%s:%d)" % (type(x).__name__, x, os.path.basename(tb.filename), tb.lineno), "%s:%d %s" % (s.file, ln, n or "")) from x
        def e1(fr): r = go(fr); return (r[0] if r else None) if type(r) is list else r
        def em(fr): r = go(fr); return r if type(r) is list else [r]
        a = N(e1, em); a.call = go; return a
    def args(s):
        if s.cur()[0] == "str": return [s.simple()]
        if s.at("{"): return [s.tab()]
        s.need("("); L = []
        if not s.eat(")"):
            L.append(s.exp())
            while s.eat(","): L.append(s.exp())
            s.need(")")
        return L
    def body(s, me=False, name="?"):
        fs = FS(s.fs, s.file); s.fs, old = fs, s.fs; fs.name = name
        if me: fs.dec("self")
        if s.eat("<"):
            while not s.eat(">"): s.i += 1
        s.need("(")
        while not s.eat(")"):
            if s.eat("..."): fs.va = True; s.ann()
            else: fs.dec(s.name()); s.ann()
            if not s.at(")"): s.need(",")
        fs.np = fs.n
        if s.eat(":"): s.typ()
        fs.code = s.blk(("end",)); s.need("end"); s.fs = old; ups = fs.ups
        return N(lambda fr: LF(fs, [fr[p] for _, p in ups]))
    def blk(s, stop):
        L = []
        while True:
            while s.eat(";"): pass
            k, v, ln = s.cur()
            if k == "eof" or v in stop and k == "kw":
                if k == "eof" and "eof" not in stop: raise lint.Bad("%s:%d: блок не закрыт" % (s.file, ln))
                return L
            f = s.stat()
            if f: L.append((ln, f))
    def sb(s, stop, names=()):
        s.fs.sc.append({}); ks = [s.fs.dec(n) for n in names]; c = s.blk(stop); s.fs.sc.pop(); return (c, ks) if names else c
    def many(s):
        L = [s.exp()]
        while s.eat(","): L.append(s.exp())
        ev, last = [e.ev for e in (L[:-1] if L[-1].mv else L)], L[-1].mv
        if len(ev) == 1 and not last: q = ev[0]; return lambda fr: [q(fr)]
        return (lambda fr: [e(fr) for e in ev] + last(fr)) if last else (lambda fr: [e(fr) for e in ev])
    def stat(s):
        k, v, ln = s.cur()
        if s.eat("@"): s.name(); return
        if s.eat("local"):
            if s.eat("function"):
                n = s.name(); q = s.fs.dec(n); b = s.body(name=n).ev
                def f(fr): fr[q] = [None]; fr[q][0] = b(fr)
                return f
            L = []
            while True:
                L.append(s.name()); s.ann()
                if s.eat("<"): s.name(); s.need(">")
                if not s.eat(","): break
            e = s.many() if s.eat("=") else None; ks = [s.fs.dec(n) for n in L]
            if len(ks) == 1 and e:
                q = ks[0]
                def f(fr): r = e(fr); fr[q] = [r[0] if r else None]
                return f
            def f(fr):
                r = e(fr) if e else ()
                for i, q in enumerate(ks): fr[q] = [r[i] if i < len(r) else None]
            return f
        if s.eat("function"):
            n = s.name(); a = s.var(n); me = False
            while s.eat("."): n = s.name(); a = s.ix(a.ev, lambda fr, n=n: n)
            if s.eat(":"): n = s.name(); a = s.ix(a.ev, lambda fr, n=n: n); me = True
            b = s.body(me, n).ev; st = a.set; return lambda fr: st(fr, b(fr))
        if s.eat("if"):
            L = []; c = s.exp().ev; s.need("then"); L.append((c, s.sb(("elseif", "else", "end")))); z = None
            while s.eat("elseif"): c = s.exp().ev; s.need("then"); L.append((c, s.sb(("elseif", "else", "end"))))
            if s.eat("else"): z = s.sb(("end",))
            s.need("end")
            def f(fr):
                for c, b in L:
                    q = c(fr)
                    if q is not None and q is not False: return run(b, fr)
                if z: return run(z, fr)
            return f
        if s.eat("while"):
            c = s.exp().ev; s.need("do"); s.loop += 1; b = s.sb(("end",)); s.loop -= 1; s.need("end")
            def f(fr):
                while True:
                    q = c(fr)
                    if q is None or q is False: return
                    r = run(b, fr)
                    if r is BRK: return
                    if r is not None and r is not CNT: return r
            return f
        if s.eat("repeat"):
            s.fs.sc.append({}); s.loop += 1; b = s.blk(("until",)); s.loop -= 1; s.need("until"); c = s.exp().ev; s.fs.sc.pop()
            def f(fr):
                while True:
                    r = run(b, fr)
                    if r is BRK: return
                    if r is not None and r is not CNT: return r
                    q = c(fr)
                    if q is not None and q is not False: return
            return f
        if s.eat("for"):
            L = [s.name()]; s.ann()
            while s.eat(","): L.append(s.name()); s.ann()
            if s.eat("="):
                a = s.exp().ev; s.need(","); z = s.exp().ev; st = s.exp().ev if s.eat(",") else None; s.need("do"); s.loop += 1; b, ks = s.sb(("end",), L); s.loop -= 1; s.need("end"); q = ks[0]
                def f(fr):
                    i, e, d = num(a(fr)), num(z(fr)), num(st(fr)) if st else 1
                    while i <= e if d > 0 else i >= e:
                        fr[q] = [i]; r = run(b, fr)
                        if r is BRK: return
                        if r is not None and r is not CNT: return r
                        i += d
                return f
            s.need("in"); e = s.many(); s.need("do"); s.loop += 1; b, ks = s.sb(("end",), L); s.loop -= 1; s.need("end")
            def f(fr):
                r = e(fr); it = r[0]
                if type(it) is T:
                    if it.mt and it.mt.get("__iter"): r = it.mt.get("__iter")(it); it = r[0]
                    else:
                        for kv in it.items():
                            for i, q in enumerate(ks): fr[q] = [kv[i] if i < 2 else None]
                            r = run(b, fr)
                            if r is BRK: return
                            if r is not None and r is not CNT: return r
                        return
                if it is None: raise LuaErr("обход nil")
                st, c = r[1] if len(r) > 1 else None, r[2] if len(r) > 2 else None
                while True:
                    v = call(it, [st, c]); v = v if type(v) is list else [v]
                    if not v or v[0] is None: return
                    c = v[0]
                    for i, q in enumerate(ks): fr[q] = [v[i] if i < len(v) else None]
                    r = run(b, fr)
                    if r is BRK: return
                    if r is not None and r is not CNT: return r
            return f
        if s.eat("do"): b = s.sb(("end",)); s.need("end"); return lambda fr: run(b, fr)
        if s.eat("return"):
            if s.cur()[0] == "eof" or s.cur()[1] in ("end", "else", "elseif", "until", ";"): return lambda fr: []
            return s.many()
        if s.eat("break"): return lambda fr: BRK
        if k == "id" and v == "continue" and s.t[s.i + 1][1] not in ("=", ".", "(", "[", ":", ","): s.i += 1; return lambda fr: CNT
        if k == "id" and v in ("type", "export") and s.t[s.i + 1][0] == "id":
            s.i += 1
            if v == "export": s.i += 1
            s.name()
            if s.eat("<"):
                while not s.eat(">"): s.i += 1
            s.need("="); s.typ(); return
        a = s.suf()
        if s.at("=") or s.at(","):
            L = [a]
            while s.eat(","): L.append(s.suf())
            s.need("="); e = s.many()
            if len(L) == 1: st = a.set; return lambda fr: st(fr, (e(fr) or [None])[0])
            def f(fr):
                r = e(fr)
                for i, q in enumerate(L): q.set(fr, r[i] if i < len(r) else None)
            return f
        o = s.cur()[1]
        if o in ("+=", "-=", "*=", "/=", "//=", "%=", "^=", "..="):
            s.i += 1; e = s.exp().ev; g, st, q = a.ev, a.set, OPS[o[:-1]]; return lambda fr: st(fr, q(g(fr), e(fr)))
        g = a.call
        if not g: raise lint.Bad("%s:%d: пустая строка" % (s.file, ln))
        def f(fr): g(fr)
        return f
# ---------- библиотеки ----------
def pat(p):
    """Шаблон Lua в выражение Python."""
    CL = dict(a="A-Za-z", d="0-9", l="a-z", u="A-Z", w="A-Za-z0-9", s=r"\s", p=r"!-/:-@\[-`{-~", x="0-9A-Fa-f", c=r"\x00-\x1f"); o = ""; i = 0
    if p[:1] == "^": o = r"\A"; i = 1
    while i < len(p):
        c = p[i]
        if c == "%":
            i += 1; c = p[i]; q = "[%s]" % CL[c] if c in CL else "[^%s]" % CL[c.lower()] if c.lower() in CL else re.escape(c)
        elif c == "[":
            j = i + 1; q = "["
            if p[j] == "^": q += "^"; j += 1
            while p[j] != "]" or j == i + 1:
                if p[j] == "%": j += 1; q += CL.get(p[j], re.escape(p[j]))
                else: q += "\\" + p[j] if p[j] in "[]\\" else p[j]
                j += 1
            i = j; q += "]"
        elif c == ".": q = "[\\s\\S]"
        elif c in "()": o += c; i += 1; continue
        elif c == "$" and i == len(p) - 1: o += r"\Z"; i += 1; continue
        else: q = re.escape(c)
        i += 1
        if i < len(p) and p[i] in "*+?-": q += {"*": "*", "+": "+", "?": "?", "-": "*?"}[p[i]]; i += 1
        o += q
    return re.compile(o)
def fmt(f, *a):
    a = list(a)
    def r(m):
        q = m.group(0)
        if q == "%%": return "%"
        v = a.pop(0) if a else None
        if q[-1] in "di": return (q[:-1] + "d") % int(num(v))
        if q[-1] in "xX": return q % int(num(v))
        if q[-1] == "s": return q % ts(v)
        if q[-1] == "q": return '"' + ts(v) + '"'
        if q[-1] == "c": return chr(int(v))
        return q % num(v)
    return re.sub(r"%(?:%|[-+ #0]*\d*(?:\.\d+)?[a-zA-Z])", r, f)
def sub(s, i, j=-1): n = len(s); i, j = int(i), int(j); i = max(n + i + 1, 1) if i < 0 else max(i, 1); j = n + j + 1 if j < 0 else min(j, n); return s[i - 1:j] if i <= j else ""
def gsub(s, p, r, n=None):
    c = [0]
    def f(m):
        c[0] += 1; g = m.groups() or (m.group(0),)
        if type(r) is str: return re.sub(r"%(.)", lambda q: (m.group(0) if q.group(1) == "0" else (m.groups() or (m.group(0),))[int(q.group(1)) - 1]) if q.group(1).isdigit() else q.group(1), r)
        v = r.get(g[0]) if type(r) is T else one(r(*g)); return m.group(0) if v is None or v is False else ts(v)
    out = pat(p).sub(f, s, count=int(n) if n else 0); return [out, c[0]]
def find(s, p, i=1, plain=None):
    i = int(i) - 1
    if plain: k = s.find(p, i); return [k + 1, k + len(p)] if k >= 0 else None
    m = pat(p).search(s, i); return [m.start() + 1, m.end(), *m.groups()] if m else None
def match(s, p, i=1): m = pat(p).search(s, int(i) - 1); return (list(m.groups()) or [m.group(0)]) if m else None
def gmatch(s, p): it = pat(p).finditer(s); return lambda *_: (lambda m: (list(m.groups()) or [m.group(0)]) if m else None)(next(it, None))
STR.update(format=fmt, sub=sub, len=lambda s: length(s), rep=lambda s, n, sep="": sep.join([s] * max(int(n), 0)), upper=lambda s: "".join(c.upper() if c.isascii() else c for c in s), lower=lambda s: "".join(c.lower() if c.isascii() else c for c in s), byte=lambda s, i=1, j=None: [ord(c) for c in sub(s, i, i if j is None else j)], char=lambda *a: "".join(chr(int(c)) for c in a), gsub=gsub, find=find, match=match, gmatch=gmatch, split=lambda s, d=",": T(s.split(d) if d else list(s)), reverse=lambda s: s[::-1])
def lib(**k): t = T(); [t.set(a, b) for a, b in k.items()]; return t
def sort(t, f=None):
    import functools; a = t.arr(); a.sort(key=functools.cmp_to_key((lambda x, y: -1 if one(f(x, y)) else 1 if one(f(y, x)) else 0) if f else (lambda x, y: -1 if lt(x, y) else 1 if lt(y, x) else 0)))
    for i, v in enumerate(a): t.h[i + 1] = v
def insert(t, *a):
    if len(a) == 1: t.set(t.ln() + 1, a[0]); return
    i = int(a[0]); n = t.ln()
    for k in range(n, i - 1, -1): t.h[k + 1] = t.h[k]
    t.n = n + 1 if n >= i - 1 else n; t.h[i] = a[1]
def remove(t, i=None):
    n = t.ln()
    if n == 0: return None
    i = n if i is None else int(i); v = t.h.get(i)
    if not 1 <= i <= n: return None
    for k in range(i, n): t.h[k] = t.h[k + 1]
    del t.h[n]; t.n = n - 1; return v
def clone(t): q = T(); q.h = dict(t.h); q.n = t.n; q.mt = t.mt; return q
def clear(t): t.h.clear(); t.n = 0
def tfind(t, v, i=1): return next((k for k in range(int(i), t.ln() + 1) if eq(t.h.get(k), v)), None)
def tmove(a, f, e, t, b=None):
    b = b or a; L = [a.get(i) for i in range(int(f), int(e) + 1)]; [b.set(int(t) + i, v) for i, v in enumerate(L)]; return b
def lnext(t, k=None):
    L = t.items(); i = 0 if k is None else next(j + 1 for j, q in enumerate(L) if eq(q[0], k)); return list(L[i]) if i < len(L) else None
def freeze(t): t.ro = True; return t
def noise(x, y=0, z=0):
    def h(a, b, c): q = (a * 374761393 + b * 668265263 + c * 2147483647) & 0xffffffff; q = ((q ^ (q >> 13)) * 1274126177) & 0xffffffff; return ((q ^ (q >> 16)) & 0xffff) / 32768 - 1
    x, y, z = float(x), float(y or 0), float(z or 0); X, Y, Z = math.floor(x), math.floor(y), math.floor(z); f = lambda t: t * t * (3 - 2 * t); u, v, w = f(x - X), f(y - Y), f(z - Z); L = lambda a, b, t: a + (b - a) * t
    return .6 * L(L(L(h(X, Y, Z), h(X + 1, Y, Z), u), L(h(X, Y + 1, Z), h(X + 1, Y + 1, Z), u), v), L(L(h(X, Y, Z + 1), h(X + 1, Y, Z + 1), u), L(h(X, Y + 1, Z + 1), h(X + 1, Y + 1, Z + 1), u), v), w)
import random; RND = random.Random(1)
def rnd(a=None, b=None): return RND.random() if a is None else RND.randint(1, int(a)) if b is None else RND.randint(int(a), int(b))
def buf(n): return Buf(bytearray(int(n)))
class Buf:
    TN = "buffer"; __slots__ = ("b",)
    def __init__(s, b): s.b = b
import struct
def rw(c): z = struct.calcsize(c); u, p = struct.Struct("<" + c).unpack_from, struct.Struct("<" + c).pack_into; m = (1 << 8 * z) - 1; fl = c in "fd"; return (lambda b, i: u(b.b, int(i))[0]), (lambda b, i, v: p(b.b, int(i), v if fl else (int(v) & m if c.isupper() else ((int(v) + (1 << 8 * z - 1)) & m) - (1 << 8 * z - 1))))
def fill(b, o, v, n=None): o = int(o); n = len(b.b) - o if n is None else int(n); b.b[o:o + n] = bytes([int(v) & 255]) * n
def bcopy(t, to, s, so=0, n=None): so = int(so or 0); n = len(s.b) - so if n is None else int(n); t.b[int(to):int(to) + n] = s.b[so:so + n]
U = lambda v: int(v) & 0xffffffff
def fold(f): return lambda *a: __import__("functools").reduce(f, [U(q) for q in a])
def glob():
    g = T(); D = dict(math=lib(floor=lambda x: math.floor(x) if math.isfinite(x) else x, ceil=lambda x: math.ceil(x) if math.isfinite(x) else x, abs=abs, max=lambda *a: max(a), min=lambda *a: min(a), sqrt=lambda x: math.sqrt(x) if x >= 0 else math.nan, sin=math.sin, cos=math.cos, tan=math.tan, asin=lambda x: math.asin(x) if abs(x) <= 1 else math.nan, acos=lambda x: math.acos(x) if abs(x) <= 1 else math.nan, atan=math.atan, atan2=math.atan2, exp=math.exp, log=lambda x, b=None: (math.log(x) if b is None else math.log(x, b)) if x > 0 else -math.inf, rad=math.radians, deg=math.degrees, pi=math.pi, huge=math.inf, random=rnd, randomseed=lambda n: RND.seed(n), noise=noise, fmod=math.fmod, sign=lambda x: (x > 0) - (x < 0), clamp=lambda x, a, b: max(a, min(b, x)) if a <= b else (_ for _ in ()).throw(LuaErr("clamp: min больше max")), round=lambda x: math.floor(x + .5) if x >= 0 else -math.floor(-x + .5), modf=lambda x: [math.trunc(x), x - math.trunc(x)], pow=pw, lerp=lambda a, b, t: a + (b - a) * t, map=lambda x, a, b, c, d: c + (x - a) * (d - c) / (b - a)),
        string=lib(**STR), table=lib(insert=insert, remove=remove, concat=lambda t, d="", i=1, j=None: d.join(ts(v) for v in t.arr()[int(i) - 1:j]), sort=sort, clone=clone, clear=clear, find=tfind, move=tmove, create=lambda n, v=None: T([v] * int(n)) if v is not None else T(), unpack=lambda t, i=1, j=None: [t.get(k) for k in range(int(i), int(j if j is not None else t.ln()) + 1)], pack=lambda *a: (lambda t: (t.set("n", len(a)), t)[1])(T(a)), freeze=freeze, isfrozen=lambda t: t.ro, maxn=lambda t: t.ln()),
        bit32=lib(bxor=fold(lambda a, b: a ^ b), band=fold(lambda a, b: a & b), bor=fold(lambda a, b: a | b), bnot=lambda a: U(~U(a)), rshift=lambda a, n: U(a) >> int(n), lshift=lambda a, n: U(U(a) << int(n)), extract=lambda a, f, w=1: (U(a) >> int(f)) & ((1 << int(w)) - 1)),
        buffer=lib(create=buf, len=lambda b: len(b.b), fill=fill, copy=bcopy, fromstring=lambda s: Buf(bytearray(s.encode("latin1"))), tostring=lambda b: b.b.decode("latin1"), **{a + n: f for n, c in (("u8", "B"), ("i8", "b"), ("u16", "H"), ("i16", "h"), ("u32", "I"), ("i32", "i"), ("f32", "f"), ("f64", "d")) for a, f in zip(("read", "write"), rw(c))}),
        utf8=lib(len=lambda s: len(s), char=lambda *a: "".join(chr(int(c)) for c in a), codes=lambda s: [lnext, T([ord(c) for c in s]), None], graphemes=lambda s: gmatch(s, ".")),
        type=lambda v=None: {"table": "table", "nil": "nil", "boolean": "boolean", "number": "number", "string": "string", "function": "function", "buffer": "buffer", "Vector3": "vector"}.get(tn(v), "userdata"), typeof=lambda v=None: tn(v), tostring=ts, tonumber=tonum, print=lambda *a: print(*[ts(v) for v in a]), select=lambda n, *a: len(a) if n == "#" else list(a[int(n) - 1:]) if n > 0 else list(a[int(n):]), next=lnext, pairs=lambda t: [lnext, t, None], ipairs=lambda t: [lambda q, i: [i + 1, q.get(i + 1)] if q.get(i + 1) is not None else None, t, 0], unpack=lambda t, *a: t.arr(), setmetatable=setmt, getmetatable=lambda t: t.mt if type(t) is T else None, rawget=lambda t, k: t.get(k), rawset=lambda t, k, v: t.set(k, v), rawequal=lambda a, b: a is b, rawlen=lambda t: t.ln(), error=err, assert_=None, pcall=pcall, xpcall=xpcall)
    D["assert"] = lambda *a: list(a) if a and a[0] is not None and a[0] is not False else (_ for _ in ()).throw(LuaErr(a[1] if len(a) > 1 else "assertion failed!")); del D["assert_"]; [g.set(k, v) for k, v in D.items()]; return g
def tonum(v=None, b=10):
    if type(v) in (int, float): return v
    if type(v) is not str: return None
    try: return int(v, int(b)) if b != 10 else num(v.strip()) if v.strip()[:2].lower() != "0x" else int(v.strip(), 16)
    except (LuaErr, ValueError): return None
def setmt(t, m): t.mt = m; return t
def err(v=None, lvl=None): raise LuaErr(v)
def pcall(f, *a):
    try: r = call(f, a); return [True] + (r if type(r) is list else [r])
    except LuaErr as x: return [False, x.v if type(x.v) is T else "%s (%s)" % (x.v, x.where)]
def xpcall(f, h, *a):
    old = RT.file, RT.line
    try: r = call(f, a); return [True] + (r if type(r) is list else [r])
    except LuaErr as x: RT.file, RT.line = old; r = h(x.v if type(x.v) is T else "%s (%s)" % (x.v, x.where)); return [False] + (r if type(r) is list else [r])
