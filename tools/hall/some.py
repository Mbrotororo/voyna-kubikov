# Несколько кусков зала отдельным файлом: blender -b --factory-startup -P tools/hall/some.py -- arm roof0 roof1  ->  art/hall/some.glb
import bpy, sys, os
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); K = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R_ + "/art/hall/room.glb")
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type != "MESH" or o.name not in ["hall_" + k for k in K]]; assert len(bpy.data.objects) == len(K); bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=R_ + "/art/hall/some.glb", export_format="GLB", use_selection=True, export_yup=True, export_materials="NONE"); print("КУСКИ", [o.name for o in bpy.data.objects])
