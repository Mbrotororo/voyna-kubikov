"""Проверка Luau без Studio: разбор текста целиком и поиск неизвестных имён. python tools/studio/lint.py [файлы]; без файлов проверяет весь src."""
import re, sys, os, glob
sys.stdout.reconfigure(encoding="utf-8"); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KW = set("and break do else elseif end false for function if in local nil not or repeat return then true until while".split())
GL = set("game workspace script require print warn error assert type typeof pairs ipairs next select tostring tonumber pcall xpcall setmetatable getmetatable rawget rawset rawequal rawlen unpack newproxy math string table task os debug coroutine bit32 utf8 buffer vector shared _G _VERSION tick time wait spawn delay plugin loadstring Instance Vector3 Vector2 CFrame Color3 UDim UDim2 Enum Ray Region3 BrickColor TweenInfo NumberRange NumberSequence NumberSequenceKeypoint ColorSequence ColorSequenceKeypoint Rect RaycastParams OverlapParams Random Font DateTime Content PhysicalProperties Axes Faces PathWaypoint DockWidgetPluginGuiInfo SharedTable settings elapsedTime gcinfo".split())
TK = re.compile(r"""(?P<ws>\s+)|(?P<com>--\[(?P<q>=*)\[.*?\](?P=q)\]|--[^\n]*)|(?P<str>\[(?P<r>=*)\[.*?\](?P=r)\]|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|(?P<num>0[xX][\da-fA-F_]+|0[bB][01_]+|(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?)|(?P<id>[A-Za-z_]\w*)|(?P<op>\.\.\.|\.\.=|//=|==|~=|<=|>=|\+=|-=|\*=|/=|%=|\^=|->|::|\.\.|//|[-+*/%^#<>=(){}\[\];:,.?|&@])""", re.S)
class Bad(Exception): pass
class P:
    def __init__(s, src):
        s.t = []; i = 0; line = 1
        while i < len(src):
            m = TK.match(src, i)
            if not m: raise Bad("%d: непонятный знак %r" % (line, src[i]))
            k = m.lastgroup if m.lastgroup not in ("q", "r") else ("com" if m.group("com") else "str"); k = next(n for n in ("ws", "com", "str", "num", "id", "op") if m.group(n) is not None)
            if k not in ("ws", "com"): s.t.append(("kw" if k == "id" and m.group() in KW else k, m.group(), line))
            line += m.group().count("\n"); i = m.end()
        s.t.append(("eof", "", line)); s.i = 0; s.sc = [set()]; s.un = []; s.loop = 0; s.va = [True]; s.unused = []
    def cur(s): return s.t[s.i]
    def at(s, v): return s.cur()[1] == v and s.cur()[0] in ("kw", "op")
    def eat(s, v):
        if s.at(v): s.i += 1; return True
        return False
    def need(s, v):
        if not s.eat(v): raise Bad("%d: нужно %r, а стоит %r" % (s.cur()[2], v, s.cur()[1]))
    def name(s):
        if s.cur()[0] != "id": raise Bad("%d: нужно имя, а стоит %r" % (s.cur()[2], s.cur()[1]))
        s.i += 1; return s.t[s.i - 1][1]
    def dec(s, n): s.sc[-1].add(n)
    def use(s, n, ln):
        if n not in GL and not any(n in q for q in s.sc): s.un.append((ln, n))
    # ---- типы
    def typ(s):
        s.eat("|") or s.eat("&"); s.typ1()
        while s.eat("|") or s.eat("&"): s.typ1()
    def typ1(s):
        k, v, ln = s.cur()
        if s.eat("..."): s.typ1()
        elif k == "str" or v in ("nil", "true", "false"): s.i += 1
        elif s.eat("{"):
            while not s.eat("}"):
                if s.eat("["): s.typ(); s.need("]"); s.need(":"); s.typ()
                elif s.cur()[0] in ("id", "kw") and s.t[s.i + 1][1] == ":": s.i += 2; s.typ()
                else: s.typ()
                s.eat(",") or s.eat(";")
        elif s.at("(") or s.at("<"):
            if s.eat("<"):
                while not s.eat(">"): s.i += 1
            s.need("(")
            while not s.eat(")"):
                if s.cur()[0] == "id" and s.t[s.i + 1][1] == ":": s.i += 2
                s.typ(); s.eat(",")
            if s.eat("->"): s.typ()
        elif k == "id":
            s.i += 1
            if v == "typeof" and s.eat("("): s.exp(); s.need(")")
            while s.eat("."): s.name()
            if s.eat("<"):
                while not s.eat(">"): s.typ(); s.eat(",")
        else: raise Bad("%d: нужен тип, а стоит %r" % (ln, v))
        while s.eat("?"): pass
        if s.eat("->"): s.typ()
    def ann(s):
        if s.eat(":"): s.typ()
    # ---- выражения
    PR = {"or": (1, 1), "and": (2, 2), "<": (3, 3), ">": (3, 3), "<=": (3, 3), ">=": (3, 3), "~=": (3, 3), "==": (3, 3), "..": (5, 4), "+": (6, 6), "-": (6, 6), "*": (7, 7), "/": (7, 7), "//": (7, 7), "%": (7, 7), "^": (10, 9)}
    def exp(s, lim=0):
        if s.at("not") or s.at("-") or s.at("#"): s.i += 1; s.exp(8)
        else: s.simple()
        while s.eat("::"): s.typ()
        while s.cur()[0] in ("op", "kw") and s.cur()[1] in s.PR and s.PR[s.cur()[1]][0] > lim:
            q = s.PR[s.cur()[1]][1]; s.i += 1; s.exp(q)
            while s.eat("::"): s.typ()
    def simple(s):
        k, v, ln = s.cur()
        if k in ("num", "str") or v in ("nil", "true", "false"):
            s.i += 1
            if k == "str" and v[0] == "`":
                for q in re.findall(r"(?<!\\)\{(.*?)\}", v): p = P(q); p.sc = s.sc; p.exp(); s.un += [(ln, n) for _, n in p.un]
        elif v == "..." and k == "op":
            if not s.va[-1]: raise Bad("%d: ... вне функции с ..." % ln)
            s.i += 1
        elif s.at("{"): s.tab()
        elif s.eat("function"): s.body()
        elif s.eat("if"):
            s.exp(); s.need("then"); s.exp()
            while s.eat("elseif"): s.exp(); s.need("then"); s.exp()
            s.need("else"); s.exp()
        else: s.suf()
    def tab(s):
        s.need("{")
        while not s.eat("}"):
            if s.eat("["): s.exp(); s.need("]"); s.need("="); s.exp()
            elif s.cur()[0] == "id" and s.t[s.i + 1][1] == "=" and s.t[s.i + 1][0] == "op": s.i += 2; s.exp()
            else: s.exp()
            if not (s.eat(",") or s.eat(";")): s.need("}"); break
    def suf(s):
        k, v, ln = s.cur(); call = False
        if s.eat("("): s.exp(); s.need(")"); lv = False
        else: s.name() if k == "id" else s.need("выражение"); s.use(v, ln); lv = True
        while True:
            if s.eat("."): s.name(); lv, call = True, False
            elif s.eat("["): s.exp(); s.need("]"); lv, call = True, False
            elif s.eat(":"): s.name(); s.args(); lv, call = False, True
            elif s.at("(") or s.at("{") or s.cur()[0] == "str": s.args(); lv, call = False, True
            else: return lv, call
    def args(s):
        if s.cur()[0] == "str": s.i += 1
        elif s.at("{"): s.tab()
        else:
            s.need("(")
            if not s.eat(")"):
                s.exp()
                while s.eat(","): s.exp()
                s.need(")")
    def body(s, me=False):
        s.sc.append({"self"} if me else set()); va = False
        if s.eat("<"):
            while not s.eat(">"): s.i += 1
        s.need("(")
        while not s.eat(")"):
            if s.eat("..."): va = True; s.ann()
            else: s.dec(s.name()); s.ann()
            if not s.at(")"): s.need(",")
        if s.eat(":"): s.typ()
        s.va.append(va); lp, s.loop = s.loop, 0; s.block(("end",)); s.need("end"); s.loop = lp; s.va.pop(); s.sc.pop()
    # ---- команды
    def scoped(s, stop): s.sc.append(set()); s.block(stop); s.sc.pop()
    def block(s, stop):
        while True:
            while s.eat(";"): pass
            k, v, ln = s.cur()
            if k == "eof" or v in stop and k == "kw":
                if k == "eof" and "eof" not in stop: raise Bad("%d: файл кончился, а блок не закрыт" % ln)
                return
            if s.stat(): 
                while s.eat(";"): pass
                if not (s.cur()[0] == "eof" and "eof" in stop or s.cur()[1] in stop): raise Bad("%d: после return или break стоит %r" % (s.cur()[2], s.cur()[1]))
                return
    def stat(s):
        k, v, ln = s.cur()
        if s.eat("@"): s.name(); return
        if s.eat("local"):
            if s.eat("function"): s.dec(s.name()); s.body(); return
            L = []
            while True:
                L.append(s.name()); s.ann()
                if s.eat("<"): s.name(); s.need(">")
                if not s.eat(","): break
            if s.eat("="):
                s.exp()
                while s.eat(","): s.exp()
            [s.dec(n) for n in L]
        elif s.eat("function"):
            n = s.name(); s.use(n, ln); me = False
            while s.eat("."): s.name()
            if s.eat(":"): s.name(); me = True
            s.body(me)
        elif s.eat("if"):
            s.exp(); s.need("then"); s.scoped(("elseif", "else", "end"))
            while s.eat("elseif"): s.exp(); s.need("then"); s.scoped(("elseif", "else", "end"))
            if s.eat("else"): s.scoped(("end",))
            s.need("end")
        elif s.eat("while"): s.exp(); s.need("do"); s.loop += 1; s.scoped(("end",)); s.loop -= 1; s.need("end")
        elif s.eat("repeat"): s.sc.append(set()); s.loop += 1; s.block(("until",)); s.loop -= 1; s.need("until"); s.exp(); s.sc.pop()
        elif s.eat("for"):
            L = [s.name()]; s.ann()
            while s.eat(","): L.append(s.name()); s.ann()
            if s.eat("="): s.exp(); s.need(","); s.exp(); s.eat(",") and s.exp()
            else:
                s.need("in"); s.exp()
                while s.eat(","): s.exp()
            s.need("do"); s.sc.append(set(L)); s.loop += 1; s.block(("end",)); s.loop -= 1; s.sc.pop(); s.need("end")
        elif s.eat("do"): s.scoped(("end",)); s.need("end")
        elif s.eat("return"):
            if not (s.cur()[0] == "eof" or s.cur()[1] in ("end", "else", "elseif", "until", ";")):
                s.exp()
                while s.eat(","): s.exp()
            return True
        elif s.eat("break") or k == "id" and v == "continue" and s.t[s.i + 1][1] not in ("=", ".", "(", "[", ":", ","):
            if v == "continue": s.i += 1
            if not s.loop: raise Bad("%d: %s вне цикла" % (ln, v))
            return True
        elif k == "id" and v in ("type", "export") and s.t[s.i + 1][0] == "id":
            s.eat("x"); s.i += 1
            if v == "export": s.i += 1
            s.name()
            if s.eat("<"):
                while not s.eat(">"): s.i += 1
            s.need("="); s.typ()
        else:
            lv, call = s.suf()
            if s.at("=") or s.at(","):
                while s.eat(","): lv &= s.suf()[0]
                if not lv: raise Bad("%d: слева от = не переменная" % ln)
                s.need("="); s.exp()
                while s.eat(","): s.exp()
            elif s.cur()[1] in ("+=", "-=", "*=", "/=", "//=", "%=", "^=", "..="): s.i += 1; s.exp()
            elif not call: raise Bad("%d: строка начинается с %r и ничего не делает" % (ln, v))
bad = 0; F = sys.argv[1:] or sorted(glob.glob(ROOT + "/src/**/*.luau", recursive=True))
for f in F:
    try: p = P(open(f, encoding="utf-8").read()); p.block(("eof",)); er = ["%d: неизвестное имя %s" % q for q in p.un]
    except Bad as e: er = [str(e)]
    bad += len(er); [print(os.path.relpath(f, ROOT).replace("\\", "/") + ":" + q) for q in er]
print("проверено", len(F), "ошибок", bad)
