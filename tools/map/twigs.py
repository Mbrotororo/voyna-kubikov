"""Картинка листвы: настоящие ветки, трава и папоротник, смоделированные и снятые в Blender. blender -b -P twigs.py -> leaves.png (1024 x 1024, 16 клеток)
Клетка: корень внизу посередине, ветка растёт вверх. Порядок клеток в kit.CELLS."""
import bpy, math, sys, os, random
import numpy as np
from mathutils import Vector as V, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); R = random.Random(11); U = R.uniform
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


class B:
    """копилка граней: точки, грани и цвет на вершину"""
    def __init__(s): s.v, s.f, s.c = [], [], []
    def quad(s, a, b, c, d, col, col2=None): n = len(s.v); s.v += [a, b, c, d]; s.f.append((n, n + 1, n + 2, n + 3)); col2 = col2 or col; s.c += [col, col, col2, col2]


def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def shade(c, k): return tuple(min(1, x * k) for x in c)
def rgb(*c): return tuple((x / 255) ** 2.2 for x in c)


def stick(o, a, b, w0, w1, col):
    """веточка: две скрещенные полоски"""
    d = (b - a); d = d.normalized() if d.length else V((0, 1, 0)); s = d.cross(V((0, 0, 1))); s = s.normalized() if s.length > .01 else V((1, 0, 0)); n = d.cross(s)
    for q in (s, n): o.quad(a - q * w0, a + q * w0, b + q * w1, b - q * w1, col)


def needle(o, p, d, l, w, c0, c1):
    s = d.cross(V((U(-.4, .4), U(-.4, .4), 1))).normalized() * w; e = p + d * l + V((0, 0, -l * .08)); o.quad(p - s, p + s, e + s * .35, e - s * .35, c0, c1)


def shoot(o, a, d, L, nl, cols, wood, w=.006, step=.0085, curl=0.):
    """побег хвойного: иголки по кругу, к концу короче и светлее"""
    n = max(3, int(L / step)); p = a.copy()
    for i in range(n):
        f = i / n; d2 = (d + V((0, 0, curl * f))).normalized(); q = p + d2 * (L / n); s = d2.cross(V((0, 0, 1))).normalized(); up = s.cross(d2)
        if i % 3 == 0 or i == n - 1: stick(o, p, q + d2 * step * 2, w * (1 - f * .7), w * (1 - f * .75), wood)
        for k in range(5):
            a_ = U(-1.9, 1.9) if k else U(-3.1, 3.1); side = s * math.sin(a_) + up * math.cos(a_) * .55; dd = (d2 * U(.55, .95) + side).normalized(); t = R.random()
            needle(o, p, dd, nl * U(.7, 1.1) * (1 - .45 * f ** 3), nl * .052, shade(mix(cols[0], cols[1], t * .5), .75), mix(cols[0], cols[1], min(1, t * .6 + f * .55)))
        p = q
    return p


WHITE = (rgb(150, 164, 172), rgb(240, 244, 250))


def bough(o, cols, wood, W=.43, H=.93, tiers=17, nl=.05, droop=.1, snow=0):
    """еловая лапа: главный побег, боковые, на боковых ещё короткие"""
    root = V((0, .02, 0)); shoot(o, root, V((0, 1, 0)), H, nl * 1.05, cols, wood, .011)
    for i in range(tiers):
        f = (i + .3) / tiers; y = .03 + f * H * .95
        for sg in (-1, 1):
            L = (W * (1 - f) ** .72 + .035) * U(.86, 1.06); a = U(.78, .98) - f * .2; d = V((math.sin(a) * sg, math.cos(a), U(-.12, .1))); p = V((0, y + U(-.01, .01), 0)); shoot(o, p, d, L, nl, WHITE if snow and R.random() < .5 else cols, wood, .006, curl=-droop)
            m = int(L / .075)
            for j in range(1, m):
                g = j / m
                for s2 in (-1, 1):
                    if R.random() < .82: b = a * sg + s2 * U(.55, .8); shoot(o, p + d * L * g, V((math.sin(b), math.cos(b), U(-.25, .15))), (L * (1 - g) * .5 + .02) * U(.7, 1.1), nl * .92, WHITE if snow and R.random() < .62 else cols, wood, .004)
    if snow:
        for i in range(snow):
            f = R.random() ** .85; w = W * (1 - f) ** .72; x = U(-w, w); y = .05 + f * H * .92 + abs(x) * .5; r = U(.016, .044)
            if y < 1.0: blob(o, V((x, y, U(.035, .06))), r * U(.5, 1.), r * .42, r * .25, rgb(214, 224, 236))


def blob(o, c, rx, ry, rz, col):
    P = []; n, m = 9, 5
    for i in range(m + 1):
        t = math.pi * i / m; P.append([c + V((math.sin(t) * math.cos(6.283 * j / n) * rx * U(.9, 1.1), math.sin(t) * math.sin(6.283 * j / n) * ry * U(.9, 1.1), math.cos(t) * rz)) for j in range(n)])
    for i in range(m):
        for j in range(n): k = (j + 1) % n; o.quad(P[i][j], P[i][k], P[i + 1][k], P[i + 1][j], col)


def leaf(o, p, d, up, L, W, prof, col, fold=.25, curl=.3):
    """лист из двух половинок со сгибом по жилке"""
    d = d.normalized(); s = d.cross(up); s = s.normalized() if s.length > .01 else V((1, 0, 0)); n = s.cross(d); m = len(prof); last = None
    for i, w in enumerate(prof):
        f = i / (m - 1); c = p + d * L * f - n * curl * L * f * f; a = c + s * w * W + n * fold * w * W; b = c - s * w * W + n * fold * w * W; k = .82 + .3 * f
        if last: o.quad(last[0], last[1], c, a, shade(col, k)); o.quad(last[1], last[2], b, c, shade(col, k * .9))
        last = (a, c, b)
    stick(o, p - d * L * .18, p + d * L * .1, .0022, .0018, shade(col, .7))


OAK = (.06, .5, .34, .78, .5, 1., .62, .9, .45, .05); BIR = (.05, .72, 1., .86, .6, .34, .04); BUS = (.05, .6, 1., .95, .6, .05)


def spray(o, n, L, W, prof, cols, wood, spread=.44, hub=(0, .5), arms=9, layers=3):
    """лиственная ветка: сучки во все стороны, листья на них в несколько слоёв, нижние темнее"""
    c = V((hub[0], hub[1], -.12)); tips = []
    for i in range(arms):
        a = 6.283 * i / arms + U(-.3, .3); l = spread * U(.62, 1.); p = c.copy(); d = V((math.cos(a), math.sin(a), U(0, .5)))
        for k in range(5): q = p + d.normalized() * l / 5; stick(o, p, q, .009 * (1 - k * .16), .009 * (1 - k * .18), wood); tips.append((q, d.copy(), (k + 1) / 5)); d += V((U(-.35, .35), U(-.35, .35), U(-.1, .15))); p = q
    for lay in range(layers):
        for i in range(n):
            q, d, f = R.choice(tips); p = q + V((U(-.07, .07), U(-.07, .07), (lay - layers + 1) * .06 + U(0, .05))); dd = (d.normalized() * .7 + V((U(-1, 1), U(-1, 1), U(-.5, .4)))).normalized(); t = R.random()
            if (p + dd * L - V((0, .5, 0))).to_2d().length > .487: continue
            leaf(o, p, dd, V((U(-.5, .5), U(-.5, .5), 1)), L * U(.7, 1.15), W * U(.8, 1.1), prof, shade(mix(cols[0], cols[1], t), (.5, .78, 1.)[lay + 3 - layers]), U(.1, .4), U(.1, .5))


def tuft(o):
    cols = (rgb(46, 62, 40), rgb(104, 118, 70)); wood = rgb(96, 70, 50)
    for lay in range(2):
        for i in range(17):
            a = i * 2.4 + lay; l = U(.14, .3); e = V((math.cos(a) * l, .5 + math.sin(a) * l, U(-.1, .1) + lay * .06)); stick(o, V((0, .5, -.05)), e, .009, .005, wood)
            for k in range(64): b = a + R.gauss(0, 1.); g = U(.35, 1.); p = V((0, .5, 0)).lerp(e, g); d = V((math.cos(b), math.sin(b), U(-.2, .7))).normalized(); t = R.random(); needle(o, p, d, U(.12, .185), .0032, shade(cols[0], .6 + lay * .25), shade(mix(cols[0], cols[1], t), .72 + lay * .3))


def palm(o):
    c0, c1 = rgb(74, 92, 48), rgb(140, 146, 82)
    for i in range(70):
        f = i / 70; y = .02 + f * .84; L = .45 * math.sin(math.pi * (.13 + .84 * f)) ** .75 + .03
        for sg in (-1, 1): a = sg * (1.2 - .72 * f + U(-.07, .07)); leaf(o, V((0, y, 0)), V((math.sin(a), math.cos(a), U(-.1, .2))), V((sg * .5, 0, 1)), L * U(.84, 1.04), .0085, (.6, 1, 1, .8, .5, .05), mix(c0, c1, R.random()), .5, .22)
    stick(o, V((0, 0, 0)), V((0, .9, 0)), .016, .004, rgb(142, 134, 84))


def fern(o):
    c0, c1 = rgb(58, 76, 38), rgb(116, 128, 66)
    for q in sorted(range(13), key=lambda q: -abs(q - 6)):
        a = (q - 6) * .22 + U(-.05, .05); L = U(.66, .96) * (1 - abs(q - 6) * .05); p = V((0, .01, -abs(q - 6) * .03)); n = 34; base = mix(c0, c1, R.random())
        for i in range(n):
            f = i / n; b = a + (q - 6) * .16 * f * f; d = V((math.sin(b), math.cos(b), .25 - .7 * f)); nx = p + d.normalized() * L / n; stick(o, p, nx, .0045 * (1 - f * .7), .0045 * (1 - f * .72), rgb(112, 104, 62))
            for sg in (-1, 1): leaf(o, p, V((math.sin(b + sg * 1.15), math.cos(b + sg * 1.15), -.1)), V((0, 0, 1)), .125 * math.sin(math.pi * (.12 + .85 * f)) + .012, .0125, (.6, 1, .85, .6, .05), shade(base, U(.75, 1.1)), .2, .25)
            p = nx


def blades(o, n, h0, h1, spread, c0, c1, w=.0085, seeds=0, lean=.5):
    """пучок травы: каждая травинка сужается и гнётся, у высокой колоски"""
    for i in range(n):
        x = max(-.4, min(.4, R.gauss(0, spread))); L = U(h0, h1) * (1 - abs(x) * .7); a = x * lean * 1.6 + U(-.28, .28); p = V((x, 0, U(-.12, .12))); t = R.random(); col = mix(c0, c1, t ** 1.4); m = 7; ww = w * U(.7, 1.2); b = a; z = p.z
        for k in range(m):
            f = k / m; b2 = b + a * .16 + (.05 if a > 0 else -.05); q = p + V((math.sin(b), math.cos(b), 0)) * L / m; s = V((math.cos(b), -math.sin(b), 0)); wa, wb = ww * (1 - f ** 2.2), ww * (1 - ((k + 1) / m) ** 2.2); o.quad(p - s * wa, p + s * wa, q + s * wb, q - s * wb, shade(col, .42 + .75 * f), shade(col, .42 + .75 * (k + 1) / m)); p = q; b = b2
        if i < seeds:
            for k in range(26): f = k / 26; d = V((math.sin(b + (-1) ** k * .5), math.cos(b + (-1) ** k * .5), .1)); needle(o, p + V((math.sin(b), math.cos(b), 0)) * f * .12, d, .03 * (1 - f * .5), .0042, rgb(150, 128, 82), rgb(190, 168, 116))


def litter(o):
    """опавшие листья и ветки: ложится на землю"""
    P = (rgb(122, 92, 52), rgb(96, 70, 44), rgb(148, 118, 62), rgb(84, 66, 46), rgb(104, 98, 52))
    for i in range(150):
        a = U(0, 6.283); r = .45 * R.random() ** .7; p = V((math.cos(a) * r, .5 + math.sin(a) * r, U(0, .05))); b = U(0, 6.283); leaf(o, p, V((math.cos(b), math.sin(b), U(-.1, .2))), V((U(-.6, .6), U(-.6, .6), 1)), U(.05, .085), U(.014, .024), R.choice((OAK, BIR)), shade(R.choice(P), U(.7, 1.1)), U(0, .5), U(-.3, .5))
    for i in range(9): a = U(0, 6.283); r = U(0, .3); p = V((math.cos(a) * r, .5 + math.sin(a) * r, .03)); b = U(0, 6.283); stick(o, p, p + V((math.cos(b), math.sin(b), 0)) * U(.08, .2), .006, .003, rgb(82, 66, 52))


def ivy(o):
    """плющ и мох на стену: свисает сверху вниз"""
    c = (rgb(52, 70, 38), rgb(98, 110, 58))
    for i in range(16):
        p = V((U(-.4, .4), 1., 0)); L = U(.35, .95)
        for k in range(int(L / .03)):
            q = p + V((U(-.02, .02), -.03, 0)); stick(o, p, q, .003, .003, rgb(84, 70, 50)); p = q
            for _ in range(2): a = U(0, 6.283); leaf(o, p, V((math.cos(a), math.sin(a) - .5, .2)), V((U(-.4, .4), U(-.2, .4), 1)), U(.04, .062), U(.017, .024), (.3, 1, .8, .9, .4, .05), shade(mix(*c, R.random()), U(.7, 1.1)))


FIR = (rgb(38, 54, 38), rgb(92, 106, 64)); BARK = rgb(88, 70, 54)
CELL = [lambda o: bough(o, FIR, BARK), lambda o: bough(o, (rgb(40, 54, 42), rgb(84, 98, 70)), BARK, snow=120),
        lambda o: spray(o, 105, .092, .034, BIR, (rgb(92, 106, 48), rgb(148, 146, 76)), rgb(106, 90, 76)), lambda o: spray(o, 85, .13, .036, OAK, (rgb(62, 78, 36), rgb(112, 118, 58)), rgb(86, 70, 54)),
        tuft, palm, fern, lambda o: blades(o, 190, .34, .93, .15, rgb(74, 90, 42), rgb(150, 146, 82), seeds=16),
        lambda o: bough(o, (rgb(34, 48, 36), rgb(78, 92, 58)), BARK, W=.36, tiers=13, nl=.058, droop=.4), lambda o: spray(o, 120, .078, .027, BUS, (rgb(70, 86, 42), rgb(122, 126, 66)), rgb(92, 76, 58), hub=(0, .42), arms=11),
        lambda o: blades(o, 120, .5, .97, .17, rgb(104, 100, 54), rgb(182, 160, 104), .0062, 60, .65), lambda o: blades(o, 170, .25, .8, .16, rgb(134, 112, 68), rgb(200, 176, 124), .0072, 20, .8),
        litter, ivy, lambda o: blades(o, 60, .6, .98, .13, rgb(78, 92, 48), rgb(134, 138, 80), .0125, 24, .35), lambda o: blades(o, 230, .2, .62, .2, rgb(66, 84, 38), rgb(132, 134, 70), .0078, 0, .9)]
o = [B() for _ in CELL]
only = os.environ.get("CELL")
for i, f in enumerate(CELL):
    if only and str(i) not in only.split(","): continue
    f(o[i])
m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; vc = m.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "c"; m.node_tree.links.new(vc.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .75; b.inputs["Specular IOR Level"].default_value = .15
for i, q in enumerate(o):
    if not q.v: continue
    q.f = [f for f in q.f if all(abs(q.v[j].x) < .488 and .0 <= q.v[j].y + .006 < .99 for j in f)]  # что вылезло за клетку, срезать
    me = bpy.data.meshes.new("c"); ox, oy = i % 4, 3 - i // 4; me.from_pydata([(p.x + ox + .5, p.y + oy, p.z) for p in q.v], [], q.f); c = me.color_attributes.new("c", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.concatenate([np.array(q.c, np.float32), np.ones((len(q.c), 1), np.float32)], 1).ravel()); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new("c", me))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
s = bpy.data.lights.new("s", "SUN"); s.energy = 2.6; s.angle = .3; so = bpy.data.objects.new("s", s); so.rotation_euler = (math.radians(-32), math.radians(-18), 0); sc.collection.objects.link(so)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 4; co = bpy.data.objects.new("c", c); co.location = (2, 2, 5); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 2048; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; tmp = HERE + "/_out/twigs.png"; os.makedirs(HERE + "/_out", exist_ok=True); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(tmp); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "STRAIGHT"; a = np.array(im.pixels[:], np.float32).reshape(2048, 2048, 4)[::-1]
rgb_ = a[..., :3] * a[..., 3:]; al = a[..., 3]; D = lambda x: x.reshape(1024, 2, 1024, 2, *x.shape[2:]).mean((1, 3)); rgb_, al = D(rgb_), D(al)
# вокруг листьев продлить их цвет, иначе по краям будет тёмная кайма
w_ = al.copy(); acc = rgb_.copy()
for r in (1, 1, 2, 2, 4, 4, 8):
    s_, t_ = acc.copy(), w_.copy()
    for dy, dx in ((r, 0), (-r, 0), (0, r), (0, -r)): s_ += np.roll(acc, (dy, dx), (0, 1)) * .6; t_ += np.roll(w_, (dy, dx), (0, 1)) * .6
    fill = w_ < .35; acc[fill] = (s_ / np.maximum(t_, 1e-5)[..., None] * np.minimum(t_, 1)[..., None])[fill]; w_[fill] = np.minimum(t_, 1)[fill]
col = np.where(w_[..., None] > 1e-4, acc / np.maximum(w_, 1e-4)[..., None], .25)
al = np.clip((al - .12) * 1.7, 0, 1); e = 2
for i in range(5): al[max(0, i * 256 - e):i * 256 + e] = 0; al[:, max(0, i * 256 - e):i * 256 + e] = 0
out = bpy.data.images.new("o", 1024, 1024, alpha=True, float_buffer=False); out.colorspace_settings.name = "Non-Color"; out.pixels = np.concatenate([np.clip(col, 0, 1), al[..., None]], -1)[::-1].ravel().tolist(); out.filepath_raw = HERE + "/leaves.png"; out.file_format = "PNG"; out.save()
print("листва", [len(q.f) for q in o])
