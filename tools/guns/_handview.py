"""Снимки каждой детали рук отдельно: blender -b -P tools/guns/_handview.py -- [bake]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); G = {"__file__": HERE + "/gk.py"}
for q in ("gk.py", "lib.py", "hands.py"): exec(compile(open(HERE + "/" + q, encoding="utf-8").read(), q, "exec"), G)
bpy = G["bpy"]; V = G["V"]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.world = bpy.data.worlds.new("w"); G["build"]()
dx = {"handr": -4.2, "fistr": -2.1 - 3, "handl": -6, "low": 2.2 - 9, "up": 4.0 - 12}
G["cyl"]("grip", "gun", (dx["handr"], 0, -.7), (dx["handr"], 0, .5), .2); G["cyl"]("grip", "gun", (dx["handl"], -1.2, 0), (dx["handl"], 1.2, 0), .3)
for g, L in G["PARTS"].items():
    for o in L: o.location.x += dx.get(g, 0)
G["nodes"]()
for n, q in G["NET"].items(): col, rg, me = G["PAL"][n][:3]; b = q["pr"]; b.inputs["Base Color"].default_value = [(x / 255 * (.86 if n in ("skin", "skind", "nail") else .5)) ** 2.2 for x in col] + [1]; b.inputs["Roughness"].default_value = rg; q["t"].links.new(b.outputs[0], q["out"].inputs[0])
sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.view_settings.view_transform = "Standard"; sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.5, .54, .6, 1)
for e, en in (((40, 0, -60), 3.5), ((55, 0, 130), 1.6)): l = bpy.data.lights.new("s", "SUN"); l.energy = en; o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(x) for x in e]; sc.collection.objects.link(o)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 10.6; sc.render.resolution_x, sc.render.resolution_y = 1500, 560
for n, d in (("a", (-.35, -1, .45)), ("b", (.5, 1, .8))): cam.location = V(d) * 20; cam.rotation_euler = (-V(d)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = G["PREV"] + "/hands_%s.png" % n; bpy.ops.render.render(write_still=True)
