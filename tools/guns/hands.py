# Руки от первого лица, как в хороших блочных играх: гладкий рукав, из него сразу кисть цельным бруском со скошенными гранями. Без пальцев.
# Всё вдоль Z: верх к плечу, низ к кончикам. Кожа и ткань светлые: цвет игра умножает сама.
PAL.update({
 "skin": ((226, 214, 206), .62, 0, (252, 246, 240), .5),
 "fab": ((196, 196, 194), .86, 0, (240, 240, 236), .45), "fabd": ((150, 150, 148), .88, 0, (206, 206, 202), .4),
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
DX = {"hand": 0, "low": 3, "up": 6}  # разведены, чтобы при запекании не затеняли друг друга; игра вычитает сдвиг
def build():
    blk("hand", "skin", (0, 0, 0), (.8, .8, 1.6), (.15,) * 4, .075); sleeve("low", 2.7, 1.0, .86, True); sleeve("up", 3.0, 1.02, .98, False)
    for g, L in PARTS.items():
        for o in L: o.data.transform(M.Translation((DX[g], 0, 0)))
