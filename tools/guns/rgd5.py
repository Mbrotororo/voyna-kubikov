# Обычная граната: корпус 58 мм, высота с запалом 117 мм. Стоит вертикально, рычаг сзади
def lz(g, p, prof, n=36, c=(0, 0)):
    bm = bmesh.new(); R = [[bm.verts.new((c[0] + r * math.sin(2 * pi * i / n), c[1] + r * math.cos(2 * pi * i / n), z)) for i in range(n)] for z, r in prof]
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); return done(bm, g, p, 0, 1, 34)


def lever(g, ring, z, r, top, w=.07):
    """Запал с рычагом и кольцом: z низ запала, r отступ рычага, top верх."""
    lz(g, "steel", [(z, .13), (z + .02, .15), (z + .1, .15), (z + .12, .1), (z + .3, .1), (z + .32, .13), (z + .42, .13), (z + .44, .06)], 22); box(g, "olived", (0, .02, z + .44), (.14, .3, .1), None, .02, 2)
    _prism(g, "olived", crv([(-.1, z + .5), (.12, z + .5), (.2, z + .42), (r, z - .05), (r + .02, z - top), (r - .02, z - top), (r - .04, z - .06), (.16, z + .38), (.08, z + .46), (-.1, z + .46)]), w, bevel=.008, seg=1)
    cyl(ring, "steel", (-.14, -.04, z + .43), (.14, -.04, z + .43), .014, n=8); a = [(-.14 - .16 + .16 * math.cos(t), -.04, z + .43 - .02 + .16 * math.sin(t)) for t in [2 * pi * i / 20 for i in range(21)]]; _tube(ring, "steel", a, .013, 8)


def build():
    lz("body", "olive", [(-.4, .1), (-.4, .2), (-.375, .24), (-.26, .278), (-.08, .29), (-.02, .29), (-.005, .305), (.025, .305), (.04, .29), (.12, .28), (.22, .25), (.29, .205), (.33, .15), (.35, .15)]); lz("body", "steel", [(.31, .14), (.32, .165), (.37, .165), (.38, .12)], 24); [box("body", "white", (.0, -.283, -.12 - i * .08), (.2 - i * .05, .008, .03), None, 0) for i in range(2)]; lever("lever", "ring", .37, .3, .58)
