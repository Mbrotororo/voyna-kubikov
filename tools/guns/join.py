"""Всё оружие art/guns/glb/*.glb -> art/guns/guns.glb (один импорт в Studio) и art/guns/parts.json (середины и размеры деталей в стадах).
blender -b --factory-startup -P tools/guns/join.py"""
import bpy, glob, json, os, sys
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []  # имена: собрать только их в art/guns/new.glb
R = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", "guns"); K = .357  # 100 мм = 0,357 стада
bpy.ops.wm.read_factory_settings(use_empty=True); out = {}
for f in sorted(glob.glob(R + "/glb/*.glb")):
    g = os.path.basename(f)[:-4]
    if ONLY and g not in ONLY: continue
    bpy.ops.import_scene.gltf(filepath=f); q = json.load(open(R + "/glb/" + g + ".json"))
    c = lambda v: [round(-v[0] * K, 4), round(v[2] * K, 4), round(v[1] * K, 4)]  # Blender (x, y, z), перёд −Y -> стады, перёд −Z
    out[g] = {"parts": {n: [c(p[0]), [abs(x) for x in c(p[1])]] for n, p in q["parts"].items()}, "lo": c(q["lo"]), "hi": c(q["hi"])}
for o in list(bpy.data.objects):
    if o.type != "MESH": bpy.data.objects.remove(o)
    else: o.data.materials.clear(); o.scale = (K, K, K)
bpy.context.view_layer.update(); bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.export_scene.gltf(filepath=R + ("/new.glb" if ONLY else "/guns.glb"), export_format="GLB", use_selection=True, export_yup=True, export_materials="NONE")
if ONLY: old = json.load(open(R + "/parts.json")); old.update(out); out = old
json.dump(out, open(R + "/parts.json", "w"), indent=0); print("JOIN", len(out), len(bpy.data.objects))
