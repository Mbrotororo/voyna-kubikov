"""tools/blender.sh tools/suits/build.py [bake] [export] army …  Без bake: быстрый снимок без картинок. card: снимки для карточек магазина (картинки уже запечены)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); GH = os.path.join(os.path.dirname(HERE), "guns"); A = sys.argv[sys.argv.index("--") + 1:]; FL = {"card", "bake", "export"}
for gid in [a for a in A if a not in FL]:
    t = time.time(); G = {"__file__": GH + "/gk.py", "HERE_": HERE}; ex = lambda f: exec(compile(open(f, encoding="utf-8").read(), os.path.basename(f), "exec"), G); ex(GH + "/gk.py"); ex(GH + "/lib.py")
    O = os.path.join(G["ROOT"], "art", "suits"); G.update(OUT=O, TEX=O + "/tex", PREV=O + "/preview", GLB=O + "/glb"); [os.makedirs(O + q, exist_ok=True) for q in ("", "/tex", "/preview", "/glb")]
    ex(HERE + "/kit.py"); G["bpy"].ops.wm.read_factory_settings(use_empty=True); sc = G["bpy"].context.scene; sc.world = G["bpy"].data.worlds.new("w"); sc.render.threads_mode = "FIXED"; sc.render.threads = 4
    ex(HERE + "/" + gid + ".py"); G["build"](); G["finish_suit"](gid, A, G["VAR"]); print("OK", gid, round(time.time() - t, 1), "c")
