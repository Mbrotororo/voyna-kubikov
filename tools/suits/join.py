"""art/suits/glb/*.glb -> art/suits/suits.glb (один импорт в Studio) и art/suits/parts.json (сдвиг от середины части тела и размер, в стадах).
tools/blender.sh tools/suits/join.py"""
import bpy, glob, json, os, sys
R = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art", "suits"); bpy.ops.wm.read_factory_settings(use_empty=True); out = {}
for f in sorted(glob.glob(R + "/glb/*.glb")):
    g = os.path.basename(f)[:-4]; K = .357 if g[0] == "h" else 1; q = json.load(open(f[:-4] + ".json")); had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f)
    if len(sys.argv) > sys.argv.index("--") + 1 and g not in sys.argv[sys.argv.index("--") + 1:]: [bpy.data.objects.remove(o) for o in set(bpy.data.objects) - had]  # только названные костюмы: повторный импорт не трогает остальные
    for o in set(bpy.data.objects) - had: o.scale = (K, K, K); o.data.materials.clear()
    c = lambda v: [round(-v[0] * K, 4), round(v[2] * K, 4), round(v[1] * K, 4)]
    out[g] = {"parts": {n: [c(p[0]), [abs(x) for x in c(p[1])]] for n, p in q["parts"].items()}, "sheets": q["sheets"], "variants": q["variants"]}
bpy.context.view_layer.update(); bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.export_scene.gltf(filepath=R + "/suits.glb", export_format="GLB", use_selection=True, export_yup=True, export_materials="NONE"); json.dump(out, open(R + "/parts.json", "w"), indent=0); print("JOIN", len(out), len(bpy.data.objects))
