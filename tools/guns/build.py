"""blender -b --factory-startup -P tools/guns/build.py -- [quick] [bake] [export] ak74m …"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; FL = {"quick", "bake", "export"}
for gid in [a for a in A if a not in FL]:
    t = time.time(); G = {"__file__": HERE + "/gk.py", "HERE_": HERE}; [exec(compile(open(HERE + "/" + q, encoding="utf-8").read(), q, "exec"), G) for q in ("gk.py", "lib.py")]
    G["bpy"].ops.wm.read_factory_settings(use_empty=True); sc = G["bpy"].context.scene; sc.world = G["bpy"].data.worlds.new("w"); sc.render.threads_mode = "FIXED"; sc.render.threads = 4
    exec(compile(open(HERE + "/" + gid + ".py", encoding="utf-8").read(), gid + ".py", "exec"), G); G["build"](); G["finish"](gid, A); print("OK", gid, round(time.time() - t, 1), "c")
