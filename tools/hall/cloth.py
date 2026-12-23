# Полотно настольного флага с костями: игра качает его как на ветру (Controllers/MenuHall.luau). Рисунок флага ложится картинкой.
# blender -b --factory-startup -P tools/hall/cloth.py  ->  art/hall/flag.glb. Длина 2.7, высота 1.8, начало у древка сверху.
import bpy, os, math; from mathutils import Vector as V
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
L, H, NX, NY, N, T = 2.7, 1.8, 36, 6, 9, .012                                           # N костей, первая у древка
B = lambda x, y, z: V((-x, z, y)); vs, fs, uv = [], [], []
for s in (1, -1):
    b0 = len(vs)
    for i in range(NX + 1): vs += [B(L * i / NX, -H * j / NY, s * T) for j in range(NY + 1)]
    for i in range(NX):
        for j in range(NY): q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q if s < 0 else q[::-1]; fs.append([b0 + a * (NY + 1) + c for a, c in q]); uv += [(a / NX, 1 - c / NY) for a, c in q]
me = bpy.data.meshes.new("flag_cloth"); me.from_pydata(vs, [], fs); l = me.uv_layers.new(name="UVMap"); [l.data[i].__setattr__("uv", q) for i, q in enumerate(uv)]; me.shade_smooth(); o = bpy.data.objects.new("flag_cloth", me); sc.collection.objects.link(o)
print("НОРМАЛЬ", [tuple(round(x, 2) for x in me.polygons[k].normal) for k in (0, NX * NY)])
ar = bpy.data.armatures.new("rig"); a = bpy.data.objects.new("flag_rig", ar); sc.collection.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode="EDIT")
for i in range(N): x = L * i / (N - 1); e = ar.edit_bones.new("w%d" % i); e.head = B(x, 0, 0); e.tail = B(x, .3, 0)
bpy.ops.object.mode_set(mode="OBJECT"); G = [o.vertex_groups.new(name="w%d" % i) for i in range(N)]
for k, v in enumerate(vs): t = max(0, min(N - 1, -v.x / L * (N - 1))); i = min(int(t), N - 2); G[i].add([k], 1 - (t - i), "REPLACE"); G[i + 1].add([k], t - i, "REPLACE") if t > i else None
o.parent = a; m = o.modifiers.new("a", "ARMATURE"); m.object = a; [q.select_set(True) for q in (o, a)]
bpy.ops.export_scene.gltf(filepath=R_ + "/art/hall/flag.glb", export_format="GLB", use_selection=True, export_yup=True, export_materials="NONE", export_skins=True, export_animations=False, export_apply=False); print("ФЛАГ", len(fs))
