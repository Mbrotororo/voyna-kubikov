"""Запечь краску построек базы из art/base/kit.blend прямо в art/base/up/*.png. Света в картинке нет: солнце и тени в игре настоящие.
blender -b art/base/kit.blend -P tools/base/bake.py -- threads кусок …"""
import bpy, sys, os, time, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", "base"); TEX = OUT + "/up"; os.makedirs(TEX, exist_ok=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = int(A[0]); SMALL = {"jersey": 256, "bags": 512, "mast": 512, "socket": 256, "pole": 256, "flag": 256, "radartop": 512, "crates": 512}
def link(node):
    for m in bpy.data.materials:
        if m.use_nodes and "OUT" in m.node_tree.nodes: N = m.node_tree.nodes; m.node_tree.links.new(N[node].outputs[0], N["OUT"].inputs[0])
def go(o, name, kind, spp, px):
    im = bpy.data.images.new(name, px, px, float_buffer=True); im.colorspace_settings.name = "Non-Color"
    for m in bpy.data.materials:
        if m.use_nodes and "IMG" in m.node_tree.nodes: q = m.node_tree.nodes["IMG"]; q.image = im; m.node_tree.nodes.active = q
    sc.cycles.samples = spp; sc.render.bake.margin = 4
    if kind == "DIFFUSE": bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"})
    else: bpy.ops.object.bake(type="EMIT")
    a = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(a); return im, a.reshape(px, px, 4)[::-1, :, :3]
for g in A[1:]:
    t0 = time.time(); o = bpy.data.objects["base_" + g]; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; px = SMALL.get(g, 1024); [setattr(k, "hide_render", k != o) for k in bpy.data.objects if k.type == "MESH"]
    link("COL"); _, col = go(o, g + "c", "EMIT", 16, px); a = (np.clip(col, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
    im = bpy.data.images.new(g + "o", px, px); im.pixels.foreach_set(np.dstack([a[::-1].astype(np.float32) / 255, np.ones((px, px, 1), np.float32)]).ravel()); im.filepath_raw = "%s/%s.png" % (TEX, g); im.file_format = "PNG"; im.save(); print("BAKED", g, px, round(time.time() - t0, 1), "c", flush=True)
