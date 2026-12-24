"""Уличная мелочь, деревья и памятники. Мелочь и деревья стоят целиком (prop), середина коробки в земле. Памятники и фонтан ломаются как дома."""
from ckit import *
from ckit import _ico
from kit import card
Y = np.array((0, 1., 0)); Z = np.array((0, 0, 1.)); X_ = np.array((1., 0, 0)); TAU = math.tau
def unit(v): v = np.array(v, float); return v / (np.linalg.norm(v) or 1)
def small(S, H, n, r, h, hp, mat="metal"): return model(S, H, S, n, prop=dict(r=r, h=h, hp=hp, mat=mat, c=S / 2))


# ---------- общие приёмы ----------
def _st(m, along, around, r, n):
    """рисунок для гранёной поверхности: функция (ряд, грань) -> место на полосе"""
    if m not in SKIN: return lambda a, i: (0., 0.)
    h = STRIP[SKIN[m]][2]
    if STRIP[SKIN[m]][4]: w = h * max(1, round(TAU * r / h)) / n; return lambda a, i: (along[a], i * w)
    w = around / n; return lambda a, i: (i * w, -along[a])


def loft(k, P, S, m, n=8, t=1., vox=True, ref=None, caps=(.4, .4), ph=0., sm=1):
    """мягкая труба по точкам P. S: толщина в каждой точке, число или (вбок, вверх). ref: куда смотрит «верх» сечения. caps: насколько выпуклы торцы, None открыт. sm: на сколько частей скруглить каждый отрезок"""
    P = [np.array(p, float) for p in P]; S = [(q, q) if np.isscalar(q) else q for q in S]
    if sm > 1:  # плавная линия через все точки, толщина тоже плавная
        Q = [np.array((*p, *z)) for p, z in zip(P, S)]; Q = [2 * Q[0] - Q[1]] + Q + [2 * Q[-1] - Q[-2]]; O = []
        for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): O += [.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) for f in (j / sm for j in range(sm))]
        O.append(Q[-2]); P = [q[:3] for q in O]; S = [(max(.03, q[3]), max(.03, q[4])) for q in O]
    T = [unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) for i in range(len(P))]
    ref = np.array(ref, float) if ref is not None else (Y if abs(T[0][1]) < .9 else Z); s = unit(np.cross(T[0], ref)); G = []; L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    for p, (a, b), d in zip(P, S, T):
        s = unit(s - d * (s @ d)); v = np.cross(s, d); G.append([(p + s * math.cos(e) * a + v * math.sin(e) * b, unit(s * math.cos(e) / a + v * math.sin(e) / b)) for e in (ph + TAU * i / n for i in range(n))])
    H = []
    for q in range(len(G)):  # нормали по самой поверхности: видны утолщения и сужения
        a, b = G[max(0, q - 1)], G[min(len(G) - 1, q + 1)]; H.append([(lambda w, o: unit(w if w @ o > 0 else -w) if abs(unit(w) @ o) > .2 else o)(np.cross(b[i][0] - a[i][0], G[q][(i + 1) % n][0] - G[q][i - 1][0]), G[q][i][1]) for i in range(n)])
    G = [[(v[0], w) for v, w in zip(g, h)] for g, h in zip(G, H)]; rm = max(max(q) for q in S); f = _st(m, L, TAU * rm, rm, n)
    for q in range(len(P) - 1):
        if vox: d = P[q + 1] - P[q]; l = np.linalg.norm(d); x = d / l; z = unit(np.cross(x, Y if abs(x[1]) < .95 else Z)); r = (sum(S[q]) + sum(S[q + 1])) / 4; k.fill((P[q] + P[q + 1]) / 2, np.array((l / 2 + r * .3, max(r, .5), max(r, .5))), np.stack([x, np.cross(z, x), z], 1), MAT[m][2], r)
        for i in range(n): j = (i + 1) % n; k.face(m, [G[q][i][0], G[q + 1][i][0], G[q + 1][j][0], G[q][j][0]], [G[q][i][1], G[q + 1][i][1], G[q + 1][j][1], G[q][j][1]], t, st=[f(q, i), f(q + 1, i), f(q + 1, i + 1), f(q, i + 1)] if m in SKIN else None)
    for g, p, d, sz, c in ((G[0], P[0], -T[0], S[0], caps[0]), (G[-1], P[-1], T[-1], S[-1], caps[1])):
        if c is None: continue
        e = p + d * min(sz) * c
        for i in range(n): a, b = g[i], g[(i + 1) % n]; k.face(m, [a[0], b[0], e], [unit(a[1] * c + d), unit(b[1] * c + d), d] if c else d, t, st=[(q[0], q[1] if abs(d[1]) < .7 else q[2]) for q in (a[0], b[0], e)] if m in SKIN else None)


def lathe(k, x, z, prof, m, n=12, t=1., vox=True, smooth=False, ph=0.):
    """тело вращения. prof: точки (радиус, высота) от низа снаружи, через верх, внутрь чаши"""
    prof = [(float(r), float(y)) for r, y in prof]; E = []; L = [0.]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]): E.append(unit((y1 - y0, r0 - r1))); L.append(L[-1] + math.hypot(r1 - r0, y1 - y0))
    rm = max(r for r, _ in prof); f = _st(m, L, TAU * rm, rm, n); D = [(math.cos(ph + TAU * i / n), math.sin(ph + TAU * i / n)) for i in range(n)]
    for q, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
        if L[q + 1] - L[q] < 1e-6: continue
        a = unit(E[q] + E[q - 1]) if smooth and q else E[q]; b = unit(E[q] + E[q + 1]) if smooth and q + 1 < len(E) else E[q]; flat = abs(E[q][1]) > .98
        for i in range(n):
            c, d = D[i], D[(i + 1) % n]; V = [(c, r0, y0, a, q, i), (c, r1, y1, b, q + 1, i), (d, r1, y1, b, q + 1, i + 1), (d, r0, y0, a, q, i + 1)]; V = [v for v in V if v[1] > 1e-6 or v[0] is c]
            P = [(x + v[0][0] * v[1], v[2], z + v[0][1] * v[1]) for v in V]; k.face(m, P, [np.array((v[0][0] * v[3][0], v[3][1], v[0][1] * v[3][0])) for v in V], t, st=([(p[0], p[2]) for p in P] if flat else [f(v[4], v[5]) for v in V]) if m in SKIN else None)
    if vox:
        xx, zz = np.meshgrid(np.arange(k.W) + .5 - x, np.arange(k.D) + .5 - z); rr = np.hypot(xx, zz)
        for y in range(max(0, int(min(y for _, y in prof))), min(k.H, math.ceil(max(y for _, y in prof)))):
            g = y + .5; C_ = [r0 + (r1 - r0) * (g - y0) / (y1 - y0) for (r0, y0), (r1, y1) in zip(prof, prof[1:]) if min(y0, y1) <= g < max(y0, y1)]; ins = np.zeros(rr.shape, bool)
            for r in C_: ins ^= rr < max(r, .72)
            k.v[y][ins] = MAT[m][2]
def ball(k, c, r, m, n=12, q=6, t=1., vox=True): lathe(k, c[0], c[2], [(r * math.sin(math.pi * i / q), c[1] - r * math.cos(math.pi * i / q)) for i in range(q + 1)], m, n, t, vox, True)
def poly(k, P, m, n, t=1.):
    """плоский выпуклый многоугольник без кубиков"""
    P = [np.array(p, float) for p in P]; k.face(m, P, np.array(n, float), t)
def disc(k, c, r, m, n=8, axis=Z, t=1., ph=0.):
    c = np.array(c, float); axis = unit(axis); s = unit(np.cross(Y, axis)) if abs(axis[1]) < .9 else np.array((1., 0, 0)); v = np.cross(axis, s); poly(k, [c + (s * math.cos(ph + TAU * i / n) + v * math.sin(ph + TAU * i / n)) * r for i in range(n)], m, axis, t)
def deco(k, c, s, m, r=None, t=1., skip=""): k.box(c, s, m, r, t=t, vox=False, skip=skip)  # украшение без кубиков


# ---------- фонари ----------
def band(k, c, y, r, m, h=.25, n=8): lathe(k, c, c, [(r + .1, y - h), (r + .1, y + h), (r - .08, y + h + .12)], m, n, vox=False)  # обруч на столбе
def led(k, p, d, L=3.6):
    """плоская светодиодная голова от точки p в сторону d (вдоль z): цельный корпус со скошенным верхом, снизу в рамке плафон, сверху рёбра и датчик"""
    p = np.array(p, float); D = np.array((0, .07, d)); D /= np.linalg.norm(D); U = np.cross(D, (1, 0, 0)); U = U if U[1] > 0 else -U; X = np.array((1., 0, 0)); at = lambda a, b, h: p + X * a + D * b + U * h
    O = [(-.3, 0), (-.96, L * .27), (-.96, L * .86), (-.62, L), (.62, L), (.96, L * .86), (.96, L * .27), (.3, 0)]; m = (0, L * .55); f = lambda q, s, h: at(m[0] + (q[0] - m[0]) * s, m[1] + (q[1] - m[1]) * s, h)
    for a, b in zip(O, O[1:] + O[:1]):
        n = unit(X * (b[1] - a[1]) - D * (b[0] - a[0])); n = n if n @ (X * (a[0] + b[0]) / 2 + D * ((a[1] + b[1]) / 2 - m[1])) > 0 else -n
        poly(k, [at(*a, -.2), at(*b, -.2), at(*b, .14), at(*a, .14)], "c_grey", n); poly(k, [at(*a, .14), at(*b, .14), f(b, .72, .38), f(a, .72, .38)], "c_grey", unit(n * .6 + U), 1.08)
    poly(k, [f(q, .72, .38) for q in O], "c_grey", U, 1.12); poly(k, [at(*q, -.2) for q in O], "c_grey", -U, .8); a, b, e = .68, L * .3, L * .86; R_ = [(-a, b), (a, b), (a, e), (-a, e)]
    for q, r, n in zip(R_, R_[1:] + R_[:1], (-D, X, D, -X)): poly(k, [at(*q, -.2), at(*r, -.2), at(*r, -.34), at(*q, -.34)], "c_white", n)
    poly(k, [at(*q, -.34) for q in R_], "lampY", -U); M = np.stack([X, U, D], 1)
    for q in range(4): k.box(at(0, L * (.34 + q * .1), .45), (1.1, .2, .1), "c_steel", M, vox=False, skip="dlr")
    k.box(at(0, L * .8, .5), (.3, .34, .3), "c_dark", M, vox=False, skip="d")
def foot(k, c, r):
    """бетонный стакан и фланец с болтами у основания столба"""
    lathe(k, c, c, [(r * 2.7, -1), (r * 2.6, .4), (0, .45)], "cnc", 6, .95); deco(k, (c, .55, c), (r * 3.4, .22, r * 3.4), "c_dark", skip="d"); [deco(k, (c + a * r * 1.35, .78, c + b * r * 1.35), (.22, .26, .22), "c_steel", skip="d") for a in (-1, 1) for b in (-1, 1)]
def door(k, c, y, r, w, h): deco(k, (c, y, c + r), (w, h, .16), "c_steel", skip="b"); deco(k, (c + w * .3, y, c + r + .13), (.12, .32, .1), "c_black", skip="b")  # дверца с замком


@small(14, 36, 2, .5, 32, 60)
def fonar(k, i):
    c = 7
    if i == 0:  # современный: труба, плавный рожок, плоская голова
        foot(k, c, .6); loft(k, [(c, .5, c), (c, 9, c)], [.62, .55], "c_grey", 8, caps=(None, None)); lathe(k, c, c, [(.62, 8.8), (.66, 9.4), (.42, 9.9)], "c_steel", 8, vox=False); door(k, c, 4.4, .6, .62, 2.2); band(k, c, 14, .42, "c_steel", .1)
        loft(k, [(c, 9.5, c), (c, 29, c)], [.44, .32], "c_grey", 8, caps=(None, None)); loft(k, [(c, 29, c), (c, 31, c + .12), (c, 32.7, c + .6), (c, 33.9, c + 1.45), (c, 34.5, c + 2.5), (c, 34.7, c + 3.35)], [.32, .31, .29, .27, .24, .17], "c_grey", 8, vox=False, caps=(None, None)); led(k, (c, 34.72, c + 3.1), 1, 3.6)
        lathe(k, c, c, [(.42, 28.7), (.42, 29.3)], "c_steel", 8, vox=False)
    else:  # под старину: чугунный столб с каннелюрами, завиток и подвесной фонарь
        lathe(k, c, c, [(1.9, -1), (1.9, .6), (1.25, 1.4), (1.05, 4.2), (1.35, 4.5), (1.3, 4.9), (.7, 5.5), (.78, 7.4), (.5, 8.)], "c_dark", 8, 1., ph=.39)
        for q in range(8):
            a = q * TAU / 8; g = [np.array((math.cos(a + e) * r, y, math.sin(a + e) * r)) + (c, 0, c) for r, y, e in ((.44, 8, -.24), (.6, 8, 0), (.44, 8, .24), (.32, 25, -.24), (.44, 25, 0), (.32, 25, .24))]; [poly(k, [g[j], g[j + 1], g[j + 4], g[j + 3]], "c_dark", (math.cos(a + e), 0, math.sin(a + e)), .9) for j, e in ((0, -.7), (1, .7))]
        loft(k, [(c, 8, c), (c, 31.4, c)], [.46, .26], "c_dark", 6, .8, caps=(None, None)); band(k, c, 25.3, .46, "c_dark", .35)
        lathe(k, c, c, [(.28, 31.2), (.55, 31.7), (.26, 32.1), (.42, 32.7), (0, 33.9)], "c_dark", 6, 1.1, vox=False)
        loft(k, [(c, 26.4, c + .2), (c, 29., c + .75), (c, 31.4, c + 2.2), (c, 31.9, c + 3.7), (c, 30.2, c + 4.55)], [.2, .19, .18, .17, .14], "c_dark", 5, vox=False, caps=(None, None), sm=2)
        loft(k, [(c, 29.3 + math.sin(a) * r, c + 2.35 + math.cos(a) * r) for a, r in ((2.75, 1.45), (3.7, 1.22), (4.6, 1.08), (5.5, .95), (6.4, .8), (7.3, .64), (8.3, .46), (9.5, .26))], [.13] * 8, "c_dark", 3, vox=False, caps=(None, None))  # завиток под дугой
        x, z, y = c, c + 4.55, 26.2; lathe(k, x, z, [(1.12, y + 2.25), (1.45, y + 2.25), (1.4, y + 2.55), (.5, y + 3.3), (.16, y + 4.1)], "c_dark", 6, 1.1, vox=False); lathe(k, x, z, [(.72, y), (1.16, y + 2.25)], "lampY", 6, vox=False); lathe(k, x, z, [(0, y - .6), (.82, y - .05), (.82, y + .12), (.7, y + .12)], "c_dark", 6, 1.1, vox=False)
        for q in range(6): a = q * TAU / 6; loft(k, [(x + math.cos(a) * .78, y + .05, z + math.sin(a) * .78), (x + math.cos(a) * 1.22, y + 2.3, z + math.sin(a) * 1.22)], [.08, .08], "c_black", 3, vox=False, caps=(None, None))


@small(22, 46, 1, .7, 40, 60)
def fonarb(k, i):
    c = 11; foot(k, c, .8); loft(k, [(c, .5, c), (c, 41.5, c)], [.82, .42], "c_grey", 8, caps=(None, None)); door(k, c, 4.6, .82, .8, 2.6); band(k, c, 10, .74, "c_steel"); band(k, c, 37.8, .46, "c_steel", .5)
    lathe(k, c, c, [(.52, 41.2), (.66, 41.5), (.66, 42.2), (.26, 42.8), (0, 45.2)], "c_steel", 6, vox=False)
    for s in (-1, 1):
        loft(k, [(c, 37.8, c + s * .3), (c, 40.2, c + s * .95), (c, 42.1, c + s * 2.4), (c, 43.3, c + s * 4.4), (c, 43.7, c + s * 6.6)], [.3, .3, .27, .24, .17], "c_grey", 6, vox=False, caps=(None, None)); led(k, (c, 43.72, c + s * 6.35), s, 4.4)
        loft(k, [(c, 41.8, c + s * .3), (c, 42.4, c + s * 2.6)], [.13, .13], "c_steel", 3, vox=False, caps=(None, None))


# ---------- светофор ----------
def signal(k, p, d, lens=("lampR", "lampY", "c_green"), s=1.55, board=True, nl=12):
    """секции светофора: p середина корпуса, d куда смотрит (единичный по x или z)"""
    p = np.array(p, float); d = np.array(d, float); u = np.cross(Y, d); n = len(lens); r = s * .4; rect = lambda w, h, e: [p + d * e + u * a * w / 2 + Y * b * h / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if board: deco(k, p, np.abs(u) * (s + 1.1) + Y * (n * s + 1.1) + np.abs(d) * .14, "c_white"); poly(k, rect(s + .8, n * s + .8, .15), "c_black", d)
    deco(k, p + d * .3, np.abs(u) * s + Y * n * s + np.abs(d) * .7, "c_dark", skip=("b" if d[2] > 0 else "f" if d[2] < 0 else "l" if d[0] > 0 else "r") if board else "")  # со щитом спина корпуса не видна
    for q, m in enumerate(lens):
        o = p + Y * ((n - 1) / 2 - q) * s + d * .72; disc(k, o + d * .03, r * 1.12, "c_black", 8, d, ph=.39); disc(k, o + d * .12, r, m, nl, d, 1.24, .39)
        for a in range(4):  # козырёк: снаружи и изнутри
            e = [math.radians(-20 + 220 * (a + b) / 4) for b in (0, 1)]; g = [u * math.cos(h) + Y * math.sin(h) for h in e]; rr = r * 1.14; q4 = [o + g[0] * rr, o + g[1] * rr, o + g[1] * rr + d * (.35 + .75 * max(0, math.sin(e[1]))), o + g[0] * rr + d * (.35 + .75 * max(0, math.sin(e[0])))]; w = unit(g[0] + g[1]); poly(k, q4, "c_black", w); poly(k, q4[::-1], "c_black", -w, .8)
def walker(k, p, d):
    """пешеходный светофор: красный стоит, зелёный идёт"""
    p = np.array(p, float); d = np.array(d, float); u = np.cross(Y, d); q3 = np.abs(d); a3 = np.abs(u); deco(k, p, a3 * 1.5 + Y * 3. + q3 * .8, "c_dark"); deco(k, p + d * .5 + Y * 1.55, a3 * 1.6 + Y * .1 + q3 * 1.4, "c_black", skip="b")
    for y, m, g in ((.74, "lampR", 0), (-.74, "c_green", .22)):
        o = p + d * .5 + Y * y; poly(k, [o + u * a * .62 + Y * b * .62 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "c_black", d); o = o + d * .1; disc(k, o + Y * .42, .13, m, 6, d, 1.24)
        for a, b, w, h in ((0, .1, .16, .38), (-.09 - g, -.32, .07, .5), (.09 + g, -.32, .07, .5)): x = o + u * a + Y * b; l = a * .5 if abs(a) > .2 else 0; poly(k, [x + u * (-w + l) - Y * h / 2, x + u * (w + l) - Y * h / 2, x + u * (w - l) + Y * h / 2, x + u * (-w - l) + Y * h / 2], m, d, 1.24)


@small(12, 24, 2, .5, 18, 40)
def svet(k, i):
    c = 6; top = (17.6, 22.4)[i]; r = (.4, .55)[i]; foot(k, c, r + .05); loft(k, [(c, .5, c), (c, top, c)], [r, r * .8], "c_grey", 8, caps=(None, .5))
    for y, h, m in ((1.6, .4, "c_yellow"), (2.35, .35, "c_black"), (3.1, .4, "c_yellow")): lathe(k, c, c, [(r + .1, y - h), (r + .1, y + h)], m, 8, vox=False)
    y = (14.6, 11.4)[i]; signal(k, (c, y, c + r + .55), Z, board=i == 0, nl=(12, 10)[i]); deco(k, (c, y, c + r + .1), (.5, 3.4, .7), "c_dark", skip="bf"); walker(k, (c + r + .85, 9.6, c), (1, 0, 0)); deco(k, (c + r + .2, 9.6, c), (.7, 2., .4), "c_dark", skip="lr")
    deco(k, (c + r + .2, 4.6, c), (.5, 1.1, .8), "c_yellow", skip="l"); disc(k, (c + r + .5, 4.5, c), .24, "c_red", 6, (1, 0, 0), 1.2)
    if i == 0: signal(k, (c - r - .55, 14.6, c), (-1, 0, 0), board=False); deco(k, (c - r - .1, 14.6, c), (.7, 3.4, .5), "c_dark", skip="lr")
    else:  # вылет над дорогой
        loft(k, [(c, 19.6, c), (c + .8, 20.7, c), (c + 2.2, 21.1, c), (c + 5.8, 21.2, c)], [.34, .32, .28, .22], "c_grey", 5, vox=False, caps=(None, .2)); loft(k, [(c, 22.2, c), (c + 3.6, 21.3, c)], [.09, .09], "c_steel", 3, vox=False, caps=(None, None))
        signal(k, (c + 4.2, 19.6, c + .75), Z, nl=10); deco(k, (c + 4.2, 21.1, c + .3), (1., .9, .7), "c_dark", skip="f"); lathe(k, c, c, [(.62, 19), (.62, 20.2)], "c_steel", 8, vox=False)


# ---------- знаки ----------
@small(6, 13, 4, .35, 12, 15)
def znak(k, i):
    c = 3; lathe(k, c, c, [(.75, -1), (.72, .15), (.3, .3), (0, .3)], "cnc", 8, .9); loft(k, [(c, .2, c), (c, 12.6, c)], [.19, .19], "c_silver", 6, caps=(None, .6)); y = 10.3; z = c + .34
    F = lambda P, e, m, t=1.: poly(k, [(c + a, y + b, z + e) for a, b in P], m, Z, t)
    def plate(P, m, back="c_grey"):
        """щит: лицо, изнанка и ребро"""
        F(P, 0, m); poly(k, [(c + a, y + b, z - .14) for a, b in P[::-1]], back, -Z, .9); q = P[1:] + P[:1]; [poly(k, [(c + a[0], y + a[1], z), (c + a[0], y + a[1], z - .14), (c + b[0], y + b[1], z - .14), (c + b[0], y + b[1], z)], back, unit((b[1] - a[1], a[0] - b[0], 0)), .8) for a, b in zip(P, q)]; k.fill((c, y, c), np.array((1.6, 1.6, .5)), np.eye(3), 8)
    ring = lambda r, n=20, p=0.: [(math.cos(p + TAU * q / n) * r, math.sin(p + TAU * q / n) * r) for q in range(n)]
    box = lambda w, h, b=.22: [(w - b, -h), (w, b - h), (w, h - b), (w - b, h), (b - w, h), (-w, h - b), (-w, b - h), (b - w, -h)]
    bar = lambda a, b, w: [(a[0] - (b[1] - a[1]) * g, a[1] + (b[0] - a[0]) * g) for g in (w / math.dist(a, b), -w / math.dist(a, b))] + [(b[0] - (b[1] - a[1]) * g, b[1] + (b[0] - a[0]) * g) for g in (-w / math.dist(a, b), w / math.dist(a, b))]
    if i == 0:  # пешеходный переход
        plate(box(1.75, 1.75), "c_white"); F(box(1.6, 1.6, .16), .07, "c_blue", 1.2); F([(-1.3, -1.12), (1.3, -1.12), (0, 1.25)], .14, "c_white"); o = lambda P: [(a * .8, b * .8 - .2) for a, b in P]
        F([(a * .15 + .03, b * .15 + .53) for a, b in ring(1, 8)], .21, "c_black")
        for a, b, w in (((.02, .66), (-.05, .02), .14), ((-.09, .08), (.31, -.44), .09), ((.28, -.36), (.37, -.86), .08), ((-.02, .08), (-.22, -.48), .09), ((-.18, -.4), (-.52, -.82), .08), ((.04, .6), (.38, .2), .065), ((-.0, .6), (-.34, .22), .065)): F(o(bar(a, b, w)), .21, "c_black")
        [F([(-1 + q * .5, -1.05), (-.75 + q * .5, -1.05), (-.72 + q * .44, -.93), (-.92 + q * .44, -.93)], .21, "c_black") for q in range(4)]
    if i == 1:  # стоп: восьмиугольник с ладонью
        a = TAU / 16; plate(ring(1.95, 8, a), "c_white"); F(ring(1.76, 8, a), .07, "c_red", 1.2); F([(-.42, -1.05), (.32, -1.05), (.52, -.55), (.55, .1), (-.55, .1), (-.56, -.5)], .14, "c_white")
        for q, h in enumerate((.82, 1.1, 1.16, .92)): x = -.42 + q * .28; F([(x - .11, .1), (x + .11, .1), (x + .11, h - .08), (x + .05, h), (x - .05, h), (x - .11, h - .08)], .14, "c_white")
        F([(.5, -.62), (.94, .02), (.97, .2), (.82, .22), (.54, -.12)], .14, "c_white")
    if i == 2:  # ограничение 40
        plate(ring(1.85), "c_white"); R0, R1 = ring(1.78), ring(1.32); [F([R0[q], R0[(q + 1) % 20], R1[(q + 1) % 20], R1[q]], .07, "c_red", 1.2) for q in range(20)]
        for a, b in (((-.2, -.75), (-.2, .75)), ((-.2, .7), (-.88, -.22)), ((-1., -.28), (.02, -.28))): F(bar(a, b, .12), .07, "c_black")
        O = [[(.56 + math.cos(TAU * q / 10) * r, math.sin(TAU * q / 10) * h) for q in range(10)] for r, h in ((.42, .76), (.2, .52))]; [F([O[0][q], O[0][(q + 1) % 10], O[1][(q + 1) % 10], O[1][q]], .07, "c_black") for q in range(10)]
    if i == 3:  # парковка и табличка под ней
        plate(box(1.75, 1.75), "c_white"); F(box(1.6, 1.6, .16), .07, "c_blue", 1.2); F(bar((-.5, -1.15), (-.5, 1.15), .19), .14, "c_white"); A = [[(.0 + max(0, math.cos(g)) * r * 1.15, .48 + math.sin(g) * r) for g in (-math.pi / 2 + math.pi * q / 8 for q in range(9))] for r in (.67, .31)]
        [F([A[0][q], A[0][q + 1], A[1][q + 1], A[1][q]], .14, "c_white") for q in range(8)]; [F([(-.32, e - .18), (.0, e - .18), (.0, e + .18), (-.32, e + .18)], .14, "c_white") for e in (.97, -.01)]
        y = 7.6; plate(box(1.75, .62, .1), "c_white"); F([(-1.05, -.22), (1.05, -.22), (1.05, .02), (.6, .08), (.3, .36), (-.45, .36), (-.75, .08), (-1.05, .02)], .07, "c_black"); F([(-.52, .09), (-.08, .09), (-.08, .27), (-.38, .27)], .14, "c_white"); F([(.0, .09), (.42, .09), (.24, .27), (.0, .27)], .14, "c_white"); [F([(e + a * .2, -.24 + b * .2) for a, b in ring(1, 8)], .14, "c_black") for e in (-.6, .6)]; y = 10.3
    for q in ((-.9, .9) if i != 3 else (-.9, .9, -2.7)): deco(k, (c, y + q, c - .08), (.62, .16, .5), "c_steel", skip="f")


# ---------- скамейка и клумба ----------
WD = "board"  # доска с волокнами
@small(10, 5, 2, 2.4, 3, 25, "wood")
def skam(k, i):
    c = 5; x0, x1 = .7, 7.3; xm = (x0 + x1) / 2; bx = 8.85
    if i == 0:  # чугунные боковины, рейки
        for q in range(5): k.box((xm, 1.72 + (.05 if q in (0, 4) else 0), c + .95 - q * .4), (x1 - x0, .16, .33), WD, vox=False, t=1.16 + .12 * (q % 3))
        for q in range(4): k.box((xm, 2.35 + q * .42, c - .9 - q * .13), (x1 - x0, .33, .14), WD, rot(rx=-16), vox=False, t=1.2 + .12 * (q % 2))
        for x in (x0 + .5, x1 - .5):
            loft(k, [(x, 0, c + 1.05), (x, .8, c + .75), (x, 1.55, c + .9)], [(.16, .13)] * 3, "c_dark", 4, vox=False, ph=.78); loft(k, [(x, 0, c - 1.15), (x, .9, c - .8), (x, 1.6, c - .86), (x, 3.9, c - 1.56)], [(.16, .13)] * 4, "c_dark", 4, vox=False, ph=.78)
            loft(k, [(x, 1.5, c + .95), (x, 1.5, c - .85)], [(.15, .12)] * 2, "c_dark", 4, vox=False, ph=.78, caps=(None, None)); loft(k, [(x, 1.6, c + .85), (x, 2.7, c + .95), (x, 2.85, c + .5), (x, 2.75, c - 1.2)], [(.15, .1)] * 4, "c_dark", 4, vox=False, ph=.78, caps=(None, None))
        k.fill((xm, 1, c), np.array((3.3, 1, 1)), np.eye(3), 5)
        lathe(k, bx, c, [(.55, 0), (.72, .35), (.86, 2.5), (.92, 2.55), (.92, 2.75), (.78, 2.75), (.72, 1.2), (0, 1.2)], "c_dark", 8, 1.05)
        for q in range(8): a = q * TAU / 8 + .39; u = np.array((math.cos(a), 0, math.sin(a))); p, e = np.array((bx, .55, c)) + u * .74, np.array((bx, 2.42, c)) + u * .86; x = unit(e - p); w = np.cross(u, x); k.box((p + e) / 2, (np.linalg.norm(e - p), .34, .14), WD, np.stack([x, unit(w), np.cross(x, unit(w))], 1), vox=False, t=1.22)
    else:  # бетонные блоки, толстый брус, спинка на полскамьи
        for x in (x0 + .9, x1 - .9): k.box((x, .72, c), (1.3, 1.44, 1.9), "cnc", skip="d", t=1.02); deco(k, (x, .12, c), (1.4, .24, 2.), "c_dark", skip="du")
        k.fill((xm, 1, c), np.array((3.3, .5, 1)), np.eye(3), 5)
        for q in range(4): k.box((xm, 1.62, c + .82 - q * .545), (x1 - x0, .36, .5), WD, vox=False, t=1.12 + .14 * (q % 2) + .06 * (q == 3))
        for x in (x0 + .7, x0 + 3.4): loft(k, [(x, 1.5, c - 1.06), (x, 2., c - 1.2), (x, 3.7, c - 1.5)], [(.14, .1)] * 3, "c_dark", 4, vox=False, ph=.78)
        for q in range(2): k.box((x0 + 2.05, 2.75 + q * .62, c - 1.12 - q * .11), (3.9, .54, .2), WD, rot(rx=-10), vox=False, t=1.3 - q * .1)
        loft(k, [(x1 - .25, 1.75, c + .7), (x1 - .25, 2.65, c + .62), (x1 - .25, 2.65, c - .62), (x1 - .25, 1.75, c - .7)], [(.1, .1)] * 4, "c_dark", 4, vox=False, ph=.78)
        k.box((bx, 1.35, c), (1.35, 2.7, 1.35), "c_steel", skip="d", t=.9); deco(k, (bx, 3.35, c), (1.5, .16, 1.5), "c_dark"); [deco(k, (bx + a * .6, 3., c + b * .6), (.12, .66, .12), "c_dark", skip="ud") for a in (-1, 1) for b in (-1, 1)]; deco(k, (bx, 2.74, c), (1.05, .1, 1.05), "c_black", skip="d")
        for a, b, sk in ((0, .7, "b"), (0, -.7, "f"), (.7, 0, "l"), (-.7, 0, "r")): [deco(k, (bx + a + (g * .34 if b else 0), 1.45, c + b + (g * .34 if a else 0)), (.3, 1.9, .1) if b else (.1, 1.9, .3), WD, t=1.15 + .1 * g, skip=sk + "d") for g in (-1, 0, 1)]


def fold(k, p, d, g, w, l, cell, n, t, h=.24):
    """карточка листвы, согнутая по диагонали: ребром она в полоску не превращается, а граней столько же. p середина, d вверх по картинке, g куда смотрит. Не вылезает за коробку"""
    d = unit(d); s = unit(np.cross(d, g)); g = np.cross(s, d); cu, cv = kit.CELLS[cell]; e = .004; P = [p + s * a * w / 2 + d * b * l / 2 + g * (h if a * b < 0 else -h) * w / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; lo, hi = np.min(P, 0), np.max(P, 0); B_ = np.array((k.W, k.H, k.D))
    o = np.maximum(0, .05 - lo) * (1, 0, 1) - np.maximum(0, hi - B_ + .05); k.face("foil", [q + o for q in P], unit(n), t, [(cu + e, cv + .25 - e), (cu + .25 - e, cv + .25 - e), (cu + .25 - e, cv + e), (cu + e, cv + e)])
def bloom(k, p, w, m, t, tilt):
    """цветок: пять лепестков и серединка"""
    g = unit(tilt); u = unit(np.cross(g, Z)); v = np.cross(u, g); a0 = jit(3); D = lambda a: u * math.cos(a) + v * math.sin(a)
    for j in range(5): a = a0 + TAU * j / 5; poly(k, [p - g * w * .18, p + D(a - .5) * w + g * w * .12, p + D(a + .5) * w * .96 + g * w * (.12 + jit(.12))], m, unit(g - D(a) * .3), t * (.9 + .08 * (j % 3)))
    poly(k, [p + D(a0 + 2.094 * j) * w * .3 + g * w * .1 for j in range(3)], "c_yellow" if m != "c_yellow" else "c_orange", g, t)
def flowers(k, c, r, y, clumps, per, m, w=.2, h=.55, sq=0, ph=0., rad=.75):
    """кустики с цветами по кольцу радиуса r: под ними зелень, цветы вплотную на разной высоте. m: цвета кустиков по очереди; sq: не круг, а квадрат"""
    for q in range(clumps):
        a = ph + q * TAU / clumps + jit(.1); f = 1 / max(abs(math.cos(a)), abs(math.sin(a))) if sq else 1; o = np.array((c + math.cos(a) * r * f, y, c + math.sin(a) * r * f)); mm = m[q % len(m)]
        for b in (a + .5, a + 2.1): card(k, o + (jit(.15), -.15, jit(.15)), (jit(.2), 1, jit(.2)), (math.cos(b), 0, math.sin(b)), rad * 2.5, h + .55, "bush", n=(math.cos(a) * .3, 1, math.sin(a) * .3), t=R.uniform(.78, 1.), seg=1)
        for j in range(per):
            b = j * 2.39996 + q; e = math.sqrt((j + .4) / per) * rad; s = np.array((math.cos(b), 0, math.sin(b))); bloom(k, o + s * e + (0, h + (1 - e / rad) * .22 + jit(.1), 0), w * R.uniform(.85, 1.2), mm, R.uniform(.92, 1.2), s * e * .6 + (jit(.25), 1, jit(.25)))
def greens(k, c, r, y, n, w=(1.6, 2.4), h=(1.1, 1.6), cells=("bush", "lawn"), t=(.7, 1.), r0=0.):
    for q in range(n): a = q * 2.39996; e = math.sqrt(r0 ** 2 + (r * r - r0 * r0) * (q + .5) / n); b = a * 1.7 + jit(.7); card(k, (c + math.cos(a) * e, y, c + math.sin(a) * e), (jit(.3) + math.cos(a) * .25, 1, jit(.3) + math.sin(a) * .25), (math.cos(b), 0, math.sin(b)), R.uniform(*w), R.uniform(*h), cells[q % len(cells)], n=(math.cos(a) * .4, 1, math.sin(a) * .4), t=R.uniform(*t), seg=1)
def topiary(k, c, y, r, n, size=2.6, sq=1., core=True):
    """стриженый шар: тёмное нутро и листья по поверхности"""
    core and k.blob((c, y, c), (r * 1.6, r * 1.6 * sq, r * 1.6), "c_leafy", seed=3, sub=2, rough=.05, flat=False, vox=False, t=.5)
    for q in range(n): z = 1 - 1.86 * (q + .5) / n; a = q * 2.39996; s = math.sqrt(1 - z * z); u = np.array((math.cos(a) * s, z, math.sin(a) * s)); g = unit(u + (jit(.4), jit(.4), jit(.4))); d = np.cross(g, (jit(1), jit(1), jit(1))); w = size * R.uniform(.8, 1.2); fold(k, np.array((c, y, c)) + u * (r, r * sq, r) * .94, d, g, w, w, "bush", u + (0, .3, 0), (.72 + .4 * (z + 1) / 2) * R.uniform(.88, 1.1), .2)


@small(14, 6, 3, 5.6, 2.4, 120, "concrete")
def klumba(k, i):
    c = 7; k.fill((c, 1, c), np.array((4, 1, 4)), np.eye(3), 3)
    if i == 0:  # круглая чаша на ножке: тюльпаны кольцом, жёлтые бархатцы, стриженый шар
        lathe(k, c, c, [(4.3, -.6), (4.3, .35), (3.9, .5), (4.5, .9), (6.1, 1.8), (6.45, 1.9), (6.45, 2.6), (5.7, 2.6), (5.6, 2.1)], "cnc", 16, 1.06, vox=False); lathe(k, c, c, [(6.55, 2.12), (6.55, 2.36)], "cnd", 16, .8, vox=False); lathe(k, c, c, [(5.7, 2.15), (3, 2.45), (0, 2.6)], "lawn", 10, .62, vox=False)
        flowers(k, c, 4.75, 2.15, 13, 7, ("c_red", "c_red", "c_white"), .22, .6, rad=.85); flowers(k, c, 2.95, 2.5, 8, 6, ("c_yellow", "c_orange"), .21, .65, ph=.2); topiary(k, c, 4.1, 1.7, 58, 1.8); greens(k, c, 5.4, 2.1, 14, (1.4, 2.), (.7, 1.), ("lawn",), r0=3.6)
    if i == 1:  # квадратный ящик, по краю лавка из реек
        k.box((c, .1, c), (11.6, .9, 11.6), "cnd", skip="d", t=1.05, vox=False); k.box((c, 1.35, c), (11.1, 1.7, 11.1), "cnc", skip="d", t=1.05, vox=False)
        for sg in (-1, 1):
            for ax in (0, 1):
                L = 12.2 if ax == 0 else 9.6; s = (L, .4, 1.3) if ax == 0 else (1.3, .4, L); p = (c, 2.4, c + sg * 5.45) if ax == 0 else (c + sg * 5.45, 2.4, c); k.box(p, s, "cnc", vox=False, t=1.1); [deco(k, np.array(p) + ((0, .27, e) if ax == 0 else (e, .27, 0)), (L - 2.4, .16, .34) if ax == 0 else (.34, .16, L - .6), WD, t=1.2 + .12 * (e > 0), skip="d") for e in (-.4, 0, .4)]
        for d in (Z, -Z, X_, -X_): u = np.cross(Y, d); [poly(k, [np.array((c, 0, c)) + d * 5.63 + u * (e + s * .07) + Y * y for s, y in ((-1, .56), (1, .56), (1, 2.18), (-1, 2.18))], "c_dark", d, .8) for e in (-1.85, 1.85)]  # швы плит
        k.face("lawn", [(c - 4.8, 2.3, c + 4.8), (c + 4.8, 2.3, c + 4.8), (c + 4.8, 2.3, c - 4.8), (c - 4.8, 2.3, c - 4.8)], Y, .62); flowers(k, c, 3.95, 2.3, 18, 6, ("c_white", "c_blue", "c_white"), .19, .5, sq=1); greens(k, c, 3., 2.2, 24, (1.6, 2.2), (1.2, 1.7), ("bush", "fern")); flowers(k, c, 2.3, 2.6, 6, 5, ("c_yellow",), .2, .75)
        greens(k, c, 1.6, 2.3, 16, (2.2, 3.), (2.3, 3.3), ("reed", "grass"), (.8, 1.1))
    if i == 2:  # шестигранная, два яруса
        lathe(k, c, c, [(6.7, -.6), (6.7, .3), (6.4, .5), (6.4, 1.3), (6.7, 1.4), (6.7, 1.8), (5.8, 1.8), (5.8, 1.4)], "trv", 6, 1.05, vox=False); lathe(k, c, c, [(3.5, 1.2), (3.5, 2.7), (3.8, 2.8), (3.8, 3.2), (3.1, 3.2), (3.1, 2.8)], "trv", 6, 1.05, ph=.52, vox=False); lathe(k, c, c, [(5.9, 1.4), (3.4, 1.6)], "lawn", 6, .62, vox=False); lathe(k, c, c, [(3.2, 2.85), (0, 3.05)], "lawn", 6, .62, vox=False)
        flowers(k, c, 4.65, 1.5, 15, 6, ("c_red", "c_white", "c_red"), .2, .45); greens(k, c, 5.2, 1.4, 16, (1.4, 2), (.7, 1.), ("lawn",), r0=3.9); greens(k, c, 2.8, 2.8, 24, (1.8, 2.6), (1.2, 2.), ("bush", "fern")); flowers(k, c, 2.1, 3., 7, 5, ("c_orange", "c_yellow"), .21, .9); flowers(k, c, .3, 3., 2, 5, ("c_orange",), .22, 1.4, rad=.6)


# ---------- деревья ----------
def tree(k, H, y0, prof, cells, cards, size, lobes, tr, m="bark", white=0., up=0., lean=0., dark=.6, big=.5, core=.5, bright=1.2, spread=.8):
    """городское дерево: ствол, сучья к шапкам листвы, тёмная середина. prof(f): радиус кроны, f от 0 внизу кроны до 1 на макушке; up: насколько листья тянутся вверх"""
    c = k.W / 2; ax = lambda y: np.array((c + lean * (y / H) ** 2 * H + .25 * math.sin(y * .31 + k.var), y, c + .22 * math.sin(y * .27 + 2 + k.var))); top = y0 + (H - y0) * .72; ys = [-.8, .6, 2.4, y0, (y0 + top) / 2, top]; loft(k, [ax(y) for y in ys], [tr * q for q in (1.7, 1.15, 1., .84, .5, .2)], m, 7, 1., caps=(None, None))
    if white: loft(k, [ax(y) for y in (.3, .6, 2.4, white)], [tr * q + .1 for q in (1.32, 1.15, 1., .97)], "c_white", 7, .92, vox=False, caps=(None, None)); q = ax(white); lathe(k, q[0], q[2], [(tr * .97 + .1, white), (tr * .8, white + .04)], "c_white", 7, .9, vox=False)
    for q in range(5): a = q * 1.257 + jit(.4); loft(k, [(c + math.cos(a) * tr * .8, tr * .9, c + math.sin(a) * tr * .8), (c + math.cos(a) * tr * 2.3, -.4, c + math.sin(a) * tr * 2.3)], [tr * .36, tr * .16], m, 3, .9, vox=False, caps=(None, None))
    hc = H - y0; rm = max(prof(f / 20) for f in range(21)); mid = np.array((ax(y0 + hc * .45)[0], y0 + hc * .45, c)); C = []
    for q in range(lobes):
        f = (q + .6) / lobes; a = q * 2.39996 + jit(.3); last = q == lobes - 1; rl = rm * big * R.uniform(.78, 1.16) * (1.08 - .5 * f); rl = min(rl, prof(f) * .9 + size * .22); lo, hi = y0 + rl * .45, H - rl * .85 - size * .36; y = lo + (hi - lo) * (1 if last else f * .97) - (rl * .7 if last and up else 0); out = max(0, prof((y - y0) / hc) - rl * spread - size * .2) * (0 if last else R.uniform(.86, 1.14)); e = ax(y) * (1, 0, 1) + (math.cos(a) * out, y, math.sin(a) * out); C.append((e, rl)); s = ax(max(y0 * .85, y - out * .9 - hc * .06))
        if out > 1: w = (s + e) / 2 + (math.cos(a) * out * .1, -out * .08, math.sin(a) * out * .1); loft(k, [s, w, e], [tr * .4 * (1 - .4 * f), tr * .27, tr * .1], m, 3, .95, vox=False, caps=(None, None))
    if core: k.blob(mid + (0, hc * .04, 0), (rm * 2 * core, hc * core * 1.12, rm * 2 * core), "c_leafy", seed=k.var + 2, sub=1, rough=.3, flat=False, vox=False, t=.5)
    per = (cards - 34) // lobes; O_ = []; light = lambda p, u: (lambda v: (dark + (bright - dark) * (.24 * (u[1] + 1) / 2 + .38 * min(1, np.linalg.norm(v)) ** 1.5 + .38 * min(1, max(0, (p[1] - y0) / hc))), u * .7 + v * .6 + (0, .35, 0)))((p - mid) / (rm, hc * .5, rm))
    for q, (e, r) in enumerate(C):
        o = unit((e - mid) * (1, .7, 1) + (0, .2, 0))
        for j in range(per):
            z = 1 - 2 * (j + .5) / per; a = j * 2.39996 + q; s = math.sqrt(1 - z * z); u = np.array((math.cos(a) * s, z, math.sin(a) * s))
            if u @ o < -.3: u = unit(u + o * 1.3)
            p = e + u * (r, r * .85, r) * R.uniform(.78, 1.08); g = unit(u + (jit(.5), jit(.5), jit(.5))); d = np.cross(g, (jit(1), jit(1), jit(1))); d = unit(d if not up else d + Y * up * 2); w = size * R.uniform(.8, 1.18) * min(1, .45 + r / (rm * big * 1.3))
            if j % 6 == 0: d = unit(u * .8 + np.cross(u, (jit(1), jit(1), jit(1))) + (0, up * 1.2, 0)); p = e + (p - e) * 1.1; w *= .84  # веточки торчат наружу: край кроны рваный
            t, n = light(p, u); O_.append(p); fold(k, p, d, g, w, w, cells[j % 2], n, t * R.uniform(.9, 1.1))
    T_ = []  # последние карточки закрывают самые большие прорехи, чтобы сверху не зияла середина
    for f in np.linspace(.14, .82, 12):
        for a in np.linspace(0, TAU, 18, endpoint=False): u = np.array((math.cos(a), 0, math.sin(a))); y = y0 + hc * f; T_.append(ax(y) * (1, 1, 1) + u * prof(f) * .84)
    T_ = np.array(T_); far = np.min(np.linalg.norm(T_[:, None] - np.array(O_)[None], axis=2), 1)
    for j in range(34):
        p = T_[int(far.argmax())]; far = np.minimum(far, np.linalg.norm(T_ - p, axis=1)); u = unit((p - mid) / (rm, hc * .5, rm) * (1, .8, 1)); t, n = light(p, u); w = size * R.uniform(1., 1.2); fold(k, p + u * jit(.5), np.cross(u, (jit(1), jit(1), jit(1))) + Y * up, unit(u + (jit(.25), jit(.25), jit(.25))), w, w, cells[j % 2], n, t * R.uniform(.92, 1.08))


@small(26, 38, 3, 1., 14, 120, "wood")
def lipa(k, i):
    """липа: ровная густая крона яйцом, начинается невысоко"""
    H = (37, 33, 28)[i]; r = (10.5, 10, 8.4)[i]; tree(k, H, (11, 10, 8.5)[i], lambda f: r * math.sin(math.pi * min(1, .3 + .68 * f)) ** .8, ("bush", "birch"), 280, (6.5, 6.2, 5.5)[i], (14, 13, 11)[i], (1.05, .95, .75)[i], white=(0, 4.6, 0)[i], lean=(.02, -.03, .03)[i])


@small(24, 34, 2, 1., 13, 140, "wood")
def klen(k, i):
    """клён: широкая круглая крона, крупный лист"""
    H = (33, 28.5)[i]; r = (9.9, 9.)[i]; tree(k, H, (10., 8.6)[i], lambda f: r * math.sin(math.pi * (.2 + .78 * f)) ** .75, ("oak", "oak"), 286, (6.8, 6.2)[i], (12, 11)[i], (1.1, .9)[i], white=(4.6, 0)[i], lean=(-.03, .04)[i], dark=.64, bright=1.26, big=.52)


@small(14, 52, 2, .95, 40, 160, "wood")
def topol(k, i):
    """пирамидальный тополь: узкая свеча, ветки вверх"""
    H = (51, 44)[i]; r = (5.4, 4.9)[i]; tree(k, H, (6, 5)[i], lambda f: r * min(1, (f + .14) * 3.) ** .7 * (1 - f ** 2.1) ** .8, ("birch", "bush"), 296, (5., 4.8)[i], (17, 17)[i], (1., .9)[i], white=(4.6, 4.2)[i], up=.8, big=.8, core=.42, spread=.7)


@small(12, 8, 2, .6, 3, 20, "wood")
def kust(k, i):
    c = 6
    if i == 0:  # стриженый куб
        w, h = 4.7, 5.4; k.box((c, h / 2 - .1, c), (w * 2 - 1.6, h - .8, w * 2 - 1.6), "c_leafy", vox=False, t=.5, skip="d")
        for a, b, g, e in [((x, 0, 0), (0, 0, 1), (0, 1, 0), 0) for x in (-1, 1)] + [((0, 0, z), (1, 0, 0), (0, 1, 0), 0) for z in (-1, 1)] + [((0, 1, 0), (1, 0, 0), (0, 0, 1), 1)]:
            a, b, g = (np.array(q, float) for q in (a, b, g)); nu, nv = 8, 8 if e else 6
            for q in range(nu):
                for j in range(nv):
                    u = (q + .5) / nu * 2 - 1; v = (j + .5) / nv; s = R.uniform(2.3, 3.); lim = (w - s * .36) / w; u = min(lim, max(-lim, u + jit(.08))); p = np.array((c, 0, c)) + a * (h - .15 if e else w - .2) + b * u * w + (g * min(lim, max(-lim, v * 2 - 1 + jit(.08))) * w if e else g * min(h - s * .3, v * h + .3 + jit(.2))) + a * jit(.16)
                    fold(k, p, b * jit(1) + g * jit(1), a + b * jit(.3) + g * jit(.3), s, s, "bush", a + (0, .35, 0) + b * u * .3, (1.04 if e else .68 + .36 * v) * R.uniform(.88, 1.12), .16)
    else: topiary(k, c, 3.4, 4.3, 190, 2.9, .92)
    for q in range(5): a = q * 1.257; k.log((c + math.cos(a) * .5, -.5, c + math.sin(a) * .5), (c + math.cos(a) * 1.5, 1.6, c + math.sin(a) * 1.5), .2, "bark", n=4, ends=None, vox=q == 0)
    for q in range(12): a = q * TAU / 12 + jit(.2); r = (4.3, 2.3)[i] * (1 / max(abs(math.cos(a)), abs(math.sin(a))) if i == 0 else 1); card(k, (c + math.cos(a) * r, -.3, c + math.sin(a) * r), (math.cos(a) * .3, 1, math.sin(a) * .3), (math.cos(a), 0, math.sin(a)), 2.4, 1.5, "lawn", n=Y, t=R.uniform(.7, .95), seg=1)


# ---------- памятники ----------
def frustum(k, c, y0, y1, a0, a1, m, t=1., top=True, bot=False):
    """четырёхгранный столб, сужается от половины стороны a0 к a1. a: число или (по x, по z). bot: низ нависает, его видно снизу"""
    (ax, az), (bx, bz) = ((q, q) if np.isscalar(q) else q for q in (a0, a1)); cx, cz = c
    for s in (-1, 1):
        e = [y0] + [q for q in range(8, 200, 8) if y0 + .01 < q < y1 - .01] + [y1]
        for y, g in zip(e, e[1:]):  # полосы по 8 стадов со своим сдвигом: пятна камня не повторяются столбиком
            f, h = (y - y0) / (y1 - y0), (g - y0) / (y1 - y0); (ux, uz), (wx, wz) = ((ax + (bx - ax) * q, az + (bz - az) * q) for q in (f, h)); o = (y // 8) * 11 + 40 + s * 5
            k.face(m, [(cx - s * ux, y, cz + s * uz), (cx + s * ux, y, cz + s * uz), (cx + s * wx, g, cz + s * wz), (cx - s * wx, g, cz + s * wz)], unit((0, (az - bz) / (y1 - y0), s)), t, st=[(o - ux, -y), (o + ux, -y), (o + wx, -g), (o - wx, -g)])
            k.face(m, [(cx + s * ux, y, cz + s * uz), (cx + s * ux, y, cz - s * uz), (cx + s * wx, g, cz - s * wz), (cx + s * wx, g, cz + s * wz)], unit((s, (ax - bx) / (y1 - y0), 0)), t, st=[(o + 13 - uz, -y), (o + 13 + uz, -y), (o + 13 + wz, -g), (o + 13 - wz, -g)])
    bot and k.face(m, [(cx - ax, y0, cz - az), (cx + ax, y0, cz - az), (cx + ax, y0, cz + az), (cx - ax, y0, cz + az)], -Y, t * .9)
    top and k.face(m, [(cx - bx, y1, cz + bz), (cx + bx, y1, cz + bz), (cx + bx, y1, cz - bz), (cx - bx, y1, cz - bz)], Y, t)
    for y in range(int(y0), math.ceil(y1 - .01)): f = min(1, max(0, (y + .5 - y0) / (y1 - y0))); w = k._win((cx - ax - (bx - ax) * f, y, cz - az - (bz - az) * f), (cx + ax + (bx - ax) * f, y + 1, cz + az + (bz - az) * f)); k.v[w] = MAT[m][2]
def stack(k, c, L, m=None):
    """ступени и пояса друг на друге: [(низ, верх, половина по x, половина по z, материал)]"""
    for j, (y0, y1, a, b, q) in enumerate(L): frustum(k, c, y0, y1, (a, b), (a, b), q, bot=y0 > 0 and (j == 0 or a > L[j - 1][2] or b > L[j - 1][3]))
BR = "c_beige"  # бронза с патиной: серо-бурая, яркость t везде умножаем на BT. Не c_brown: та рассыпается деревянными кубиками
BT = .46
def leaf(k, p, d, up, w, l, m, t): p = np.array(p, float); d = unit(d); s = unit(np.cross(d, up)); a = p + d * l * .45; poly(k, [p, a + s * w, p + d * l], m, unit(up + s * .7), t); poly(k, [p, p + d * l, a - s * w], m, unit(up - s * .7), t * .86)
def wreath(k, p, r, d, m="c_yellow", t=.66):
    """лавровый венок на стене: p середина, d куда смотрит"""
    p = np.array(p, float); d = np.array(d, float); u = np.cross(Y, d); at = lambda a, e=1.: p + (u * math.cos(a) + Y * math.sin(a)) * r * e
    for s in (-1, 1):
        A = [math.radians(-90 + s * (6 + 158 * q / 11)) for q in range(12)]; loft(k, [at(a) + d * .15 for a in A[::2]] + [at(A[-1]) + d * .15], [.16] * 7, m, 4, t * .8, vox=False, caps=(None, None))
        for q, a in enumerate(A):
            g = (-u * math.sin(a) + Y * math.cos(a)) * s; o = u * math.cos(a) + Y * math.sin(a); l = r * (.42 - .012 * q)
            for e, h in ((.75, .3), (-.75, .3), (0, .45)): leaf(k, at(a) + d * h * .6, g + o * e + d * .22, d, l * .22, l, m, t * (1 if e else .92))
    for s in (-1, 1): e = at(-math.pi / 2) + d * .35; poly(k, [e, e + u * s * r * .16 - Y * r * .5, e + u * s * r * .4 - Y * r * .42, e + u * s * r * .16 + Y * .1], m, d, t * .85)  # лента
def relief(k, o, d, P, e0, e1, t, m=BR):
    """выпуклая накладка: многоугольник P [(вбок, вверх)] на плоскости с нормалью d в точке o, от глубины e0 до e1"""
    e0, e1 = (.2 + (e - .2) * .65 for e in (e0, e1)); u = np.cross(Y, d); at = lambda a, b, e: o + u * a + Y * b + d * e; area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])); P = P if area > 0 else P[::-1]; poly(k, [at(*q, e1) for q in P], m, d, t)
    for a, b in zip(P, P[1:] + P[:1]):
        if math.dist(a, b) > .02: n = u * (b[1] - a[1]) - Y * (b[0] - a[0]); poly(k, [at(*a, e0), at(*b, e0), at(*b, e1), at(*a, e1)], m, unit(n), t * .9)
def plaque(k, p, w, h, d, kind):
    """бронзовая доска в рамке с выпуклой картиной вместо надписи. kind 0: город и солнце, 1: крепость и копья"""
    p = np.array(p, float); d = np.array(d, float); u = np.abs(np.cross(Y, d)); q = np.abs(d); deco(k, p + d * .1, u * (w - .3) + Y * (h - .3) + q * .2, BR, t=.72 * BT); [deco(k, p + d * .2 + Y * s * (h / 2 - .2), u * w + Y * .4 + q * .4, "c_yellow", t=.6) for s in (-1, 1)]; [deco(k, p + d * .2 + np.cross(Y, d) * s * (w / 2 - .2), u * .4 + Y * (h - .8) + q * .4, "c_yellow", t=.6) for s in (-1, 1)]
    H = lambda x0, x1, y1, e, t, s=0.: relief(k, p, d, [(x0, b - s), (x1, b - s), (x1, y1), (x0, y1)], .2, e, t * BT); b = -h / 2 + .4; L = w / 2 - .55
    if kind == 0:
        y = b + .5; S_ = [(1.15 * math.cos(math.pi * j / 8), y + .9 + 1.15 * math.sin(math.pi * j / 8)) for j in range(9)]; relief(k, p, d, S_, .2, .32, .75, "c_yellow")
        for j in range(9): a = math.pi * (j + .5) / 9; v = np.array((math.cos(a), math.sin(a))); n = np.array((-v[1], v[0])); g = np.array((0, y + .9)); r1 = min(3.6 - .5 * (j % 2), (h / 2 - .55 - y - .9) / max(.05, v[1])); relief(k, p, d, [tuple(g + v * 1.4 - n * .09), tuple(g + v * r1 - n * .03), tuple(g + v * r1 + n * .03), tuple(g + v * 1.4 + n * .09)], .2, .3, .7, "c_yellow")
        for x, g, y1, e in ((-3.95, .55, 1.9, .5), (-2.85, .5, 3., .62), (-1.8, .5, 2.2, .5), (-.8, .42, 1.55, .66), (.25, .55, 1.25, .5), (1.35, .45, 2.5, .62), (2.4, .55, 1.8, .5), (3.55, .5, 2.7, .66)):
            x *= L / 4.45; H(x - g, x + g, b + y1, e, 1.15); [relief(k, p, d, [(x - g * .55, b + v), (x + g * .55, b + v), (x + g * .55, b + v + .16), (x - g * .55, b + v + .16)], e, e + .11, .5 * BT) for v in np.arange(.75, y1 - .3, .5)]
        H(-L, L, b + .4, .74, 1.3, .1)
    else:
        for x0, x1, y1, e in ((-L, L, 2.1, .5), (-L + .4, -L + 2.3, 3.3, .72), (L - 2.3, L - .4, 3.3, .72), (-1.5, 1.5, 3.9, .8)):
            H(x0, x1, b + y1, e, 1.1); n = max(2, int((x1 - x0) / 1.1)); s = (x1 - x0) / (n * 2 - 1); [relief(k, p, d, [(x0 + 2 * j * s, b + y1), (x0 + (2 * j + 1) * s, b + y1), (x0 + (2 * j + 1) * s, b + y1 + .45), (x0 + 2 * j * s, b + y1 + .45)], .2, e, 1.2 * BT) for j in range(n)]
        relief(k, p, d, [(-.75, b), (.75, b), (.75, b + 1.5), (.45, b + 2.05), (0, b + 2.25), (-.45, b + 2.05), (-.75, b + 1.5)], .8, .92, .4 * BT)
        for s in (-1, 1):
            for j in range(4): x = s * (2.35 + j * .75) * L / 7.4; y = h / 2 - 1.5 + .2 * (j % 2); relief(k, p, d, [(x - .06, b), (x + .06, b), (x + .06, y), (x - .06, y)], .2, 1., 1.35 * BT); relief(k, p, d, [(x, y), (x + .16, y + .22), (x, y + .8), (x - .16, y + .22)], .2, 1., .72, "c_yellow")
            for j in range(3): x, y = s * (2.7 + j * 1.15) * L / 7.4, b + .75; relief(k, p, d, [(x + .52 * math.cos(TAU * g / 10), y + .52 * math.sin(TAU * g / 10)) for g in range(10)], .5, 1.08, 1.22 * BT); relief(k, p, d, [(x + .17 * math.cos(TAU * g / 6), y + .17 * math.sin(TAU * g / 6)) for g in range(6)], 1.08, 1.18, .7, "c_yellow")
        H(-L, L, b + .22, 1.2, 1.3, .1)
def chains(k, c, hx, hz, y):
    """гранитные столбики с цепями вокруг, спереди проход"""
    P = [(-hx, hz), (-hx, 0), (-hx, -hz), (0, -hz), (hx, -hz), (hx, 0), (hx, hz)]
    for x, z in P: x += c; z += c; lathe(k, x, z, [(1.1, y), (1.1, y + .5), (.8, y + .8), (.7, y + 2.7), (.95, y + 2.9), (.95, y + 3.3), (0, y + 3.9)], "std", 8, 1.1)
    for a, b in zip(P, P[1:]): loft(k, [(c + a[0] + (b[0] - a[0]) * f, y + 2.6 - 1.5 * (1 - (2 * f - 1) ** 2), c + a[1] + (b[1] - a[1]) * f) for f in (0, .17, .34, .5, .66, .83, 1)], [.15] * 7, "c_black", 4, vox=False, caps=(None, None))
def bunch(k, x, z, y, m, n=9):
    """букет на ступени"""
    for q in range(n): a = -.5 + q / (n - 1); e = np.array((x + a * 1.5 + jit(.15), y + .35 + jit(.15), z + jit(.35))); loft(k, [(x + a * .4, y + .1, z + 1.8), e], [.05, .05], "c_green", 3, vox=False, caps=(None, None)); [poly(k, [e + (0, .16, 0), e + (math.cos(b) * .24, 0, math.sin(b) * .24), e + (math.cos(b + 1.571) * .24, 0, math.sin(b + 1.571) * .24)], m, unit((math.cos(b + .8), .8, math.sin(b + .8))), 1.2 - .1 * j) for j, b in enumerate((0, 1.571, 3.142, 4.712))]
def uplight(k, x, z, y, c): d = unit((c - x, 0, c - z)); deco(k, (x, y + .35, z), (1.1, .7, 1.1), "c_dark", skip="d"); disc(k, (x, y + .75, z), .42, "lampY", 8, Y)


def rider(k, c, y, z):
    """вымышленный конный воин: конь, всадник в шлеме, плащ, круглый щит и копьё"""
    A = lambda P: [(c + p[0], y + p[1], z + p[2]) for p in P]; L = lambda P, S, n=8, t=1.15, vox=True, ref=None, caps=(.4, .4), sm=1: loft(k, A(P), S, BR, n, t * BT, vox, ref, caps, sm=sm)
    # конь: туловище, шея, голова, уши, грива
    L([(0, 11.7, -8.4), (0, 11.8, -7), (0, 11.8, -4.5), (0, 11.3, -1), (0, 11.2, 2.5), (0, 11.7, 5.3), (0, 12.4, 7.2)], [(1.3, 1.9), (2.5, 3), (3, 3.3), (2.75, 2.9), (2.9, 3.2), (2.5, 3.4), (1.3, 2.1)], 14, sm=2)
    L([(0, 11.6, 3.6), (0, 14.4, 6.4), (0, 17.6, 8.6), (0, 19.9, 9.7)], [(1.7, 3.2), (1.6, 2.9), (1.1, 2), (.95, 1.5)], 10, sm=2); L([(0, 20.3, 8.6), (0, 20.2, 9.9), (0, 18.9, 11.6), (0, 17.2, 12.9), (0, 16.1, 13.7), (0, 15.3, 14.15)], [(.75, .9), (1.12, 1.45), (.92, 1.3), (.64, .84), (.68, .8), (.5, .56)], 10, sm=2, caps=(.4, .5))
    for s in (-1, 1): L([(s * .33, 15.95, 14.2), (s * .37, 15.82, 14.42)], [(.13, .18), (.08, .1)], 6, .45, vox=False)  # ноздри
    for s in (-1, 1): L([(s * .62, 20.9, 9.2), (s * .78, 21.8, 9.3), (s * .74, 22.7, 9.7)], [(.36, .24), (.32, .16), (.05, .05)], 5, vox=False, caps=(None, 0)); L([(s * .98, 19.5, 11.1), (s * 1.12, 19.35, 11.3)], [.26, .16], 6, .7, vox=False)
    for q in range(9): f = q / 8; o = np.array((.1, 14.2 + 7. * f, 3.7 + 4.9 * f)); L([o, o + (.8, -.1, -.6), o + (1.35, -1.2, -.7), o + (1.5, -2.5, -.2)], [(.4, .5), (.42, .62), (.32, .5), (.06, .1)], 5, .92 + .16 * (q % 2), vox=False)
    for s, P in ((1, [(.9, 12.6, -5.6), (1.6, 10.6, -5.6), (1.8, 8, -5), (1.8, 4.9, -7.5), (1.8, 1.7, -6.9), (1.8, .5, -6.6)]), (-1, [(-.9, 12.6, -5.2), (-1.6, 10.6, -5), (-1.8, 8.2, -3.6), (-1.8, 4.7, -5), (-1.8, 1.7, -3.7), (-1.8, .5, -3.2)]), (1, [(.8, 12.4, 4.6), (1.5, 10.4, 5), (1.65, 8, 5.3), (1.65, 4.9, 5.6), (1.65, 1.7, 5.2), (1.65, .5, 5.5)]), (-1, [(-.8, 12.4, 4.6), (-1.5, 10.6, 5.6), (-1.65, 8.9, 7.4), (-1.65, 8, 9.7), (-1.65, 5.2, 9.1), (-1.65, 4.2, 8.4)])):
        b = P[0][2] < 0; L(P, [(1.5, 2.2), (1.4, 2.2), (1.02, 1.5), (.68, .86), (.5, .53), (.64, .68)] if b else [(1.4, 1.9), (1.2, 1.6), (.92, 1.1), (.74, .78), (.48, .5), (.64, .68)], 8, ref=Z, sm=2); h = np.array(P[-1]); up = P[-1][1] > 2; L([h + (0, .15, 0), h + (0, -.75, .15) if not up else h + (0, -.6, -.6)], [(.64, .7), (.9, .98)], 8, .95, ref=Z, caps=(None, 0))
    L([(0, 13.6, -8), (0, 13.6, -9.6), (0, 11, -11), (0, 7, -10.9), (0, 3.6, -10)], [(.6, .6), (.8, .75), (1.2, 1), (.95, .85), (.12, .12)], 8, 1.05, ref=Y, sm=2)
    # попона с каймой, ремни, лука седла
    E = [math.radians(-28 + 236 * q / 12) for q in range(13)]; G = [[(c + math.cos(e) * w * 1.09, y + yy + math.sin(e) * h * 1.07, z + g) for e in E] for g, yy, w, h in ((-3.7, 11.7, 2.98, 3.24), (-1.6, 11.38, 2.82, 2.98), (.6, 11.25, 2.82, 3), (2.8, 11.25, 2.9, 3.22))]; NN = [np.array((math.cos(e), math.sin(e), 0)) for e in E]
    for a, b in zip(G, G[1:]): [k.face(BR, [a[q], a[q + 1], b[q + 1], b[q]], [NN[q], NN[q + 1], NN[q + 1], NN[q]], .8 * BT) for q in range(12)]
    for g in (G[0], G[-1]): loft(k, g, [.16] * 13, BR, 4, 1.24 * BT, vox=False, caps=(None, None))
    for q in (0, -1): loft(k, [g[q] for g in G], [.16] * 4, BR, 4, 1.24 * BT, vox=False)
    L([(-1.2, 14.4, 1.9), (0, 15.6, 2.2), (1.2, 14.4, 1.9)], [.4, .5, .4], 6, 1.05, vox=False, sm=2); L([(0, 14.9, 5), (0, 14.7, 5.4)], [(1.72, 3.05), (1.76, 3.1)], 12, .8, vox=False, caps=(None, None)); L([(0, 17.34, 12.8), (0, 16.95, 13.08)], [(.76, .97), (.75, .95)], 8, .8, vox=False, caps=(None, None))
    # всадник: тело, ворот из колец, голова, шлем, прорези глаз
    L([(0, 14.2, -.2), (0, 16.6, -.2), (0, 19.2, 0), (0, 20.7, .1), (0, 21.5, .2)], [(1.75, 1.5), (1.45, 1.1), (2.05, 1.35), (1.5, .95), (.7, .7)], 12, ref=Z, sm=2); lathe(k, c, z + .3, [(2.05, y + 20.3), (1.95, y + 20.7), (1.42, y + 21.5), (1.2, y + 22.6)], BR, 12, .95 * BT, smooth=True); L([(0, 17, -.15), (0, 16.4, -.15)], [(1.62, 1.28), (1.66, 1.32)], 12, .8, vox=False, ref=Z, caps=(None, None))
    lathe(k, c, z + .35, [(1.24, y + 22.5), (1.24, y + 22.9), (1.42, y + 22.9), (1.42, y + 23.25), (1.28, y + 23.3), (1.1, y + 24.2), (.55, y + 25.1), (.14, y + 25.7), (0, y + 26.6)], BR, 12, 1.24 * BT, vox=False); deco(k, (c, y + 22.45, z + 1.6), (.26, 1.1, .24), BR, t=1.2 * BT); [deco(k, (c + s * .48, y + 22.6, z + 1.46), (.5, .2, .16), "c_black") for s in (-1, 1)]
    L([(0, 21, -.7), (0, 19.4, -1.7), (0, 17.2, -2.9), (0, 15.9, -5.2), (0, 15.1, -8.6)], [(1.7, .5), (2.5, .5), (2.9, .42), (3.3, .36), (3.6, .12)], 10, 1., ref=Y, sm=2)  # плащ
    for q in (-1.9, -.7, .6, 1.8): L([(q * .55, 20.6, -1.05), (q, 17.9, -2.95), (q * 1.15, 16.3, -5.2), (q * 1.4, 15.3, -8.5)], [(.2, .2), (.34, .3), (.36, .28), (.3, .12)], 5, 1.1, vox=False, sm=2)  # складки
    for s in (-1, 1): L([(s * 1.2, 14.9, .3), (s * 3.1, 13, 3), (s * 3.45, 9.8, 1.9), (s * 3.5, 8.3, 1.7)], [(1.25, 1.25), (1., 1.02), (.76, .8), (.5, .56)], 8, ref=Z, sm=2); L([(s * 3.5, 8.3, 1.1), (s * 3.6, 8.1, 3.5)], [(.55, .5), (.42, .3)], 6, 1.05, vox=False); L([(s * 3.2, 11.6, 1.6), (s * 3.75, 7.7, 2.3)], [.1, .1], 3, .8, vox=False, caps=(None, None))
    L([(1.6, 20.2, 0), (2.4, 19.6, 0), (2.9, 17.9, .5), (2.6, 17, 3)], [(.8, .8), (.9, .9), (.68, .68), (.5, .5)], 8, sm=2); L([(-1.6, 20.2, 0), (-2.6, 19.8, .3), (-3.8, 19.7, 1.3), (-4.2, 21.9, 2.6)], [(.8, .8), (.9, .9), (.68, .68), (.5, .5)], 8, sm=2)
    L([(2.62, 17.05, 2.5), (2.55, 17., 3.2), (2.45, 16.9, 3.8)], [(.46, .5), (.62, .6), (.4, .42)], 8, 1.12); L([(-4.22, 21.4, 2.4), (-4.2, 22.2, 2.7), (-4.12, 22.9, 2.85)], [(.42, .44), (.62, .66), (.48, .5)], 8, 1.12, ref=Z)  # кулаки
    for q in range(4): L([(-4.75, 21.75 + q * .3, 2.35 + q * .04), (-4.72, 21.75 + q * .3, 2.95 + q * .04), (-4.25, 21.78 + q * .3, 3.32 + q * .04)], [.15, .16, .13], 4, 1.15, vox=False)  # пальцы на древке
    L([(3.5, 18, 1.4), (3.9, 18, 1.45)], [2.9, 2.75], 16, 1.05, vox=False, ref=Y, caps=(.05, .03)); L([(3.95, 18, 1.45), (4.15, 18, 1.48)], [2.2, 2.15], 16, .85, vox=False, ref=Y, caps=(None, .06)); L([(4.15, 18, 1.46), (4.75, 18, 1.5)], [.8, .5], 8, 1.24, vox=False, ref=Y)  # щит
    a, b = np.array((-4.55, 9.5, 1.6)), np.array((-4., 34, 3.8)); L([a, b], [.3, .26], 6, 1., vox=False); e = unit(b - a); L([b, b + e * .9, b + e * 3.4], [(.3, .3), (.85, .26), (.04, .04)], 6, 1.24, vox=False)
    for s in (-1, 1): L([(2.5, 17, 3.4), (s * 1.9, 16, 7.5), (s * .75, 16.9, 13.3)], [.1, .1, .1], 3, .75, vox=False, caps=(None, None))


@model(40, 72, 40, 2)
def pam(k, i):
    c = 20; F = Z
    if i == 0:  # гранитная стела с золотым шаром и венком
        stack(k, (c, c), [(0, 1.2, 19.4, 19.4, "lim"), (1.2, 2.4, 15.4, 15.4, "lim"), (2.4, 3.6, 12.6, 12.6, "lim"), (3.6, 5.6, 10, 10, "std")]); frustum(k, (c, c), 5.6, 6.6, 9.6, 8.4, "std"); frustum(k, (c, c), 6.6, 18, 8.4, 8, "grr", .92); stack(k, (c, c), [(18, 18.8, 8.6, 8.6, "std"), (18.8, 20, 9.4, 9.4, "std")]); frustum(k, (c, c), 20, 21.4, 8.6, 6.4, "std"); frustum(k, (c, c), 21.4, 24, 5.9, 5.7, "std")
        frustum(k, (c, c), 24, 61, 5., 3.1, "trv"); stack(k, (c, c), [(61, 61.8, 3.5, 3.5, "std"), (61.8, 62.8, 4., 4., "std")]); frustum(k, (c, c), 62.8, 64, 3.2, 1.6, "std")
        ball(k, (c, 67.2, c), 3.5, "c_yellow", 16, 8, .82); lathe(k, c, c, [(3.45, 66.9), (3.75, 67), (3.75, 67.4), (3.45, 67.5)], "c_yellow", 16, .6, vox=False)
        for q in range(4):  # узкие тёмные вставки по граням стелы и бронзовый пояс внизу
            d = np.array(((0, 0, 1.), (1, 0, 0), (0, 0, -1), (-1, 0, 0))[q]); u = np.cross(Y, d); o = np.array((c, 0, c)); f = lambda y: 5 - 1.9 * (y - 24) / 37 + .12; poly(k, [o + d * f(28) - u * 1.5 + Y * 28, o + d * f(28) + u * 1.5 + Y * 28, o + d * f(57) + u * .95 + Y * 57, o + d * f(57) - u * .95 + Y * 57], "c_dark", d, 1.1)
            for w in (-1, 1): k.beam(o + d * f(28) + u * w * 1.55 + Y * 28, o + d * f(57) + u * w * 1. + Y * 57, .4, .3, "c_yellow", vox=False, t=.62)
            deco(k, o + d * 5.05 + Y * 24.7, np.abs(u) * (9.7 if q % 2 else 10.5) + Y * 1.3 + np.abs(d) * .4, "c_yellow", t=.62)
        wreath(k, (c, 12.4, c + 8.35), 3.9, Z); wreath(k, (c, 12.4, c - 8.35), 3.9, -Z); [plaque(k, (c + s * 8.3, 12.2, c), 10.4, 7, (s, 0, 0), 0) for s in (-1, 1)]
        k.mass = [(.6, 0, .6, 39.4, 1.2, 39.4), (6, 1.51, 6, 34, 3.6, 34), (11.6, 3.91, 11.6, 28.4, 20, 28.4), (15.4, 20.31, 15.4, 24.6, 44, 24.6), (16.5, 44.31, 16.5, 23.5, 63.5, 23.5), (17, 63.81, 17, 23, 70.4, 23)]  # зазор .31: иначе far.py выбросит верх нижней коробки
    else:  # бронзовый всадник на высоком постаменте
        stack(k, (c, c), [(0, 1.2, 19.4, 19.4, "lim"), (1.2, 2.4, 15.4, 16.4, "lim"), (2.4, 3.6, 11.6, 14.8, "lim"), (3.6, 5.4, 8.6, 13.2, "grr")]); frustum(k, (c, c), 5.4, 6.6, (8.4, 13), (7.2, 11.8), "grr"); frustum(k, (c, c), 6.6, 22, (7., 11.6), (6.6, 11.2), "std"); stack(k, (c, c), [(22, 22.8, 7.3, 11.9, "grr"), (22.8, 24, 8, 12.6, "grr")]); frustum(k, (c, c), 24, 25, (7.4, 12), (6.6, 11.4), "grr")
        k.box((c, 25.3, c - .3), (9.6, .6, 21.6), BR, t=.8 * BT); rider(k, c, 25.6, c - 1.6)
        wreath(k, (c, 14.6, c + 11.55), 3.9, Z); [plaque(k, (c + s * 6.86, 14.4, c), 16, 8, (s, 0, 0), 1) for s in (-1, 1)]
        k.mass = [(.6, 0, .6, 39.4, 1.2, 39.4), (12.6, 1.51, 8, 27.4, 25.2, 32), (17.3, 25.51, 10, 22.7, 39.6, 15.6), (17.3, 34.4, 15.6, 22.7, 50, 22), (18.4, 25.51, 22, 21.6, 47, 27.4), (18.9, 41, 27.4, 21.1, 46.4, 31.8)]  # задние ноги с крупом, всадник с боками, грудь с передней ногой, голова: просвет под брюхом виден
    chains(k, c, 17.4, 17.4, 1.2); bunch(k, c - 2.4, c + (13.8, 15.2)[i], (2.4, 2.4)[i], "c_red"); bunch(k, c + 3, c + (13.8, 15.2)[i], (2.4, 2.4)[i], "c_white", 7); [uplight(k, c + a * 13.6, c + b * 13.6, 2.4 if i == 0 else 2.4, c) for a in (-1, 1) for b in (-1, 1)]


@model(70, 22, 70, 1)
def fontan(k, i):
    """круглый фонтан: широкий бассейн с гранитным бортом, две чаши, струи"""
    c = 35; n = 28; ST = "lim"
    lathe(k, c, c, [(34.6, 0), (34.6, 1), (31.4, 1), (31.4, 1.4), (30.8, 1.8), (30.8, 3.4), (29.2, 3.4), (29.2, 1)], ST, n); lathe(k, c, c, [(31.8, 3.4), (31.8, 4.3), (28.7, 4.3), (28.7, 3.4)], "std", n, 1.15); lathe(k, c, c, [(29.2, 1.02), (0, 1.02)], "pbb", n, .9, vox=False); lathe(k, c, c, [(29.1, 3.05), (0, 3.05)], "glass", n, vox=False)
    lathe(k, c, c, [(9.4, 1), (9.4, 2.4), (8.6, 2.7), (8.2, 3.8), (6.6, 4.4), (4.4, 5.6), (3.4, 7.6), (3.2, 9), (4.4, 9.8), (4.4, 10.3)], ST, 16, smooth=False)
    lathe(k, c, c, [(4.4, 10), (8.4, 10.6), (12, 11.8), (13.8, 13), (14.4, 13.2), (14.4, 14), (13.2, 14), (12.4, 13), (0, 12)], ST, 24, 1.03); lathe(k, c, c, [(12.8, 13.55), (0, 13.55)], "glass", 24, vox=False)
    lathe(k, c, c, [(3, 12), (3, 13.9), (2.2, 14.4), (1.7, 15.6), (2.4, 16.4)], ST, 12); lathe(k, c, c, [(2.4, 16.2), (4.8, 16.6), (7., 17.5), (7.2, 17.9), (7.2, 18.6), (6.4, 18.6), (6, 18), (0, 17.4)], ST, 18, 1.03); lathe(k, c, c, [(6.2, 18.35), (0, 18.35)], "glass", 18, vox=False)
    lathe(k, c, c, [(1.3, 17.4), (1.3, 18.7), (.8, 19), (1.35, 19.7), (1.25, 20.4), (.5, 21), (.3, 21.4), (0, 21.4)], BR, 10, BT)
    def drop(p, d, l, r, t):
        """вытянутая капля: две трёхгранные пирамидки"""
        d = unit(d); s = unit(np.cross(d, (.3, 1, .2) if abs(d[1]) < .9 else X_)); v = np.cross(s, d); o = [s * math.cos(e) + v * math.sin(e) for e in (0, 2.094, 4.189)]
        for i in range(3): a, b = p + o[i] * r, p + o[(i + 1) % 3] * r; n = o[i] + o[(i + 1) % 3]; poly(k, [a, b, p + d * l * .4], "c_white", unit(n + d * .3), t); poly(k, [a, b, p - d * l * .6], "c_white", unit(n - d * .2), t)
    def jet(a, P, w, nd=8, veil=0):
        """струя: у сопла сплошная, дальше рвётся на вытянутые капли, внизу пена и брызги. veil: прозрачная пелена вокруг, 2 для крутой дуги"""
        u = np.array((math.cos(a), 0, math.sin(a))); P = [np.array((c, y, c)) + u * r for r, y in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; m = len(P) - 1
        def at(f): i = min(m - 1, int(f * m)); g = f * m - i; A, B, C_, D = Q[i:i + 4]; return .5 * (2 * B + (C_ - A) * g + (2 * A - 5 * B + 4 * C_ - D) * g * g + (3 * B - A - 3 * C_ + D) * g ** 3)
        side = np.array((-u[2], 0, u[0])); loft(k, [at(f) for f in (0, .16, .32, .5)], [w * q * (.5 if veil else 1) for q in (.85, .8, .62, .2)], "c_white", 3, 1.04, vox=False, ref=side, caps=(None, 0), ph=a)
        if veil: F = (.05, .3, .55, .8, 1) if veil == 1 else (.04, .22, .36, .5, .64, .8, 1); loft(k, [at(f) for f in F], [w * (.85 + 1.5 * f) for f in F], "glass", 4, vox=False, ref=side, caps=(None, None), ph=a)
        for q in range(nd): f = .26 + .72 * (q + R.random() * .8) / nd; p = at(f); d = at(min(1, f + .03)) - at(max(0, f - .03)); drop(p + np.array((jit(1), jit(.6), jit(1))) * w * 1.7 * f, d, w * R.uniform(4.5, 8.5) * (1.15 - .4 * f), w * R.uniform(.42, .8) * (.75 + .5 * f), R.uniform(.9, 1.12))
        e = P[-1] + Y * .07; g = [e + np.array((math.cos(TAU * q / 8), 0, math.sin(TAU * q / 8))) * w * R.uniform(2.6, 5) for q in range(8)]; [poly(k, [e + Y * w * .5, g[q], g[(q + 1) % 8]], "c_white", unit(Y + (g[q] - e) * .2), R.uniform(.86, 1.05)) for q in range(8)]
        for q in range(2 if veil else 1): b = R.uniform(0, TAU); drop(e + np.array((math.cos(b) * w * 3.4, w * R.uniform(2, 5), math.sin(b) * w * 3.4)), (math.cos(b) * .5, 1, math.sin(b) * .5), w * 2.2, w * .5, 1.)
    for q in range(8): jet((q + .5) * TAU / 8, [(.2, 21.3), (1.4, 21.9), (2.9, 21.3), (4.4, 18.4)], .11, 4)
    for q in range(10): jet(q * TAU / 10, [(7., 18.5), (8.2, 18.), (9.1, 16.2), (9.6, 13.6)], .15, 5)
    for q in range(16): jet((q + .5) * TAU / 16, [(14.2, 13.95), (15.8, 13.), (17.2, 9), (18.2, 3.1)], .2, 7, 1)
    for q in range(12):  # встречные струи от борта и подсветка под водой
        a = q * TAU / 12; jet(a, [(26, 3.5), (24.7, 7.4), (23, 8.6), (21.3, 7.2), (20, 3.1)], .15, 6, 2); lathe(k, c + math.cos(a) * 26, c + math.sin(a) * 26, [(.6, 1), (.3, 3.2), (.16, 3.6)], "c_dark", 6, vox=False); b = a + TAU / 24; disc(k, (c + math.cos(b) * 24, 1.12, c + math.sin(b) * 24), .8, "lampB", 7, Y)
    for q in range(8):  # тумбы с шарами на борту
        a = (q + .5) * TAU / 8; x, z = c + math.cos(a) * 30.3, c + math.sin(a) * 30.3; lathe(k, x, z, [(2.1, 1), (2.1, 5), (2.4, 5.2), (2.4, 5.8), (1.1, 6), (.9, 6.4)], ST, 8, 1.02, ph=a + TAU / 16); ball(k, (x, 7.7, z), 1.6, "std", 12, 6, 1.2)
    k.mass = [(.6, 0, 19, 69.4, 4, 51), (12, 0, 51.51, 58, 3.9, 66), (12, 0, 4, 58, 3.9, 18.49), (29.5, 4.31, 29.5, 40.5, 11, 40.5), (22.5, 11, 22.5, 47.5, 14, 47.5), (29.6, 14.31, 29.6, 40.4, 18.6, 40.4)]
