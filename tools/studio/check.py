"""Быстрая проверка .luau без Studio: сходятся ли скобки и end, нет ли неизвестных имён. python tools/studio/check.py [файлы]"""
import re, sys, glob, os
if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8")
G = set("""_G _VERSION assert error getmetatable ipairs next pairs pcall print rawequal rawget rawset rawlen require select setmetatable tonumber tostring type typeof unpack xpcall newproxy
math string table coroutine os utf8 bit32 buffer task debug game workspace script plugin shared warn tick time wait delay spawn elapsedTime vector
Vector3 Vector2 CFrame Color3 UDim2 UDim Instance Enum Ray Region3 Region3int16 Vector3int16 Vector2int16 TweenInfo NumberRange NumberSequence NumberSequenceKeypoint ColorSequence ColorSequenceKeypoint
Rect BrickColor PhysicalProperties RaycastParams OverlapParams Random DateTime Font Content Faces Axes PathWaypoint nil true false self""".split())
KW = set("and break continue do else elseif end for function if in local not or repeat return then until while".split())
TOK = re.compile(r'--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[.*?\]\2\]|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`|0[xX][0-9a-fA-F_]+|\d[\d_]*\.?\d*(?:[eE][+-]?\d+)?|\.\d+|[A-Za-z_]\w*|\.\.\.|\.\.=|//=|[-+*/%^]=|::|->|==|~=|<=|>=|\.\.|//|\n|\S', re.S)
def check(path):
    src = open(path, encoding="utf-8").read(); T = []; line = 1
    for m in TOK.finditer(src):
        t = m.group()
        if t == "\n": T.append(("\n", line)) if not T or T[-1][0] != "\n" else None; line += 1; continue
        if not t.startswith("--"): T.append((t, line))
        line += t.count("\n")
    err = []; i = 0; scopes = [set()]; blocks = []; n = len(T)
    tk = lambda k: T[k][0] if 0 <= k < n else ""
    name = lambda t: re.match(r"[A-Za-z_]\w*$", t) and t not in KW
    def nl(k):
        while tk(k) == "\n": k += 1
        return k
    def skip_type(k):
        """одно выражение типа, вернуть место после него"""
        k = nl(k)
        while True:
            t = tk(k)
            if t in "({" and t: 
                d = 0
                while k < n:
                    if tk(k) in ("(", "{"): d += 1
                    if tk(k) in (")", "}"): d -= 1
                    k += 1
                    if d == 0: break
            elif t == "typeof": k += 1; continue
            else:
                k += 1
                while tk(k) == ".": k += 2
                if tk(k) == "<":
                    d = 0
                    while k < n:
                        if tk(k) == "<": d += 1
                        if tk(k) == ">": d -= 1
                        k += 1
                        if d == 0: break
            if tk(k) == "?": k += 1
            j = k if tk(k) != "\n" else k
            if tk(j) in ("->", "|", "&"): k = nl(j + 1); continue
            return k
    def params(k, S):
        k += 1
        while tk(k) != ")" and k < n:
            t = tk(k)
            if name(t): S.add(t); k += 1
            else: k += 1; 
            if tk(k) == ":": k = skip_type(k + 1)
        k += 1
        if tk(k) == ":": k = skip_type(k + 1)
        return k
    pend = None; br = []
    while i < n:
        t, ln = T[i]
        if t == "\n": i += 1; continue
        p = tk(i - 1) if tk(i - 1) != "\n" else tk(i - 2) if False else tk(i - 1)
        if t in ("type", "export") and p in ("\n", "", "end") and (tk(i + 1) == "type" or name(tk(i + 1))) and (t == "export" or tk(i + 2) in ("=", "<")):
            while tk(i) != "=": i += 1
            i = skip_type(i + 1); continue
        if t == "::": i = skip_type(i + 1); continue
        if t == "local":
            if tk(i + 1) == "function": scopes[-1].add(tk(i + 2)); i += 1; T[i + 1] = (tk(i + 1), ln); continue
            k = i + 1; new = []
            while True:
                new.append(tk(k)); k += 1
                if tk(k) == ":": k = skip_type(k + 1)
                if tk(k) == ",": k += 1; continue
                break
            # правая часть видит старые имена: добавим имена в конце строки, но для простоты сразу
            scopes[-1].update(new); i = k; continue
        if t == "function":
            S = set(); k = i + 1
            if name(tk(k)):
                if tk(k + 1) in (".", ":"):
                    if not any(tk(k) in s for s in scopes): err.append(f"{ln}: неизвестно {tk(k)}")
                    if tk(k + 1) == ":": S.add("self")
                elif not any(tk(k) in s for s in scopes): scopes[-1].add(tk(k))
                while tk(k) != "(" and tk(k) != "<": k += 1
            if tk(k) == "<":
                while tk(k) != "(": k += 1
            k = params(k, S); scopes.append(S); blocks.append(("function", ln)); i = k; continue
        if t == "for":
            k = i + 1; S = set()
            while tk(k) not in ("in", "="):
                if name(tk(k)): S.add(tk(k))
                k += 1
                if tk(k) == ":": k = skip_type(k + 1)
            pend = S; i = k + 1; continue
        if t == "do": scopes.append(pend or set()); pend = None; blocks.append(("do", ln)); i += 1; continue
        if t == "then": scopes.append(set()); blocks.append(("then", ln)); i += 1; continue
        if t == "repeat": scopes.append(set()); blocks.append(("repeat", ln)); i += 1; continue
        if t in ("else", "elseif"):
            if not blocks or blocks[-1][0] != "then": err.append(f"{ln}: лишний {t}")
            elif t == "elseif": scopes.pop(); blocks.pop()
            else: scopes[-1] = set()
            i += 1; continue
        if t in ("end", "until"):
            if not blocks or (t == "until") != (blocks[-1][0] == "repeat"): err.append(f"{ln}: лишний {t}, открыт {blocks[-1:]}")
            else: blocks.pop(); scopes.pop()
            i += 1; continue
        if t in "({[" and len(t) == 1: br.append((t, ln))
        elif t in ")}]" and len(t) == 1:
            if not br or "({["[")}]".index(t)] != br[-1][0]: err.append(f"{ln}: скобка {t}, открыта {br[-1:]}"); break
            br.pop()
        elif name(t) and p not in (".", ":") and not any(t in s for s in scopes) and t not in G:
            if t != "_" and not (tk(i + 1) == "=" and br and br[-1][0] == "{"): err.append(f"{ln}: неизвестно {t}")
        i += 1
    if blocks: err.append(f"не закрыто: {blocks[-3:]}")
    if br: err.append(f"не закрыта скобка: {br[-3:]}")
    return err
files = [] if __name__ != "__main__" else sys.argv[1:] or [f for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "**", "*.luau"), recursive=True) if "Art" not in f]
bad = 0
for f in files:
    e = check(f)
    if e: bad += 1; print(f); [print("   ", x) for x in e[:8]]
if __name__ == "__main__": print("проверено", len(files), "плохих", bad); sys.exit(1 if bad or not files else 0)
