# Бинт: рулон 100 мм шириной, диаметр 56 мм, хвост свисает
def strip(g, p, line, w, t=.012, x=0):
    """Полоса ткани вдоль линии (y, z), ширина w по X."""
    q = [V(a) for a in crv(line, False, 120, 3)]; bm = bmesh.new(); R = []
    for i, a in enumerate(q):
        d = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); n = V((-d.y, d.x)) * t; R.append([bm.verts.new((x + sx * w, a.x + s * n.x, a.y + s * n.y)) for sx, s in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    for a, b in zip(R, R[1:]):
        for i in range(4): bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return done(bm, g, p, 0, 1, 40)
def build():
    b = "body"; cyl(b, "cloth", (-.49, 0, 0), (.49, 0, 0), .262, n=48, bevel=.012)
    for sx in (-1, 1): spiral = [(.03 + .245 * t / 120) for t in range(121)]; tube(b, "white", [(sx * .492, r * math.cos(t * .32), r * math.sin(t * .32)) for t, r in enumerate(spiral)], .0075, 5)
    strip(b, "cloth", [(.27 * math.sin(a), .27 * math.cos(a)) for a in [i * .35 for i in range(5)]] + [(.285, .0), (.3, -.2), (.36, -.42), (.33, -.62), (.38, -.8)], .5)
    for i in range(9): box(b, "white", (-.44 + i * .11, .2, .185), (.006, .06, .004), RX(-44), 0)
    box(b, "steel", (0, -.262, .03), (.34, .012, .1), None, .004); [box(b, "steel", (s * .17, -.266, .03), (.03, .014, .14), None, .004) for s in (-1, 1)]
