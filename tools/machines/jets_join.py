# Все каналы, вырезанные куски и детали двигателя в один файл для ввоза: art/jets/jets.glb. blender -b --factory-startup -P tools/machines/jets_join.py
import bpy, glob, os
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(q for q in glob.glob(R_ + "/art/jets/*.glb") if not q.endswith("jets.glb")) + [R_ + "/art/machines/jet.glb"]: bpy.ops.import_scene.gltf(filepath=f)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type != "MESH"]; n = [o.name for o in bpy.data.objects]; assert not [q for q in n if "." in q], [q for q in n if "." in q][:5]
bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=R_ + "/art/jets/jets.glb", export_format="GLB", use_selection=True, export_yup=True, export_materials="NONE", export_apply=False, export_tangents=False); print("В ОДНОМ ФАЙЛЕ", len(n), max((len(o.data.polygons), o.name) for o in bpy.data.objects))
