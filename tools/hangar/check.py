"""Снимок готовых листов на модели без всякого света: так ангар будет выглядеть в игре.  blender -b art/hangar/room.blend -P tools/hangar/check.py -- a b d e"""
import bpy, sys, os, math
from mathutils import Vector as V
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", "hangar"); A = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; B = lambda x, y, z: V((-x, z, y))
for o in [o for o in bpy.data.objects if o.type == "LIGHT"]: bpy.data.objects.remove(o)
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    g = o.name.split("_", 1)[1]; m = bpy.data.materials.new("F_" + g); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); q = t.nodes.new("ShaderNodeOutputMaterial"); i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load("%s/up/%s.png" % (OUT, g)); t.links.new(i.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], q.inputs[0]); m.use_backface_culling = True
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"; sc.use_nodes = False; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(62); cam.data.clip_end = 600; sc.render.resolution_x, sc.render.resolution_y = [int(v) for v in os.environ.get("RES", "1280,720").split(",")]; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
for n, p, to in (("a", (5, 17, 54), (3, 5, 0)), ("b", (0, 22, 14), (0, 3, -50)), ("c", (3, 9, 24), (3, 5, 0)), ("d", (-14, 14, 8), (-52, 6, -34)), ("e", (14, 14, 12), (56, 10, -34))):
    if n in A: cam.location = B(*p); cam.rotation_euler = (B(*to) - B(*p)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = OUT + "/fin_%s.jpg" % n; bpy.ops.render.render(write_still=True)
print("OK")
