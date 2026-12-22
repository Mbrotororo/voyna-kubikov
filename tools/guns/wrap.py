# Повязка на руку или ногу: чехол 100 на 100 на 100 мм, в игре растягивается под часть тела
def build():
    import random; R = random.Random(7); b = "body"; n = 40
    def ring(z, r, tilt, ph): return [(r * (abs(math.cos(a)) ** .55) * (1 if math.cos(a) > 0 else -1), r * (abs(math.sin(a)) ** .55) * (1 if math.sin(a) > 0 else -1), z + tilt * math.cos(a + ph)) for a in [2 * pi * i / n for i in range(n)]]
    for k in range(6):
        z = -.4 + k * .16; t = (.05 if k % 2 else -.05); ph = R.random(); r = .5 + .012 * (k % 2) + R.random() * .008; bm = bmesh.new(); rows = [[bm.verts.new(p) for p in ring(z + dz, r + dr, t, ph)] for dz, dr in ((-.11, -.05), (-.105, -.004), (-.09, .004), (0, .012), (.09, .004), (.105, -.004), (.11, -.05))]
        for a, c in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
        done(bm, b, "cloth", 0, 1, 50)
    box(b, "cloth", (.1, -.53, .1), (.16, .07, .12), RY(20), .03, 3); box(b, "cloth", (.0, -.535, .0), (.05, .02, .24), RY(24), .008); box(b, "cloth", (.17, -.535, -.02), (.05, .02, .22), RY(-20), .008)
