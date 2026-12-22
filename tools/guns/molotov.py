# Бутылка с горючим: высота 300 мм, тряпка в горлышке
exec(compile(open(HERE_ + "/rgd5.py", encoding="utf-8").read().split("def build")[0], "rgd5.py", "exec"))
def build():
    lz("body", "glass", [(-1.2, .3), (-1.2, .35), (-1.17, .37), (.2, .37), (.36, .34), (.52, .24), (.64, .165), (.76, .14), (1.12, .13), (1.13, .15), (1.2, .15), (1.21, .13)], 44); lz("body", "white", [(-.72, .371), (-.719, .376), (-.06, .376), (-.059, .371)], 44); lz("body", "orange", [(-.62, .3762), (-.619, .378), (-.5, .378), (-.499, .3762)], 44); lz("body", "orange", [(-.28, .3762), (-.279, .378), (-.16, .378), (-.159, .3762)], 44)
    lz("rag", "cloth", [(1.0, .1), (1.18, .12), (1.21, .175), (1.26, .185), (1.3, .15), (1.34, .1)], 16); import random; R = random.Random(4)
    for k in range(4):
        a = k * 2 * pi / 4 + R.random(); d = V((math.sin(a), math.cos(a), 0)); P_ = [d * .04 + V((0, 0, 1.24)), d * .14 + V((0, 0, 1.42 + R.random() * .06)), d * .27 + V((0, 0, 1.4)), d * .34 + V((0, 0, 1.22)), d * (.36 + R.random() * .05) + V((.05 * R.random(), .05 * R.random(), .95 - R.random() * .5))]
        P_ = crv(P_, False, 120, 3); bm = bmesh.new(); s = V((-d.y, d.x, 0)); rows = []
        for i, q in enumerate(P_): w = .05 + .13 * (i / len(P_)) ** .6; q = V(q); rows.append([bm.verts.new(q - s * w + d * .012), bm.verts.new(q + d * (.03 + .02 * math.sin(i * 1.7))), bm.verts.new(q + s * w + d * .012), bm.verts.new(q + s * w - d * .006), bm.verts.new(q - d * .004), bm.verts.new(q - s * w - d * .006)])
        for a_, b_ in zip(rows, rows[1:]):
            for i in range(6): bm.faces.new((a_[i], a_[(i + 1) % 6], b_[(i + 1) % 6], b_[i]))
        bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); done(bm, "rag", "cloth", 0, 1, 50)
    for z in (.8, .84, .88): a = [(.147 * math.cos(t), .147 * math.sin(t), z) for t in [2 * pi * i / 24 for i in range(25)]]; _tube("body", "steel", a, .012, 6)
