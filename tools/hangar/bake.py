"""Запечь куски ангара из art/hangar/room.blend: краска (резко) и свет (мягко, без зерна) отдельно, их сводит compose.py.
blender -b art/hangar/room.blend -P tools/hangar/bake.py -- threads кусок …"""
import bpy, sys, os, time, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", os.environ.get("ZAL", "hangar")); TEX = OUT + "/tex"; os.makedirs(TEX, exist_ok=True)
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
try:
    pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "OPTIX"; pf.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pf.devices]; sc.cycles.device = "GPU"
except Exception as e: print("без видеокарты", e)
sc.render.threads_mode = "FIXED"; sc.render.threads = int(A[0]); SMALL = {"flat": 256, "sky": 512, "crane": 512, "flood": 512, "out": 512, "rings": 1024, "rings2": 512, "tarps": 512}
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
def denoise(im, name, px):
    sc.use_nodes = True; t = sc.node_tree; t.nodes.clear(); i = t.nodes.new("CompositorNodeImage"); i.image = im; d = t.nodes.new("CompositorNodeDenoise"); c = t.nodes.new("CompositorNodeComposite"); t.links.new(i.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], c.inputs[0])
    sc.render.resolution_x = sc.render.resolution_y = px; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"; sc.render.filepath = "%s/%s_light.exr" % (TEX, name); sc.render.use_compositing = True
    v = [o for o in bpy.data.objects if not o.hide_render]; [setattr(o, "hide_render", True) for o in v]; cam = bpy.data.objects.new("dc", bpy.data.cameras.new("dc")); sc.collection.objects.link(cam); sc.camera = cam; s = sc.cycles.samples; sc.cycles.samples = 1
    bpy.ops.render.render(write_still=True); [setattr(o, "hide_render", False) for o in v]; sc.cycles.samples = s; bpy.data.objects.remove(cam)
    q = bpy.data.images.load(sc.render.filepath); q.colorspace_settings.name = "Non-Color"; a = np.empty(px * px * 4, np.float32); q.pixels.foreach_get(a); bpy.data.images.remove(q); os.remove(sc.render.filepath); return a.reshape(px, px, 4)[::-1, :, :3]
for g in A[1:]:
    t0 = time.time(); o = bpy.data.objects[os.environ.get("ZAL", "hangar") + "_" + g]; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; px = SMALL.get(g, 1024)
    link("COL"); _, col = go(o, g + "c", "EMIT", 8, px); link("MASK"); _, mk = go(o, g + "m", "EMIT", 1, px); link("PR"); im, raw = go(o, g + "l", "DIFFUSE", 20, px); li = denoise(im, g, px)
    np.savez_compressed("%s/%s.npz" % (TEX, g), col=col.astype(np.float16), mask=mk[:, :, 0].astype(np.float16), light=li.astype(np.float16)); print("BAKED", g, px, round(time.time() - t0, 1), "c", "свет", round(float(li.mean()), 3), flush=True)
