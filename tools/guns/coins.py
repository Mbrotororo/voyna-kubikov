# Наборы жетонов для магазина: горсть, мешочек, патронный ящик, деревянный ящик, сейф. Общие приёмы, сами наборы ниже: N задаёт coins1..coins5.py
import random
RZ = lambda d: M.Rotation(math.radians(d), 4, "Z")
TAGS = {"bare": [], "brass": []}
def oval(k, n, w=.2, h=.33): return [(math.copysign(abs(math.cos(2 * pi * i / n)) ** .62, math.cos(2 * pi * i / n)) * w * k, math.copysign(abs(math.sin(2 * pi * i / n)) ** .8, math.sin(2 * pi * i / n)) * h * k) for i in range(n)]
def tag(m, p="bare", n=14, low=False):
    """Жетон: овал с бортиком, строчки, дырка. m ставит его на место, лицом вверх."""
    TAGS[p].append((m, n, low))
def flush():
    PAL["bare"] = ((150, 154, 160), .3, 1, (228, 230, 234), .7); PAL["brass"] = ((196, 146, 62), .3, 1, (250, 220, 150), .7)
    A = [(m, p, n, low) for p, L in TAGS.items() for m, n, low in L]; A.sort(key=lambda q: round(q[0].translation.z, 1)); k = max(1, math.ceil(len(A) / 100))
    for c in range(k):
        g = "heap%d" % (c + 1); part = A[c * len(A) // k:(c + 1) * len(A) // k]
        for p in ("bare", "brass"):
            bm = bmesh.new()
            for m, q, n, low in part:
                if q != p: continue
                prof = [(.93, 0), (1, .014), (1, .04), (.94, .052)] + ([] if low else [(.85, .052), (.81, .036)])
                R = [[bm.verts.new(m @ V((x, y, z))) for x, y in oval(e, n)] for e, z in prof]
                for a, b in zip(R, R[1:]):
                    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
                bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
            if not bm.verts: bm.free(); continue
            me = bpy.data.meshes.new(g); bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); [setattr(f, "smooth", True) for f in bm.faces]; bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(40)); me.materials.append(mat(p))
            o = bpy.data.objects.new(g + "_t", me); bpy.context.scene.collection.objects.link(o); PARTS.setdefault(g, []).append(o)
        for kind in ("gun", "hole"): # строчки и дырка: плоские, лицом туда же, куда жетон
            me = bpy.data.meshes.new(g); vs, fs = [], []
            for m, q, n, low in part:
                if low: continue
                L = [[(-.12, .1 - e * .085, .046), (-.12 + w, .1 - e * .085, .046), (-.12 + w, .136 - e * .085, .046), (-.12, .136 - e * .085, .046)] for e, w in enumerate((.2, .24, .15, .2))] if kind == "gun" else [[(.04 * math.cos(pi * i / 4), .25 + .04 * math.sin(pi * i / 4), .056) for i in range(8)]]
                for F in L: fs.append(range(len(vs), len(vs) + len(F))); vs += [m @ V(v) for v in F]
            if not vs: continue
            me.from_pydata(vs, [], [list(f) for f in fs]); me.materials.append(mat(kind)); o = bpy.data.objects.new(g + "_f", me); bpy.context.scene.collection.objects.link(o); PARTS[g].append(o)
def put(x, y, z, yaw, tx=0, ty=0): return M.Translation(V((x, y, z))) @ RX(tx) @ RY(ty) @ RZ(yaw)
def pile(cx, cy, z0, rx, ry, H, n, seed, tilt=24, gold=.16, base=True, flat=1.8, square=False):
    """Горка жетонов: сверху подробные, под ними тёмное наполнение."""
    r = random.Random(seed)
    if base:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1); bmesh.ops.transform(bm, matrix=M.Translation(V((cx, cy, z0))) @ M.Diagonal((rx * .9, ry * .9, H * .74, 1)), verts=bm.verts)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z0 - .05], context="VERTS"); done(bm, "body", "steel", 0)
    for i in range(n):
        u = math.sqrt((i + .5) / n); a = i * 2.39996 + r.uniform(-.3, .3); x, y = math.cos(a) * u, math.sin(a) * u
        if square: k = max(abs(x), abs(y), 1e-6); s = math.hypot(x, y) / k; x, y = x * min(s, 1.16), y * min(s, 1.16)
        d = min(1, math.hypot(x, y)); z = z0 + H * (1 - d ** flat); sl = math.degrees(math.atan(H / max(rx, ry) * flat * d ** (flat - 1)))
        t = math.degrees(math.atan2(y, x)); m = M.Translation(V((cx + x * rx, cy + y * ry, z + r.uniform(0, .05)))) @ RZ(t) @ RY(min(sl, 42) + r.uniform(-tilt, tilt)) @ RX(r.uniform(-tilt, tilt)) @ RZ(r.uniform(0, 360))
        tag(m, "brass" if r.random() < gold else "bare", 12)
def fallen(L, seed=3):
    r = random.Random(seed)
    for x, y in L: tag(put(x, y, .003, r.uniform(0, 360), r.uniform(-3, 3), r.uniform(-3, 3)), "brass" if r.random() < .25 else "bare", 14)
def chain(P, r=.016): tube("body", "bare", crv(P, False, n=5) if False else P, r, 6)
def wave(a, b, z, k=.12, n=16, h=0): a, b = V((*a, z)), V((*b, z)); d = (b - a).normalized(); s = V((-d.y, d.x, 0)); return [a.lerp(b, i / n) + s * math.sin(i / n * 7) * k + V((0, 0, math.sin(i / n * pi) * h)) for i in range(n + 1)]
def turn(p, prof, n=40, wob=0, k=9, seed=1, x0=0, y0=0, sx=1, sy=1, g="body"):
    """Тело вращения вокруг вертикали, wob складки ткани."""
    r = random.Random(seed); ph = [r.uniform(0, 6) for _ in range(4)]; bm = bmesh.new(); R = []
    for z, q in prof:
        w = wob * min(1, max(0, z) / .8 + .2); ring = []
        for i in range(n):
            a = 2 * pi * i / n; f = 1 + w * (math.sin(a * k + ph[0] + z * 1.2) * .5 + math.sin(a * (k * 2 + 1) + ph[1]) * .25 + math.sin(a * 3 + ph[2] + z * 2) * .4); ring.append(bm.verts.new((x0 + math.cos(a) * q * f * sx, y0 + math.sin(a) * q * f * sy, z)))
        R.append(ring)
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return done(bm, g, p, 0, 1, 50)
def stack(x, y, z, n, p="bare", yaw=0):
    """Ровная стопка жетонов."""
    m = M.Translation(V((x, y, z))) @ RZ(yaw)
    for i in range(n - 1): tag(m @ M.Translation(V((math.sin(i * 2.1) * .012, math.cos(i * 1.7) * .012, i * .056))) @ RZ(math.sin(i * 3.3) * 4), p, 10, True)
    tag(m @ M.Translation(V((0, 0, (n - 1) * .056))), p, 14)

def set1():
    b = "body"; pile(0, 0, 0, .95, .9, .46, 46, 5); fallen([(-1.15, -.35), (1.1, -.5), (.45, -1.1), (-.5, -1.15), (1.05, .55), (-1.0, .7)])
    chain([(-1.5, -.8, .02), (-1.2, -.95, .02), (-.85, -.75, .03), (-.6, -.55, .2), (-.35, -.45, .36), (0, -.38, .45), (.35, -.45, .4), (.6, -.7, .22), (.85, -.95, .06), (1.25, -1.0, .02), (1.5, -.75, .02), (1.42, -.45, .02)])
def set2():
    b = "body"; PAL["canvas"] = ((118, 112, 78), .95, 0, (160, 152, 112), .5); PAL["canvasd"] = ((84, 80, 54), .95, 0, (124, 118, 84), .4); PAL["rope"] = ((170, 148, 104), .95, 0, (206, 186, 142), .5)
    turn("canvas", [(0, .74), (.06, .98), (.2, 1.12), (.55, 1.24), (.95, 1.2), (1.25, 1.06), (1.42, .95), (1.5, .94), (1.62, 1.04), (1.78, 1.14), (1.84, 1.12), (1.82, 1.05), (1.7, .98), (1.55, .9)], 60, .05, 11)
    turn("rope", [(1.44, .98), (1.47, 1.03), (1.51, 1.03), (1.54, .98)], 44, .03, 11); [tube(b, "rope", [(s * .1, -.98, 1.49), (s * .2, -1.12, 1.44), (s * .28, -1.2, 1.24), (s * .22, -1.26, 1.0)], .032, 8) for s in (-1, 1)]; [ball(b, "rope", (s * .22, -1.27, .97), .065, 10) for s in (-1, 1)]; ball(b, "rope", (0, -1.03, 1.49), .085, 12, (1.3, .8, .9))
    # нашивка с тиснёным жетоном
    box(b, "canvasd", (0, -1.215, .66), (.92, .05, .72), RX(-2), .02, 2); [box(b, "rope", (x, -1.247, .66), (.02, .01, .66), RX(-2), 0) for x in (-.42, .42)]; [box(b, "rope", (0, -1.247 + (z - .66) * .03, z), (.86, .01, .02), RX(-2), 0) for z in (.35, .97)]
    tag(M.Translation(V((0, -1.24, .66))) @ RX(88) @ RZ(0), "brass", 18)
    pile(0, 0, 1.6, .66, .66, .5, 44, 9, 18); fallen([(-1.2, -1.15), (-.75, -1.5), (.35, -1.62), (.95, -1.35), (1.45, -.95), (-1.55, -.6), (1.6, -.3)], 7); tag(put(.55, -1.42, .03, 40, 10, 14), "bare", 16)
def crate_heap(w, l, z, H, n, seed, tilt=26): pile(0, 0, z, w, l, H, n, seed, tilt, square=True, flat=2.4)
def set3():
    b = "body"; W, L, H, t = .82, 1.5, 1.75, .045
    box(b, "olive", (0, 0, .05), (W * 2, L * 2, .1), None, .03, 2)
    for s in (-1, 1): box(b, "olive", (s * (W - t / 2), 0, H / 2), (t, L * 2, H), None, .012, 2); box(b, "olive", (0, s * (L - t / 2), H / 2), (W * 2, t, H), None, .012, 2)
    # продавленные рёбра, кромка, рамка на боках
    for s in (-1, 1):
        for z in (.35, 1.12): box(b, "olive", (s * W, 0, z), (.06, L * 1.7, .05), None, .022, 2)
        for y in (-L * .85, L * .85): box(b, "olive", (s * W, y, .735), (.06, .05, .82), None, .022, 2)
        box(b, "olived", (s * (W + .012), 0, H - .07), (.05, L * 2.03, .12), None, .015, 2); box(b, "olived", (0, s * (L + .012), H - .07), (W * 2.05, .05, .12), None, .015, 2)
        [box(b, "yellow", (s * (W + .002), -.42 + i * .28, .82), (.006, .16, .05 if i % 2 else .09), None, 0) for i in range(4)]
    # крышка откинута назад, ручка, замок
    K = M.Translation(V((0, L + .06, H - .02))) @ RX(-108)
    def lid(p, c, s, bv=.015): o = box(b, p, c, s, None, bv, 2); o.data.transform(K)
    lid("olive", (0, -L, .03), (W * 2.08, L * 2.06, .06), .02); [lid("olive", (s * W * 1.02, -L, -.06), (.05, L * 2.06, .18)) for s in (-1, 1)]; [lid("olive", (0, -L + s * L * 1.02, -.06), (W * 2.08, .05, .18)) for s in (-1, 1)]; [lid("rubber", (s * W * .93, -L, -.02), (.08, L * 1.9, .05)) for s in (-1, 1)]
    o = tube(b, "steel", [(0, -L * 1.5, .08), (0, -L * 1.42, .2), (0, -L, .24), (0, -L * .58, .2), (0, -L * .5, .08)], .035, 10); o.data.transform(K)
    cyl(b, "steel", (-W * .8, L + .06, H - .03), (W * .8, L + .06, H - .03), .05, n=14); box(b, "steel", (0, -L - .05, H - .35), (.36, .05, .5), None, .015, 2); tube(b, "steel", [(-.16, -L - .09, H - .12), (-.16, -L - .13, H - .5), (.16, -L - .13, H - .5), (.16, -L - .09, H - .12)], .028, 8)
    crate_heap(W * .62, L * .78, H - .08, .5, 64, 21, 18); fallen([(-1.35, -.9), (-1.2, .3), (1.35, -.6), (1.3, .75), (.1, -2.1), (-.6, -1.95), (.7, -1.95)], 11); chain([(.5, -1.0, H + .04), (.75, -1.1, H + .06), (.9, -1.15, H - .06), (.93, -1.2, H - .5), (.98, -1.25, H - .95), (.96, -1.22, H - 1.2)])
def set4():
    b = "body"; PAL["plank"] = ((150, 112, 66), .8, 0, (196, 156, 104), .6); PAL["plankd"] = ((126, 92, 54), .82, 0, (176, 138, 90), .6); W, L, H = 1.7, 2.6, 2.0; r = random.Random(4)
    for i in range(4):
        z = .28 + i * .47; p = lambda: "plank" if r.random() < .6 else "plankd"
        for s in (-1, 1): box(b, p(), (s * W, 0, z), (.12, L * 2 + r.uniform(-.03, .05), .44), RX(r.uniform(-.4, .4)), .02, 2); box(b, p(), (0, s * L, z), (W * 2 - .1, .12, .44), RY(r.uniform(-.4, .4)), .02, 2)
    box(b, "plankd", (0, 0, .1), (W * 2, L * 2, .1), None, .01)
    for s in (-1, 1):
        for q in (-1, 1):
            box(b, "plank", (s * (W + .1), q * (L - .55), 1.0), (.1, .3, H + .02), None, .02, 2); box(b, "gun", (s * (W + .05), q * (L + .05), 1.0), (.14, .14, H + .06), None, .03, 2)
            for z in (.12, H - .1): box(b, "gun", (s * (W + .075), q * (L - .2), z), (.05, .5, .2), None, .012); box(b, "gun", (s * (W - .2), q * (L + .075), z), (.5, .05, .2), None, .012); [cyl(b, "bare", (s * (W + .1), q * (L - .1 - k * .22), z), (s * (W + .125), q * (L - .1 - k * .22), z), .035, n=8, bevel=.006) for k in range(2)]; [cyl(b, "bare", (s * (W - .1 - k * .22), q * (L + .1), z), (s * (W - .1 - k * .22), q * (L + .125), z), .035, n=8, bevel=.006) for k in range(2)]
        PAL["rope"] = ((170, 148, 104), .95, 0, (206, 186, 142), .5); box(b, "plankd", (0, s * (L + .1), 1.3), (1.3, .1, .3), None, .02, 2); tube(b, "rope", [(-.45, s * (L + .14), 1.34), (-.42, s * (L + .32), 1.18), (-.2, s * (L + .4), .95), (.2, s * (L + .4), .95), (.42, s * (L + .32), 1.18), (.45, s * (L + .14), 1.34)], .055, 10)
    # крышка прислонена сзади
    K = M.Translation(V((W + .55, 0, .06))) @ RY(-14)
    for i in range(4): o = box(b, "plank" if i % 2 else "plankd", (0, 0, .42 + i * .83), (.1, L * 2.04, .8), None, .02, 2); o.data.transform(K)
    for q in (-1, 1): o = box(b, "plankd", (.1, q * 1.7, 1.66), (.1, .32, 3.2), None, .02, 2); o.data.transform(K)
    crate_heap(W * .8, L * .84, H - .2, .8, 150, 31, 22); fallen([(-2.2, -1.4), (-2.35, .2), (-2.15, 1.5), (-1.0, -3.1), (.3, -3.2), (-2.6, -.6)], 13); tag(put(-1.9, -.4, .12, 20, 8, 62), "brass", 16)
def set5():
    b = "body"; PAL["safe"] = ((52, 62, 56), .42, .55, (122, 132, 124), .7); PAL["safed"] = ((34, 40, 37), .5, .5, (92, 100, 94), .6); PAL["felt"] = ((34, 58, 44), .95, 0, (48, 76, 58), .2); W, D, H, t = 2.1, 1.9, 5.4, .22
    box(b, "safe", (0, D - t / 2, H / 2 + .15), (W * 2, t, H), None, .05, 3)
    for s in (-1, 1): box(b, "safe", (s * (W - t / 2), 0, H / 2 + .15), (t, D * 2, H), None, .05, 3); box(b, "safe", (0, 0, .15 + t / 2 if s < 0 else H + .15 - t / 2), (W * 2, D * 2, t), None, .05, 3); [cyl(b, "gun", (s * (W - .35), q * (D - .35), 0), (s * (W - .35), q * (D - .35), .16), .2, n=18, bevel=.02) for q in (-1, 1)]
    box(b, "felt", (0, D - t - .02, H / 2 + .15), (W * 2 - t * 2, .03, H - t * 2), None, 0); [box(b, "felt", (s * (W - t - .015), .1, H / 2 + .15), (.03, D * 2 - .5, H - t * 2), None, 0) for s in (-1, 1)]
    Z = [.15 + t, 1.95, 3.6]
    for z in Z[1:]: box(b, "safed", (0, .12, z - .05), (W * 2 - t * 2, D * 2 - .6, .1), None, .015, 2); box(b, "bare", (0, -D + .43, z - .05), (W * 2 - t * 2, .04, .13), None, .01)
    # дверь открыта, штурвал, ригели, шкала
    K = M.Translation(V((-W + .02, -D - .04, 0))) @ RZ(-112)
    def dr(o): o.data.transform(K)
    dr(box(b, "safe", (W, 0, H / 2 + .15), (W * 2 - .06, .34, H - .06), None, .06, 3)); dr(box(b, "safed", (W, .24, H / 2 + .15), (W * 2 - .55, .2, H - .55), None, .04, 2)); dr(box(b, "safed", (W, -.185, H / 2 + .15), (W * 2 - .7, .04, H - .7), None, .02, 2))
    for z in (1.1, 2.0, 2.85, 3.7, 4.6): dr(cyl(b, "bare", (W * 2 - .4, .24, z), (W * 2 + .02, .24, z), .11, n=18, bevel=.02))
    for z in (.95, H - .65): dr(cyl(b, "bare", (.02, -.2, z - .3), (.02, -.2, z + .3), .11, n=18, bevel=.02))
    c = (W, 2.55); dr(cyl(b, "bare", (c[0], -.2, c[1]), (c[0], -.56, c[1]), .15, n=24, bevel=.02)); dr(cyl(b, "steel", (c[0], -.2, c[1]), (c[0], -.26, c[1]), .42, n=36, bevel=.02))
    n = 40; dr(tube(b, "bare", [(c[0] + math.cos(2 * pi * i / n) * .62, -.5, c[1] + math.sin(2 * pi * i / n) * .62) for i in range(n + 1)], .055, 10)); [dr(tube(b, "bare", [(c[0], -.5, c[1]), (c[0] + math.cos(a) * .62, -.5, c[1] + math.sin(a) * .62)], .045, 10)) for a in (pi / 2, pi * 7 / 6, pi * 11 / 6)]
    dr(cyl(b, "steel", (W, -.2, 4.0), (W, -.27, 4.0), .4, n=40, bevel=.02)); dr(cyl(b, "gun", (W, -.27, 4.0), (W, -.36, 4.0), .27, n=30, bevel=.03)); [dr(box(b, "white", (W + math.sin(2 * pi * i / 20) * .34, -.272, 4.0 + math.cos(2 * pi * i / 20) * .34), (.014, .008, .07), RY(18 * i), 0)) for i in range(20)]
    # полки: стопки, горки. Внизу высыпалось наружу
    r = random.Random(8)
    for i in range(7):
        for j in range(2): stack(-1.5 + i * .5, -1.0 + j * .85, Z[2], r.randint(5, 13), "brass" if (i + j) % 3 == 0 else "bare", r.uniform(-8, 8))
    pile(0, -.1, Z[1], 1.42, 1.1, .85, 74, 41, 22, square=True, flat=2.2); pile(0, -.2, Z[0], 1.42, 1.25, .95, 78, 43, 22, square=True, flat=2.2)
    pile(.25, -2.45, 0, 1.15, .75, .3, 34, 45, 18); fallen([(1.7, -2.6), (-1.0, -3.3), (.4, -3.5), (1.5, -3.2), (2.0, -2.1)], 17)
def build(): [set1, set2, set3, set4, set5][N - 1](); flush()
