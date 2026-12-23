"""Пробная картинка модели в Blender: стена, дерево и камень приблизительно, вершинные тени настоящие."""
import bpy, math, sys, os
from mathutils import Vector
from kit import tint, MID
E_ = lambda p: (p[0], -p[2], p[1])


def material(name):
    """деталь модели как в игре: лист текстур, умноженный на цвет вершины"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "c"; L = nt.links.new
    if name[:3] == "tex" or name == "leaves":
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".png")); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L(t.outputs[0], mx.inputs[6]); L(vc.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .9; b.inputs["Specular IOR Level"].default_value = .15
        if name == "leaves": g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .45; L(t.outputs[1], g.inputs[0]); L(g.outputs[0], b.inputs["Alpha"])
    elif name == "glass": b.inputs["Base Color"].default_value = (.1, .14, .16, 1); b.inputs["Roughness"].default_value = .08
    else: c = [(v / 255) ** 2.2 for v in {"neonR": (255, 84, 72), "neonY": (255, 206, 110), "neonB": (96, 168, 255)}[name]] + [1]; b.inputs["Base Color"].default_value = c; b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = 3
    return m


def put(k, at=(0, 0, 0)):
    for (name, ck), (V, F) in k.groups.items():
        me = bpy.data.meshes.new(name); me.from_pydata([E_([q / 32 for q in v[0]]) for v in V], [], F); at_ = me.color_attributes.new("c", "BYTE_COLOR", "POINT")
        for i, v in enumerate(V): g = min(1, v[2] / 205); at_.data[i].color_srgb = (*(g * q for q in tint(MID[v[4]])), 1)
        u = me.uv_layers.new(name="u")
        for q in me.loops: a, b = V[q.vertex_index][3]; u.data[q.index].uv = (a, 1 - b)
        me.normals_split_custom_set_from_vertices([E_(v[1]) for v in V]); o = bpy.data.objects.new(name, me); o.location = E_(at); me.materials.append(material(name)); bpy.context.collection.objects.link(o)


def scene(ground=(.12, .17, .05)):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .62, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9
    s = bpy.data.lights.new("s", "SUN"); s.energy = 4; s.angle = .02; s.color = (1, .93, .82); o = bpy.data.objects.new("s", s); o.rotation_euler = (math.radians(48), 0, math.radians(38)); sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=900); p = bpy.context.object; m = bpy.data.materials.new("g"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*ground, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1; p.data.materials.append(m)
    sc.view_settings.view_transform = "AgX"; return sc


def shot(path, eye, look, res=(1100, 700), fov=50):
    sc = bpy.context.scene; c = bpy.data.cameras.new("c"); c.angle = math.radians(fov); c.clip_end = 5000; o = bpy.data.objects.new("c", c); o.location = E_(eye); d = Vector(E_(look)) - Vector(E_(eye)); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path; sc.render.image_settings.file_format = "JPEG"; bpy.ops.render.render(write_still=True)
