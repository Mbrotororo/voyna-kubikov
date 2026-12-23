"""Киношная обработка снимка Blender: дымка по дальности, сияние, лучи от солнца, блики в объективе, мокрый блеск. film.shoot(sc, файл, sun=(x, y) на единицу глубины, ...)"""
import bpy, os, numpy as np
def blur(a, r):
    # размытие через уменьшение: быстро и без посторонних библиотек
    if r < 1: return a
    n = max(1, int(r / 3)); h, w = a.shape[:2]; H, W = -(-h // n) * n, -(-w // n) * n; b = np.pad(a, ((0, H - h), (0, W - w), (0, 0)), "edge").reshape(H // n, n, W // n, n, -1).mean((1, 3)); s = r / n; k = np.exp(-np.arange(-int(3 * s) - 1, int(3 * s) + 2) ** 2 / (2 * s * s)); k /= k.sum(); m = len(k) // 2
    for ax in (0, 1): q = np.pad(b, [(m, m) if i == ax else (0, 0) for i in range(3)], "edge"); b = sum(k[i] * np.take(q, np.arange(i, i + b.shape[ax]), ax) for i in range(len(k)))
    return samp(b, (np.arange(h) + .5) / n - .5, (np.arange(w) + .5) / n - .5, grid=True)
def samp(a, y, x, grid=False):
    if grid: y, x = np.meshgrid(y, x, indexing="ij")
    y, x = np.clip(y, 0, a.shape[0] - 1), np.clip(x, 0, a.shape[1] - 1); y0, x0 = y.astype(int), x.astype(int); y1, x1 = np.minimum(y0 + 1, a.shape[0] - 1), np.minimum(x0 + 1, a.shape[1] - 1); fy, fx = (y - y0)[..., None], (x - x0)[..., None]
    return (a[y0, x0] * (1 - fx) + a[y0, x1] * fx) * (1 - fy) + (a[y1, x0] * (1 - fx) + a[y1, x1] * fx) * fy
def shoot(sc, path, sun, cam, haze=(), tint=((.6, .55, .62), (1.6, 1, .6)), rays=.55, flare=1.0, exposure=0.0, disc=1.0, sat=1.28, clear=None):
    vl = sc.view_layers[0]; vl.use_pass_z = True; sc.use_nodes = True; T = sc.node_tree; T.nodes.clear(); rl = T.nodes.new("CompositorNodeRLayers"); base = path[:-4] + "_"; fo = T.nodes.new("CompositorNodeOutputFile"); fo.base_path = os.path.dirname(path); fo.format.file_format = "OPEN_EXR"; fo.format.color_depth = "32"; fo.file_slots.clear(); nm = os.path.basename(base)
    for s in ("Image", "Depth"): fo.file_slots.new(nm + s); T.links.new(rl.outputs[s], fo.inputs[nm + s])
    co = T.nodes.new("CompositorNodeComposite"); T.links.new(rl.outputs["Image"], co.inputs[0]); bpy.ops.render.render(); f = "%04d.exr" % sc.frame_current
    def rd(s): im = bpy.data.images.load(base + s + f); w, h = im.size; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, im.channels)[::-1]
    a, z = rd("Image")[..., :3].astype(np.float64), rd("Depth")[..., 0].astype(np.float64); np.savez_compressed(path[:-4] + "_raw.npz", a=a.astype(np.float16), z=z.astype(np.float32), **({} if clear is None else dict(clear=clear.astype(np.float16)))); [os.remove(base + s + f) for s in ("Image", "Depth")]
    finish(sc, a, z, path, sun, cam.data.angle, cam.data.shift_x, cam.data.shift_y, haze, tint, rays, flare, exposure, disc, sat, clear)
def finish(sc, a, z, path, sun, angle, shx, shy, haze, tint, rays, flare, exposure, disc, sat=1.28, clear=None):
    h, w = a.shape[:2]; tw = 2 * np.tan(angle / 2); px = w / tw; sx, sy = w / 2 + (sun[0] - shx * tw) * px, h / 2 - (sun[1] - shy * tw) * px; Y, X = np.mgrid[0:h, 0:w].astype(np.float64); D = np.hypot(X - sx, Y - sy) / w; sky = (z > 1e6)[..., None].astype(float); near = np.exp(-(D / .15) ** 2)[..., None]; c0, c1 = np.array(tint[0]), np.array(tint[1]); hz = c0 * (1 - near) + c1 * near
    for z0, z1, k, pw in haze: q = (np.clip((np.log(np.maximum(z, 1)) - np.log(z0)) / (np.log(z1) - np.log(z0)), 0, 1) ** pw * k)[..., None] * (1 - sky); q = q if clear is None else q * (1 - clear[..., None]); a = a * (1 - q) + hz * q
    # солнце и сияние вокруг, закрытое тем, что ближе
    vis = blur(sky, 3)[int(np.clip(sy, 0, h - 1)), int(np.clip(sx, 0, w - 1)), 0]; a = a + sky * (np.exp(-(D / .011) ** 6)[..., None] * np.array((40, 29, 15)) * disc + np.exp(-D / .02)[..., None] * np.array((3.2, 1.7, .6)) * disc)
    # лучи: смазать яркое небо от солнца наружу
    src = np.minimum(a, 5) * sky * np.exp(-(D / .1) ** 2)[..., None]; s4 = src[::4, ::4]; r = np.zeros_like(s4); yy, xx = np.mgrid[0:s4.shape[0], 0:s4.shape[1]].astype(np.float64); n = 70
    for i in range(n): t = 1 - i / n * .85; r += samp(s4, sy / 4 + (yy - sy / 4) * t, sx / 4 + (xx - sx / 4) * t) * (.965 ** i)
    r = blur(samp(r / n, np.arange(h) / 4, np.arange(w) / 4, grid=True), w / 500); a = a + r * rays * 2.2
    br = np.maximum(a - 1.1, 0); br = np.minimum(br, 12); a = a + sum(blur(br, w * s) * k for s, k in ((.003, .14), (.01, .09), (.03, .05), (.09, .025)))
    # цвет: тени холоднее, света теплее, насыщенность выше
    lu = (a @ np.array((.2126, .7152, .0722)))[..., None]; a = np.maximum(lu + (a - lu) * sat, 0); k = np.clip(lu / .5, 0, 1); a = a * ((1 - k) * np.array((.9, .98, 1.12)) + k * np.array((1.05, 1, .94)))
    # блики стёкол: линия от солнца через центр кадра, полоса и звезда
    if flare: 
        e = flare * .5 * float(vis > .2); cx, cy = w / 2, h / 2; f = np.zeros_like(a)
        def ghost(t, rad, col, soft=.12, ring=0): d = np.hypot(X - (sx + (cx - sx) * t), Y - (sy + (cy - sy) * t)) / w / rad; m = 1 / (1 + np.exp((d - 1) / soft)); m = m * (.35 + .65 * np.clip(d, 0, 1) ** 3) if not ring else np.exp(-((d - 1) / soft) ** 2); return m[..., None] * np.array(col)
        for q in ((.55, .012, (.5, .32, .12)), (.9, .026, (.1, .22, .16)), (1.35, .016, (.34, .2, .1)), (1.75, .05, (.07, .1, .2)), (2.15, .022, (.3, .16, .08)), (2.6, .075, (.06, .13, .1))): f += ghost(*q)
        f += ghost(0, .105, (.16, .07, .03), .06, 1) * .7; f += (np.exp(-np.abs(Y - sy) / (h * .0035)) * np.exp(-np.abs(X - sx) / (w * .16)))[..., None] * np.array((1.1, .6, .34)); an = np.arctan2(Y - sy, X - sx); f += ((np.abs(np.cos(an * 3 + .4)) ** 60 * np.exp(-D / .035)) + .5 * np.abs(np.cos(an * 5 + 1.1)) ** 90 * np.exp(-D / .02))[..., None] * np.array((2.6, 1.7, .9)); a = a + f * e
    im = bpy.data.images.new("fin", w, h, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"; im.pixels.foreach_set(np.dstack([a * 2 ** exposure, np.ones((h, w))])[::-1].astype(np.float32).ravel()); sc.render.image_settings.file_format = "PNG"; im.save_render(path, scene=sc)

if __name__ == "__main__" and "--" in os.sys.argv:
    # переснять обработку без рендера: blender -b --factory-startup -P tools/icons/film.py -- картинка.png "dict(...)"
    A = os.sys.argv[os.sys.argv.index("--") + 1:]; d = np.load(A[0][:-4] + "_raw.npz"); sc = bpy.context.scene; q = eval(A[1]); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = q.pop("look", "AgX - Medium High Contrast"); sc.view_settings.exposure = q.pop("ev", 0)
    finish(sc, d["a"].astype(np.float64), d["z"].astype(np.float64), A[2], **q, clear=d["clear"].astype(np.float64) if "clear" in d else None)
