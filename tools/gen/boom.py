# -*- coding: utf-8 -*-
"""Взрыв по кадрам: art/fx/boom1.png и boom2.png, по 1024 на 1024, 4 на 4 клетки по 256 пикселей, вместе 32 кадра от вспышки до растаявшего дыма.
Всё посчитано здесь, чужих картинок нет: объёмное облако (шары плюс вздутый шум), течение гриба, жар внутри, копоть снаружи,
свет сверху слева, проход лучом по глубине. Для проверки глазами: shots/boom_prev.jpg. Запуск: python tools/gen/boom.py (полторы минуты)."""
import sys; sys.path.insert(0, r"C:/1DEX1/roblox/voyna-kubikov/tools/city"); import slot
import os, time
import numpy as np
from PIL import Image

T0 = time.time()
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SHOTS = ROOT + "/shots/"
f32 = np.float32
CELL, NF, COLS, BIG = 255, 32, 4, 256
AT = lambda i: i * 24 / (NF - 1)   # кадр листа в шаг течения (0..24)
SEED = 7
N = 128; M = N - 1            # запечённый шум: куб N текселей, повторяется без шва
DQ, NQ = 1.5, 41              # грубая сетка течения: куб от -DQ до DQ, NQ узлов по стороне
DZ = 1.2                      # половина глубины сцены
SC = 94.0                     # текселей шума на единицу сцены (в поздних кадрах это один тексель на пиксель)
SKY, DARK = (128, 150, 176), (30, 32, 36)
K = lambda f, xs, ys: float(np.interp(f, xs, ys))
SMOKE = bool(os.environ.get("BOOM_SMOKE"))   # для настройки: один дым без огня
def sst(a, b, x):
    t = np.clip((x - a) * (1.0 / (b - a)), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- шум, запекается один раз
def worley(g, C):
    """квадрат расстояния до ближайшей случайной точки (в клетках): даёт круглые бугры с острыми складками"""
    c = N // C; fp = g.random((C, C, C, 3), dtype=f32); u = (np.arange(c, dtype=f32) + .5) / c
    b1 = np.full((C, C, C, c, c, c), 9, f32); b2 = b1.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for d in (-1, 0, 1):
                q = np.roll(fp, (-a, -b, -d), (0, 1, 2))
                e0 = (u[:, None, None] - (a + q[..., 0])[..., None, None, None]) ** 2
                e1 = (u[None, :, None] - (b + q[..., 1])[..., None, None, None]) ** 2
                e2 = (u[None, None, :] - (d + q[..., 2])[..., None, None, None]) ** 2
                dd = e0 + e1 + e2; np.minimum(b2, np.maximum(b1, dd), out=b2); np.minimum(b1, dd, out=b1)
    b1 = np.sqrt(b1); b2 = np.sqrt(b2); dome = (1 - np.minimum(1.3 * b1 * b1, 1)) ** .6 * sst(0, .3, b2 - b1)   # купол над каждой точкой, между куполами глубокая узкая складка
    return dome.transpose(0, 3, 1, 4, 2, 5).reshape(N, N, N)
def perlin(g, n):
    """плавный шум со знаком (градиентный), n клеток на период"""
    c = N // n; gr = g.normal(size=(n, n, n, 3)).astype(f32); gr /= np.linalg.norm(gr, axis=-1, keepdims=True)
    u = (np.arange(c, dtype=f32) + .5) / c; fade = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    out = np.zeros((n, n, n, c, c, c), f32)
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1):
                G = np.roll(gr, (-a, -b, -d), (0, 1, 2))
                dot = G[..., 0][..., None, None, None] * (u - a)[:, None, None] + G[..., 1][..., None, None, None] * (u - b)[None, :, None] + G[..., 2][..., None, None, None] * (u - d)[None, None, :]
                w = (fade(u) if a else fade(1 - u))[:, None, None] * (fade(u) if b else fade(1 - u))[None, :, None] * (fade(u) if d else fade(1 - u))[None, None, :]
                out += dot * w
    return out.transpose(0, 3, 1, 4, 2, 5).reshape(N, N, N)
def trisample(tex, p0, p1, p2):
    i0 = np.floor(p0).astype(np.int32); i1 = np.floor(p1).astype(np.int32); i2 = np.floor(p2).astype(np.int32)
    f0 = (p0 - i0).astype(f32); f1 = (p1 - i1).astype(f32); f2 = (p2 - i2).astype(f32); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1):
                out = out + tex[(i0 + a) & M, (i1 + b) & M, (i2 + d) & M] * ((f0 if a else 1 - f0) * (f1 if b else 1 - f1) * (f2 if d else 1 - f2))
    return out
def bake():
    g = np.random.default_rng(SEED); ii = np.arange(N, dtype=f32)
    def warp(tex, amp):   # искажение координат: бугры закручиваются
        V = [sum(perlin(g, n) * (amp * k) for n, k in ((4, 1.0), (8, .45), (16, .2))) for _ in range(3)]
        return trisample(tex, ii[:, None, None] + V[0], ii[None, :, None] + V[1], ii[None, None, :] + V[2])
    a = 0
    for C, w in ((4, 1.0), (8, .5), (16, .25)): a = a + w * worley(g, C)
    a = warp(a, 14.0); lo, hi = np.percentile(a, (.5, 99.5)); ta = np.clip((a - lo) / (hi - lo), 0, 1).astype(f32)
    b = sum(perlin(g, n) * w for n, w in ((2, 1.0), (4, .62), (8, .36), (16, .2), (32, .11)))
    b = warp(b, 22.0); tb = (b / b.std()).astype(f32)
    return ta.ravel(), tb.ravel()
def lookup(tex, qa, qb, qc, sc, off):
    """ближайший тексель запечённого шума в точках (qa, qb, qc)"""
    i = (qa * sc + (off[0] + 8192.0)).astype(np.int32); i &= M; i <<= 7
    j = (qb * sc + (off[1] + 8192.0)).astype(np.int32); j &= M; i |= j; i <<= 7
    j = (qc * sc + (off[2] + 8192.0)).astype(np.int32); j &= M; i |= j
    return tex.take(i)

# ---------------------------------------------------------------- шары и течение (движение шаров считается заранее для всех кадров)
def csample(F, pts):
    """значение грубого поля F [NQ, NQ, NQ, k] (оси y, x, z) в точках pts [..., 3] (x, y, z)"""
    u = np.clip((pts + DQ) * ((NQ - 1) / (2 * DQ)), 0, NQ - 1.001); i = u.astype(np.intp); fr = (u - i).astype(f32)
    ix, iy, iz = i[..., 0], i[..., 1], i[..., 2]; fx, fy, fz = fr[..., 0:1], fr[..., 1:2], fr[..., 2:3]
    c = lambda a, b, d: F[iy + a, ix + b, iz + d]
    return ((c(0, 0, 0) * (1 - fx) + c(0, 1, 0) * fx) * (1 - fy) + (c(1, 0, 0) * (1 - fx) + c(1, 1, 0) * fx) * fy) * (1 - fz) + ((c(0, 0, 1) * (1 - fx) + c(0, 1, 1) * fx) * (1 - fy) + (c(1, 0, 1) * (1 - fx) + c(1, 1, 1) * fx) * fy) * fz
def lattice(g, n):
    """плавное случайное векторное поле на грубой сетке: решётка n узлов, растянутая до NQ"""
    a = g.normal(size=(n + 1, n + 1, n + 1, 3)).astype(f32)
    for ax in range(3):
        t = np.linspace(0, n, NQ, endpoint=False, dtype=f32); i = t.astype(int); fr = t - i; fr = fr * fr * (3 - 2 * fr); sh = [1, 1, 1, 1]; sh[ax] = NQ; fr = fr.reshape(sh)
        a = np.take(a, i, ax) * (1 - fr) + np.take(a, i + 1, ax) * fr
    return a
def curl(psi):
    h = 2 * DQ / (NQ - 1); d = lambda k, ax: np.gradient(psi[..., k], h, axis=ax)   # оси массива: 0 = y, 1 = x, 2 = z; компоненты: 0 = x, 1 = y, 2 = z
    return np.stack([d(2, 0) - d(1, 2), d(0, 2) - d(2, 1), d(1, 1) - d(0, 0)], -1).astype(f32)
def rot(axis, ang):
    x, y, z = axis; c, s_ = np.cos(ang), np.sin(ang); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s_, x * z * C + y * s_], [y * x * C + z * s_, c + y * y * C, y * z * C - x * s_], [z * x * C - y * s_, z * y * C + x * s_, c + z * z * C]], f32)
def simulate():
    """шары (клубы): каждый несёт свой кусок шума, летит в общем течении и медленно переворачивается, как клуб в грибе"""
    g = np.random.default_rng(SEED + 1)
    C = [(0.0, 0.0, 0.0)]; R = [.60]; kind = [0]; nr = 13
    for i in range(nr):
        y = 1 - 2 * (i + .5) / nr; r = np.sqrt(1 - y * y); a = i * 2.39996 + g.uniform(-.3, .3); k = g.uniform(.44, .62)
        C.append((np.cos(a) * r * k, (y + g.uniform(-.1, .1)) * k, np.sin(a) * r * k)); R.append(g.uniform(.33, .47)); kind.append(1)
    for i in range(7):
        v = g.normal(size=3); v /= np.linalg.norm(v); v[2] *= .6; k = g.uniform(.74, .93); C.append(tuple(v * k)); R.append(g.uniform(.15, .25)); kind.append(2)
    C = np.array(C, f32); R = np.array(R, f32); kind = np.array(kind); nb = len(R); dist = np.linalg.norm(C, axis=1)
    fend = np.where(kind == 0, 18, np.where(kind == 1, g.uniform(10, 17, nb), g.uniform(6, 10, nb))).astype(f32)   # в каком кадре клуб гаснет
    shrink = g.uniform(0, 1, nb).astype(f32); off = g.uniform(0, N, (nb, 3)).astype(f32)
    axes = []
    for i in range(nb):   # ось переворота: по кольцу вокруг вертикали (верх клуба уходит наружу), плюс случайная добавка
        h = np.array([C[i, 0], 0, C[i, 2]]); a = np.cross([0, 1, 0], h / (np.linalg.norm(h) + 1e-6)) * (kind[i] == 1) + g.normal(size=3) * .45; axes.append(a / np.linalg.norm(a))
    spin = g.uniform(.6, 1.3, nb); ang = g.uniform(0, 6.28, nb)
    eddy = [[curl(lattice(g, n)) for _ in range(5)] for n in (4, 8)]
    for e in eddy:
        for v in e: v /= np.abs(v).mean() * 2
    out = []
    for f in range(NF):
        h = np.clip((fend - f) / 4.0, 0, 1); rr = R * (1 - shrink * K(f, [14, 24], [0, .35])); rr[0] = R[0] * K(f, [0, 2, 5], [1.3, 1.2, 1.0])
        out.append((C.copy(), rr.copy(), h.copy(), [rot(axes[i], ang[i]) for i in range(nb)], off))
        # гриб: вихрь Хилла (внутри шара вверх по оси и вниз по бокам, снаружи обтекание вниз)
        a = 1.05; cy = .12; U = K(f, [0, 2, 6, 16, 24], [0, .008, .024, .020, .016])
        def vel(p):
            x, y, z = p[..., 0], p[..., 1] - cy, p[..., 2]; r2 = x * x + y * y + z * z; r = np.sqrt(r2) + 1e-6
            vin = np.stack([1.5 * U * x * y / a ** 2, 1.5 * U * (1 - (2 * (x * x + z * z) + y * y) / a ** 2), 1.5 * U * z * y / a ** 2], -1)
            k = a ** 3 / (2 * r ** 3); vy = -U; dotr = vy * y / r
            vout = np.stack([-3 * k * dotr * x / r, vy + k * (vy - 3 * dotr * y / r), -3 * k * dotr * z / r], -1)
            return np.where((r < a)[..., None], vin, vout).astype(f32)
        ph = f / 8.0; i0 = int(ph); w = ph - i0; w = w * w * (3 - 2 * w)
        tu = sum((e[i0] * (1 - w) + e[min(i0 + 1, 4)] * w) * am for e, am in zip(eddy, (K(f, [0, 3, 10, 24], [.022, .018, .013, .011]), K(f, [0, 3, 10, 24], [.010, .008, .006, .006]))))
        fly = np.where(kind == 2, K(f, [0, 2, 5, 9], [.035, .03, .012, 0]), 0)[:, None] * C / (dist[:, None] + 1e-6)   # мелкие выбросы летят наружу
        C = C + vel(C) + csample(tu, C) + fly
        ang = ang + spin * K(f, [0, 3, 8, 24], [.11, .08, .055, .04])
    return out

# ---------------------------------------------------------------- один кадр
def upsample(F, ay, ax, az):
    (iy, fy), (ix, fx), (iz, fz) = ay, ax, az
    a = F[:, :, iz] * (1 - fz) + F[:, :, iz + 1] * fz
    a = a[:, ix] * (1 - fx)[None, :, None] + a[:, ix + 1] * fx[None, :, None]
    return a[iy] * (1 - fy)[:, None, None] + a[iy + 1] * fy[:, None, None]
def shadow(rho, fx, fz):
    """сколько дыма между точкой и светом: свет идёт сверху вниз, слева направо и от зрителя вглубь"""
    S, _, Z = rho.shape; out = np.empty_like(rho); acc = np.zeros((S, Z), f32)
    for i in range(S):
        r = rho[i]; out[i] = acc; out[i] += r * .5; acc += r
        t = acc[:-1] * fx; acc *= (1 - fx); acc[1:] += t
        t = acc[:, :-1] * fz; acc *= (1 - fz); acc[:, 1:] += t
    return out
def blur3(a, n):
    for _ in range(n):
        for ax in range(3): a = (a + np.roll(a, 1, ax) + np.roll(a, -1, ax)) * (1 / 3)
    return a
def firecol(H):
    """цвет огня по накопленному жару: тёмно-красный, рыжий, жёлтый, почти белый"""
    return np.stack([1 - np.exp(-4.0 * H), 1 - np.exp(-1.25 * H ** 1.6), 1 - np.exp(-.35 * H ** 2.4)], -1)

def render(f, cam, S, Z, st, fast=False):
    """кадр f. cam = (середина x, середина y, половина ширины вида в единицах сцены). Возвращает цвет, умноженный на альфу [S, S, 3], и альфу [S, S]"""
    BC, BR, BH, BM, BO = st; cx, cy, zoom = cam
    s1 = (np.arange(S, dtype=f32) + .5) / S * 2 - 1
    gx = (cx + s1 * zoom).astype(f32); gy = (cy - s1 * zoom).astype(f32); gz = (((np.arange(Z, dtype=f32) + .5) / Z * 2 - 1) * DZ).astype(f32)
    hx = 2 * zoom / S; hz = 2 * DZ / Z
    # клубы: у каждого шара своя «цветная капуста» (купола выпирают наружу, складки уходят внутрь), шум повёрнут вместе с клубом
    asp = K(f, [0, 2, 4, 6], [.60, .36, .12, 0]); amp = K(f, [0, 3, 8, 16, 24], [.24, .25, .26, .27, .28]); bias = .36
    d = np.full((S, S, Z), -9, f32); Nf = np.zeros((S, S, Z), f32); Th = np.zeros((S, S, Z), f32)
    for i, (c, r, h, Rm, o) in enumerate(zip(BC, BR, BH, BM, BO)):
        e = r + .25 + (asp * 1.4 if i == 0 else 0)
        x0, x1 = np.searchsorted(gx, [c[0] - e, c[0] + e]); y0, y1 = np.searchsorted(-gy, [-(c[1] + e), -(c[1] - e)]); z0, z1 = np.searchsorted(gz, [c[2] - e, c[2] + e])
        if x1 <= x0 or y1 <= y0 or z1 <= z0: continue
        X = gx[x0:x1] - c[0]; Y = gy[y0:y1] - c[1]; Zz = gz[z0:z1] - c[2]
        rad = np.sqrt(Y[:, None, None] ** 2 + X[None, :, None] ** 2 + Zz[None, None, :] ** 2); idx = None
        for k in range(3):
            j = ((Y * (SC * Rm[k, 1]) + (o[k] + 8192.0))[:, None, None] + (X * (SC * Rm[k, 0]))[None, :, None] + (Zz * (SC * Rm[k, 2]))[None, None, :]).astype(np.int32); j &= M
            if idx is None: idx = j
            else: idx <<= 7; idx |= j
        sd = TA.take(idx); sd -= bias; sd *= amp; sd += r; sd -= rad
        if i == 0 and asp > 0:   # вспышка: лучи наружу, зависят только от направления
            inv = 46.0 / (rad + 1e-3); sp = lookup(TA, X[None, :, None] * inv, Y[:, None, None] * inv, Zz[None, None, :] * inv, 1.0, (17, 5, 77)); sp *= sp
            sd += (sp * 1.6 - .2) * asp * sst(.2, .6, rad); del inv, sp
        dv = d[y0:y1, x0:x1, z0:z1]; msk = sd > dv; np.copyto(dv, sd, where=msk); np.copyto(Nf[y0:y1, x0:x1, z0:z1], TB.take(idx), where=msk); np.copyto(Th[y0:y1, x0:x1, z0:z1], f32(h), where=msk)
    del rad, idx, sd, msk
    ero = K(f, [14, 18, 22, 24], [0, .08, .22, .34])
    if ero > 0: d -= ero * (.6 + .5 * Nf)
    rho = sst(-.02, .02, d)
    # корка копоти снаружи, огонь под ней; корка со временем толстеет и густеет, а где узор отрицательный, она тонкая и огонь виден
    ws = K(f, [0, 2, 3, 5, 8, 11, 14, 17, 18], [0, 0, .05, .06, .08, .14, .25, .6, 3.0])
    if SMOKE: ws = 9
    if ws > 0:
        sw = np.exp(Nf * .9); sw *= (2.6 - 2 * Th); sw *= ws; np.maximum(sw, .03, out=sw)
        m = 1 - np.clip(d / sw - .4, 0, .6) * (1 / .6); m = m * m * (3 - 2 * m); del sw
    else: m = np.zeros_like(rho)
    m = np.maximum(m, f32(K(f, [14, 18.5], [0, 1])))   # к концу огня внутри нет, один дым
    rho_s = rho * m; rho_f = rho - rho_s; del m
    haze = sst(-.06, .0, d + Nf * .02); haze *= K(f, [0, 3, 8, 24], [.0, .06, .15, .2]); haze *= (1 - rho); rho_s += haze; del haze
    Hg = K(f, [0, 1, 2, 3, 5, 8, 12, 16, 19], [3.4, 3.1, 2.7, 2.2, 1.8, 1.45, 1.05, .7, .5])
    Tem = sst(-.02, K(f, [0, 3, 8], [.42, .3, .22]), d); Tem *= .6; Tem += .4; Tem *= np.clip(1 + .22 * Nf, .5, 1.5); Tem *= (.75 + .25 * Th) * Hg
    sig_s = K(f, [0, 3, 5, 8, 11, 16, 18, 20, 21, 22, 23, 24], [6, 6, 12, 25, 40, 45, 22, 9, 4, 1.6, .5, .12]); sig_f = K(f, [0, 2, 4, 24], [7, 9, 13, 13])
    if SMOKE: sig_s = 45
    ext = rho_s * sig_s + rho_f * sig_f
    tau = np.cumsum(ext, 2); tau -= ext; Tr = np.exp(tau * -hz); del tau
    al = 1 - np.exp(ext * -hz); A = (Tr * al).sum(2)
    if fast: return None, A
    g = Tr * al / (ext + 1e-6); del Tr, al, ext
    # свет на дыме
    Ld = np.array([.55, -.75, .42]); fx = Ld[0] / -Ld[1]; fz = Ld[2] / -Ld[1] * hx / hz; step = hx * np.linalg.norm(Ld) / -Ld[1]
    acc = shadow(rho_s, fx, fz)
    Lk = .75 * np.exp(acc * (-sig_s * step * .5)) + .25 * np.exp(acc * (-sig_s * step * .1)); del acc
    top = np.cumsum(rho_s, 0); La = .25 + .75 * np.exp(top * (-sig_s * hx * .08)); del top
    # зарево: огонь подсвечивает дым рядом
    e3 = rho_f * Tem; c4 = S // 51; cz = 4
    nz = Z // cz; lo = e3.reshape(51, c4, 51, c4, nz, cz).mean((1, 3, 5)); lo = .6 * blur3(lo, 2) + .4 * blur3(lo, 7)
    u = np.clip((np.arange(S) + .5) / c4 - .5, 0, 49.999); iu = u.astype(int); fu = (u - iu).astype(f32); u = np.clip((np.arange(Z) + .5) / cz - .5, 0, nz - 1.001); iw = u.astype(int); fw = (u - iw).astype(f32)
    G = upsample(lo, (iu, fu), (iu, fu), (iw, fw)); del e3
    Ws = g * rho_s; Ws *= sig_s
    S_key = (Ws * Lk).sum(2); S_amb = (Ws * La).sum(2); S_glow = (Ws * G).sum(2)
    Hh = (g * rho_f * Tem).sum(2) * sig_f
    alb = K(f, [0, 6, 10, 14, 20, 24], [.10, .11, .18, .25, .34, .36]); warm = K(f, [0, 10, 20], [1, 1, 0])
    albc = alb * (np.array([1, .9, .78]) * warm + np.array([1, .985, .97]) * (1 - warm))
    smoke = albc * (np.array([1.0, .96, .90]) * 1.2 * S_key[..., None] + np.array([.62, .68, .78]) * .5 * S_amb[..., None]) + np.array([1.0, .40, .07]) * 1.2 * S_glow[..., None]
    P = smoke + firecol(Hh)
    return P.astype(f32), A

# ---------------------------------------------------------------- сборка листа
def finish(P, A):
    """из накопленного цвета делает прямую альфу, гасит края клетки, растягивает цвет под прозрачное"""
    al = np.maximum(A, P.max(-1)); al = np.clip(al, 0, 1)
    rgb = np.clip(P / np.maximum(al, 1e-4)[..., None], 0, 1)
    i = np.arange(CELL) + .5; w = sst(3.5, 10, np.minimum(i, CELL - i)); al = al * w[:, None] * w[None, :]
    a8 = np.round(al * 255); ok = (a8 > 0).astype(f32); c = rgb * ok[..., None]
    def box(a): p = np.pad(a, [(1, 1), (1, 1)] + [(0, 0)] * (a.ndim - 2)); return sum(p[i:i + CELL, j:j + CELL] for i in range(3) for j in range(3))
    for _ in range(CELL):
        if ok.min() > 0: break
        cs = box(c); ws = box(ok); new = (ok == 0) & (ws > 0); c[new] = cs[new] / ws[new][:, None]; ok[new] = 1
    return np.concatenate([np.round(c * 255), a8[..., None]], -1).astype(np.uint8)
def over(cell, bg):
    a = cell[..., 3:].astype(f32) / 255; return (cell[..., :3] * a + np.array(bg, f32) * (1 - a)).round().astype(np.uint8)
def target_w(f): return .55 + .37 * (1 - (1 - min(f, 8) / 8) ** 1.5)

def mix(sim, f):
    """состояние шаров между двумя шагами течения"""
    a = int(min(f, 23.999)); u = f - a
    return tuple(np.asarray(p) * (1 - u) + np.asarray(q) * u for p, q in zip(sim[a], sim[a + 1]))

if __name__ == "__main__":
    only = [int(q) for q in os.environ.get("BOOM_ONLY", "").split(",") if q.strip()]
    TA, TB = bake(); sim = simulate(); print("шум и течение %.1f с" % (time.time() - T0))
    st = [mix(sim, AT(i)) for i in range(NF)]; half = 102
    # сначала мелкий проход: где края облака, чтобы поставить его по центру и на нужную ширину
    cams = []
    for i in range(NF):
        V = 1.5; _, A = render(AT(i), (0, 0, V), half, 64, st[i], fast=True); m = A > .12 * max(A.max(), 1e-3)
        xs = np.where(m.any(0))[0]; ys = np.where(m.any(1))[0]; px = 2 * V / half
        x0, x1 = -V + xs[0] * px, -V + (xs[-1] + 1) * px; y1, y0 = V - ys[0] * px, V - (ys[-1] + 1) * px
        cams.append(((x0 + x1) / 2, (y0 + y1) / 2, max((x1 - x0) / 2 / target_w(AT(i)), (y1 - y0) / 2 / .92)))
    cams = np.array(cams); pad = np.concatenate([cams[:1], cams, cams[-1:]]); cams = pad[:-2] * .25 + pad[1:-1] * .5 + pad[2:] * .25
    cells = {}
    for i in (only or range(NF)):
        P, A = render(AT(i), cams[i], CELL, 128, st[i]); cells[i] = finish(P, A); print("кадр %d, %.0f с" % (i, time.time() - T0), flush=True)
    W = BIG * COLS; pv = np.zeros((BIG * 4, BIG * 8, 3), np.uint8)
    sheets = np.zeros((2, W, W, 4), np.uint8)
    for i, c in cells.items():
        y, x = divmod(i % 16, COLS); sheets[i // 16, y * BIG:y * BIG + CELL, x * BIG:x * BIG + CELL] = c
    for k in range(2): pv[:, k * W:(k + 1) * W] = over(sheets[k], SKY)
    Image.fromarray(pv).save(SHOTS + "boom_prev.jpg", quality=90)
    if not only:
        for k in range(2): Image.fromarray(sheets[k], "RGBA").save(ROOT + "/art/fx/boom%d.png" % (k + 1))
    print("готово %.1f с" % (time.time() - T0))
