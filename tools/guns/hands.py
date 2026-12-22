# Руки от первого лица, как в хороших блочных играх: цельная кисть со скошенными гранями, пальцы только прорезаны, светлая манжета, гладкий рукав.
# Начало координат кисти: правая держит рукоять (ось Z), левая лежит под цевьём (ось Y). Кожа и ткань светлые: цвет игра умножает сама.
PAL.update({
 "skin": ((226, 214, 206), .62, 0, (252, 246, 240), .5), "nail": ((248, 238, 232), .4, 0, (255, 250, 246), .3), "gap": ((120, 92, 82), .8, 0, (120, 92, 82), 0),
 "fab": ((196, 196, 194), .86, 0, (240, 240, 236), .45), "fabd": ((150, 150, 148), .88, 0, (206, 206, 202), .4), "shirt": ((226, 222, 214), .85, 0, (250, 248, 242), .4),
})
_nodes0 = nodes
def nodes():
    """Мягкие разводы на коже и чуть заметное плетение ткани, без шума и трещин."""
    _nodes0()
    for n, q in NET.items():
        N, L = q["t"].nodes, q["t"].links; tc = N.new("ShaderNodeTexCoord")
        def tint(f, k, col):
            r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = .42; r.inputs[2].default_value = .68; r.inputs[4].default_value = k; L.new(f, r.inputs[0]); x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; L.new(r.outputs[0], x.inputs[0]); L.new(q["col"], x.inputs[6]); x.inputs[7].default_value = (*col, 1); q["col"] = x.outputs[2]
        def noise(sc, de): x = N.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = sc; x.inputs["Detail"].default_value = de; L.new(tc.outputs["Object"], x.inputs[0]); return x.outputs[0]
        for x in N:
            if x.type == "BEVEL": x.inputs["Radius"].default_value = .02
        if n == "skin": tint(noise(3.4, 2), .55, (.78, .62, .55)); tint(noise(8, 2), .25, (.8, .68, .62))
        if n in ("fab", "fabd"): tint(noise(1.6, 2), .4, (.72, .72, .74))
def blk(g, p, c, s, ch=(.1, .1, .1, .1), bev=.03, r=None, tap=1.0):
    """Брусок со скошенными стоячими рёбрами: ch скосы углов (−x−y, +x−y, +x+y, −x+y), bev фаска сверху и снизу, tap сужение к верху."""
    w, d, h = s[0] / 2, s[1] / 2, s[2] / 2; a, b, e, f = ch; P = []
    for q in ([(-w, -d + a), (-w + a, -d)], [(w - b, -d), (w, -d + b)], [(w, d - e), (w - e, d)], [(-w + f, d), (-w, d - f)]): P += q if math.dist(*q) > 1e-4 else q[:1]
    bm = bmesh.new(); lo = [bm.verts.new((x, y, -h)) for x, y in P]; hi = [bm.verts.new((x * tap, y * tap, h)) for x, y in P]; n = len(P)
    bm.faces.new(lo[::-1]); bm.faces.new(hi); [bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i])) for i in range(n)]
    bmesh.ops.transform(bm, matrix=M.Translation(V(c)) @ (r or M()), verts=bm.verts); return done(bm, g, p, bev, 1, 24)
def right(g, index):
    W, X = .86, -.05
    blk(g, "skin", (X, .2, .0), (W, .56, .88), (0, 0, .16, .16), .05)  # ладонь
    zs = (.107, -.109, -.325) if index else (.325, .107, -.109, -.325); h = .212
    for z in zs: blk(g, "skin", (X, -.27, z), (W, .42, h), (.13, .13, 0, 0), .022)  # пальцы спереди: тонкие прорези между ними
    box(g, "gap", (X, -.12, (max(zs) + min(zs)) / 2), (W - .07, .5, max(zs) - min(zs) + h - .06), None, 0)
    for z in zs: blk(g, "nail", (X + W / 2 - .003, -.1, z), (.014, .13, .12), (0, 0, 0, 0), .004)
    if index:  # указательный лежит вдоль и заходит на спуск
        blk(g, "skin", (-.375, -.42, .345), (.21, .9, .212), (.05, .05, 0, 0), .03, RX(-3)); blk(g, "skin", (-.2, -.84, .4), (.44, .19, .2), (.05, .06, .03, .03), .03)
    blk(g, "skin", (.38, -.02, .33), (.22, .78, .23), (.05, .08, .04, 0), .035, RX(4)); blk(g, "nail", (.487, -.2, .35), (.014, .19, .13), (0, 0, 0, 0), .004, RX(4))  # большой палец
    blk(g, "skin", (-.12, .56, -.08), (.66, .4, .68), (0, 0, .1, .1), .05)  # запястье
def left(g):
    blk(g, "skin", (.02, .02, -.53), (1.0, .94, .34), (.12, .12, .12, .12), .06)  # ладонь снизу
    ys = (-.342, -.114, .114, .342)
    for y in ys: blk(g, "skin", (-.41, y, -.13), (.22, .224, .68), (.02, .02, .02, .02), .026, None); blk(g, "nail", (-.518, y, .12), (.012, .12, .13), (0, 0, 0, 0), .004)
    box(g, "gap", (-.4, 0, -.16), (.13, .84, .6), None, 0)
    blk(g, "skin", (.43, -.06, -.17), (.22, .36, .66), (.06, .06, .06, .06), .04, RX(14)); blk(g, "nail", (.536, -.02, .03), (.014, .16, .17), (0, 0, 0, 0), .004, RX(14))
    blk(g, "skin", (.12, .56, -.56), (.66, .42, .5), (0, 0, .1, .1), .05)
def sleeve(g, L, w0, w1, hem):
    """Гладкий рукав-брусок вдоль Z: ширина w0 сверху, w1 снизу, крупные скосы по рёбрам, шов и подгиб."""
    c = .17; bm = bmesh.new(); R = []
    for t, k in ((0, 1), (.5, 1.035), (1, 1)):
        w = (w0 + (w1 - w0) * t) / 2 * k; q = c * w / .45; P = [(-w, -w + q), (-w + q, -w), (w - q, -w), (w, -w + q), (w, w - q), (w - q, w), (-w + q, w), (-w, w - q)]; R.append([bm.verts.new((x, y, L / 2 - L * t)) for x, y in P])
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1])
    for a, b in zip(R, R[1:]): [bm.faces.new((a[i], b[i], b[(i + 1) % 8], a[(i + 1) % 8])) for i in range(8)]
    done(bm, g, "fab", .025, 1, 20)
    if hem:  # подогнутый край у манжеты
        w = w1 + .05; blk(g, "fab", (0, 0, -L / 2 + .1), (w, w, .2), (.17,) * 4, .03)
def cuff(g, w, L): blk(g, "shirt", (0, 0, 0), (w, w, L), (.14,) * 4, .03)
DX = {"handr": 0, "fistr": 3, "handl": 6, "fistl": 9, "low": 0, "up": 3, "cuff": 6}  # разведены, чтобы при запекании не затеняли друг друга; игра вычитает сдвиг
def spread():
    for g, L in PARTS.items():
        for o in L: o.data.transform(M.Translation((DX[g], 0, 0)))
def build():  # рукава отдельно в sleeve.py: у каждой половины своя картинка, так чётче
    right("handr", True); right("fistr", False); left("handl"); right("fistl", False)
    for o in PARTS["fistl"]: o.data.transform(M.Diagonal((-1, 1, 1, 1))); o.data.flip_normals()  # левый кулак: зеркало правого
    spread()
