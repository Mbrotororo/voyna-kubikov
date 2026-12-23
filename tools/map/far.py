"""Картинка деревьев для дальнего леса: каждое дерево снято сбоку. blender -b -P far.py -> far.png (8 клеток 128 x 256)"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, kit, nature, houses, preview
import numpy as np
kit.K.snow = False; o = np.zeros((256, 1024, 4), np.float32); L = ("fir", "snowfir", "pine", "birch", "oak", "palm", "cactus", "dead")
for i, n in enumerate(L):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.05
    s = bpy.data.lights.new("s", "SUN"); s.energy = .9; q = bpy.data.objects.new("s", s); q.rotation_euler = (math.radians(35), 0, .5); sc.collection.objects.link(q)
    k = houses.BLD[n](0).bake(0); preview.put(k); W, H, D = houses.BLD[n].size
    for ob in sc.objects:
        if ob.type == 'MESH': ob.scale.x = H / 2 / W  # вся ширина коробки влезает в клетку 1:2
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = H; q = bpy.data.objects.new("c", c); q.location = (H / 4, -200, H / 2); q.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(q); sc.camera = q; c.clip_end = 900
    sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 32; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = 256, 512; sc.view_settings.view_transform = "Standard"; p = os.path.join(bpy.app.tempdir, "f.png"); sc.render.filepath = p; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; a = np.array(im.pixels[:], np.float32).reshape(512, 256, 4)[::-1]; a = a.reshape(256, 2, 128, 2, 4).mean((1, 3)); o[:, i * 128:(i + 1) * 128] = a; print("OK", n, W, H)
A = o[..., 3:]; rgb = o[..., :3].copy()
for i in range(8):  # цвет наружу за край
    c = rgb[:, i * 128:(i + 1) * 128]; m = A[:, i * 128:(i + 1) * 128, 0] > .5; c[~m] = c[m].mean(0) if m.any() else 0
rgb = rgb * np.linspace(1.04, .58, 256)[:, None, None]  # низ леса в тени: цвет вершин на листве в игре не виден
o = np.concatenate([rgb, np.where(A > .4, 1, A)], -1); im = bpy.data.images.new("far", 1024, 256, alpha=True); im.pixels = o[::-1].ravel().tolist(); im.filepath_raw = HERE + "/far.png"; im.file_format = "PNG"; im.save()
