"""Снимок запечённых рук крупно, цвета как в игре: blender -b --factory-startup -P tools/guns/_handview.py"""
import bpy, os, math
from mathutils import Vector as V
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; [bpy.ops.import_scene.gltf(filepath=R + "/art/guns/glb/%s.glb" % q) for q in ("hands", "sleeve")]
DX = {"handr": 0, "fistr": 3, "handl": 6, "fistl": 9, "low": 0, "up": 3, "cuff": 6}; TO = {"handr": (-2.6, 0, .6), "handl": (0, 0, .7), "fistl": (0, 0, -1.3), "fistr": (-2.6, 0, -1.3), "low": (2.3, 0, .25), "up": (4.2, 0, 0), "cuff": (2.3, 0, -1.32)}
def mat(tint, gid):
    m = bpy.data.materials.new("m"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
    for k, i in (("col", "Base Color"), ("rgh", "Roughness"), ("nrm", None)):
        q = t.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load("%s/art/guns/tex/%s_%s.png" % (R, gid, k), check_existing=True); q.image.colorspace_settings.name = "sRGB" if k == "col" else "Non-Color"
        if k == "col": x = t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; t.links.new(q.outputs[0], x.inputs[6]); x.inputs[7].default_value = [(c / 255) ** 2.2 for c in tint] + [1]; t.links.new(x.outputs[2], b.inputs[i])
        elif i: t.links.new(q.outputs[0], b.inputs[i])
        else: n = t.nodes.new("ShaderNodeNormalMap"); t.links.new(q.outputs[0], n.inputs["Color"]); t.links.new(n.outputs[0], b.inputs["Normal"])
    return m
sk, fb, sh = mat((236, 180, 142), "hands"), mat((74, 82, 62), "sleeve"), mat((230, 226, 218), "sleeve")
for o in list(bpy.data.objects):
    if o.type != "MESH": continue
    n = o.name.split("_")[1].split(".")[0]; o.data.materials.clear(); o.data.materials.append(sh if n == "cuff" else fb if n in ("low", "up") else sk); a = TO[n]; o.matrix_world.translation += V((a[0] - DX[n], a[1], a[2]))
sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.view_settings.view_transform = "Standard"; sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.4, .45, .5, 1)
for e, en in (((40, 0, -60), 3.5), ((55, 0, 130), 1.6)): l = bpy.data.lights.new("s", "SUN"); l.energy = en; o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(x) for x in e]; sc.collection.objects.link(o)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 9.4; sc.render.resolution_x, sc.render.resolution_y = 1800, 760
for n, d in (("a", (-.45, -1, .45)), ("b", (.35, 1, .7))): cam.location = V((.6, 0, 0)) + V(d) * 20; cam.rotation_euler = (-V(d)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = R + "/art/guns/preview/hands_%s.png" % n; bpy.ops.render.render(write_still=True)
