"""Ищет дыры в обшивке: лучи с шести сторон, если первой встретилась изнанка грани, там дыра.
blender -b --factory-startup -P tools/machines/holes.py -- a.glb b.glb ...   Печатает места (в стадах игры: x вправо, y вверх, z назад)."""
import bpy, sys, os, math, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
STEP = .12
for f in [q for q in sys.argv[sys.argv.index('--') + 1:] if q[0] != '-']:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    V, F, own = [], [], []
    for j in (f.replace('machines/', 'jets/'), f.replace('machines/', 'jets/patch/')):          # куски с вырезанными соплами и с починенной обшивкой заменяют старые
        if j == f or not os.path.exists(j) or 'jets' in j and '--old' in sys.argv and 'patch' in j: continue
        old = {o.name.split('.')[0]: o for o in bpy.context.scene.objects}; bpy.ops.import_scene.gltf(filepath=j)
        for o in [o for o in bpy.context.scene.objects if o not in old.values()]:
            n = o.name.split('.')[0]
            if n in old: bpy.data.objects.remove(old.pop(n))
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        o.data.calc_loop_triangles(); n = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]
        for t in o.data.loop_triangles: F.append([n + i for i in t.vertices]); own.append(o.name)
    T = BVHTree.FromPolygons(V, F, all_triangles=True)
    lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]
    st = max(STEP, max(hi[i] - lo[i] for i in range(3)) / 420)
    print('ФАЙЛ', f.replace('\\', '/').split('/')[-1], 'граней', len(F), 'размер', [round(hi[i] - lo[i], 1) for i in range(3)])
    for ax, name in ((2, 'сверху'), (2, 'снизу'), (0, 'сбоку+'), (0, 'сбоку-'), (1, 'спереди/сзади+'), (1, 'спереди/сзади-')):
        sg = -1 if name in ('сверху', 'сбоку+', 'спереди/сзади+') else 1
        u, w = [i for i in range(3) if i != ax]; bad = {}
        d = Vector((0, 0, 0)); d[ax] = sg
        for i in range(int((hi[u] - lo[u]) / st)):
            for j in range(int((hi[w] - lo[w]) / st)):
                p = Vector((0, 0, 0)); p[u] = lo[u] + (i + .37) * st; p[w] = lo[w] + (j + .41) * st; p[ax] = hi[ax] + 1 if sg < 0 else lo[ax] - 1
                h, nn, k, _ = T.ray_cast(p, d)
                if h and nn.dot(d) > .12: bad[(i, j)] = (h, own[k])
        # слить соседние точки в пятна
        while bad:
            s = [next(iter(bad))]; blob = []
            while s:
                q = s.pop()
                if q not in bad: continue
                blob.append(bad.pop(q)); s += [(q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            if len(blob) * st * st < .12 or len(blob) < 5: continue
            a = [min(h[0][i] for h in blob) for i in range(3)]; b = [max(h[0][i] for h in blob) for i in range(3)]
            print('  %s: площадь %.2f, x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f, %s' % (name, len(blob) * st * st, a[0], b[0], a[2], b[2], -b[1], -a[1], ','.join(k for k, _ in collections.Counter(h[1] for h in blob).most_common(3))))
