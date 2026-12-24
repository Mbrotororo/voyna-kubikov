"""Листы текстур города: python ctex.py [лист ...] -> art/city/*.png. 1024 на 1024, 32 точки на стад. Полосы и ячейки должны совпадать с ckit.py (STRIP, PIC).
Стены почти белые: цвет дома даёт оттенок материала. По ширине лист повторяется без шва, средний цвет каждой полосы держит таблица MEAN.
Рисунок делается кистью Art (в 3 раза крупнее, потом сжимается), поэтому края плавные и лист не рябит издалека."""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import slot
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get("CTEX_OUT") or os.path.join(HERE, "..", "..", "art", "city"); P = 32; N = 1024
rs = np.random.RandomState
# средний цвет полос: на него опираются оттенки материалов и цвет кубиков
MEAN = {"cwall0": ((0, 11, (189, 187, 180)), (11, 11, (190, 189, 184)), (22, 10, (201, 198, 192))), "cwall1": ((0, 8, (194, 189, 183)), (8, 8, (191, 186, 176)), (16, 8, (205, 207, 209)), (24, 4, (189, 191, 193)), (28, 4, (115, 114, 113))),
        "cglass": ((0, 11, (113, 127, 138)), (11, 11, (127, 138, 148)), (22, 10, (56, 75, 96))), "cground0": ((0, 12, (91, 92, 94)), (12, 12, (94, 95, 97)), (24, 8, (95, 96, 98))),
        "cground1": ((0, 8, (145, 142, 135)), (8, 8, (162, 155, 145)), (16, 6, (140, 138, 133)), (22, 8, (149, 149, 148)), (30, 2, (155, 153, 148))), "cground2": ((0, 16, (92, 104, 49)), (16, 8, (117, 100, 78)), (24, 4, (202, 200, 197)), (28, 4, (185, 165, 127)))}


# ---------- шум и мелочи ----------
def noise(h, w, c, seed, cy=None):
    """гладкий шум 0..1, клетка c точек по ширине и cy по высоте, без шва по ширине и высоте"""
    a = rs(seed).rand(max(1, round(h / (cy or c))), max(1, round(w / c))); y = np.arange(h) / h * a.shape[0]; x = np.arange(w) / w * a.shape[1]; j, i = y.astype(int), x.astype(int); f, g = y - j, x - i; f = (f * f * (3 - 2 * f))[:, None]; g = g * g * (3 - 2 * g); J, I = (j + 1) % a.shape[0], (i + 1) % a.shape[1]
    return (a[j][:, i] * (1 - g) + a[j][:, I] * g) * (1 - f) + (a[J][:, i] * (1 - g) + a[J][:, I] * g) * f
def fbm(h, w, c, seed, o=5, cy=None):
    q = [(noise(h, w, max(2, c >> i), seed + i * 7, max(2, (cy or c) >> i)), .55 ** i) for i in range(o)]; v = sum(a * b for a, b in q) / sum(b for _, b in q); return np.clip((v - .5) * 1.5 + .5, 0, 1)
def wrapblur(a, r):
    """размытие без шва по обеим сторонам"""
    f = np.exp(-2 * (np.pi * r) ** 2 * (np.fft.fftfreq(a.shape[0])[:, None] ** 2 + np.fft.rfftfreq(a.shape[1])[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * f, a.shape)
def soft(h, w, r, seed):
    """мягкое зерно со средним 0 и размахом около 1, пятнышки размером r точек: не рябит"""
    a = wrapblur(rs(seed).rand(h, w) - .5, r); return a / (a.std() * 3 + 1e-9)
def relief(v, k=1.):
    """свет слева сверху на неровности v (без шва)"""
    return (v - np.roll(np.roll(v, 1, 0), 1, 1)) * k
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def col(v, c): return np.clip(v, 0, 1.8)[..., None] * np.array(c, float)
def mix(a, b, k): k = k[..., None] if np.ndim(k) == 2 else k; return a * (1 - k) + np.array(b, float) * k
def lt(c, f): return tuple(min(255., q * f) for q in c)
def streaks(h, w, seed, n=40, lo=.2, hi=1.):
    """потёки сверху вниз, начало и конец растворяются"""
    r = rs(seed); o = np.zeros((h, w))
    for _ in range(n):
        x, d, y0 = r.randint(w), r.uniform(2, 11), r.randint(h); L = int(h * r.uniform(lo, hi) * .9) + 8; a = r.uniform(.2, 1); y = np.arange(L) / L; D = int(d * 2.5) + 2; q = np.arange(-D, D + 1); s = (a * smooth(0, .12, y) * (1 - y) ** 1.3)[:, None] * np.exp(-(q / d) ** 2)[None]; Y, X = (y0 + np.arange(L)) % h, (x + q) % w; o[np.ix_(Y, X)] = np.maximum(o[np.ix_(Y, X)], s)
    return o * (.55 + .45 * noise(h, w, 7, seed + 3, 40))
def cracks(h, w, seed, n=6, L=220, wd=1., fork=.12, S=2):
    """трещины без шва: 0..1, wd толщина в точках"""
    im = Image.new("L", (w * S, h * S)); d = ImageDraw.Draw(im); r = random.Random(seed)
    def go(x, y, a, L, t):
        for i in range(max(3, L // 7)):
            a += r.uniform(-.55, .55); u, v = x + math.cos(a) * 7, y + math.sin(a) * 7; q = t * (1 - .6 * i / (L / 7)) * r.uniform(.7, 1.2)
            for ox in (-w, 0, w):
                for oy in (-h, 0, h): -30 < x + ox < w + 30 and -30 < y + oy < h + 30 and d.line([((x + ox) * S, (y + oy) * S), ((u + ox) * S, (v + oy) * S)], fill=255, width=max(1, round(q * S)))
            x, y = u, v
            if r.random() < fork and L > 60: go(x, y, a + r.choice((-1, 1)) * r.uniform(.6, 1.3), L // 3, t * .7)
    for _ in range(n): go(r.random() * w, r.random() * h, r.random() * 6.3, int(L * r.uniform(.5, 1.2)), wd)
    return np.asarray(im.resize((w, h), Image.BOX), float) / 255


# ---------- кисть ----------
class Art:
    """холст w на h точек, рисуем в S раз крупнее. Цвет c: (r, g, b), [верх, низ] или функция (u, v) -> цвет. a прозрачность, soft размытие края в точках, mode: mix краска, mul тень, add свет"""
    def __init__(s, w, h, c=(128, 128, 128), S=3): s.w, s.h, s.S = w, h, S; s.a = np.zeros((h * S, w * S, 3), np.float32) + np.array(c, np.float32); s.clip = None
    def _p(s, f, b, c, a, soft, mode):
        S, m = s.S, soft * 2.6 + 1; x0, y0, x1, y1 = max(0, int((b[0] - m) * S)), max(0, int((b[1] - m) * S)), min(s.w * S, int((b[2] + m) * S) + 1), min(s.h * S, int((b[3] + m) * S) + 1)
        if x1 <= x0 or y1 <= y0: return s
        im = Image.new("L", (x1 - x0, y1 - y0)); f(ImageDraw.Draw(im), lambda x, y: (x * S - x0, y * S - y0)); im = im.filter(ImageFilter.GaussianBlur(soft * S)) if soft else im; k = (np.asarray(im, np.float32) * (a / 255.))[..., None]; q = s.a[y0:y1, x0:x1]
        if s.clip is not None: k = k * s.clip[y0:y1, x0:x1, None]
        if callable(c) or isinstance(c, list): u = np.clip(((np.arange(x0, x1) + .5) / S - b[0]) / max(b[2] - b[0], .01), 0, 1)[None]; v = np.clip(((np.arange(y0, y1) + .5) / S - b[1]) / max(b[3] - b[1], .01), 0, 1)[:, None]; C = c(u, v) if callable(c) else np.array(c[0], np.float32) * (1 - v[..., None]) + np.array(c[1], np.float32) * v[..., None]
        else: C = np.array(c, np.float32)
        if mode == "mix": q += (C - q) * k
        elif mode == "mul": q *= 1 + (C - 1) * k
        else: q += C * k
        return s
    def rect(s, x0, y0, x1, y1, c, r=0, a=1., soft=0, mode="mix"): S = s.S; return s._p(lambda d, t: d.rounded_rectangle((*t(x0, y0), t(x1, y1)[0] - 1, t(x1, y1)[1] - 1), r * S, fill=255) if (x1 - x0) * S >= 1 and (y1 - y0) * S >= 1 else None, (x0, y0, x1, y1), c, a, soft, mode)
    def oval(s, x0, y0, x1, y1, c, a=1., soft=0, mode="mix"): return s._p(lambda d, t: d.ellipse((*t(x0, y0), *t(x1, y1)), fill=255), (x0, y0, x1, y1), c, a, soft, mode)
    def dot(s, x, y, r, c, **q): return s.oval(x - r, y - r, x + r, y + r, c, **q)
    def poly(s, Q, c, a=1., soft=0, mode="mix"): X, Y = zip(*Q); return s._p(lambda d, t: d.polygon([t(*p) for p in Q], fill=255), (min(X), min(Y), max(X), max(Y)), c, a, soft, mode)
    def line(s, Q, w, c, a=1., soft=0, mode="mix", cap=False):
        X, Y = zip(*Q); W = max(1, round(w * s.S))
        def f(d, t): T = [t(*p) for p in Q]; d.line(T, fill=255, width=W, joint="curve"); cap and [d.ellipse((x - W / 2, y - W / 2, x + W / 2, y + W / 2), fill=255) for x, y in (T[0], T[-1])]
        return s._p(f, (min(X) - w, min(Y) - w, max(X) + w, max(Y) + w), c, a, soft, mode)
    def ring(s, x0, y0, x1, y1, w, c, f=(1.05, 1., .93, .86)):
        """рамка шириной w внутрь: четыре планки со скосами, f яркость верхней, левой, правой, нижней"""
        a, b, d, e = x0 + w, y0 + w, x1 - w, y1 - w
        for Q, k in (([(x0, y0), (x1, y0), (d, b), (a, b)], f[0]), ([(x0, y0), (a, b), (a, e), (x0, y1)], f[1]), ([(x1, y0), (x1, y1), (d, e), (d, b)], f[2]), ([(x0, y1), (x1, y1), (d, e), (a, e)], f[3])): s.poly(Q, lt(c, k))
        return s
    def text(s, x, y, t, size, c, bold=True, a=1., soft=0, mode="mix", face=None, dx=0, dy=0):
        """надпись, середина в (x, y)"""
        F = font(int(size * s.S), bold, face); b = F.getbbox(t); w, h = (b[2] - b[0]) / s.S, (b[3] - b[1]) / s.S; x0, y0 = x - w / 2 + dx, y - h / 2 + dy; return s._p(lambda d, q: d.text((q(x0, y0)[0] - b[0], q(x0, y0)[1] - b[1]), t, font=F, fill=255), (x0, y0, x0 + w, y0 + h), c, a, soft, mode)
    def grid(s): yy, xx = np.mgrid[0:s.h * s.S, 0:s.w * s.S].astype(np.float32); return (yy + .5) / s.S, (xx + .5) / s.S
    def up(s, a):
        """картинку или маску обычного размера растянуть до холста"""
        return np.stack([np.asarray(Image.fromarray(np.float32(a[..., i])).resize((s.w * s.S, s.h * s.S), Image.BILINEAR)) for i in range(3)], -1) if a.ndim == 3 else np.asarray(Image.fromarray(np.float32(a)).resize((s.w * s.S, s.h * s.S), Image.BILINEAR))
    def lay(s, C, k=1.): """весь слой сразу: цвет C с маской k"""; k = k[..., None] if np.ndim(k) == 2 else k; k = k if s.clip is None else k * s.clip[..., None]; s.a += (C - s.a) * k; return s
    def done(s): S = s.S; return s.a.reshape(s.h, S, s.w, S, 3).mean((1, 3)).astype(float)
_fonts = {}
def font(s, bold=True, face=None):
    k = (s, bold, face)
    if k not in _fonts:
        for f in ([face] if face else []) + ["arialbd.ttf" if bold else "arial.ttf", "segoeuib.ttf"]:
            try: _fonts[k] = ImageFont.truetype("C:/Windows/Fonts/" + f, s); break
            except OSError: pass
        else: _fonts[k] = ImageFont.load_default()
    return _fonts[k]
def cyl(c, k=.55): """круглый бок: блик слева, тень справа"""; c = np.array(c, np.float32); return lambda u, v: c * (1.12 - k * np.abs(u - .32) ** 1.3 * 1.6)[..., None] * np.ones_like(v)[..., None]
def ball(c, k=.75): """шар"""; c = np.array(c, np.float32); return lambda u, v: c * np.clip(1.22 - k * np.hypot(u - .34, v - .3) * 1.25, .2, 1.4)[..., None]
def save(name, a):
    """средний цвет полос по таблице, запись через временный файл: читающие никогда не увидят половину"""
    a = np.array(a, float)
    for top, h, c in MEAN.get(name, ()):
        q = a[top * P:(top + h) * P]
        for _ in range(3): q *= np.array(c, float) / np.clip(q[2:-2], 0, 255).reshape(-1, 3).mean(0)
    M = MEAN.get(name, ()) if name not in ("cwall0", "cglass") else ()  # издалека в край полосы затекает цвет соседней (и нижней полосы листа в верхнюю): заранее сдвигаем край в обратную сторону
    for i, (top, h, c) in enumerate(M): d = np.arange(12)[:, None, None]; f = .26 * np.exp(-(d / 6.) ** 2); g = lambda j: np.clip(np.array(c, float) - np.array(M[j % len(M)][2], float), -60, 60); a[top * P:top * P + 12] += f * g(i - 1); a[(top + h) * P - 12:(top + h) * P] += f[::-1] * g(i + 1)
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, name + ".png"); t = p + f".{os.getpid()}.tmp"; assert a.shape == (N, N, 3) and np.isfinite(a).all(); Image.fromarray(np.uint8(np.clip(a, 0, 255) + .5)).save(t, "PNG")
    for i in range(40):
        try: os.replace(t, p); break
        except PermissionError: time.sleep(.25)
    print(name, a.shape, "готово" if not os.path.exists(t) else "НЕ ЗАПИСАНО")
def sheet(): """пустой лист 32 на 32 стада и функция put(x, y, картинка)"""; o = np.ones((N, N, 3)) * 128.; return o, lambda x, y, a: o.__setitem__((slice(int(y * P), int(y * P) + a.shape[0]), slice(int(x * P), int(x * P) + a.shape[1])), a)


# ---------- что отражается в стекле ----------
def street(h, w, seed, roofs=.5, clouds=1., n=4, cell=(9, 13), S=2):
    """улица напротив: небо с облаками и дома с окнами. roofs: на какой высоте кончаются крыши, доля от верха"""
    r = random.Random(seed); A = Art(w, h, S=S); yy, xx = A.grid(); v = np.clip(yy / h / max(roofs, .2), 0, 1.2)[..., None]; A.a[:] = np.array((112, 146, 186), np.float32) * (1 - v) + np.array((186, 202, 214), np.float32) * v
    c = smooth(.5, .82, fbm(h, w, max(24, w // 3), seed + 1, 5, max(16, h // 6))) * clouds; A.lay(A.up((np.array((226, 230, 233.)) * (.86 + .14 * fbm(h, w, w // 5, seed + 2))[..., None])), A.up(c) * .8); x = -r.uniform(0, w / n)
    while x < w:
        W = w / n * r.uniform(.6, 1.5); y = h * roofs * r.uniform(.72, 1.3); b = r.choice(((96, 98, 100), (112, 104, 94), (82, 90, 100), (104, 92, 86), (76, 82, 88))); b = lt(b, r.uniform(.72, 1.)); A.rect(x, y, x + W, h + 4, [lt(b, 1.08), lt(b, .8)]); A.rect(x + W * .8, y, x + W, h + 4, lt(b, .7)); A.rect(x - 1, y, x + W + 1, y + 2, lt(b, 1.2)); cw, ch = cell; j = y + ch * .7
        while j < h: [A.rect(x + W * .8 * (i + .22) / max(1, int(W * .8 / cw)), j, x + W * .8 * (i + .72) / max(1, int(W * .8 / cw)), j + ch * .5, lt(b, r.choice((.5, .55, .6, 1.3)))) for i in range(max(1, int(W * .8 / cw)))]; j += ch
        x += W + r.uniform(-4, w / n * .5)
    return A.done()
def shift(a, dy, dx, wob=0., seed=0):
    """сдвиг отражения с лёгким изгибом (стекло никогда не бывает плоским)"""
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(float)
    if wob: yy += (noise(h, w, 60, seed) - .5) * wob * 2; xx += (noise(h, w, 46, seed + 1) - .5) * wob * 2
    yy = np.clip(yy + dy, 0, h - 1.01); xx = np.clip(xx + dx, 0, w - 1.01); j, i = yy.astype(int), xx.astype(int); f, g = (yy - j)[..., None], (xx - i)[..., None]; return (a[j, i] * (1 - g) + a[j, i + 1] * g) * (1 - f) + (a[j + 1, i] * (1 - g) + a[j + 1, i + 1] * g) * f


# ---------- вещи за стеклом ----------
def folds(u, n, seed):
    """складки ткани вдоль u 0..1, яркость около 1"""
    r = rs(seed); x = (u + .3 / n * np.sin(u * 9 + r.rand() * 6)) * n * 6.283 + r.rand() * 6; return .9 + .16 * np.sin(x) + .07 * np.sin(x * 2 + 1.1 + r.rand()) + .05 * np.sin(x * .37 + r.rand() * 6)
def drape(A, x0, x1, c, seed, side="l", tie=None, a=1., n=6, y0=0, y1=256, lum=.8):
    """штора от x0 до x1. tie: на какой высоте подхвачена; a меньше 1: тюль"""
    yy, xx = A.grid(); f = 1. if tie is None else 1 - .52 * np.exp(-np.abs((yy - tie) / 62) ** 1.5); W = (x1 - x0) * f; u = (xx - x0) / W if side == "l" else (x1 - xx) / W; m = ((u >= 0) & (u <= 1) & (yy >= y0) & (yy <= y1)).astype(np.float32); s = folds(np.clip(u, 0, 1), n, seed) * (1.1 - .32 * yy / A.h) * lum
    if a > .9: sh = np.clip(1 - np.abs(u - 1.05) * W / 12, 0, 1) * (u > 1) * (yy <= y1); A.a *= (1 - .4 * sh)[..., None]
    if tie: s *= 1 - .3 * np.exp(-((yy - tie) / 5) ** 2)
    return A.lay(np.array(c, np.float32) * s[..., None], m * a * (1. if a > .9 else np.clip(.55 + s * .55, 0, 1.2)))
def leaf_(A, x, y, L, w, a, c, **q):
    """лист растения из точки (x, y) под углом a"""
    ca, sa = math.cos(a), math.sin(a); A.poly([(x + t * L * ca - o * w * sa, y + t * L * sa + o * w * ca) for t, o in ((0, 0), (.25, .4), (.55, .5), (.8, .28), (1, 0), (.8, -.28), (.55, -.5), (.25, -.4))], c, **q)
def plant(A, x, y, s, r, kind="geran", pot=(168, 92, 62), lum=.85):
    """цветок в горшке: низ горшка в (x, y), s ширина горшка"""
    G = lambda f: lt(r.choice(((74, 112, 50), (92, 130, 60), (58, 94, 46), (104, 138, 70))), f * lum); t = y - s * .85
    if kind == "cact": [A.oval(x + a * s - b * s, t - h * s, x + a * s + b * s, t + 4, cyl(lt((76, 116, 62), lum), .8)) for a, b, h in ((0, .24, 1.1), (-.3, .13, .6), (.28, .14, .75))]
    elif kind == "ficus":
        for i in range(5): a = -1.57 + (i - 2) * .2; q = s * r.uniform(1.2, 2.2); A.line([(x, t), (x + math.cos(a) * q, t + math.sin(a) * q)], 1.2, lt((80, 70, 44), lum)); [leaf_(A, x + math.cos(a) * q * e, t + math.sin(a) * q * e, s * .62, s * .26, a + r.choice((-1, 1)) * r.uniform(.4, 1.2), G(r.uniform(.6, 1.15))) for e in (.35, .5, .65, .8, .92, 1)]
    elif kind == "vine": [leaf_(A, x + math.cos(a) * s * .3 + q * (1 if math.cos(a) > 0 else -1) * s * .3, t - s * .2 + q * s * 1.9, s * .34, s * .24, r.uniform(0, 3.1), G(r.uniform(.6, 1.15))) for a in (.3, 1.2, 2, 2.9) for q in (0, .15, .3, .5, .7, .9)]
    else:
        for i in range(46): a, q = r.uniform(3.3, 6.1), s * r.uniform(.2, 1.) ** .6 * 1.05; A.dot(x + math.cos(a) * q, t + math.sin(a) * q * .85 - s * .1, s * r.uniform(.1, .17), G(.55 + .55 * i / 46))
        f = {"geran": (206, 52, 58), "pink": (220, 130, 160), "white": (232, 228, 220), "geranv": (142, 84, 170)}.get(kind); f and [A.dot(x + cx * s + r.uniform(-.16, .16) * s, t - cy * s + r.uniform(-.12, .12) * s, s * .075, lt(f, r.uniform(.7, 1.1) * lum)) for cx, cy in ((-.4, .72), (.1, 1.0), (.5, .62), (-.1, .5)) for _ in range(13)]
    A.poly([(x - s * .44, y - s * .82), (x + s * .44, y - s * .82), (x + s * .32, y), (x - s * .32, y)], cyl(lt(pot, lum))); A.rect(x - s * .5, y - s * .98, x + s * .5, y - s * .76, cyl(lt(pot, lum * 1.12)), r=1)
def cat(A, x, y, s, c=(66, 62, 60)):
    A.oval(x - s * .42, y - s * 1.0, x + s * .42, y + s * .12, cyl(c)); A.dot(x, y - s * 1.12, s * .3, ball(lt(c, 1.1))); [A.poly([(x + q * s * .28, y - s * 1.2), (x + q * s * .24, y - s * 1.58), (x + q * s * .04, y - s * 1.36)], lt(c, .95)) for q in (-1, 1)]; [A.dot(x + q * s * .11, y - s * 1.14, s * .045, (196, 190, 90)) for q in (-1, 1)]; A.oval(x - s * .22, y - s * .8, x + s * .22, y - s * .1, lt(c, 2.4), a=.5, soft=2)
def room(A, r, wall=(150, 140, 124), lum=.42, lit=False, stuff=("shelf", "lamp")):
    """комната: потолок, стены, пол и мебель в глубине"""
    w, h = A.w, A.h; a, b, c, d = w * .17, w * .83, h * .17, h * .76; W = lambda f: lt(wall, f * lum); A.rect(0, 0, w, h, W(.8)); A.poly([(0, 0), (w, 0), (b, c), (a, c)], [W(1.25), W(1.)]); A.poly([(0, h), (w, h), (b, d), (a, d)], [lt((112, 84, 60), lum * .7), lt((130, 98, 70), lum * 1.1)]); A.poly([(0, 0), (a, c), (a, d), (0, h)], W(.72)); A.poly([(w, 0), (b, c), (b, d), (w, h)], W(.88)); A.rect(a, c, b, d, [W(1.), W(.8)])
    for q in stuff:
        x = r.uniform(a + 4, b - 60)
        if q == "shelf":
            A.rect(x, d - 92, x + 54, d, lt((96, 66, 44), lum * 1.1))
            for j in range(4): A.rect(x + 3, d - 89 + j * 22, x + 51, d - 70 + j * 22, lt((60, 42, 30), lum)); u = x + 4; [(A.rect(u + i * 4.6, d - 70 + j * 22 - r.uniform(10, 16), u + i * 4.6 + 4, d - 70 + j * 22, lt(r.choice(((170, 70, 56), (70, 100, 140), (190, 170, 120), (90, 120, 80), (200, 196, 186))), lum))) for i in range(10) if r.random() < .85]
        elif q == "door": A.rect(x, d - 104, x + 44, d, lt((230, 220, 200), lum * 1.15)); A.rect(x + 4, d - 100, x + 40, d, lt((250, 232, 190), lum * 1.5) if not lit else lt((190, 150, 100), lum))
        elif q == "ward": A.rect(x, d - 112, x + 62, d, cyl(lt((150, 112, 76), lum), .5)); A.rect(x + 30.4, d - 110, x + 31.6, d, lt((60, 44, 30), lum)); [A.rect(x + e, d - 60, x + e + 1.6, d - 48, lt((220, 216, 200), lum)) for e in (27, 33.5)]
        elif q == "pic": A.rect(x, c + 22, x + 44, c + 54, lt((60, 44, 30), lum * 1.2)); A.rect(x + 3, c + 25, x + 41, c + 51, [lt((150, 180, 200), lum * 1.2), lt((96, 120, 70), lum * 1.1)])
        elif q == "tv": A.rect(x, d - 62, x + 58, d - 28, (16, 18, 22), r=2); A.rect(x + 2, d - 60, x + 56, d - 30, [(66, 104, 150), (40, 62, 84)] if r.random() < .6 else [(26, 30, 36), (18, 20, 24)]); A.rect(x - 6, d - 24, x + 64, d, lt((120, 88, 60), lum))
        elif q == "lamp":
            x = w * r.uniform(.4, .6); A.line([(x, 0), (x, c + 10)], 1, W(.4)); A.poly([(x - 8, c + 8), (x + 8, c + 8), (x + 20, c + 26), (x - 20, c + 26)], [lt((226, 206, 168), lum * 1.3 if not lit else 1.1), lt((240, 214, 160), lum * 1.5 if not lit else 1.2)])
            if lit: A.oval(x - 18, c + 22, x + 18, c + 29, (255, 246, 214)); A.dot(x, c + 24, 70, (90, 66, 30), a=.8, soft=26, mode="add"); A.dot(x, c + 24, 30, (60, 50, 30), soft=9, mode="add")
        elif q == "fridge": A.rect(x, d - 104, x + 36, d, cyl(lt((214, 216, 218), lum))); A.rect(x, d - 72, x + 36, d - 70.6, lt((90, 92, 96), lum)); [(lambda u, v: A.rect(u, v, u + 4, v + 5, lt(r.choice(((200, 60, 50), (60, 120, 190), (230, 190, 60))), lum * 1.2)))(x + r.uniform(4, 28), d - r.uniform(40, 98)) for _ in range(6)]
    return A
def office(A, r, lum=.5, n=4, lit=.8, desks=True, glow=.95):
    """офис снизу: потолок с рядами светильников, колонна, столы"""
    w, h = A.w, A.h; c = h * .4; A.rect(0, 0, w, h, [lt((70, 76, 84), lum * 1.2), lt((46, 50, 56), lum)]); A.poly([(0, 0), (w, 0), (w * .72, c), (w * .28, c)], [lt((150, 154, 158), lum), lt((92, 96, 102), lum)]); f = lambda x, t: (w / 2 + (x - .5) * w * (1.5 - 1.06 * t), c * t)
    for i in range(3):
        for j in range(n):
            t0 = 1 - .82 ** (j * 1.9 + .3); t1 = 1 - .82 ** (j * 1.9 + 1.4); x = (i + .5) / 3; on = r.random() < lit; A.poly([f(x - .07, t0), f(x + .07, t0), f(x + .07, t1), f(x - .07, t1)], (250, 246, 230) if on else lt((180, 184, 186), lum), a=glow if on else .5)
    A.rect(w * .18, c * .5, w * .26, h, cyl(lt((120, 124, 128), lum))); A.rect(w * .7, c * .7, w * .75, h, cyl(lt((104, 108, 112), lum)))
    if desks:
        for x in (.02, .34, .56, .8): X = x * w; A.rect(X, h * .8, X + w * .2, h * .82, lt((170, 160, 146), lum)); A.rect(X + w * .05, h * .68, X + w * .15, h * .78, (20, 22, 26)); A.rect(X + w * .056, h * .688, X + w * .144, h * .772, r.choice(((60, 88, 118), (36, 42, 50), (76, 90, 98)))); A.rect(X, h * .82, X + w * .2, h, lt((60, 62, 66), lum))
    return A
def slats(A, y1, c=(216, 214, 206), pitch=6.4, lum=.8, x0=0, x1=256, gap=.12):
    """горизонтальные жалюзи сверху до y1"""
    yy, xx = A.grid(); t = (yy / pitch) % 1; s = (1.1 - .42 * t) * (1 - .55 * smooth(1 - gap * 2, 1, t)) * lum * (1.06 - .14 * yy / 256); A.lay(np.array(c, np.float32) * s[..., None], ((yy < y1) & (xx >= x0) & (xx < x1)).astype(np.float32)); [A.rect(x0 + (x1 - x0) * q - .6, 0, x0 + (x1 - x0) * q + .6, y1, lt(c, .62 * lum)) for q in (.16, .5, .84)]; A.rect(x0, y1 - 1, x1, y1 + 3, lt(c, .9 * lum)); return A.rect(x0, y1 + 3, x1, y1 + 14, (.6,) * 3, a=.8, soft=4, mode="mul")
def roller(A, y1, c, lum=.8, x0=0, x1=256):
    A.rect(x0, y1, x1, y1 + 12, (.55,) * 3, soft=4, mode="mul"); A.rect(x0, 0, x1, y1, [lt(c, 1.05 * lum), lt(c, .9 * lum)]); A.rect(x0, y1 - 5, x1, y1, [lt(c, 1.1 * lum), lt(c, .6 * lum)]); return A


# ---------- окна ----------
def window(inside, cols, c=(232, 233, 230), rows=(), style="pvc", seed=0, k=.38, roofs=.55, tr=.74, broken=False):
    """окно 256 на 256: комната inside(A, r), отражение улицы (k сила), рама с профилем, уплотнитель, петли. rows: [(створка, высота перекладины)]"""
    n = 256; r = random.Random(seed * 13 + 5); A = Art(n, n); inside(A, r); R = street(n + 48, n + 48, 200 + seed, roofs, cell=(8, 12)); G = []; F = {"pvc": 8, "wood": 9, "alu": 5}[style]; S = {"pvc": 8.5, "wood": 9, "alu": 4.5}[style]; e = (n - 2 * F) / cols
    for i in range(cols):  # створки и стёкла
        ys = [F] + [F + (n - 2 * F) * y for j, y in rows if j == i] + [n - F]
        for a, b in zip(ys, ys[1:]): G.append((F + i * e, a, F + (i + 1) * e, b))
    I = [(x0 + S + 1.6, y0 + S + 1.6, x1 - S - 1.6, y1 - S - 1.6) for x0, y0, x1, y1 in G]
    if broken: broken(A, r, I, R)
    for i, (x0, y0, x1, y1) in enumerate(I):
        a, b, d, f = (int(q * A.S) for q in (x0, x1, y0, y1)); q = A.a[d:f, a:b]; t = shift(R, 24 + r.uniform(-14, 14), 24 + r.uniform(-16, 16), 4 if style == "wood" else 1.6, seed + i)[int(y0):int(y1) + 1, int(x0):int(x1) + 1]; t = np.stack([np.asarray(Image.fromarray(np.float32(t[..., j])).resize((b - a, f - d), Image.BICUBIC)) for j in range(3)], -1)
        if not broken: q *= tr; q += (t - 26) * k * r.uniform(.84, 1.1) * np.array((.86, .97, 1.08), np.float32); q *= np.array((.95, .99, 1.02), np.float32)
        A.poly([(x0 + (x1 - x0) * .1, y1), (x0 + (x1 - x0) * .55, y1), (x1, y0 + (y1 - y0) * .3), (x1, y0), (x0 + (x1 - x0) * .8, y0)], (255, 255, 255), a=.035, soft=3); A.line([(x0, y0 + 2), (x1, y0 + 2)], 7, (.42,) * 3, soft=3.2, mode="mul"); A.line([(x0 + 1, y0), (x0 + 1, y1)], 4, (.55,) * 3, soft=2.4, mode="mul"); A.line([(x1, y0), (x1, y1)], 2, (.75,) * 3, soft=1.5, mode="mul"); A.line([(x0, y1 - 1), (x1, y1 - 1)], 2, (30, 26, 20), soft=1.2, mode="add")
    fm = np.ones((n * A.S, n * A.S), np.float32)
    for x0, y0, x1, y1 in I: fm[int(y0 * A.S):int(y1 * A.S), int(x0 * A.S):int(x1 * A.S)] = 0
    keep = A.a.copy(); A.ring(0, 0, n, n, F + 1, c, (1.0, .97, .94, .9)); A.ring(0, 0, n, n, 1.6, c, (.7, .72, .6, .55))
    for x0, y0, x1, y1 in G:
        A.ring(x0 - .8, y0 - .8, x1 + .8, y1 + .8, 1.5, c, (.42, .42, .46, .5)); A.ring(x0 + .7, y0 + .7, x1 - .7, y1 - .7, S, c, (1.03, 1., .97, .95)); A.ring(x0 + .7, y0 + .7, x1 - .7, y1 - .7, 1.3, c, (1.14, 1.06, .86, .76)); A.ring(x0 + S - 2, y0 + S - 2, x1 - S + 2, y1 - S + 2, 2.4, c, (.74, .84, 1.05, 1.12)); A.ring(x0 + S + .3, y0 + S + .3, x1 - S - .3, y1 - S - .3, 1.5, (46, 47, 48) if style != "wood" else (150, 140, 122), (.7, .8, 1.1, 1.2))
    if style == "wood":  # волокна, облезшая краска, петли, шпингалет
        g = A.up(fbm(n, n, 60, 700 + seed, 4, 5) * .5 + fbm(n, n, 5, 701 + seed, 3, 90) * .5); A.a *= (.8 + .4 * g)[..., None]
        if sum(c) > 450: p = smooth(.66, .74, A.up(fbm(n, n, 20, 710 + seed, 5))) * (.5 + .4 * g); A.lay(np.array((158, 138, 112), np.float32) * (.6 + .7 * g)[..., None], p); A.a *= (1 - .25 * smooth(.52, .6, A.up(fbm(n, n, 26, 710 + seed, 5))) * (1 - p))[..., None]
        for x0, y0, x1, y1 in G: q = x0 + 1 if x0 < n / 2 else x1 - 4; [A.rect(q, y, q + 3, y + 11, cyl((92, 88, 82))) for y in (y0 + (y1 - y0) * .16, y1 - (y1 - y0) * .16 - 11) if y1 - y0 > 60]
    elif style == "pvc":
        for x0, y0, x1, y1 in G: q = x0 - .6 if x0 < n / 2 else x1 - 1.6; y1 - y0 > 90 and [A.rect(q, y, q + 2.4, y + 9, cyl(lt(c, .84)), r=1) for y in (y0 + 12, y1 - 22)]
        [A.rect(n * q - 4, n - 5.4, n * q + 4, n - 3.6, lt(c, .45), r=.8) for q in (.2, .5, .8)]; A.a *= (1 - .1 * A.up(fbm(n, n, 90, 720 + seed, 3) * np.linspace(0, 1, n)[:, None] ** 2))[..., None]
    A.a = keep * (1 - fm[..., None]) + A.a * fm[..., None]; return A.done()
def sill(A, y=236, c=(214, 212, 204), lum=.7): A.rect(0, y, 256, 256, [lt(c, lum), lt(c, lum * .7)]); A.rect(0, y - 6, 256, y, (.6,) * 3, a=.7, soft=4, mode="mul")
TULLE = (232, 234, 234)
def wins():
    pvc, al, gr, dk = (233, 234, 231), (150, 156, 162), (94, 99, 106), (52, 55, 60); L = []; add = lambda f, *a, **q: L.append(window(f, *a, seed=len(L) + 1, **q))
    def f(A, r): room(A, r, stuff=("shelf", "lamp")); drape(A, -6, 118, TULLE, 1, "l", a=.5, n=12); drape(A, -8, 70, (204, 186, 154), 2, "l", tie=150, n=5); drape(A, 190, 262, (204, 186, 154), 3, "r", tie=150, n=5); sill(A); plant(A, 146, 238, 30, r, "geran"); plant(A, 184, 238, 22, r, "cact", (120, 130, 140))
    add(f, 2, pvc, [(1, .3)])
    def f(A, r): room(A, r, (150, 152, 146), stuff=("fridge", "pic")); roller(A, 84, (214, 206, 186)); sill(A); [A.rect(x, 206, x + 13, 236, cyl(q)) for x, q in ((40, (120, 60, 50)), (57, (190, 180, 150)), (74, (70, 100, 90)))]; plant(A, 200, 238, 30, r, "ficus", (210, 206, 196))
    add(f, 2, pvc)
    def f(A, r): room(A, r, (130, 140, 150), stuff=("ward", "pic")); drape(A, -4, 262, TULLE, 4, "l", a=.34, n=24); drape(A, -8, 76, (112, 142, 170), 5, "l", n=6); drape(A, 178, 264, (112, 142, 170), 6, "r", n=6); sill(A); cat(A, 106, 236, 28)
    add(f, 2, pvc)
    def f(A, r): room(A, r, (238, 204, 146), lum=.92, lit=True, stuff=("ward", "pic", "lamp")); drape(A, -6, 262, (255, 236, 196), 7, "l", a=.22, n=22, lum=1); drape(A, -8, 74, (226, 168, 98), 8, "l", tie=160, n=6, lum=1.02); drape(A, 184, 264, (226, 168, 98), 9, "r", tie=160, n=6, lum=1.02); sill(A, c=(230, 196, 146), lum=.9); plant(A, 170, 238, 28, r, "pink")
    add(f, 2, pvc, [(1, .3)], k=.14, tr=.94)
    def f(A, r): room(A, r, stuff=("tv", "pic", "lamp")); drape(A, -6, 262, TULLE, 10, "l", a=.42, n=26); drape(A, -8, 60, (208, 200, 178), 11, "l", tie=165, n=5); drape(A, 200, 264, (208, 200, 178), 12, "r", tie=165, n=5); sill(A); plant(A, 98, 238, 28, r, "vine", (200, 196, 186)); plant(A, 158, 238, 26, r, "white")
    add(f, 3, pvc)
    def f(A, r): room(A, r, (156, 134, 116), stuff=("shelf", "pic")); roller(A, 46, (222, 214, 196)); drape(A, -8, 78, (158, 92, 72), 13, "l", n=6); drape(A, 182, 264, (158, 92, 72), 14, "r", n=6); sill(A); plant(A, 112, 238, 26, r, "ficus"); plant(A, 150, 238, 22, r, "geran", (120, 130, 140))
    add(f, 3, pvc)
    def f(A, r): room(A, r, (140, 124, 92), stuff=("ward", "lamp")); A.rect(0, 118, 256, 121, (150, 120, 80)); drape(A, -4, 262, (226, 222, 208), 15, "l", a=.8, n=22, y0=119, lum=.72); drape(A, -8, 50, (150, 124, 84), 16, "l", n=4, y1=118); drape(A, 206, 264, (150, 124, 84), 17, "r", n=4, y1=118); sill(A, c=(150, 126, 96)); plant(A, 64, 238, 30, r, "geran"); A.rect(170, 204, 190, 237, [(150, 170, 160), (110, 130, 116)], r=3, a=.8); A.rect(173, 198, 187, 205, (200, 190, 160))
    add(f, 2, (116, 78, 50), [(0, .32)], "wood", k=.42)
    def f(A, r): room(A, r, (120, 132, 116), lum=.36, stuff=("shelf",)); drape(A, -8, 92, (196, 190, 170), 18, "l", n=7, tie=170, lum=.66); drape(A, 196, 264, (196, 190, 170), 19, "r", n=5, lum=.62); sill(A, c=(180, 172, 154)); [A.rect(x, 236 - h, x + w, 236, cyl(q)) for x, w, h, q in ((104, 14, 26, (120, 140, 120)), (122, 12, 20, (170, 120, 70)), (138, 34, 14, (150, 120, 84)))]; A.rect(140, 212, 170, 223, (180, 160, 130))
    add(f, 3, (214, 209, 196), [(1, .32)], "wood", k=.42)
    def loggia(A, r, wall):  # за остеклением балкона: стена дома, дверь, бельё, лыжи, шкаф
        A.rect(0, 0, 256, 256, [lt(wall, .36), lt(wall, .56)]); A.rect(0, 0, 256, 26, lt(wall, .3)); A.rect(92, 58, 146, 256, (58, 62, 68)); A.ring(92, 58, 146, 256, 5, (190, 190, 186), (.8, .8, .7, .7)); A.rect(99, 66, 139, 170, [(80, 92, 104), (44, 50, 58)]); A.line([(0, 40), (256, 44)], 1, (200, 200, 196))
    def f(A, r): loggia(A, r, (176, 168, 152)); [A.poly([(x, 41), (x + w, 41), (x + w - 2, 41 + h), (x + 3, 42 + h)], lambda u, v, q=q: np.array(q, np.float32) * folds(u, 2, 5)[..., None] * (1 - .25 * v)[..., None] * .8) for x, w, h, q in ((14, 40, 62, (214, 216, 214)), (58, 26, 44, (90, 126, 164)), (154, 30, 70, (190, 84, 76)), (190, 46, 54, (224, 214, 186)))]; A.rect(196, 128, 252, 256, cyl((150, 116, 80))); A.rect(222, 132, 223, 256, (70, 50, 36)); [A.line([(20 + i * 7, 256), (30 + i * 7, 110)], 2.4, q) for i, q in enumerate(((180, 60, 50), (190, 70, 56), (70, 74, 80)))]; plant(A, 70, 236, 26, r, "vine")
    add(f, 4, pvc, [(i, .5) for i in range(4)], k=.42)
    def f(A, r): loggia(A, r, (190, 176, 150)); roller(A, 78, (206, 188, 150), x0=0, x1=66, lum=.76); roller(A, 100, (206, 188, 150), x0=192, x1=256, lum=.76); [A.line([(x + 22 * math.cos(q / 5), 212 + 22 * math.sin(q / 5)) for q in range(33)], 2.4, (24, 26, 30)) for x in (160, 220)]; [A.line(q, 2.6, (196, 66, 50)) for q in ([(160, 212), (178, 180), (208, 182), (190, 212), (160, 212)], [(176, 174), (190, 212)], [(220, 212), (206, 170), (214, 166)], [(170, 172), (182, 171)])]; [A.rect(18, 256 - j * 26 - 26, 62, 256 - j * 26 - 1, cyl(q, .4)) for j, q in enumerate(((170, 132, 88), (150, 112, 74), (184, 150, 104)))]; plant(A, 76, 256, 24, r, "ficus")
    add(f, 4, al, [(i, .42) for i in range(4)], "alu", k=.42)
    def f(A, r): room(A, r, (150, 148, 142), stuff=("pic", "tv", "lamp")); drape(A, -4, 262, TULLE, 20, "l", a=.36, n=28); drape(A, -8, 58, (206, 198, 182), 21, "l", n=5); drape(A, 196, 264, (206, 198, 182), 22, "r", n=6); plant(A, 172, 252, 38, r, "ficus", (70, 74, 80))
    add(f, 2, gr, (), "alu", k=.44)
    def f(A, r): office(A, r, .42, lit=.3, glow=.6); slats(A, 104, x1=128); slats(A, 70, x0=128)
    add(f, 2, dk, (), "alu", k=.46)
    def f(A, r): room(A, r, stuff=("door",)); sill(A); plant(A, 190, 240, 24, r, "cact"); slats(A, 224, (222, 219, 208), x1=128); slats(A, 206, (222, 219, 208), x0=128)
    add(f, 2, pvc, (), k=.24, tr=.86)
    def f(A, r):  # лестничная клетка: марш, перила, лампа, почтовые ящики
        A.rect(0, 0, 256, 256, [(66, 72, 70), (84, 92, 88)]); A.rect(0, 150, 256, 256, (62, 86, 88)); A.poly([(0, 40), (256, 168), (256, 200), (0, 72)], [(126, 126, 120), (96, 96, 92)]); A.poly([(0, 72), (256, 200), (256, 214), (0, 86)], (38, 42, 42)); [A.line([(x, x * .5 + 40), (x, x * .5 - 14)], 2.4, (44, 48, 52)) for x in range(10, 256, 20)]; A.line([(0, -14), (256, 114)], 5, (120, 72, 44)); A.oval(172, 20, 204, 30, (206, 200, 176)); A.dot(188, 26, 34, (34, 30, 20), soft=14, mode="add"); [A.rect(18 + i * 21, 196, 36 + i * 21, 222, [(92, 116, 140), (66, 86, 106)]) for i in range(5)]
    add(f, 1, (202, 204, 202), [(0, .333), (0, .667)], "alu", k=.36)
    def f(A, r): room(A, r, (92, 86, 78), lum=.22, stuff=("ward",)); drape(A, 128, 196, (150, 144, 130), 24, "l", n=5, lum=.46)
    def shards(A, r, I, R):  # выбитое стекло: осколки держатся по краям, трещины от удара
        for i, (x0, y0, x1, y1) in enumerate(I):
            cx, cy = (x0 + (x1 - x0) * .56, y0 + (y1 - y0) * .4) if i == 0 else (x0 + (x1 - x0) * .4, y0 + (y1 - y0) * .72); m = 19 if i == 0 else 23; an = sorted(r.uniform(0, 6.283) for _ in range(m)); far = 300; T = lambda a, q: (cx + math.cos(a) * q, cy + math.sin(a) * q); A.clip = np.zeros(A.a.shape[:2], np.float32); A.clip[int(y0 * 3):int(y1 * 3), int(x0 * 3):int(x1 * 3)] = 1; H = [((r.uniform(44, 100) if j % 3 else r.uniform(16, 44)) if i == 0 else r.uniform(9, 24)) for j in range(m)]; H.append(H[0]); an.append(an[0] + 6.283)
            for j in range(m):
                a, b = an[j], an[j + 1]; Q = [T(a, H[j]), T((a + b) / 2, (H[j] + H[j + 1]) / 2 + r.uniform(-12, 16)), T(b, H[j + 1]), T(b, far), T((a + b) / 2, far), T(a, far)]; c = R[int(np.clip(40 + (y0 + y1) / 2 * .5 + r.uniform(-60, 60), 0, 300)), int(np.clip(cx + r.uniform(-90, 90), 0, 300))] * r.uniform(.8, 1.2); A.poly(Q, lt(c, 1.), a=r.uniform(.42, .6)); A.line(Q[:3], 1.6, (206, 222, 220), a=.8); A.line([T(a, H[j]), T(a, far)], .8, (196, 210, 210), a=.6)
            if i: [A.line([T(a, q * r.uniform(.9, 1.1)) for a in an], .7, (196, 210, 210), a=.5) for q in (34, 58, 92)]
        A.clip = None
    add(f, 2, (150, 144, 132), (), "wood", broken=shards)
    def f(A, r): office(A, r, .42, lit=.3, glow=.62)
    add(f, 1, (44, 47, 52), (), "alu", k=.46, roofs=.62); save("cwin", np.concatenate([np.concatenate(L[i:i + 4], 1) for i in range(0, 16, 4)]))


# ---------- стены ----------
def cellgrid(h, w, ny, nx, off=0., S=3):
    """сетка плиток S раз мельче: расстояние до краёв (верх, низ, лево, право) в точках, номера ряда и столбца"""
    yy, xx = np.mgrid[0:h * S, 0:w * S]; y = (yy + .5) / S * ny / h; j = y.astype(int); x = ((xx + .5) / S * nx / w + (j % 2) * off) % nx; i = x.astype(int); fy, fx = (y - j) * h / ny, (x - i) * w / nx; return fy, h / ny - fy, fx, w / nx - fx, j, i
def shrink(v, S=3): h, w = v.shape[0] // S, v.shape[1] // S; return v.reshape(h, S, w, S, *v.shape[2:]).mean((1, 3))
def big(a, S=3): return np.repeat(np.repeat(a, S, 0), S, 1)
def wall0():
    h, W = 11 * P, N; y = np.arange(h)[:, None].astype(float); x = np.arange(W)[None].astype(float)
    # панель: бетон с каменной крошкой, шов по этажу и через 16 стадов, замазка вдоль швов
    st = soft(h, W, 1.1, 1); st2 = soft(h, W, 1.8, 2); v = .86 + .03 * (fbm(h, W, 190, 3, 4) - .5) + .02 * st + .1 * smooth(.3, .6, st2) - .1 * smooth(.32, .62, -st2) + .06 * smooth(.42, .6, st) + relief(soft(h, W, 6, 20), .06)
    dy = np.minimum(y, h - y); wob = noise(h, W, 50, 4) * 3; dx = np.minimum(x % 512, 512 - x % 512); jy, jx = np.broadcast_to(dy, (h, W)), np.broadcast_to(dx, (h, W)); smear = np.maximum(1 - smooth(4, 10 + wob, jy), 1 - smooth(4, 9 + wob, jx)); v = v * (1 - smear * .7) + (.9 + .03 * st2) * smear * .7; v -= .3 * np.maximum(1 - smooth(1, 3.4, jy), 1 - smooth(1, 3.2, jx)); v += .06 * np.maximum((y > 3) * (y < 5) * 1., ((x % 512) > 3) * ((x % 512) < 4.6) * 1.)
    s = streaks(h, W, 5, 90, .1, .5); v -= .05 * s + .035 * smooth(.78, 1, y / h) * noise(h, W, 70, 6); a = mix(col(v, (226, 223, 215)), (150, 116, 84), .16 * streaks(h, W, 8, 9, .08, .25)); a = mix(a, (118, 112, 100), .05 * smooth(.5, .9, fbm(h, W, 130, 9)))
    # панель в мелкой плитке: тон каждой плитки, скруглённый край, затирка, несколько отпало
    t, b, l, r, j, i = cellgrid(h, W, 25, 73); q = rs(9).rand(25, 73); d = np.minimum(np.minimum(t, b), np.minimum(l, r)); g = 1 - smooth(.5, 1.3, d); v = .87 + .1 * (q[j, i] - .5) * (1 + .6 * (rs(10).rand(25, 73)[j, i] > .9)) + .06 * (1 - smooth(1, 3, np.minimum(t, l))) - .05 * (1 - smooth(1, 3, np.minimum(b, r))) - .03 * t / 14; v = v * (1 - g) + .66 * g
    lost = np.zeros((25, 73), bool); [lost.__setitem__((p, e), True) for p, e in ((6, 25), (6, 26), (15, 58))]; L = lost[j, i]; hole = .73 + .09 * big(soft(h, W, 2, 14)) - .1 * (1 - smooth(1, 4, np.minimum(t, l))); v = np.where(L, hole, v); v = shrink(v); v += .05 * (fbm(h, W, 170, 11, 3) - .5) + .012 * soft(h, W, 1.4, 12) - .045 * streaks(h, W, 15, 60, .1, .5); jy = np.maximum(1 - smooth(2, 4.4, np.broadcast_to(dy, (h, W))), 1 - smooth(1.6, 3.6, np.broadcast_to(dx, (h, W)))); v = v * (1 - jy) + jy * (.6 + .04 * soft(h, W, 2, 13)); b_ = col(v, (232, 230, 224))
    # штукатурка: шагрень со светом сбоку, едва заметные трещинки. Она же внутри комнат, поэтому спокойная
    h = N - 2 * h; z = soft(h, W, 2.2, 21) + .8 * soft(h, W, 4.5, 22) + 1.2 * soft(h, W, 11, 27); v = .885 + relief(z, .055) + .035 * (fbm(h, W, 210, 23, 4) - .5) + .012 * soft(h, W, 1.3, 26) - .025 * streaks(h, W, 24, 26, .2, .7); ck = cracks(h, W, 25, 4, 150, .9); v -= .13 * ck; v += .03 * np.roll(ck, 1, 0); c = col(v, (232, 229, 222)); save("cwall0", np.concatenate([a, b_, c]))
def wall1():
    W = N; h = 8 * P
    # облицовочный кирпич 32 на 8 точек: обжиг, скруглённые края, шов
    t, b, l, r, j, i = cellgrid(h, W, 32, 32, .5); R = rs(31); q = R.normal(0, .042, (32, 32)); m = R.rand(32, 32); q = np.where(m < .07, -.13 + q * .5, np.where(m > .95, .08, q)); wv = big(soft(h, W, 5, 36)); d = np.minimum(np.minimum(t, b), np.minimum(l, r)) + wv * .25; g = 1 - smooth(.35, 1., d); v = .85 + q[j, i] + .07 * (1 - smooth(.8, 2, t)) - .12 * (1 - smooth(.8, 2.4, b)) + .03 * wv; hue = R.normal(0, 1, (32, 32))[j, i]; a = col(v, (232, 226, 220)); a *= 1 + np.stack([hue * .008, -hue * .002, -hue * .008], -1); a = shrink(mix(a, (178, 173, 164), g * .8))
    v = 1 + .06 * soft(h, W, 1.2, 34) + .05 * (fbm(h, W, 160, 33, 3) - .5) - .05 * streaks(h, W, 35, 40, .15, .6); a *= v[..., None]; a = mix(a, (236, 234, 228), .1 * smooth(.68, .9, fbm(h, W, 70, 37)))
    # камень: плиты 128 на 64 со своим рисунком жилок
    t, b, l, r, j, i = cellgrid(h, W, 4, 8, .5, 2); R = rs(41); H2, W2 = h * 2, W * 2; vein = noise(H2, W2, 220, 42, 13) * .6 + noise(H2, W2, 90, 43, 6) * .4; fine = noise(H2, W2, 70, 44, 5); pit = smooth(.76, .9, noise(H2, W2, 17, 45, 6) * .75 + .25 * noise(H2, W2, 160, 46, 18)); wav = ((noise(H2, W2, 260, 47) - .5) * 26).astype(int); Y, X = np.mgrid[0:H2, 0:W2]; oy, ox = R.randint(0, H2, (4, 8))[j, i], R.randint(0, W2, (4, 8))[j, i]; Y, X = (Y + wav + oy) % H2, (X + ox) % W2; tone = R.normal(0, .032, (4, 8))[j, i]
    v = .87 + tone + .06 * (vein[Y, X] - .5) + .03 * (fine[Y, X] - .5) - .08 * pit[Y, X]; d = np.minimum(np.minimum(t, b), np.minimum(l, r)); v += .06 * (1 - smooth(1.4, 3.2, np.minimum(t, l))) - .08 * (1 - smooth(1.4, 3.6, np.minimum(b, r))); g = 1 - smooth(.7, 1.5, d); c0 = col(v, (234, 228, 216)); c0 *= 1 + np.stack([.03 * (vein[Y, X] - .5), 0 * vein, -.07 * (vein[Y, X] - .5)], -1); bb = shrink(mix(c0, (92, 88, 82), g * .8), 2); bb *= (1 + .05 * soft(h, W, 1.5, 48) + .05 * smooth(.3, .55, soft(h, W, 2.1, 38)) - .06 * smooth(.3, .55, soft(h, W, 1.9, 39)) + .04 * (fbm(h, W, 180, 49, 3) - .5) - .045 * streaks(h, W, 50, 30, .15, .5))[..., None]
    # алюминиевые кассеты 256 на 128: фаска, мягкий блик, лёгкая волна листа
    yy, xx = np.mgrid[0:h, 0:W].astype(float); y, x = yy % 128, xx % 256; k = rs(51).normal(0, .014, (2, 4))[(yy // 128).astype(int), (xx // 256).astype(int)]; v = .9 + k + .03 * (y / 128 - .5) + .05 * np.exp(-((x * .8 + y * 1.1 - 150) / 80) ** 2) + relief(fbm(h, W, 150, 52, 2), .9) + .02 * (fbm(h, W, 256, 53, 2) - .5); v += .09 * np.maximum((1 - smooth(4, 7, y)), (1 - smooth(4, 7, x))) - .1 * np.maximum(smooth(123, 127, y), smooth(251, 255, x)); g = np.maximum(1 - smooth(3, 4.2, y), 1 - smooth(3, 4.2, x)); v -= .03 * streaks(h, W, 54, 26, .1, .35); c = col(v, (230, 232, 234)); c = mix(c, (44, 46, 50), g * .92); c = mix(c, (90, 93, 98), ((y < 1) | (x < 1)) * .6)
    # профлист: трапеция шагом 16, стык листов, саморезы с редкой ржавчиной
    h4 = 4 * P; yy, xx = np.mgrid[0:h4 * 4, 0:W * 4]; x = ((xx + .5) / 4) % 16; v = np.interp(x, (0, 1.2, 2.6, 3.6, 5, 12.4, 13.4, 14.8, 16), (.66, .6, .72, 1.02, .93, .9, .86, .66, .66)); v = shrink(v, 4); yy, xx = np.mgrid[0:h4, 0:W].astype(float); v += .035 * (fbm(h4, W, 200, 61, 3) - .5) + .02 * (1 - yy / h4) - .2 * (1 - smooth(1, 2.6, yy)) + .05 * np.exp(-((yy - 3.4) / 1) ** 2); d = col(v, (224, 226, 228)); A = Art(W, h4, S=2); A.a[:] = A.up(d); R = rs(63)
    for i in range(0, 64, 2):
        X = i * 16 + 9; A.dot(X, 9, 1.9, (150, 152, 154)); A.dot(X - .4, 8.6, .8, (236, 238, 240)); A.rect(X - 1.6, 10.6, X + 1.8, 12.4, (.72,) * 3, soft=.7, mode="mul")
        if R.rand() < .2: L = R.uniform(12, 40); A.rect(X - 1.2, 11, X + 1.4, 11 + L, lambda u, v: np.array((150, 98, 62), np.float32) * np.ones_like(u + v)[..., None], a=.22, soft=1.6); A.rect(X - 2.2, 10, X + 2.4, 11 + L * .4, (138, 86, 52), a=.24, soft=1.8)
    d = A.done()
    # рулонная кровля: наплавленный край, заплаты с битумом, посыпка, следы луж
    v = .72 + .07 * (fbm(h4, W, 150, 71, 4) - .5) + .05 * soft(h4, W, 1.2, 72) + .05 * soft(h4, W, 2.4, 77); e = col(v, (176, 174, 172)); A = Art(W, h4, S=2); A.a[:] = A.up(e); R = random.Random(73); sh = [(R.randint(20, 90) + q * 250, R.randint(18, 62), R.randint(60, 150), R.randint(26, 48), R.uniform(.92, .95)) for q in (0, 2)]
    for x, y, w, hh, k in sh: Q = [(x + R.uniform(-2, 2), y + R.uniform(-2, 2)), (x + w + R.uniform(-3, 3), y + R.uniform(-2, 2)), (x + w + R.uniform(-2, 2), y + hh + R.uniform(-2, 2)), (x + R.uniform(-3, 3), y + hh)]; A.poly(Q, (.9,) * 3, soft=2.2, mode="mul"); A.poly(Q, (k,) * 3, mode="mul"); A.line(Q[:2], 1, (14, 14, 13), a=.5, soft=.5, mode="add")
    for x in (236, 700): A.line([(x, 0), (x + 3, h4)], 6, (.6,) * 3, soft=1.4, mode="mul"); A.line([(x + 4, 0), (x + 7, h4)], 1.4, (24, 24, 22), soft=.6, mode="add")
    e = A.done(); yy = np.arange(h4)[:, None]; w = 2.5 + 3 * noise(h4, W, 26, 78) + 2 * noise(h4, W, 9, 79); e *= (1 - .42 * (1 - smooth(w, w + 2.4, yy)))[..., None]; e += (16 * np.exp(-((yy - w - 4) / 1.4) ** 2))[..., None]; f = wrapblur(rs(74).rand(h4, W), 16); f = (f - f.min()) / (f.max() - f.min()); e *= (1 - .09 * smooth(.62, .74, f) + .05 * np.exp(-((f - .62) / .025) ** 2))[..., None]; save("cwall1", np.concatenate([a, bb, c, d, e]))


# ---------- навесное стекло ----------
def towers(h, w, seed, n=3, row=22, clouds=.6, cold=False):
    """отражение для фасада: повторяется и по высоте, поэтому дома напротив тянутся вверх через все этажи"""
    r = random.Random(seed); v = fbm(h, w, 256, seed + 1, 4, 176); a = np.array((150, 176, 202.)) * (.86 + .24 * v)[..., None]; a = mix(a, (222, 228, 232), smooth(.52, .86, fbm(h, w, 200, seed + 2, 5, 118)) * clouds); A = Art(w, h, S=2); A.a[:] = A.up(a); X = [w * (i + r.uniform(.1, .7)) / n for i in range(n)]
    for x in X:
        W = w / n * r.uniform(.34, .66); b = lt(r.choice(((112, 122, 134), (118, 120, 122) if cold else (128, 122, 114), (104, 118, 132))), r.uniform(.92, 1.05)); b = b if cold else tuple(q * .72 + e * .28 for q, e in zip(b, (150, 174, 198))); m = max(2, round(W / 17))
        for o in (-w, 0, w):
            if x + o > w or x + o + W < 0: continue
            A.rect(x + o, -4, x + o + W, h + 4, b); A.rect(x + o + W, -4, x + o + W * 1.22, h + 4, lt(b, .72)); q = random.Random(seed)
            for j in range(h // row): [A.rect(x + o + W * (i + .2) / m, (j + .25) * row, x + o + W * (i + .8) / m, (j + .8) * row, lt(b, q.choice((.72, .78, .84, 1.12)))) for i in range(m)]
    return A.done()
def pane(R, x0, x1, r, my=16, mx=13, wob=2.6):
    """кусок отражения в одном стекле: свой сдвиг и лёгкая волна, по высоте без шва"""
    h, w = R.shape[:2]; y = np.arange(h)[:, None]; x = np.arange(x0, x1)[None]; k = 6.283 / h; X = x + r.uniform(-mx, mx) + wob * np.sin(y * k * r.choice((1, 2)) + r.random() * 6) + wob * .5 * np.sin(y * k * 4 + r.random() * 6); Y = y + r.uniform(-my, my) + wob * np.sin((x - x0) / (x1 - x0) * 4.5 + r.random() * 6)
    j, i = np.floor(Y).astype(int), np.floor(X).astype(int); f, g = (Y - j)[..., None], (X - i)[..., None]; G = lambda a, b: R[a % h, b % w]; return (G(j, i) * (1 - g) + G(j, i + 1) * g) * (1 - f) + (G(j + 1, i) * (1 - g) + G(j + 1, i + 1) * g) * f
def tone_to(a, c):
    """привести средний цвет куска к c"""
    for _ in range(2): a = np.clip(a * (np.array(c, float) / a.reshape(-1, 3).mean(0)), 0, 250)
    return a
def glassrow(h, w, E, y1, seed, tone=.12, k=.62, blinds=(), lights=(), people=()):
    """ряд стёкол: E края по ширине, y1 низ стекла. Каждое стекло стоит чуть под своим углом: своё смещение и тон отражения"""
    r = random.Random(seed); A = Art(w, h, (46, 52, 60), S=2); R = towers(h, w, seed + 5)
    for i, (x0, x1) in enumerate(zip(E, E[1:])):
        W = x1 - x0; A.rect(x0, 0, x1, y1, [(64, 72, 80), (38, 44, 52)])
        if i in lights: [A.poly([(x0 + W * (.5 + (q - .5) * 1.1), 6), (x0 + W * (.5 + (q - .5) * 1.1) + W * .2, 6), (x0 + W * (.5 + (q - .5) * .7) + W * .13, y1 * .2), (x0 + W * (.5 + (q - .5) * .7), y1 * .2)], (255, 240, 206), a=.4) for q in (.08, .5, .84)]; A.rect(x0, 0, x1, y1, (34, 28, 16), mode="add")
        if i in people: A.rect(x0, y1 - 46, x1, y1 - 42, (120, 112, 100)); A.rect(x0 + W * .2, y1 - 70, x0 + W * .58, y1 - 48, (18, 20, 24)); A.rect(x0 + W * .23, y1 - 68, x0 + W * .55, y1 - 50, (58, 78, 98)); A.rect(x0, y1 - 42, x1, y1, (52, 54, 58))
        if i in blinds: b = blinds[i] * y1; yy = np.arange(0, b, 6.); A.rect(x0, 0, x1, b, [(150, 154, 154), (128, 131, 132)]); [A.rect(x0, y + 4.4, x1, y + 6, (102, 105, 107), a=.8) for y in yy]; A.rect(x0, b, x1, b + 8, (.6,) * 3, soft=3, mode="mul")
    a = A.done(); o = np.empty_like(a)
    for x0, x1 in zip(E, E[1:]):
        x0, x1 = int(round(x0)), int(round(x1)); t = pane(R, x0, x1, r) * r.uniform(1 - tone, 1 + tone); g = 1 + .05 * np.linspace(-1, 1, x1 - x0)[None, :, None] * r.choice((-1, 1)); o[:, x0:x1] = a[:, x0:x1] * .62 + t * k * g
    return o
def glass():
    W = N; h = 11 * P; E = [i * 128 for i in range(9)]; a = glassrow(h, W, E, h - 84, 81, .07, .6, {2: .3, 5: .52}, (0, 6), (1, 4, 7)); a = tone_to(a, (106, 124, 138)); yy = np.arange(h)[:, None]; sp = towers(h, W, 81 + 5)[h - 88:] * .22 + np.array((40, 48, 56)); a[h - 88:] = sp * np.repeat(rs(94).uniform(.94, 1.06, 8), 128)[None, :, None] * (1.1 - .2 * np.linspace(0, 1, 88))[:, None, None]
    A = Art(W, h, S=2); A.a[:] = A.up(a); al = (180, 186, 191)
    for i in range(9): x = i * 128; A.rect(x + 5, 0, x + 10, h, (.6,) * 3, soft=2, mode="mul"); A.rect(x - 2, -2, x + 5, h + 2, al); A.rect(x - 2, -2, x - .8, h + 2, (128, 134, 140)); A.rect(x + .4, -2, x + 1.8, h + 2, (222, 227, 231)); A.rect(x + 3.6, -2, x + 5, h + 2, (118, 124, 131))
    for y0, y1 in ((-3, 5), (h - 88, h - 82), (h - 3, h + 5)): A.rect(-2, y1, W + 2, y1 + 5, (.6,) * 3, soft=2, mode="mul"); A.rect(-2, y0, W + 2, y1, al); A.rect(-2, y0, W + 2, y0 + 1.4, (222, 227, 231)); A.rect(-2, y1 - 1.6, W + 2, y1, (112, 118, 125))
    a = A.done()
    # ленточный: тёмное стекло и светлая глухая полоса
    s = 128; E = [i * W / 12 for i in range(13)]; b = glassrow(h, W, E, h - s, 101, .07, .56, {3: .4, 8: .62}, (1, 5, 10), (0, 4, 6, 11)); b[:h - s] = tone_to(b[:h - s], (82, 98, 111)); A = Art(W, h, S=2); A.a[:] = A.up(b)
    for x in E: A.rect(x + 3, 0, x + 7, h - s, (.62,) * 3, soft=2, mode="mul"); A.rect(x - 1, 0, x + 3.4, h - s, (54, 60, 66)); A.rect(x - 1, 0, x + .2, h - s, (104, 111, 118))
    A.rect(0, 0, W, 4, (58, 64, 70)); A.rect(0, 4, W, 15, (.55,) * 3, soft=4, mode="mul"); A.rect(-2, h - s, W + 2, h + 2, [(228, 230, 232), (212, 214, 217)]); A.rect(-2, h - s, W + 2, h - s + 5, [(150, 156, 162), (96, 102, 108)]); A.rect(-2, h - s + 5, W + 2, h - s + 12, (.78,) * 3, soft=2, mode="mul"); A.rect(-2, h - 5, W + 2, h + 2, (104, 109, 115)); A.rect(-2, h - 7, W + 2, h - 5, (238, 240, 242))
    for i in range(7): x = i * W / 6; A.rect(x - .4, h - s + 5, x + 2.8, h - 5, (118, 123, 129)); A.rect(x + 2.8, h - s + 6, x + 4, h - 6, (240, 242, 244))
    b = A.done(); b[h - s + 6:h - 6] *= (1 - .06 * streaks(s - 12, W, 104, 34, .2, .7) + .03 * (fbm(s - 12, W, 200, 103, 3) - .5))[..., None]
    # тёмное стекло с тонкими швами
    h2 = N - 2 * h; R = towers(h2, W, 111, 4, 20, .5, True); r = rs(112); c = np.empty((h2, W, 3)); E = [round(i * W / 6) for i in range(7)]
    for j in range(2):
        for i in range(6): x0, x1 = E[i], E[i + 1]; t = pane(R, x0, x1, r, 14, 20)[j * 160:j * 160 + 160] * r.uniform(.84, 1.12); c[j * 160:j * 160 + 160, x0:x1] = t * np.array((.44, .55, .67)) * (1.06 - .12 * np.linspace(0, 1, 160))[:, None, None] - 8
    c = np.maximum(tone_to(c, (57, 76, 97)), 14); A = Art(W, h2, S=2); A.a[:] = A.up(c); [(A.rect(x - .2, 0, x + 2.6, h2, (22, 26, 31)), A.rect(x + 2.6, 0, x + 3.8, h2, (60, 66, 72), a=.7, mode="add")) for x in E]; [(A.rect(0, y, W, y + 2.8, (22, 26, 31)), A.rect(0, y + 2.8, W, y + 4, (60, 66, 72), a=.7, mode="add")) for y in (0, 160)]; save("cglass", np.concatenate([a, b, A.done()]))


# ---------- витрины, двери, вывески ----------
def glare(a, seed, k=.34, roofs=.42, tr=.84):
    """стекло витрины: отражение улицы поверх того, что внутри, и косой блик"""
    h, w = a.shape[:2]; R = shift(street(h + 30, w + 30, seed, roofs, n=5, cell=(12, 17)), 15, 15, 3, seed)[:h, :w]; yy, xx = np.mgrid[0:h, 0:w] / float(h); b = np.exp(-(((xx + yy * .55) % 1.1 - .55) / .13) ** 2); return a * tr + (R - 30) * (k + .05 * b[..., None])
def shelf(A, x0, x1, y, r, pal, lum=1., hh=(16, 30), kinds="bbbcj", back=None):
    """полка с товаром: b коробки, c банки, j бутылки, k книги, l буханки, f фрукты. y верх доски"""
    if back: A.rect(x0, y - hh[1] - 8, x1, y, back)
    A.rect(x0, y - 5, x1, y, (.6,) * 3, soft=3, mode="mul"); x = x0 + 2
    while x < x1 - 9:
        k = r.choice(kinds); c = lt(r.choice(pal), lum * r.uniform(.85, 1.1)); H = r.uniform(*hh)
        if k == "b": w = r.uniform(10, 18); n = r.choice((1, 1, 2, 3)); [(A.rect(x + i * w, y - H, x + i * w + w - .8, y, [lt(c, 1.08), lt(c, .86)]), A.rect(x + i * w + 1.6, y - H * .72, x + i * w + w - 2.4, y - H * .38, lt((236, 232, 222), lum), a=.75), A.rect(x + i * w + w - 2, y - H, x + i * w + w - .8, y, lt(c, .6))) for i in range(n) if x + i * w + w < x1]; x += w * n
        elif k == "c": n = r.randint(2, 4); [(A.rect(x + i * 9, y - H * .72, x + i * 9 + 8.2, y, cyl(c, .9)), A.rect(x + i * 9, y - H * .5, x + i * 9 + 8.2, y - H * .2, cyl(lt((230, 224, 210), lum), .9)), A.oval(x + i * 9, y - H * .72 - 1.6, x + i * 9 + 8.2, y - H * .72 + 1.6, lt((206, 208, 210), lum))) for i in range(n) if x + i * 9 + 9 < x1]; x += 9 * n
        elif k == "j": n = r.randint(2, 5); [(A.rect(x + i * 8, y - H * .74, x + i * 8 + 7, y, cyl(c, 1.), r=1.5), A.rect(x + i * 8 + 2.2, y - H * 1.08, x + i * 8 + 4.8, y - H * .7, cyl(c, 1.)), A.rect(x + i * 8 + .4, y - H * .5, x + i * 8 + 6.6, y - H * .2, lt((238, 234, 224), lum), a=.85), A.rect(x + i * 8 + 1.9, y - H * 1.12, x + i * 8 + 5.1, y - H * 1.0, lt((200, 60, 50), lum))) for i in range(n) if x + i * 8 + 8 < x1]; x += 8 * n
        elif k == "k": n = r.randint(6, 12); [(lambda w, u, q: (A.rect(u, y - H * q, u + w - .5, y, cyl(lt(r.choice(pal), lum * r.uniform(.75, 1.1)), .6)), A.rect(u + .8, y - H * q * .8, u + w - 1.3, y - H * q * .7, lt((232, 220, 180), lum), a=.7)))(4.6, x + i * 4.6, r.uniform(.84, 1.06)) for i in range(n) if x + i * 4.6 + 5 < x1]; x += 4.6 * n
        elif k == "l": n = r.randint(2, 4); [(A.oval(x + i * 15, y - 13, x + i * 15 + 17, y + 1, ball(c)), [A.line([(x + i * 15 + 5 + q * 3.6, y - 11), (x + i * 15 + 3 + q * 3.6, y - 6)], 1.1, lt(c, .62)) for q in range(3)]) for i in range(n) if x + i * 15 + 17 < x1]; x += 15 * n + 2
        x += r.uniform(1, 4)
    A.rect(x0, y, x1, y + 3.4, [lt((226, 224, 218), lum), lt((150, 146, 138), lum)]); [A.rect(q, y + .2, q + 7, y + 3.2, (250, 240, 170) if r.random() < .5 else (246, 246, 242)) for q in np.arange(x0 + 6, x1 - 8, 19)]
def crate(A, x, y, w, c, r, green=False):
    """ящик с фруктами, низ в y"""
    for j in range(3): [A.dot(x + 5 + i * 7.4 + (j % 2) * 3.6 + r.uniform(-.8, .8), y - 13 - j * 5 + r.uniform(-1, 1), 4.6, ball(lt(c, r.uniform(.8, 1.12)))) for i in range(int((w - 8) / 7.4))]
    green and [leaf_(A, x + r.uniform(6, w - 6), y - 22 + r.uniform(-4, 6), 10, 5, r.uniform(3.4, 6), lt((84, 130, 54), r.uniform(.7, 1.1))) for _ in range(26)]; A.rect(x, y - 14, x + w, y, [(196, 152, 98), (150, 110, 68)]); [A.rect(x, q, x + w, q + 1, (96, 68, 42)) for q in (y - 9.6, y - 5)]; [A.rect(q, y - 15, q + 3, y, (172, 130, 82)) for q in (x, x + w - 3)]; A.rect(x + w * .36, y - 12, x + w * .64, y - 4, (246, 244, 236)); A.rect(x + w * .4, y - 9, x + w * .6, y - 6.6, (190, 50, 44))
def dress(A, x, y, s, r, kind, c, c2=(60, 64, 74), skin=(226, 214, 198)):
    """манекен ростом s, ноги в y"""
    H = s / 100.; X = lambda q: x + q * H; Y = lambda q: y - q * H; A.oval(X(-17), Y(3), X(17), Y(-3), (70, 72, 76)); A.line([(x, Y(0)), (x, Y(40))], 1.6, (150, 154, 158))
    if kind == "dress": A.poly([(X(-3), Y(6)), (X(-6), Y(45)), (X(6), Y(45)), (X(3), Y(6))], cyl(skin)); A.poly([(X(-9), Y(62)), (X(9), Y(62)), (X(19), Y(26)), (X(-19), Y(26))], lambda u, v: np.array(c, np.float32) * folds(u, 4, 3)[..., None] * (1.05 - .2 * v)[..., None])
    else: [A.poly([(X(q - 4.6), Y(3)), (X(q - 6), Y(52)), (X(q + 6), Y(52)), (X(q + 4.6), Y(3))], cyl(c2, .8)) for q in (-5.6, 5.6)]; [A.oval(X(q - 5), Y(5), X(q + 5), Y(-1), (36, 32, 30)) for q in (-6, 6)]
    A.poly([(X(-13), Y(82)), (X(13), Y(82)), (X(10), Y(60)), (X(12), Y(48)), (X(-12), Y(48)), (X(-10), Y(60))], cyl(c, .8)); [A.line([(X(q * 13), Y(79)), (X(q * 17), Y(62)), (X(q * 14), Y(46))], 6.4 * H, cyl(c, .7), cap=True) or A.dot(X(q * 14), Y(44), 2.6 * H, skin) for q in (-1, 1)]; kind == "coat" and (A.line([(x, Y(80)), (x, Y(48))], 1.2, lt(c, .5)), A.poly([(X(-6), Y(83)), (X(6), Y(83)), (x, Y(66))], (236, 232, 224)), A.rect(X(-12), Y(62), X(12), Y(59.4), lt(c, .55)))
    A.rect(X(-3), Y(88), X(3), Y(80), cyl(skin)); A.oval(X(-6.4), Y(103), X(6.4), Y(85), ball(skin))
def awning(A, c, h=44, w=512, n=16, cream=(236, 231, 218)):
    """полосатый навес: ткань с прогибом, фестоны и тень на стекло"""
    A.rect(0, 0, w, h + 26, (.42,) * 3, soft=9, mode="mul"); e = w / n
    for i in range(n): q = c if i % 2 else cream; A.poly([(i * e, 0), (i * e + e, 0), (i * e + e, h - 9), (i * e, h - 9)], [lt(q, 1.06), lt(q, .84)]); A.oval(i * e, h - 18, i * e + e, h + 1, lt(q, .8)); A.rect(i * e, h - 12, i * e + e, h - 9, lt(q, .66), a=.7); A.rect(i * e + e - 2, 0, i * e + e, h - 9, lt(q, .8), a=.6)
    A.rect(0, 0, w, 5, (90, 92, 96)); A.rect(0, 5, w, 9, (.7,) * 3, soft=2, mode="mul")
def shopfront(inside, seed, frame, posts=(170, 340), base=30, awn=None, k=.34):
    """витрина 512 на 288: внутри inside(A, r), стекло с отражением, рамы с профилем, цоколь"""
    w, h = 512, 288; A = Art(w, h); inside(A, random.Random(seed)); A.a[:] = A.up(np.clip(glare(A.done(), 400 + seed, k), 0, 255)); g = h - base
    for a, b in zip((0,) + posts, posts + (w,)): A.line([(a, 5), (b, 5)], 12, (.5,) * 3, soft=5, mode="mul"); A.line([(a + 6, 0), (a + 6, g)], 7, (.62,) * 3, soft=3, mode="mul")
    A.rect(0, g, w, h, [lt(frame, 1.05), lt(frame, .78)]); A.rect(0, g, w, g + 3, lt(frame, 1.4)); A.rect(0, g + 3, w, g + 7, (.6,) * 3, soft=2, mode="mul"); A.rect(0, h - 5, w, h, lt(frame, .5)); [A.ring(a + 8, g + 7, b - 8, h - 7, 1.6, frame, (.6, .7, 1.2, 1.35)) for a, b in zip((0,) + posts, posts + (w,))]
    for x in posts + (4, w - 4): A.rect(x - 4.5, 0, x + 4.5, g, cyl(frame, .6)); A.rect(x - 5.3, 0, x - 4.5, g, (20, 20, 22)); A.rect(x + 4.5, 0, x + 5.3, g, (20, 20, 22))
    A.rect(0, 0, w, 7, [lt(frame, 1.25), lt(frame, .8)]); awn and awning(A, awn); return A.done()
def hall(A, wall, floor, lum=1., depth=.2):
    """зал магазина: задняя стена, потолок, пол"""
    w, h = A.w, A.h; d = h * depth; A.rect(0, 0, w, h, [lt(wall, 1.05 * lum), lt(wall, .75 * lum)]); A.rect(0, 0, w, d, [lt(wall, .62 * lum), lt(wall, .9 * lum)]); A.rect(0, h - 74, w, h, [lt(floor, .7 * lum), lt(floor, 1.05 * lum)])
def spots(A, X, y=20, c=(255, 240, 206), r=9, glow=60):
    for x in X: A.dot(x, y, glow, lt(c, .3), soft=glow * .38, mode="add"); A.oval(x - r, y - r * .5, x + r, y + r * .5, c); A.poly([(x - r, y), (x + r, y), (x + glow * .8, y + glow * 2.4), (x - glow * .8, y + glow * 2.4)], lt(c, .12), soft=9, mode="add")
def pendant(A, x, y, s, c, on=(255, 236, 190)): A.line([(x, 0), (x, y)], 1.2, (24, 24, 26)); A.dot(x, y + s, s * 3.2, lt(on, .28), soft=s * 1.4, mode="add"); A.poly([(x - s * .3, y), (x + s * .3, y), (x + s, y + s * .9), (x - s, y + s * .9)], cyl(c)); A.oval(x - s * .9, y + s * .74, x + s * .9, y + s * 1.08, on)
def door(w, h, c, seed, body):
    """дверь: коробка, полотно, притвор; body(A, r) рисует начинку"""
    A = Art(w, h, c); A.ring(0, 0, w, h + 8, 8, lt(c, .8), (1.1, 1., .86, .8)); A.ring(7, 7, w - 7, h + 9, 1.8, (18, 18, 18), (1, 1, 1, 1)); A.rect(8.5, 8.5, w - 8.5, h - 4, [lt(c, 1.06), lt(c, .9)]); A.ring(8.5, 8.5, w - 8.5, h - 4, 1.4, c, (1.3, 1.2, .7, .6)); body(A, random.Random(seed)); A.rect(0, h - 5, w, h, (50, 48, 46)); A.rect(0, h - 22, w, h, (.8,) * 3, soft=7, mode="mul"); a = A.done(); return a * (1 + .05 * (fbm(h, w, 40, 500 + seed) - .5) + .02 * soft(h, w, 1.3, 501 + seed))[..., None]
def panelc(A, x0, y0, x1, y1, c, deep=True, w=3): A.ring(x0, y0, x1, y1, w, c, (.62, .72, 1.12, 1.24) if deep else (1.24, 1.14, .74, .62)); A.rect(x0 + w, y0 + w, x1 - w, y1 - w, [lt(c, 1.), lt(c, .94)])
def handle(A, x, y0, y1, c=(196, 199, 203), w=3.4): A.rect(x + 1, y0 + 3, x + w + 3, y1 + 4, (.55,) * 3, soft=2, mode="mul"); [A.rect(x - .5, y, x + w + .5, y + 4, lt(c, .7)) for y in (y0 + 3, y1 - 7)]; A.rect(x, y0, x + w, y1, cyl(c), r=1.6)
def sign(w, h, t, bg, fg, seed, back=None, icon=None):
    """вывеска: короб с кромкой и объёмные буквы с толщиной, тенью и подсветкой"""
    A = Art(w, h, bg); A.rect(0, 0, w, h, [lt(bg, 1.18), lt(bg, .82)]); [A.rect(x, 4, x + 1.2, h - 4, lt(bg, .8)) for x in range(64, w - 20, 64)] if back else None; A.ring(0, 0, w, h, 5, lt(bg, .8), (1.9, 1.4, .8, .55)); A.ring(5, 5, w - 5, h - 5, 1.6, bg, (.5, .55, 1.1, 1.25)); s = 78
    while font(s * 3).getlength(t) / 3 > w - 34 - (icon and h * .8 or 0): s -= 1
    x, y = w / 2 + (h * .38 if icon else 0), h / 2; A.text(x, y, t, s, lt(fg, .55), soft=9, a=.5, mode="add"); A.text(x, y, t, s, (.35,) * 3, soft=3.5, dx=5, dy=6, mode="mul"); [A.text(x, y, t, s, lt(fg, .34 + .03 * i), dx=(4 - i) * .8, dy=(4 - i) * .9) for i in range(4)]; A.text(x, y, t, s, [lt(fg, 1.05), lt(fg, .86)]); icon and icon(A, h * .55, h / 2, h * .3)
    a = A.done(); return a * (1 + .035 * (fbm(h, w, 60, 600 + seed) - .5) - .05 * streaks(h, w, 610 + seed, 14, .2, .7))[..., None]
FOOD = [(196, 60, 44), (226, 176, 60), (86, 140, 70), (232, 228, 216), (70, 104, 160), (150, 84, 50), (214, 120, 50)]
BOOK = [(150, 50, 44), (46, 74, 120), (186, 150, 84), (56, 96, 72), (226, 218, 198), (94, 60, 92), (40, 44, 52), (196, 104, 56)]
def signs():
    o, put = sheet()
    def f(A, r):  # продукты
        hall(A, (206, 188, 158), (150, 128, 100)); [shelf(A, 8, 162, y, r, FOOD, .95, (17, 27)) for y in (96, 134)]; [shelf(A, 178, 332, y, r, FOOD, .95, (17, 28), "ccjjj") for y in (96, 134, 172)]; shelf(A, 348, 504, 96, r, [(206, 150, 88), (190, 126, 66), (222, 172, 110)], 1., (14, 20), "l", (120, 84, 54)); shelf(A, 348, 504, 134, r, [(200, 140, 78), (182, 116, 60), (226, 180, 118)], 1., (14, 20), "l", (120, 84, 54)); A.rect(348, 146, 504, 210, (216, 220, 224)); A.rect(354, 150, 498, 196, [(196, 214, 224), (150, 170, 182)]); [A.rect(360 + i * 17, 176 - (i % 3) * 5, 374 + i * 17, 194, cyl(FOOD[(i * 5) % 7], .7), r=2) for i in range(8)]
        A.rect(0, 200, 512, 262, (.55,) * 3, soft=8, mode="mul"); [crate(A, 10 + i * 62, 232 - (i % 2) * 0, 58, c, r, g) for i, (c, g) in enumerate((((214, 60, 44), 0), ((236, 150, 40), 0), ((120, 160, 60), 1), ((226, 196, 70), 0), ((170, 40, 52), 0), ((110, 150, 56), 1), ((222, 116, 46), 0), ((150, 176, 76), 0)))]; [crate(A, 38 + i * 62, 258, 58, c, r, g) for i, (c, g) in enumerate((((236, 206, 90), 0), ((96, 140, 60), 1), ((204, 54, 46), 0), ((232, 140, 50), 0), ((116, 70, 110), 0), ((196, 52, 44), 0), ((124, 158, 66), 1)))]; [pendant(A, x, 52, 15, (50, 70, 60)) for x in (84, 256, 428)]
    put(0, 0, shopfront(f, 1, (66, 70, 74), awn=(176, 50, 44)))
    def f(A, r):  # одежда и косметика
        hall(A, (206, 204, 198), (170, 160, 146), .9); A.rect(8, 30, 162, 214, [(214, 206, 196), (190, 180, 168)]); [(A.line([(14 + 0, 74), (158, 74)], 2, (120, 122, 126)), [A.poly([(x, 77), (x + 9, 82), (x + 10, 132 + (x * 7) % 13), (x - 3, 132 + (x * 7) % 13)], cyl(lt(r.choice(((190, 80, 80), (80, 110, 150), (222, 206, 176), (70, 74, 84), (150, 170, 140))), .85))) for x in range(18, 150, 11)])]; [dress(A, x, 252, 168, r, k, c, c2) for x, k, c, c2 in ((46, "dress", (190, 60, 66), None), (118, "coat", (196, 160, 112), (56, 62, 78)))]
        pal = [(236, 236, 232), (96, 160, 176), (120, 176, 130), (230, 170, 176), (220, 200, 150), (90, 130, 180)]; [shelf(A, 180, 332, y, r, pal, 1.02, (16, 27), "bbcjj", (214, 214, 210)) for y in (78, 118, 158, 198, 240)]; [shelf(A, 350, 432, y, r, pal, 1.02, (16, 27), "bcjj", (214, 214, 210)) for y in (78, 118, 158, 198, 240)]; dress(A, 470, 252, 168, r, "shirt", (72, 112, 150), (196, 186, 166)); spots(A, (44, 120, 216, 296, 392, 470), 16, (255, 244, 220), 8, 26)
    put(16, 0, shopfront(f, 2, (198, 199, 197), k=.34))
    def f(A, r):  # кафе
        hall(A, (150, 104, 70), (120, 86, 60), .95); [A.rect(8 + i * 26, 60 + j * 13, 33 + i * 26, 72 + j * 13, lt((170, 104, 78), r.uniform(.72, .95))) for i in range(7) for j in range(9)]; A.rect(198, 66, 316, 134, (40, 44, 42)); A.ring(196, 64, 318, 136, 4, (130, 88, 54)); [A.rect(210, 78 + i * 11, 210 + r.uniform(40, 62), 81 + i * 11, (206, 206, 196), a=.75) for i in range(5)]; [A.rect(292, 78 + i * 11, 304, 81 + i * 11, (226, 200, 120), a=.8) for i in range(5)]; [shelf(A, 352, 506, y, r, [(120, 78, 46), (226, 218, 200), (176, 130, 76), (70, 96, 80), (160, 60, 46)], .9, (12, 22), "cjc") for y in (80, 116)]
        A.rect(340, 164, 512, 262, [(146, 98, 62), (96, 62, 40)]); A.rect(336, 158, 512, 166, (206, 196, 180)); [A.rect(x, 170, x + 2, 262, (80, 52, 34)) for x in range(352, 512, 22)]; A.rect(360, 126, 420, 159, cyl((190, 194, 198)), r=3); A.rect(366, 132, 414, 144, (60, 64, 70)); [A.rect(x, 146, x + 7, 157, (238, 236, 230)) for x in (372, 386, 402)]; A.rect(432, 128, 506, 159, [(200, 214, 218), (160, 176, 182)], a=.8); [A.oval(438 + i * 13, 146, 449 + i * 13, 156, ball(((206, 140, 74), (120, 70, 46), (232, 196, 130))[i % 3])) for i in range(5)]
        for x in (58, 124, 238):  # столики, чашки, стулья
            A.rect(x - 2, 196, x + 2, 250, (40, 38, 38)); A.oval(x - 15, 246, x + 15, 254, (44, 42, 42)); [(A.rect(x + q * 34 - 9, 176, x + q * 34 + 9, 206, cyl((128, 78, 46)), r=5), A.rect(x + q * 34 - 11, 208, x + q * 34 + 11, 213, (150, 96, 58)), [A.line([(x + q * 34 + e, 212), (x + q * 34 + e * 1.2, 252)], 2, (46, 34, 28)) for e in (-9, 9)]) for q in (-1, 1)]; A.oval(x - 28, 188, x + 28, 200, (206, 176, 136)); A.oval(x - 28, 190, x + 28, 202, (.7,) * 3, a=.4, mode="mul"); A.rect(x - 10, 182, x - 1, 192, cyl((244, 242, 236)), r=2); A.rect(x + 6, 176, x + 11, 193, cyl((90, 130, 110)))
        plant(A, 180, 254, 32, r, "ficus", (70, 74, 78)); [pendant(A, x, 58, 16, (44, 44, 46), (255, 224, 160)) for x in (58, 140, 256, 390, 468)]
    put(0, 9, shopfront(f, 3, (96, 62, 40), awn=(52, 92, 72)))
    def f(A, r):  # книги и техника
        hall(A, (96, 104, 116), (92, 94, 98), .9); [shelf(A, 180, 332, y, r, BOOK, 1., (22, 29), "kkkkb", (74, 56, 44)) for y in (70, 108, 146, 184)]; A.rect(188, 222, 324, 262, [(150, 116, 82), (104, 78, 54)]); A.rect(184, 216, 328, 223, (186, 150, 108)); [(A.poly([(x, 216), (x + 22, 216), (x + 19, 196), (x + 3, 196)], lt(c, .9)), A.rect(x + 6, 201, x + 16, 204, (238, 230, 210))) for x, c in ((196, BOOK[0]), (226, BOOK[1]), (256, BOOK[3]), (290, BOOK[7]))]
        for x, y, w, h, c in ((14, 44, 70, 42, ((60, 130, 190), (30, 70, 90))), (92, 44, 70, 42, ((230, 150, 80), (120, 50, 60))), (14, 96, 148, 82, ((110, 170, 210), (40, 100, 80)))): A.rect(x - 2, y - 2, x + w + 2, y + h + 2, (12, 13, 15), r=2); A.rect(x, y, x + w, y + h, list(c)); A.poly([(x, y + h), (x, y + h * .7), (x + w * .3, y + h * .45), (x + w * .55, y + h * .75), (x + w * .8, y + h * .5), (x + w, y + h * .66), (x + w, y + h)], lt(c[1], .6), a=.8); A.dot(x + w * .76, y + h * .26, h * .1, (255, 236, 180)); A.rect(x - 8, y - 8, x + w + 8, y + h + 8, lt(c[0], .12), soft=7, mode="add")
        A.rect(8, 204, 164, 262, [(224, 226, 228), (170, 174, 178)]); [(A.rect(x, 184, x + 34, 204, (24, 26, 30), r=1.5), A.rect(x + 2, 186, x + 32, 202, [(120, 160, 190), (60, 80, 120)]), A.rect(x - 3, 204, x + 37, 207, (150, 154, 158))) for x in (16, 66, 116)]
        A.rect(350, 40, 504, 262, [(180, 186, 192), (140, 147, 154)]); [(A.rect(358 + i * 37, 54 + j * 44, 388 + i * 37, 88 + j * 44, (244, 245, 246)), A.rect(358 + i * 37, 88 + j * 44, 388 + i * 37, 90 + j * 44, (140, 144, 150)), (A.rect(367 + i * 37, 60 + j * 44, 379 + i * 37, 86 + j * 44, (20, 22, 26), r=2), A.rect(368.4 + i * 37, 62 + j * 44, 377.6 + i * 37, 84 + j * 44, [(90, 150, 200), (200, 110, 120)])) if (i + j) % 3 else (A.line([(364 + i * 37 + 9 + 9 * math.cos(t / 4), 74 + j * 44 + 12 * math.sin(t / 4)) for t in range(13, 26)], 2.6, (36, 38, 44)), [A.oval(q + i * 37, 70 + j * 44, q + 6 + i * 37, 84 + j * 44, (52, 56, 64)) for q in (361, 379)])) for i in range(4) for j in range(4)]; spots(A, (50, 126, 220, 292, 392, 466), 16, (230, 238, 255), 8, 24)
    put(16, 9, shopfront(f, 4, (48, 52, 58)))
    # двери: деревянная, железная с домофоном, стеклянная двустворчатая, секционные ворота
    def f(A, r):
        c = (104, 72, 48); A.a *= (.86 + .3 * A.up(fbm(256, 128, 34, 21, 4, 170) * .6 + fbm(256, 128, 7, 22, 3, 120) * .4))[..., None]
        for x0, y0, x1, y1 in ((20, 20, 60, 86), (68, 20, 108, 86), (20, 146, 60, 236), (68, 146, 108, 236)): A.ring(x0, y0, x1, y1, 3, c, (.5, .62, 1.2, 1.35)); A.ring(x0 + 9, y0 + 9, x1 - 9, y1 - 9, 3, c, (1.35, 1.2, .62, .5))
        A.ring(20, 96, 108, 136, 3, c, (.5, .62, 1.2, 1.35)); A.rect(102, 118, 113, 146, cyl((176, 148, 84)), r=2); A.rect(92, 126, 111, 130, cyl((214, 184, 110)), r=2); A.dot(107.5, 140, 1.7, (30, 24, 18)); A.dot(64, 66, 2.2, (200, 180, 120)); A.rect(52, 50, 76, 60, (222, 208, 160), r=1)
    put(0, 18, door(128, 256, (112, 78, 52), 1, f))
    def f(A, r):
        c = (92, 100, 106); panelc(A, 18, 18, 110, 126, c, False, 2); panelc(A, 18, 138, 110, 238, c, False, 2); handle(A, 98, 96, 146); A.rect(20, 104, 44, 150, [(196, 199, 202), (150, 154, 158)], r=2); A.rect(23, 108, 41, 116, (30, 46, 40)); [A.rect(23.6 + (i % 3) * 6, 120 + i // 3 * 6.4, 28 + (i % 3) * 6, 124.6 + i // 3 * 6.4, (236, 236, 232), r=.8) for i in range(12)]; A.dot(32, 148, 1.4, (220, 70, 50)); A.rect(52, 40, 80, 78, (240, 238, 230)); [A.rect(55, 45 + i * 5, 55 + r.uniform(12, 22), 47 + i * 5, (110, 112, 116)) for i in range(6)]; A.rect(56, 84, 84, 102, (236, 220, 130)); [A.rect(q, y, q + 4, y + 15, cyl((60, 64, 68))) for q in (4,) for y in (30, 120, 206)]
    put(4, 18, door(128, 256, (92, 100, 106), 2, f))
    def f(A, r):
        c = (150, 154, 158); A.rect(8, 8, 184, 252, c); R = A.up(shift(street(290, 230, 31, .46, n=4), 14, 14, 2)[:256, :192]); I = np.array((66, 62, 58), np.float32); keep = A.a.copy(); A.rect(0, 0, 192, 256, [(96, 88, 78), (58, 52, 48)]); [A.oval(x, 26, x + 26, 34, (255, 240, 206)) for x in (40, 120)]; A.rect(30, 130, 90, 220, (112, 82, 58)); A.rect(26, 124, 94, 132, (190, 176, 156)); plant(A, 142, 226, 26, r, "ficus"); A.a = A.a * .8 + (R - 26) * .42; G = A.a.copy(); A.a = keep
        for x0, x1 in ((9, 95), (97, 183)):
            A.ring(x0, 9, x1, 251, 11, c, (1.08, 1., .92, .86)); A.ring(x0, 9, x1, 251, 1.4, c, (1.3, 1.2, .6, .5)); A.rect(x0 + 11, 214, x1 - 11, 242, [lt(c, 1.02), lt(c, .88)]); A.ring(x0 + 10, 19, x1 - 10, 215, 1.8, (36, 38, 40)); a, b = int((x0 + 12) * 3), int((x1 - 12) * 3); A.a[63:639, a:b] = G[63:639, a:b]; A.line([(x0 + 12, 23), (x1 - 12, 23)], 5, (.5,) * 3, soft=2.5, mode="mul")
        A.rect(95, 8, 97, 252, (22, 23, 25)); handle(A, 84, 92, 168); handle(A, 104.6, 92, 168); A.rect(28, 84, 64, 102, (30, 112, 70), r=2); A.rect(29.4, 85.4, 62.6, 100.6, (236, 240, 236), r=1.4); A.text(46, 93, "ОТКРЫТО", 6.6, (30, 112, 70)); A.rect(122, 82, 152, 116, (244, 243, 238)); [A.rect(126, 88 + i * 5, 126 + (12 if i % 2 else 20), 90 + i * 5, (90, 94, 100)) for i in range(5)]
    put(8, 18, door(192, 256, (120, 124, 128), 3, f))
    A = Art(320, 256, (112, 124, 130)); c = (124, 137, 143)
    for j in range(8):
        y = 8 + j * 30.4; A.rect(8, y, 312, y + 30.4, [lt(c, 1.1), lt(c, .88)]); A.rect(8, y, 312, y + 1.4, lt(c, 1.35)); A.rect(8, y + 28.6, 312, y + 30.4, lt(c, .34)); [A.rect(8, y + q, 312, y + q + 1.2, lt(c, .78)) or A.rect(8, y + q + 1.2, 312, y + q + 2.2, lt(c, 1.2)) for q in (10, 19)]
    [(A.ring(22 + i * 72, 71, 82 + i * 72, 97, 3, (40, 42, 46), (.8, .9, 1.4, 1.6)), A.rect(25 + i * 72, 74, 79 + i * 72, 94, [(120, 146, 166), (70, 84, 96)])) for i in range(4)]; A.ring(0, 0, 320, 262, 9, (84, 92, 98), (1.2, 1.1, .8, .7)); A.rect(9, 9, 311, 20, (.5,) * 3, soft=4, mode="mul"); handle(A, 156, 196, 222); A.rect(148, 176, 172, 190, cyl((180, 184, 188)), r=2); A.dot(160, 183, 2.4, (30, 30, 32)); [A.poly([(9 + i * 26, 246), (22 + i * 26, 246), (30 + i * 26, 253), (17 + i * 26, 253)], (216, 172, 50), a=.75) for i in range(12)]; A.rect(9, 240, 311, 256, (.62,) * 3, soft=6, mode="mul"); g = A.done(); put(14, 18, g * (1 + .05 * (fbm(256, 320, 60, 530) - .5) - .1 * streaks(256, 320, 531, 26, .2, .6))[..., None])
    # мелочь на стенах: решётка, кондиционер, щит со счётчиками, люк
    A = Art(128, 128, (176, 179, 180)); A.ring(0, 0, 128, 128, 9, (184, 187, 188), (1.12, 1.04, .84, .74)); A.rect(9, 9, 119, 119, (26, 28, 30)); [A.poly([(9, y), (119, y), (119, y + 7.4), (9, y + 7.4)], [(206, 208, 208), (112, 115, 117)]) for y in np.arange(11, 116, 10.9)]; A.rect(9, 9, 119, 17, (.5,) * 3, soft=3, mode="mul"); [A.dot(x, y, 2.4, ball((150, 152, 152))) for x in (4.6, 123.4) for y in (5, 64, 123)]; put(24, 18, A.done() * (1 - .1 * streaks(128, 128, 540, 8))[..., None])
    A = Art(128, 128, (224, 224, 218)); A.rect(0, 0, 128, 128, [(236, 236, 230), (204, 204, 198)]); A.dot(48, 64, 45, (150, 152, 152)); A.dot(48, 64, 43, (30, 32, 34)); [A.poly([(48 + 8 * math.cos(t), 64 + 8 * math.sin(t)), (48 + 38 * math.cos(t + .1), 64 + 38 * math.sin(t + .1)), (48 + 40 * math.cos(t + .9), 64 + 40 * math.sin(t + .9)), (48 + 10 * math.cos(t + 1.3), 64 + 10 * math.sin(t + 1.3))], (74, 78, 82)) for t in (.3, 2.4, 4.5)]; A.dot(48, 64, 10, ball((96, 100, 104)))
    for q in (14, 20, 26, 32, 38): A.line([(48 + q * math.cos(t / 9), 64 + q * math.sin(t / 9)) for t in range(58)], 1, (196, 198, 198))
    [A.line([(48, 64), (48 + 43 * math.cos(t * .785), 64 + 43 * math.sin(t * .785))], 1.2, (196, 198, 198)) for t in range(8)]; A.rect(100, 4, 101.6, 124, (128, 130, 130)); [A.rect(106, y, 122, y + 2.4, (110, 112, 112)) for y in range(14, 70, 7)]; A.rect(106, 92, 122, 100, (60, 110, 160)); A.ring(0, 0, 128, 128, 3, (216, 216, 210), (1.1, 1.04, .74, .6)); put(28, 18, A.done() * (1 - .12 * streaks(128, 128, 541, 9))[..., None])
    A = Art(128, 128, (150, 155, 156)); A.ring(0, 0, 128, 128, 5, (150, 155, 156), (1.25, 1.12, .7, .55)); panelc(A, 9, 9, 119, 119, (164, 168, 168), False, 2.4); [(A.rect(x, 24, x + 36, 60, (40, 44, 48), r=3), A.rect(x + 2, 26, x + 34, 58, [(214, 218, 218), (176, 182, 184)], r=2), A.rect(x + 6, 31, x + 30, 39, (30, 34, 34)), [A.rect(x + 7.4 + i * 4.4, 32.4, x + 10.6 + i * 4.4, 37.6, (226, 228, 220)) for i in range(5)], A.dot(x + 18, 49, 5, (196, 64, 52))) for x in (22, 70)]; [A.rect(22, y, 106, y + 1.6, (96, 100, 102)) for y in (74, 80, 86)]; A.poly([(64, 92), (76, 112), (52, 112)], (236, 200, 60)); A.poly([(64.6, 97), (60, 106), (64, 105.4), (62.4, 111), (68.4, 102.4), (64.6, 103)], (30, 30, 30)); A.rect(108, 58, 113, 72, (40, 42, 44), r=1); put(24, 22, A.done() * (1 - .1 * streaks(128, 128, 542, 8))[..., None])
    A = Art(128, 128, (92, 90, 86)); A.ring(0, 0, 128, 128, 8, (104, 102, 98), (1.2, 1.1, .8, .66)); A.rect(8, 8, 120, 120, (118, 114, 108)); [A.poly([(12 + i * 13 + (j % 2) * 6.5, 14 + j * 9), (20 + i * 13 + (j % 2) * 6.5, 18 + j * 9), (19 + i * 13 + (j % 2) * 6.5, 20.4 + j * 9), (11 + i * 13 + (j % 2) * 6.5, 16.4 + j * 9)] if (i + j) % 2 else [(12 + i * 13 + (j % 2) * 6.5, 20 + j * 9), (20 + i * 13 + (j % 2) * 6.5, 16 + j * 9), (19 + i * 13 + (j % 2) * 6.5, 13.6 + j * 9), (11 + i * 13 + (j % 2) * 6.5, 17.6 + j * 9)], (150, 146, 138)) for i in range(8) for j in range(11)]; A.rect(8, 8, 120, 16, (.5,) * 3, soft=3, mode="mul"); [A.rect(x, 58, x + 12, 70, (30, 29, 28), r=3) or A.rect(x + 1, 63, x + 11, 65.4, (170, 166, 158)) for x in (16, 100)]; put(28, 22, A.done() * (.94 + .12 * fbm(128, 128, 40, 543))[..., None])
    # вывески: объёмные буквы
    cup = lambda A, x, y, s: (A.oval(x - s * .9, y + s * .55, x + s * .8, y + s * .85, (240, 214, 160)), A.poly([(x - s * .6, y - s * .3), (x + s * .5, y - s * .3), (x + s * .3, y + s * .62), (x - s * .4, y + s * .62)], cyl((250, 232, 196))), A.line([(x + s * .5 + s * .24 * math.sin(t / 3), y + s * .1 - s * .24 * math.cos(t / 3)) for t in range(10)], s * .13, (240, 214, 160)), [A.line([(x + q * s, y - s * .42), (x + q * s + s * .1, y - s * .62), (x + q * s - s * .04, y - s * .84)], s * .09, (240, 214, 160), a=.8) for q in (-.28, .1)])
    cross = lambda A, x, y, s: (A.rect(x - s * .82, y - s * .82, x + s * .82, y + s * .82, (240, 250, 242), r=4), A.rect(x - s * .24, y - s * .62, x + s * .24, y + s * .62, (30, 140, 80)), A.rect(x - s * .62, y - s * .24, x + s * .62, y + s * .24, (30, 140, 80)))
    put(0, 26, sign(384, 96, "ПРОДУКТЫ", (168, 40, 34), (250, 246, 236), 1, True)); put(12, 26, sign(320, 96, "АПТЕКА", (30, 112, 68), (244, 250, 244), 2, icon=cross)); put(22, 26, sign(320, 96, "КАФЕ", (70, 46, 34), (246, 214, 150), 3, icon=cup)); put(0, 29, sign(320, 96, "КНИГИ", (36, 64, 108), (244, 240, 226), 4, True)); put(10, 29, sign(192, 96, "М", (178, 38, 32), (255, 250, 246), 5)); put(16, 29, sign(256, 96, "КИНО", (38, 36, 56), (255, 206, 96), 6)); put(24, 29, sign(256, 96, "БАНК", (28, 62, 56), (236, 228, 196), 7)); save("csign", o)


# ---------- щиты, машины, граффити ----------
def ad_sea(A):
    r = random.Random(1); w, h = 512, 256; A.rect(0, 0, w, 118, [(54, 136, 206), (178, 220, 238)]); c = smooth(.5, .85, fbm(h, w, 150, 1301, 5, 44)) * smooth(118, 60, np.arange(h))[:, None]; A.lay(np.array((250, 252, 253), np.float32), A.up(c) * .85); A.poly([(300, 118), (330, 104), (356, 92), (384, 98), (408, 84), (440, 99), (470, 107), (512, 112), (512, 118)], [(110, 150, 170), (120, 164, 170)]); A.poly([(0, 118), (0, 96), (40, 102), (80, 111), (120, 118)], (96, 142, 156))
    A.rect(0, 117, w, h, [(18, 96, 158), (54, 196, 200)]); [A.line([(x, y), (x + r.uniform(8, 44), y)], .7 + (y - 118) / 60, (226, 248, 250), a=.16 + .2 * r.random()) for y in np.arange(121, 214, 2.6) for x in [r.uniform(-20, w) for _ in range(6)]]
    A.poly([(396, 128), (440, 128), (432, 136), (402, 136)], (244, 246, 246)); A.poly([(418, 126), (418, 80), (442, 122)], [(255, 255, 255), (222, 230, 236)]); A.poly([(414, 126), (414, 88), (400, 122)], (226, 70, 60)); A.line([(396, 139), (440, 139)], 2, (230, 246, 248), a=.6)
    S = [(x, 206 + 10 * math.sin(x / 70 + 1) + 4 * math.sin(x / 21)) for x in range(-8, 521, 8)]; A.poly([(x, y - 9) for x, y in S] + [(520, 260), (-8, 260)], (120, 220, 214), a=.7, soft=3); A.poly([(x, y - 3) for x, y in S] + [(520, 260), (-8, 260)], (250, 253, 252), a=.92, soft=1); A.poly([(x, y + 3) for x, y in S] + [(520, 262), (-8, 262)], [(214, 190, 150), (246, 226, 184)])
    A.oval(206, 240, 352, 252, (.7,) * 3, soft=4, mode="mul")
    for x in (222, 290): A.poly([(x, 236), (x + 40, 228), (x + 58, 206), (x + 62, 208), (x + 44, 233), (x + 4, 241)], [(255, 255, 255), (222, 226, 226)]); A.poly([(x + 6, 232), (x + 38, 226), (x + 54, 206), (x + 57, 207), (x + 41, 230), (x + 7, 236)], (242, 120, 74)); [A.line([(x + q, 236), (x + q + 1, 248)], 2, (214, 214, 210)) for q in (8, 38)]
    A.line([(286, 246), (274, 164)], 3.4, cyl((236, 232, 222)));
    for i in range(8): a = lambda t: (273 + 66 * math.cos(math.pi * (1 + t / 8)) * .98 - 4, 176 + 34 * math.sin(math.pi * (1 + t / 8))); A.poly([(271, 142), a(i), ((a(i)[0] + a(i + 1)[0]) / 2, (a(i)[1] + a(i + 1)[1]) / 2 + 4), a(i + 1)], [(250, 248, 240), (222, 220, 212)] if i % 2 else [(236, 84, 66), (196, 52, 44)])
    T = [(58 + 44 * (t / 12) ** 1.6, 262 - t * 16) for t in range(13)]; [A.line([p, q], 12 - i * .45, cyl(lt((148, 112, 78), 1.06 if i % 2 else .9))) for i, (p, q) in enumerate(zip(T, T[1:]))]; X, Y = T[-1]
    for a in (-2.9, -2.45, -2.0, -1.45, -.95, -.5, -.1, .35, 2.75):
        L = 92 * r.uniform(.85, 1.1); Q = [(X + math.cos(a) * L * t, Y + math.sin(a) * L * t * .8 + 62 * t * t) for t in np.linspace(0, 1, 13)]; g = r.uniform(.75, 1.15); [A.poly([p, (p[0] + s * 9 * (1 - i / 15) + (q[0] - p[0]) * 1.4, p[1] + 21 * (1.1 - i / 13)), q], lt((44, 124, 62), g * (1. if s > 0 else .76))) for i, (p, q) in enumerate(zip(Q, Q[1:])) for s in (-1, 1)]; A.line(Q, 1.8, lt((132, 160, 74), g))
    [A.dot(X + q, Y + 6 + abs(q) * .3, 5.4, ball((120, 80, 46))) for q in (-7, 1, 8)]
def ad_coffee(A):
    r = random.Random(2); w, h = 512, 256; A.rect(0, 0, w, h, [(70, 40, 26), (134, 82, 46)]); [A.dot(r.uniform(0, w), r.uniform(0, 130), r.uniform(9, 26), r.choice(((255, 196, 110), (255, 160, 84), (255, 226, 170))), a=r.uniform(.1, .3), soft=1.6) for _ in range(34)]; A.poly([(0, 150), (w, 142), (w, h), (0, h)], [(150, 94, 56), (92, 54, 32)]); g = A.up(fbm(h, w, 120, 1311, 5, 5)); A.a *= np.where((A.grid()[0] > 150 - A.grid()[1] * 8 / 512), .78 + .44 * g, 1)[..., None]; [A.line([(0, y), (w, y - 8)], 1.6, (40, 22, 14), a=.7) for y in (176, 206, 240)]
    A.oval(212, 186, 452, 254, (.35,) * 3, soft=9, mode="mul"); A.oval(214, 172, 444, 238, (206, 200, 192)); A.oval(214, 168, 444, 234, [(255, 253, 248), (226, 220, 210)]); A.oval(262, 184, 398, 222, (196, 188, 178)); A.oval(268, 186, 392, 219, (232, 226, 216))
    A.line([(396 + 30 * math.sin(t / 5), 134 - 32 * math.cos(t / 5)) for t in range(0, 17)], 13, [(255, 253, 248), (206, 198, 186)], cap=True); B = [(256 + 6 * (1 - math.cos(t / 9 * 1.57)) * 7 + 0, 98 + 106 * math.sin(t / 9 * 1.57)) for t in range(10)]; A.poly([(252, 98)] + B + [(656 - x, y) for x, y in B[::-1]] + [(404, 98)], lambda u, v: np.array((255, 252, 246), np.float32) * (1.0 - .42 * np.abs(u - .3) ** 1.5)[..., None] * (1.02 - .12 * v)[..., None])
    A.oval(252, 68, 404, 128, (250, 247, 240)); A.oval(260, 74, 396, 123, (150, 92, 52)); A.oval(264, 79, 392, 122, [(184, 116, 66), (206, 142, 86)]); m = [(328 + 15 * q * math.sin(t) ** 3 * 2.0, 101 - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * q * .78) for q in (1.35,) for t in np.linspace(0, 6.283, 50)]; A.poly(m, (250, 236, 212), soft=.7); A.poly([(328 + (x - 328) * .6, 100 + (y - 101) * .6) for x, y in m], (190, 124, 72), soft=.7); A.poly([(328 + (x - 328) * .34, 99 + (y - 101) * .34) for x, y in m], (252, 240, 220), soft=.6)
    for x0 in (296, 330, 362): Q = [(x0 + 11 * math.sin(t / 3.2 + x0) * (t / 14), 84 - t * 5.4) for t in range(16)]; A.line(Q, 9, (255, 250, 240), a=.2, soft=5); A.line(Q, 4, (255, 250, 240), a=.2, soft=2.4)
    for i in range(54):
        x, y = (r.uniform(10, 215), r.uniform(182, 250)) if i < 44 else (r.uniform(446, 506), r.uniform(196, 250)); s = r.uniform(8, 11.5) * (.72 + .5 * (y - 180) / 70); a = r.uniform(0, 3.1); c = lt((96, 56, 32), r.uniform(.7, 1.25)); E = [(x + s * math.cos(t) * math.cos(a) - s * .64 * math.sin(t) * math.sin(a), y + s * math.cos(t) * math.sin(a) + s * .64 * math.sin(t) * math.cos(a)) for t in np.linspace(0, 6.283, 20)]; A.oval(x - s, y - s * .2, x + s * 1.2, y + s * .9, (.5,) * 3, soft=2, mode="mul"); A.poly(E, ball(c)); A.line([(x + s * .9 * t * math.cos(a) - s * .12 * math.sin(t * 3.1) * math.sin(a), y + s * .9 * t * math.sin(a) + s * .12 * math.sin(t * 3.1) * math.cos(a)) for t in np.linspace(-1, 1, 9)], 1.5, lt(c, .4))
    A.poly([(70, 60), (92, 44), (150, 52), (164, 76), (160, 168), (74, 172)], lambda u, v: np.array((172, 128, 82), np.float32) * folds(u, 3, 8)[..., None]); A.poly([(74, 62), (94, 50), (148, 57), (160, 74), (118, 84)], (74, 46, 30)); A.rect(92, 102, 144, 148, (238, 226, 200), r=3); A.oval(104, 112, 132, 138, (110, 64, 36)); A.line([(118 + 4 * math.sin(t), 113 + 4 * (t + 3)) for t in np.linspace(-3, 3, 12)], 2, (238, 226, 200))
def ad_city(A):
    r = random.Random(3); w, h = 512, 256; A.rect(0, 0, w, 190, [(18, 20, 52), (196, 96, 108)]); A.rect(0, 120, w, 190, [(120, 60, 100), (250, 160, 110)], a=.5); [A.dot(r.uniform(0, w), r.uniform(0, 90), .8, (240, 240, 255), a=r.uniform(.3, .9)) for _ in range(50)]
    for lay, c, H in ((0, (92, 62, 104), (50, 110)), (1, (38, 34, 66), (36, 120))):
        x = -10
        while x < w:
            W = r.uniform(18, 40); t = r.uniform(*H) * (1.1 if 150 < x < 380 else .7); y = 188 - t; A.rect(x, y, x + W, 190, [c, lt(c, .8)]); k = r.randrange(4); k == 0 and A.line([(x + W / 2, y), (x + W / 2, y - 22)], 1.6, c); k == 1 and A.poly([(x, y), (x + W, y), (x + W * .5, y - 14)], c); k == 2 and A.rect(x + W * .25, y - 8, x + W * .75, y, c)
            if lay: [A.rect(q, z, q + 2.8, z + 3.6, r.choice(((255, 214, 130), (255, 190, 110), (190, 220, 255))), a=r.uniform(.6, 1)) for q in np.arange(x + 4, x + W - 5, 6.4) for z in np.arange(y + 6, 184, 7.4) if r.random() < .5]
            x += W + r.uniform(0, 5)
    q = A.a[int(110 * 3):int(188 * 3)][::-1]; H2 = int(256 * 3) - int(188 * 3); im = q[(np.arange(H2) * q.shape[0] // H2)]; o = (np.sin(np.arange(H2) / 5.) * 7 + np.sin(np.arange(H2) / 2.1) * 3).astype(int); im = np.stack([np.roll(im[i], o[i], 0) for i in range(H2)]); A.a[int(188 * 3):] = im * .62 + np.array((22, 24, 48)) * .5; A.rect(0, 186, w, 190, (28, 24, 44))
    for x, y, R, c in ((92, 56, 46, (255, 120, 96)), (196, 34, 34, (255, 214, 110)), (270, 62, 52, (140, 206, 255)), (372, 40, 44, (255, 150, 210)), (446, 78, 34, (255, 226, 150)), (150, 98, 26, (150, 255, 190))):
        A.dot(x, y, R * 1.1, lt(c, .26), soft=R * .36, mode="add"); A.dot(x, y, 4, (255, 255, 240), soft=2)
        for i in range(34): a = i * .1848 + r.uniform(-.05, .05); L = R * r.uniform(.8, 1.06); Q = [(x + math.cos(a) * L * t, y + math.sin(a) * L * t + 9 * t * t) for t in (.22, .45, .7, 1)]; A.line(Q, .9, c, a=.75); A.dot(*Q[-1], 1.5, lt(c, 1.2))
        A.oval(x - R * .5, 200 + (y % 9), x + R * .5, 236, lt(c, .2), soft=9, mode="add")
    [A.dot(66 + 34 * math.cos(t * .3927), 156 + 34 * math.sin(t * .3927), 2.2, r.choice(((255, 210, 120), (255, 120, 120), (130, 210, 255)))) or A.line([(66, 156), (66 + 34 * math.cos(t * .3927), 156 + 34 * math.sin(t * .3927))], .8, (190, 170, 200), a=.7) for t in range(16)]; [A.line([(66, 156), (66 + e, 190)], 2.4, (60, 50, 84)) for e in (-15, 15)]
    for i in range(46): x = i * 11.6 + r.uniform(-4, 4); s = r.uniform(7, 9.5); y = 240 + r.uniform(-4, 5); A.dot(x, y, s * .62, (14, 13, 24)); A.oval(x - s, y + s * .5, x + s, y + 34, (14, 13, 24)); r.random() < .3 and A.line([(x + s * .6, y + 6), (x + s * 1.2, y - 13)], 3, (14, 13, 24), cap=True)
    for x, y, c in ((330, 196, (226, 66, 66)), (346, 186, (250, 196, 70)), (360, 200, (80, 150, 220)), (166, 204, (120, 196, 110)), (178, 192, (232, 110, 160))): A.line([(x, y + 10), (346 if x > 250 else 172, 244)], .8, (200, 200, 210), a=.7); A.oval(x - 8, y - 10, x + 8, y + 10, ball(c, .7))
def ad_house(A):
    r = random.Random(4); w, h = 512, 256; A.rect(0, 0, w, 150, [(92, 160, 222), (206, 230, 242)]); A.lay(np.array((252, 253, 253), np.float32), A.up(smooth(.52, .84, fbm(h, w, 140, 1331, 5, 50)) * smooth(130, 70, np.arange(h))[:, None]) * .85); [A.dot(x, 138 - 12 * math.sin(x * .7) - r.uniform(0, 18), r.uniform(14, 26), lt((70, 118, 72), r.uniform(.8, 1.15)), soft=1) for x in range(-10, 530, 9)]
    A.rect(0, 142, w, h, [(120, 176, 74), (74, 138, 46)]); [A.poly([(256 + (x - 256) * .5, 142), (256 + (x + 22 - 256) * .5, 142), (256 + (x + 22 - 256) * 1.9, h), (256 + (x - 256) * 1.9, h)], (255, 255, 200), a=.09) for x in range(-300, 800, 44)]
    def tree(x, y, s, birch=0):
        A.oval(x - s * .6, y - 4, x + s * .9, y + 6, (.6,) * 3, soft=4, mode="mul"); A.poly([(x - s * .06, y), (x + s * .06, y), (x + s * .03, y - s), (x - s * .03, y - s)], cyl((228, 226, 218) if birch else (110, 80, 56))); birch and [A.rect(x - s * .05, y - s * q, x + s * .01, y - s * q + 2, (50, 48, 46)) for q in (.12, .25, .4, .5)]
        for i in range(120): a, q = r.uniform(0, 6.283), r.random() ** .5; u, v = x + math.cos(a) * q * s * .52, y - s * 1.12 + math.sin(a) * q * s * .62; k = .62 + .5 * (1 - (v - (y - s * 1.75)) / (s * 1.25)) + .1 * (u < x); A.dot(u, v, s * r.uniform(.07, .14), lt((104, 156, 64) if birch else (70, 126, 54), k * r.uniform(.85, 1.1)))
    tree(56, 168, 84); tree(464, 170, 92, 1); tree(404, 156, 60)
    wl, rf = (240, 234, 222), (118, 66, 52); A.rect(150, 176, 384, 186, (.6,) * 3, soft=5, mode="mul"); A.rect(160, 104, 266, 178, [lt(wl, 1.02), lt(wl, .9)]); A.rect(266, 118, 372, 178, [(166, 118, 78), (138, 94, 60)]); [A.rect(x, 118, x + 1.2, 178, (110, 74, 48)) for x in range(272, 372, 7)]; A.poly([(160, 105), (213, 58), (266, 105)], [lt(wl, 1.04), wl]); A.poly([(146, 110), (213, 48), (280, 110), (273, 114), (213, 59), (153, 114)], [lt(rf, 1.3), rf]); A.poly([(236, 74), (366, 74), (388, 120), (276, 120)], [lt(rf, 1.15), lt(rf, .86)]); [A.line([(236 + i * 6, 80 + i * 7), (368 + i * 3, 80 + i * 7)], .8, lt(rf, .66)) for i in range(6)]; A.rect(322, 54, 338, 82, cyl((150, 86, 66))); A.rect(319, 51, 341, 56, (190, 184, 176)); A.rect(266, 119, 380, 128, (.6,) * 3, soft=3, mode="mul")
    def win(x, y, a, b, n=2): A.rect(x - 2.5, y - 2.5, x + a + 2.5, y + b + 2.5, (250, 249, 245)); A.rect(x, y, x + a, y + b, [(120, 160, 190), (70, 88, 100)]); A.poly([(x, y + b), (x + a * .5, y), (x + a * .8, y), (x + a * .3, y + b)], (255, 255, 255), a=.18); [A.rect(x + a * i / n - 1, y, x + a * i / n + 1, y + b, (250, 249, 245)) for i in range(1, n)]
    win(176, 118, 30, 34); win(220, 118, 30, 34); win(203, 78, 20, 18); win(282, 128, 40, 48, 3); A.rect(336, 126, 358, 178, (84, 56, 40)); A.rect(340, 131, 354, 152, (150, 176, 190)); A.dot(354, 156, 1.6, (220, 200, 140)); [A.dot(x, 176 - r.uniform(0, 7), r.uniform(4, 7), lt(r.choice(((82, 134, 58), (96, 150, 66))), r.uniform(.8, 1.15))) for x in range(158, 330, 4)]; [A.dot(r.uniform(160, 326), r.uniform(166, 178), 1.7, r.choice(((236, 90, 110), (250, 210, 90), (246, 244, 240)))) for _ in range(50)]; A.poly([(334, 180), (360, 180), (420, 258), (300, 258)], [(222, 206, 176), (196, 178, 148)]); [A.line([(334 - i * 5, 184 + i * 12), (362 + i * 8.6, 184 + i * 12)], 1.2, (150, 134, 110), a=.7) for i in range(6)]
    [(A.rect(x, 192, x + 5, 216, cyl((246, 246, 242))), A.poly([(x, 192), (x + 5, 192), (x + 2.5, 188)], (250, 250, 248))) for x in range(4, 296, 11)]; [A.rect(0, y, 298, y + 3, (238, 238, 232)) for y in (197, 207)]
def carpart(kind):
    A = Art(256, 128, (205, 205, 205)); body = (208, 209, 211); dk = (24, 26, 29)
    def plate_(x, y): A.rect(x - 38, y - 9, x + 38, y + 9, (40, 42, 44), r=2); A.rect(x - 36, y - 7.4, x + 36, y + 7.4, [(244, 245, 244), (214, 216, 216)], r=1); [A.rect(x - 30 + i * 8.4, y - 4, x - 25 + i * 8.4, y + 4, (44, 46, 50)) for i in (0, 1, 2, 3, 5, 6)]
    if kind == 0:
        A.rect(0, 0, 256, 128, [(226, 227, 229), (164, 166, 169)]); A.rect(0, 13, 256, 14.6, (70, 72, 76)); A.rect(0, 14.6, 256, 17, (240, 241, 242)); A.poly([(66, 24), (190, 24), (180, 64), (76, 64)], (196, 199, 203)); A.poly([(69, 27), (187, 27), (178, 61.5), (78, 61.5)], dk); [A.rect(74 + i, 31 + i * 6, 182 - i, 33.4 + i * 6, [(170, 174, 178), (84, 88, 92)]) for i in range(5)]; A.dot(128, 44, 7, ball((190, 194, 198)))
        for s in (0, 1):
            X = (lambda x: 256 - x) if s else (lambda x: x); Q = lambda P: [(X(x), y) for x, y in P]; A.poly(Q([(5, 28), (60, 24), (70, 44), (62, 57), (12, 54)]), (28, 30, 34)); A.poly(Q([(7.4, 30), (58.6, 26.4), (67.4, 44), (60.6, 54.6), (13.6, 51.8)]), [(196, 206, 214), (104, 116, 126)]); [(A.dot(X(x), 41, 9.4, (46, 52, 58)), A.dot(X(x), 41, 7.8, ball((232, 240, 246), .6)), A.dot(X(x) - 2, 38.4, 2.4, (255, 255, 255))) for x in (24, 45)]; A.line(Q([(9, 31.6), (58, 28)]), 1.8, (250, 252, 255)); A.poly(Q([(60, 45), (67, 44), (60.6, 54), (56, 53)]), (240, 150, 50)); A.poly(Q([(14, 84), (54, 82), (60, 104), (20, 104)]), dk); A.dot(X(36), 93, 7.6, (150, 154, 158)); A.dot(X(36), 93, 6, ball((226, 230, 232), .6))
        A.poly([(74, 82), (182, 82), (190, 106), (66, 106)], dk); [A.line([(74, y), (182, y)], 1, (66, 70, 74)) for y in (88, 94, 100)]; A.rect(0, 68, 256, 69.6, (120, 122, 126)); A.rect(0, 69.6, 256, 72, (236, 237, 238)); plate_(128, 78); A.rect(0, 111, 256, 128, [(46, 48, 51), (20, 21, 23)])
    elif kind == 1:
        A.rect(0, 0, 256, 128, [(222, 223, 225), (168, 170, 173)]); A.rect(0, 9, 256, 10.6, (74, 76, 80)); A.rect(0, 10.6, 256, 12.6, (240, 241, 242)); [A.line([(x, 10), (x + e, 74)], 1.4, (90, 92, 96)) for x, e in ((60, 6), (196, -6))]
        for s in (0, 1):
            X = (lambda x: 256 - x) if s else (lambda x: x); Q = lambda P: [(X(x), y) for x, y in P]; A.poly(Q([(3, 20), (70, 24), (72, 40), (54, 56), (6, 58)]), (40, 12, 12)); A.poly(Q([(5, 22), (68, 26), (69.6, 39), (53, 54), (8, 56)]), [(206, 34, 30), (122, 14, 14)]); A.line(Q([(9, 27), (64, 30), (64.6, 37), (50, 48.6), (12, 50)]), 2.4, (255, 110, 90)); A.poly(Q([(12, 34), (42, 35.6), (38, 44), (13, 45)]), [(244, 238, 230), (200, 190, 184)]); A.poly(Q([(44, 36), (58, 36.6), (48, 45), (41, 44)]), (244, 150, 50)); A.rect(min(X(12), X(44)), 88, max(X(12), X(44)), 93, (190, 30, 26)); A.oval(min(X(40), X(66)), 109, max(X(40), X(66)), 121, cyl((196, 200, 204))); A.oval(min(X(43), X(63)), 111, max(X(43), X(63)), 119, (12, 12, 13))
        A.rect(84, 26, 172, 58, (.82,) * 3, r=4, mode="mul"); A.rect(98, 24, 158, 28, [(230, 232, 234), (140, 144, 148)], r=1.4); plate_(128, 44); A.rect(0, 74, 256, 75.8, (76, 78, 82)); A.rect(0, 75.8, 256, 78.4, (240, 241, 242)); A.poly([(0, 100), (256, 100), (256, 128), (0, 128)], [(52, 54, 57), (24, 25, 27)]); A.poly([(84, 104), (172, 104), (166, 128), (90, 128)], (16, 17, 19)); [A.rect(x, 105, x + 1.6, 128, (62, 65, 69)) for x in (100, 114, 128, 142, 156)]
    elif kind == 2:
        A.rect(0, 0, 256, 128, (14, 14, 16))
        for x in (64, 192):
            A.dot(x, 64, 61, (24, 24, 26)); A.dot(x, 64, 58, (40, 40, 43)); [A.line([(x + q * math.cos(t / 9), 64 + q * math.sin(t / 9)) for t in range(58)], .9, (62, 62, 66), a=.7) for q in (55, 49, 46)]; A.dot(x, 64, 43.6, (120, 124, 128)); A.dot(x, 64, 41.6, (30, 31, 34)); A.dot(x, 64, 31, (84, 88, 92)); A.dot(x, 64, 29, (56, 59, 63))
            for a in range(5):
                a = a * 1.2566 - 1.5708
                for d in (-.17, .17): A.poly([(x + 9 * math.cos(a + d * 2.6), 64 + 9 * math.sin(a + d * 2.6)), (x + 41 * math.cos(a + d - .09), 64 + 41 * math.sin(a + d - .09)), (x + 41 * math.cos(a + d + .09), 64 + 41 * math.sin(a + d + .09)), (x + 9 * math.cos(a + d * 2.6 + .3), 64 + 9 * math.sin(a + d * 2.6 + .3))], [(222, 225, 228), (150, 154, 158)])
            A.line([(x + 41.4 * math.cos(t / 9), 64 + 41.4 * math.sin(t / 9)) for t in range(58)], 3, [(232, 234, 236), (130, 134, 138)]); A.dot(x, 64, 12, ball((196, 200, 204))); A.dot(x, 64, 6, (90, 94, 98)); [A.dot(x + 9 * math.cos(q * 1.2566), 64 + 9 * math.sin(q * 1.2566), 1.5, (50, 52, 56)) for q in range(5)]
    else:
        A.rect(0, 0, 256, 128, (22, 24, 27)); R = shift(street(168, 296, 33, .5, 1., 5), 20, 20, 3)[:128, :256]; I = Art(256, 128, (40, 44, 50)); [(I.rect(x, 26, x + 28, 56, cyl((66, 68, 72)), r=6), I.rect(x - 8, 54, x + 38, 128, cyl((58, 60, 64)), r=8)) for x in (40, 150)]; I.line([(6, 100), (46, 74)], 7, (30, 31, 34)); g = I.done() * .7 + (R - 26) * .44; m = Art(256, 128, (0, 0, 0)); [m.poly(q, (1, 1, 1)) for q in ([(9, 120), (9, 60), (44, 9), (122, 9), (122, 120)], [(134, 120), (134, 9), (247, 9), (247, 120)])]; k = m.a; A.a = A.a * (1 - k) + A.up(g) * k; [A.line(q + q[:1], 1.6, (190, 194, 198)) for q in ([(8, 121), (8, 59), (43, 8), (123, 8), (123, 121)], [(133, 121), (133, 8), (248, 8), (248, 121)])]; A.rect(0, 122, 256, 128, [(200, 203, 206), (120, 124, 128)])
    return A.done()
def graffiti(t, seed, fill, line, back, face="impact.ttf"):
    """граффити: буквы внахлёст, заливка с переходом, толстый контур, объём, блики, подтёки. Кладётся на серую стену"""
    w, h, S = 256, 128, 3; r = random.Random(seed); wall = np.ones((h, w, 3)) * 198. * (1 + .06 * (fbm(h, w, 60, 800 + seed) - .5) + .03 * soft(h, w, 1.4, 810 + seed))[..., None]; A = Art(w, h); A.a[:] = A.up(wall); L = Image.new("L", (w * S, h * S)); F = ImageFont.truetype("C:/Windows/Fonts/" + face, 84 * S) if os.path.exists("C:/Windows/Fonts/" + face) else font(84 * S); W = [F.getlength(c) * .92 for c in t]; k = min(1.25, (w - 84) * S / sum(W)); x = (w * S - sum(W) * k) / 2 - 5 * S; Ls = []
    for i, c in enumerate(t):
        g = Image.new("L", (w * S, h * S)); b = F.getbbox(c); q = Image.new("L", (int(b[2] + 20), int(b[3] - b[1] + 20))); ImageDraw.Draw(q).text((10, 10 - b[1]), c, font=F, fill=255); q = q.resize((int(q.width * k * 1.12), int(78 * S * r.uniform(.94, 1.08)))).rotate(r.uniform(-9, 9), expand=True, resample=Image.BICUBIC); g.paste(q, (int(x), int((h * S - q.height) / 2 + r.uniform(-7, 7) * S)), q); g = np.asarray(g, float) / 255; yy, xx = np.mgrid[0:h * S, 0:w * S]; dy = 4 * S * np.sin(xx / (26. * S) + seed); dx = 5 * S * np.sin(yy / (30. * S) + i); Ls.append(g[np.clip(yy + dy, 0, h * S - 1).astype(int), np.clip(xx + dx, 0, w * S - 1).astype(int)]); x += W[i] * k
    grow = lambda m, q: np.asarray(Image.fromarray(np.uint8(np.clip(m, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(q * S * .6)), float) / 255 > .13
    fine = lambda m: np.asarray(Image.fromarray(np.uint8(m * 255)).filter(ImageFilter.GaussianBlur(1.2)), float) / 255; al = np.max(Ls, 0); [A.dot(r.uniform(30, w - 30), h / 2 + r.uniform(-26, 26), r.uniform(20, 34), back, a=.9, soft=.5) for _ in range(16)]; [A.dot(r.uniform(16, w - 16), r.uniform(8, h - 8), r.uniform(8, 22), back, a=.16, soft=7) for _ in range(10)]
    o = grow(al, 7); [A.lay(np.array(lt(line, .8), np.float32), fine(np.roll(np.roll(o, i * S, 0), int(i * .8 * S), 1))) for i in (5, 4, 3, 2, 1)]; A.lay(np.array((248, 248, 244), np.float32), fine(grow(al, 8.6)))
    yy = np.linspace(0, 1, h * S)[:, None, None]; G = np.array(fill[0]) * (1 - smooth(.25, .7, yy)) + np.array(fill[1]) * smooth(.25, .7, yy); G = G * np.ones((1, w * S, 1)); B = Art(w, h, S=S); B.a[:] = G; [B.dot(r.uniform(10, w - 10), r.uniform(60, 112), r.uniform(2, 7), lt(fill[1], 1.35), a=.8) for _ in range(34)]; [B.line([(x, 20), (x + 26, 60)], 3, lt(fill[0], 1.25), a=.5) for x in range(0, w, 23)]
    for m in Ls: A.lay(np.array(line, np.float32), fine(grow(m, 5))); A.lay(B.a, fine(m > .5)); e = (m > .5) & ~np.roll(np.roll(m > .5, 4 * S // 2, 0), 4 * S // 2, 1); e2 = np.roll(np.roll(e, 2 * S, 0), 2 * S, 1) & (m > .5); A.lay(np.array((255, 255, 255), np.float32), fine(e2) * .85)
    for _ in range(9): x = r.uniform(40, w - 40); L = r.uniform(8, 26); A.line([(x, h * .72), (x, h * .8 + L * .7)], r.uniform(1, 2), r.choice((line, fill[1])), a=.85, cap=True)
    [(A.poly([(x + q * s * math.cos(a), y + q * s * math.sin(a)) for a, q in zip(np.arange(8) * .785, (1, .22) * 4)], (255, 255, 255))) for x, y, s in ((r.uniform(40, 90), r.uniform(20, 34), 9), (r.uniform(150, 215), r.uniform(18, 32), 7))]; g = A.done(); return g * (1 + .04 * soft(h, w, 1.5, 820 + seed) - .08 * (fbm(h, w, 30, 830 + seed) - .5))[..., None]
def bills():
    o, put = sheet()
    for i, f in enumerate((ad_sea, ad_coffee, ad_city, ad_house)):
        A = Art(512, 256); f(A); [A.rect(x, 0, x + .8, 256, (0, 0, 0), a=.1) for x in (128, 256, 384)]; A.ring(0, 0, 512, 256, 4, (236, 236, 232), (1, .98, .92, .88)); a = A.done(); put(i % 2 * 16, i // 2 * 8, a * (1 + .03 * (fbm(256, 512, 120, 720 + i) - .5) - .03 * streaks(256, 512, 730 + i, 12, .2, .6))[..., None])
    for i in range(4): put(i * 8, 16, carpart(i))
    for i, q in enumerate((("РИТМ", ((250, 214, 70), (236, 90, 60)), (22, 26, 58), (90, 180, 210)), ("ЭХО", ((120, 226, 220), (40, 90, 200)), (24, 20, 40), (240, 130, 160)), ("КУБ", ((236, 238, 240), (120, 126, 136)), (18, 18, 20), (206, 50, 50)), ("СВЕТ", ((190, 236, 90), (40, 150, 90)), (30, 26, 60), (250, 190, 80)))): put(i * 8, 20, graffiti(q[0], 40 + i, *q[1:]))
    # электрощит
    A = Art(256, 256, (176, 178, 172)); c = (186, 188, 180); A.rect(0, 0, 256, 256, [lt(c, 1.06), lt(c, .88)]); A.ring(0, 0, 256, 256, 8, c, (1.2, 1.08, .8, .66)); A.rect(126.6, 8, 129.4, 248, (40, 42, 42)); [panelc(A, x, 16, x + 104, 240, c, False, 2.6) for x in (16, 136)]; [A.rect(x + 14, y, x + 90, y + 3, (70, 72, 70)) or A.rect(x + 14, y + 3, x + 90, y + 4.6, lt(c, 1.2)) for x in (16, 136) for y in (30, 38, 46, 208, 216, 224)]; A.poly([(68, 74), (112, 150), (24, 150)], (28, 28, 28)); A.poly([(68, 82), (105, 146), (31, 146)], (244, 200, 40)); A.poly([(72, 94), (56, 124), (67, 122), (60, 142), (82, 114), (70, 116), (78, 95)], (28, 28, 28)); A.rect(26, 160, 110, 188, (244, 200, 40)); A.text(68, 169, "ОПАСНО", 14, (28, 28, 28)); A.rect(40, 179, 96, 181.4, (28, 28, 28)); handle(A, 144, 110, 146); A.rect(156, 76, 224, 116, (236, 236, 230)); [A.rect(162, 82 + i * 7, 162 + (50 if i % 2 else 36), 85 + i * 7, (90, 94, 98)) for i in range(4)]; [A.rect(q, y, q + 5, y + 18, cyl((120, 122, 118))) for q in (9, 242) for y in (36, 200)]; g = A.done(); g = mix(g, (138, 96, 62), .3 * streaks(256, 256, 840, 9, .1, .35)); put(0, 24, g * (1 - .08 * streaks(256, 256, 841, 14))[..., None])
    # расписание
    r = random.Random(61); A = Art(256, 256, (240, 240, 235)); A.ring(0, 0, 256, 256, 7, (150, 154, 158), (1.25, 1.1, .8, .65)); A.rect(12, 12, 244, 46, (36, 74, 122)); A.text(128, 29, "РАСПИСАНИЕ", 20, (246, 248, 250))
    for j in range(11): y = 50 + j * 17.6; A.rect(12, y, 244, y + 17.6, (226, 231, 236) if j % 2 else (242, 243, 240)); A.rect(16, y + 2.6, 40, y + 15, r.choice(((190, 56, 48), (40, 120, 84), (50, 90, 150))), r=2); A.text(28, y + 8.6, str(r.randint(2, 98)), 10, (255, 255, 255)); A.rect(48, y + 6, 48 + r.uniform(34, 64), y + 11, (96, 102, 110)); [A.text(136 + q * 37, y + 8.8, f"{(6 + j + q * 3) % 24}:{r.randrange(0, 60, 5):02}", 11, (56, 60, 66)) for q in range(3)]
    A.poly([(150, 7), (249, 7), (249, 90)], (255, 255, 255), a=.12, soft=4); put(8, 24, A.done())
    # карта города
    r = random.Random(62); A = Art(256, 256, (232, 228, 216)); X = [0, 34, 70, 104, 146, 184, 220, 256]; Y = [0, 40, 74, 112, 150, 186, 222, 256]; f = lambda x, y: (x + 7 * math.sin(y / 60.), y + 9 * math.sin(x / 70. + .6))
    for i in range(7):
        for j in range(7):
            c = r.choice(((214, 206, 192), (222, 214, 200), (206, 200, 190), (214, 206, 192), (178, 206, 150))); q = 3; A.poly([f(X[i] + q, Y[j] + q), f(X[i + 1] - q, Y[j] + q), f(X[i + 1] - q, Y[j + 1] - q), f(X[i] + q, Y[j + 1] - q)], c)
            if c[1] > c[0]: [A.dot(*f(r.uniform(X[i] + 6, X[i + 1] - 6), r.uniform(Y[j] + 6, Y[j + 1] - 6)), 2.6, (130, 172, 106)) for _ in range(12)]
            else: [A.rect(u, v, u + r.uniform(6, 11), v + r.uniform(5, 10), lt(c, .88)) for u, v in [f(r.uniform(X[i] + 5, X[i + 1] - 14), r.uniform(Y[j] + 5, Y[j + 1] - 13)) for _ in range(4)]]
    R = [(196, -10), (186, 50), (150, 104), (156, 150), (200, 196), (206, 266)]; T = np.linspace(0, 5, 60); R = [tuple(np.array([np.interp(t + e, range(6), [p[a] for p in R]) for e in (-.4, -.2, 0, .2, .4)]).mean() for a in (0, 1)) for t in T]; A.line(R, 27, (150, 184, 206)); A.line(R, 23, (140, 190, 222)); [A.line([f(0, y), f(128, y), f(256, y)], 6, (250, 250, 246)) or A.line([f(0, y), f(128, y), f(256, y)], 3.4, (250, 214, 120)) for y in (74, 186)]; A.line([f(70, 0), f(70, 128), f(70, 256)], 6, (250, 250, 246)); A.line([f(70, 0), f(70, 128), f(70, 256)], 3.4, (250, 214, 120))
    for c, L in (((206, 50, 44), [(-6, 128), (60, 122), (118, 96), (196, 100), (262, 60)]), ((40, 110, 190), [(110, -6), (118, 96), (112, 170), (60, 262)]), ((50, 150, 90), [(262, 214), (190, 216), (112, 170), (30, 176), (-6, 200)])): A.line(L, 4.4, c); [(A.dot(x, y, 5.4, (255, 255, 255)), A.dot(x, y, 3.4, c)) for x, y in L[1:-1]]
    A.rect(0, 0, 256, 32, (36, 74, 122)); A.text(128, 18, "КАРТА ГОРОДА", 16, (246, 248, 250)); A.oval(76, 150, 100, 156, (.6,) * 3, soft=2, mode="mul"); A.poly([(76, 128), (100, 128), (88, 153)], (214, 40, 40)); A.dot(88, 124, 13, (214, 40, 40)); A.dot(88, 124, 5, (255, 255, 255)); A.ring(0, 0, 256, 256, 6, (150, 154, 158), (1.25, 1.1, .8, .65)); A.poly([(130, 0), (256, 0), (256, 120)], (255, 255, 255), a=.1, soft=4); put(16, 24, A.done())
    # афиша концерта: скрипка в луче света
    A = Art(256, 256, (24, 34, 52)); A.rect(0, 0, 256, 256, [(20, 40, 66), (112, 34, 48)]); A.poly([(150, -10), (196, -10), (244, 200), (20, 200)], (255, 214, 140), a=.3, soft=12); A.dot(128, 104, 74, (236, 164, 72)); A.dot(128, 104, 74, [(250, 200, 100), (222, 120, 60)], a=.8); q = (120, 48, 26); V = lambda x, y: (128 + (x * .84 - y * -.54) * .92, 104 + (-x * .54 + y * .84) * .92)
    B = [(0, -52), (15, -50), (26, -40), (27, -26), (18, -13), (15, -2), (22, 8), (33, 22), (35, 40), (26, 55), (0, 61)]; B = [tuple(np.array([np.interp(t + e, range(11), [p[a] for p in B]) for e in (-.3, 0, .3)]).mean() for a in (0, 1)) for t in np.linspace(0, 10, 50)]; B = B + [(-x, y) for x, y in B[::-1]]; A.poly([(x + 5, y + 6) for x, y in (V(*p) for p in B)], (30, 14, 12), a=.5, soft=3); A.poly([V(*p) for p in B], (62, 22, 14)); A.poly([V(x * .92, y * .955) for x, y in B], ball((196, 92, 42), .6)); A.poly([V(-4.6, 6), V(4.6, 6), V(3.2, -98), V(-3.2, -98)], (26, 18, 16)); A.poly([V(-6, -96), V(6, -96), V(4, -112), V(-4, -112)], (100, 42, 24)); [A.line([V(-9, -100 - i * 5), V(9, -100 - i * 5)], 2.4, (30, 20, 18)) for i in (0, 1)]; A.poly([V(-7, 34), V(7, 34), V(4, 58), V(-4, 58)], (26, 18, 16)); A.line([V(-10, 22), V(10, 22)], 3, (230, 190, 130)); [A.line([V(e, 36), V(e * .6, -96)], .7, (244, 236, 220)) for e in (-3.4, -1.2, 1.2, 3.4)]; [A.line([V(s * (13 + 2.4 * math.sin(t * 1.5)), 14 + t * 7) for t in np.linspace(-1.6, 1.6, 9)], 2, (40, 16, 12)) for s in (-1, 1)]; A.line([(40, 60), (214, 172)], 3, (70, 34, 22)); A.line([(42, 66), (210, 174)], 1.4, (240, 232, 214))
    A.text(128, 204, "КОНЦЕРТ", 36, (250, 236, 208)); A.rect(24, 224, 232, 225.6, (236, 164, 72)); A.text(128, 236, "БОЛЬШОЙ ЗАЛ   19:00", 13, (240, 214, 170)); A.ring(0, 0, 256, 256, 6, (38, 40, 44), (1.8, 1.4, .8, .6)); A.poly([(0, 0), (90, 0), (0, 130)], (255, 255, 255), a=.07, soft=3); put(24, 24, A.done()); save("cbill", o)


# ---------- земля ----------
def asphalt(h, w, seed, c=(104, 105, 108), hair=5):
    """асфальт: мягкие камешки, крупные пятна тона, волосяные трещины. Повторяется в обе стороны"""
    v = .92 + .07 * (fbm(h, w, 230, seed, 4) - .5) + .035 * soft(h, w, 1.2, seed + 1) + .03 * soft(h, w, 2, seed + 2) + .07 * smooth(.38, .62, soft(h, w, 1.2, seed + 4)) - .06 * smooth(.4, .62, soft(h, w, 1.4, seed + 5)); return col(v, c) * (1 - .3 * cracks(h, w, seed + 3, hair, 130, .9, .16))[..., None]
def paint(a, m, seed, c=(216, 216, 210), wear=.5):
    """разметка: краска облезла пятнами до асфальта, больше там, где катят колёса"""
    h, w = m.shape; f = fbm(h, w, 34, seed, 4, 22) * .6 + fbm(h, w, 8, seed + 1, 3) * .4; k = m * (1 - smooth(.0, .07, f - (.92 - wear * .5))) * (.8 + .2 * smooth(.2, .6, fbm(h, w, 60, seed + 2))); t = 1 + .05 * soft(h, w, 1.4, seed + 3) - .1 * smooth(.45, .85, fbm(h, w, 90, seed + 4)); return a * (1 - k[..., None]) + np.array(c, float) * t[..., None] * k[..., None]
def scars(a, seed, pat=(), seal=3, skid=()):
    """заплаты, трещины, залитые битумом, следы торможения. Приглушены: лист повторяется каждые 32 стада"""
    h, w = a.shape[:2]; A = Art(w, h, S=2); A.a[:] = A.up(a); r = random.Random(seed)
    for x, y, W, H, k in pat:
        Q = [(x + r.uniform(-3, 3), y + r.uniform(-2, 2)), (x + W + r.uniform(-3, 3), y + r.uniform(-2, 2)), (x + W + r.uniform(-3, 3), y + H + r.uniform(-2, 2)), (x + r.uniform(-3, 3), y + H + r.uniform(-2, 2))]; A.poly(Q, (k,) * 3, soft=.8, mode="mul"); A.line(Q + Q[:1], 3, (.88,) * 3, soft=1.3, mode="mul")
    for x, y, L, d in skid: [A.poly([(x, y + e), (x + L, y + d + e), (x + L, y + d + e + 9), (x, y + e + 9)], lambda u, v: 1 - (.24 * np.sin(np.pi * np.clip(u, 0, 1)) ** .7 * (.75 + .25 * np.sin(v * 19)))[..., None] * np.ones(3, np.float32), soft=1.4, mode="mul") for e in (0, 92)]
    for _ in range(seal):
        x, y, t0 = r.uniform(30, w - 280), r.uniform(40, h - 40), r.uniform(-.5, .5); t = t0; Q = [(x, y)]
        for _ in range(r.randint(20, 34)): t = t * .7 + t0 * .3 + r.uniform(-.75, .75); x += 7.5 * math.cos(t); y = min(h - 14, max(14, y + 7.5 * math.sin(t))); Q.append((x, y))
        u, v = Q[int(len(Q) * r.uniform(.3, .7))]; t0 = r.uniform(.6, 1.3) * (1 if v < h / 2 else -1); t = t0; F = [(u, v)]
        for _ in range(r.randint(7, 14)): t = t * .7 + t0 * .3 + r.uniform(-.7, .7); u += 6.5 * math.cos(t); v = min(h - 10, max(10, v + 6.5 * math.sin(t))); F.append((u, v))
        for E in (Q, F): A.line(E, 5, (.92,) * 3, soft=1.6, mode="mul", cap=True); A.line(E, 2.2, (.76,) * 3, soft=.7, mode="mul", cap=True); A.line([(e, f - .8) for e, f in E], .8, (12, 12, 13), a=.5, soft=.5, mode="add")
    return A.done()
def ground0():
    W, h = N, 12 * P; yy = (np.arange(h)[:, None] + .5) / P; x = (np.arange(W)[None] + .5) / P
    def lane(seed, solid, pat, skid):
        a = scars(asphalt(h, W, seed), seed + 60, pat, 2, skid); tr = np.exp(-((yy - 3.6) / 1.15) ** 2) + np.exp(-((yy - 8.4) / 1.15) ** 2); a *= (1 - .085 * tr * (.7 + .6 * noise(h, W, 128, seed + 5)))[..., None]; oil = np.exp(-((yy - 6) / .7) ** 2) * smooth(.4, .85, fbm(h, W, 150, seed + 6, 4, 40)); a *= (1 - .17 * oil)[..., None]
        e = lambda t: np.clip(t * P + .5, 0, 1)
        m = e(yy - 10.9) * e(11.3 - yy) if solid else np.maximum(e(.3 - yy), e(yy - 11.7)) * e(x % 16) * e(7 - x % 16); a = paint(a, np.broadcast_to(m, (h, W)), seed + 7, wear=.44)
        if solid: g = np.broadcast_to(smooth(11.3, 11.95, yy), (h, W)); a *= (1 - .26 * g)[..., None]; a = mix(a, (104, 92, 72), .34 * g * smooth(.4, .8, fbm(h, W, 70, seed + 9, 4, 14)))
        return a
    b = asphalt(8 * P, W, 1041, hair=6); save("cground0", np.concatenate([lane(1001, False, ((150, 60, 170, 92, .94), (640, 206, 118, 104, .97)), ((330, 62, 270, 14),)), lane(1021, True, ((420, 40, 210, 70, .95), (820, 186, 96, 100, .97)), ((110, 96, 250, 12),)), b]))
def slabs_(h, W, ny, nx, off, seed, c, joint, hue=.02, sp=.035, w=1.3, grit=.05, moss=0., S=3):
    """плиты со скруглённым краем: свой тон и оттенок у каждой, крошка, швы (с мхом)"""
    t, b, l, r, j, i = cellgrid(h, W, ny, nx, off, S); R = rs(seed); d = np.minimum(np.minimum(t, b), np.minimum(l, r)) + .5 * big(soft(h, W, 3, seed + 1), S); v = .9 + R.normal(0, sp, (ny, nx))[j, i] + .07 * (1 - smooth(w, w + 2.4, np.minimum(t, l))) - .09 * (1 - smooth(w, w + 2.8, np.minimum(b, r))); q = R.normal(0, hue, (ny, nx))[j, i]; g = shrink(1 - smooth(w - .5, w + .5, d), S); a = shrink(col(v, c) * (1 + np.stack([q, 0 * q, -q * 1.3], -1)), S)
    a *= (1 + grit * .5 * soft(h, W, 1.2, seed + 2) + grit * smooth(.35, .6, soft(h, W, 1.4, seed + 3)) - grit * smooth(.35, .6, soft(h, W, 1.5, seed + 4)) + .05 * (fbm(h, W, 170, seed + 5, 4) - .5) - .07 * smooth(.6, .85, fbm(h, W, 120, seed + 6)))[..., None]; J = np.ones((h, W, 3)) * joint
    if moss: J = mix(J, (84, 100, 50), moss * smooth(.6, .85, fbm(h, W, 70, seed + 7, 4)))
    return mix(a, J, g * .85)
def ground1():
    W = N; a = slabs_(8 * P, W, 8, 32, 0, 1101, (172, 168, 160), (96, 93, 86), .012, .028, 1.3, .045, .5); b = slabs_(8 * P, W, 4, 8, .5, 1111, (188, 180, 168), (100, 95, 88), .016, .036, 1.2, .06)
    c = slabs_(6 * P, W, 1, 4, 0, 1121, (164, 162, 156), (86, 86, 82), .008, .018, 2.2, .035); c *= (1 - .42 * cracks(6 * P, W, 1125, 3, 150, 1))[..., None]
    h = 8 * P; x = (np.arange(W)[None] + .5) / P; e = lambda t: np.clip(t * P + .5, 0, 1); z = asphalt(h, W, 1131, hair=3); z = paint(z, np.broadcast_to(e(x % 3.2) * e(1.6 - x % 3.2), (h, W)), 1135, (222, 222, 216), .42); z *= (1 - .05 * smooth(.4, .9, fbm(h, W, 240, 1139, 3)))[..., None]
    k = slabs_(2 * P, W, 1, 8, 0, 1141, (176, 174, 168), (84, 84, 80), .007, .02, 1.2, .055); k[2:7] *= 1.07; k[-9:] *= .93; save("cground1", np.concatenate([a, b, c, z, k]))
def ground2():
    W, h = N, 16 * P; r = random.Random(3)
    # газон: травинки слоями от тёмных к светлым, сухие места, клевер, редкие цветы
    tone, dry = .5 + .7 * (fbm(h, W, 200, 1201, 4) - .5), smooth(.68, 1., fbm(h, W, 130, 1205, 4)); base = np.stack([50 + 22 * tone, 62 + 18 * tone, 24 + 8 * tone], -1); dry = dry * .7 * np.sin(np.pi * (np.arange(h)[:, None] + .5) / h) ** .5; base = mix(base, (88, 80, 46), dry * .7); im = Image.fromarray(np.uint8(np.repeat(np.repeat(base, 2, 0), 2, 1))); d = ImageDraw.Draw(im); M = 46000
    for i in range(M):
        x, y = r.random() * W, r.random() * h; a, b = tone[int(y), int(x)], dry[int(y), int(x)]
        if r.random() < b * .25: continue
        k = (.62 + .5 * i / M) * (.78 + .44 * a) * r.uniform(.85, 1.15); c = (138, 136, 70) if r.random() < .05 + b * .5 else r.choice(((104, 124, 48), (92, 118, 44), (118, 134, 58), (84, 110, 46))); L = r.uniform(5, 12); g = r.gauss(0, .8); X1, Y1 = L * 1.8 * math.sin(g), L * 1.8 * math.cos(g); c = tuple(int(q * k) for q in c)
        for ox in (0, W, -W) if x < 14 or x > W - 14 else (0,):
            for oy in (0, h) if y < 16 else (0,): X, Y = (x + ox) * 2, (y + oy) * 2; d.polygon([(X - 1.7, Y - .4 * math.sin(g)), (X + 1.7, Y + .4 * math.sin(g)), (X + X1, Y - Y1)], fill=c)
    A = Art(W, h, S=2); A.a[:] = np.asarray(im, np.float32)
    for _ in range(9): cx, cy = r.uniform(40, W - 40), r.uniform(30, h - 30); [[A.dot(x + 2.3 * math.cos(q), y + 2.3 * math.sin(q), 2.1, lt((86, 116, 50), r.uniform(.8, 1.12)), a=.6) for q in (0, 2.1, 4.2)] for x, y in ((r.gauss(cx, 17), r.gauss(cy, 12)) for _ in range(26)) if 6 < x < W - 6 and 6 < y < h - 6]
    [A.dot(x, y, 1.9, (206, 178, 52), a=.9) or A.dot(x, y - .4, 1, (232, 208, 96)) for x, y in ((r.uniform(6, W - 6), r.uniform(6, h - 6)) for _ in range(24))]; [A.dot(x, y, 1.6, (214, 214, 202), a=.9) for x, y in ((r.uniform(6, W - 6), r.uniform(6, h - 6)) for _ in range(12))]; a = A.done()
    # грунт: комья со светом сбоку, камешки, травинки
    h2 = 8 * P; z = 9 * fbm(h2, W, 90, 1211, 5) + 1.4 * soft(h2, W, 5, 1212) + .8 * soft(h2, W, 2.4, 1213); v = .86 + .16 * (fbm(h2, W, 150, 1214, 4) - .5) + relief(z, .05) + .03 * soft(h2, W, 1.3, 1215); b = col(v, (138, 118, 92)); b = mix(b, (112, 88, 58), .22 * smooth(.5, .85, fbm(h2, W, 200, 1216))) * (1 - .24 * cracks(h2, W, 1217, 7, 120, .9))[..., None]; A = Art(W, h2, S=2); A.a[:] = A.up(b)
    for _ in range(230): x, y, s = r.uniform(8, W - 8), r.uniform(8, h2 - 8), 1.5 + 4 * r.random() ** 3.2; A.oval(x - s, y - s * .3, x + s * 1.5, y + s * 1.1, (.68,) * 3, soft=.9, mode="mul"); A.oval(x - s, y - s * .8, x + s, y + s * .8, ball(lt(r.choice(((150, 140, 126), (134, 126, 116), (160, 146, 122))), r.uniform(.8, 1.05)), .6))
    for _ in range(20): x, y = r.uniform(12, W - 12), r.uniform(16, h2 - 6); [A.poly([(x + q - .9, y), (x + q + .9, y), (x + q * 2.2, y - r.uniform(5, 10))], lt((104, 118, 54), r.uniform(.7, 1.05))) for q in (-4, -2, 0, 2, 4)]
    b = A.done()
    # резиновая крошка площадок: ровная, цвет даёт оттенок
    h3 = 4 * P; c = col(.9 + .03 * (fbm(h3, W, 190, 1221, 3) - .5) + .035 * soft(h3, W, 1.2, 1222) + .05 * smooth(.3, .55, soft(h3, W, 1.7, 1223)) - .05 * smooth(.3, .55, soft(h3, W, 1.6, 1224)), (226, 224, 220))
    # песок: рябь от ветра, целое число волн по высоте
    y = np.arange(h3)[:, None] / h3; w = fbm(h3, W, 256, 1231, 3, 64) * 1.6 + fbm(h3, W, 90, 1233, 2, 42) * .35; s = np.sin(6.283 * (7 * y + w)); e = col(.9 + .013 * s * smooth(.3, .8, fbm(h3, W, 150, 1234, 3)) + .06 * (fbm(h3, W, 120, 1235, 5) - .5) + .04 * soft(h3, W, 1.3, 1232) + .04 * smooth(.35, .6, soft(h3, W, 1.4, 1236)) - .05 * smooth(.42, .62, soft(h3, W, 1.5, 1237)) + relief(soft(h3, W, 7, 1238), .06), (206, 184, 142)); save("cground2", np.concatenate([a, b, c, e]))


ALL = {"cwall0": wall0, "cwall1": wall1, "cglass": glass, "cwin": wins, "csign": signs, "cbill": bills, "cground0": ground0, "cground1": ground1, "cground2": ground2}
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL: t = time.time(); ALL[n](); print("   секунд", round(time.time() - t, 1))
