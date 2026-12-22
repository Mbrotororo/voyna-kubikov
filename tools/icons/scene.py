"""Картинка загрузки: наши танки перед пробитым домом на закате. blender -b --factory-startup -P tools/icons/scene.py -- draft|full
Итог: art/icons/load.png и четыре куска load_1..4 (Roblox ужимает картинки больше 1024)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MODE = sys.argv[-1]
SELF = HERE + "/render.py"; exec(compile(open(SELF, encoding="utf-8").read().split('if __name__ == "__main__"')[0].replace("os.path.abspath(__file__)", "os.path.abspath(SELF)"), "render", "exec"))
sc = reset(); random.seed(4); full_ = MODE == "full"
W, H = (2048, 1152) if full_ else (960, 540)
sc.render.film_transparent = False; sc.cycles.samples = 260 if full_ else 40; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = -.1; sc.cycles.max_bounces = 6; sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = 3
def put(gid, x, y, rot, yaw=0, z=0): O, dress, _ = load(gid, M.Translation((x, y, z)) @ M.Rotation(math.radians(rot), 4, "Z"), yaw); dress(False); return O
# небо: низкое солнце сбоку сзади
wn = sc.world.node_tree; sky = wn.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(9); sky.sun_rotation = math.radians(-62); sky.sun_size = math.radians(1.6); sky.sun_intensity = .5; sky.dust_density = 3.2; sky.air_density = 1.3
tc = wn.nodes.new("ShaderNodeTexCoord"); mp = wn.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 4.2); wn.links.new(tc.outputs["Generated"], mp.inputs[0]); cl = wn.nodes.new("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 2.6; cl.inputs["Detail"].default_value = 9; cl.inputs["Roughness"].default_value = .6; wn.links.new(mp.outputs[0], cl.inputs[0])
cr = wn.nodes.new("ShaderNodeMapRange"); cr.inputs[1].default_value = .48; cr.inputs[2].default_value = .72; cr.inputs[4].default_value = .8; wn.links.new(cl.outputs[0], cr.inputs[0]); mx = wn.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; wn.links.new(cr.outputs[0], mx.inputs[0]); wn.links.new(sky.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (1.5, .95, .72, 1); wn.links.new(mx.outputs[2], wn.nodes["Background"].inputs[0]); wn.nodes["Background"].inputs[1].default_value = .32
sun((70, 0, -128), 8.5, 1.2, (1, .74, .48))
# машины и дома
put("t90m", 0, 0, 6, -30); put("btr82", 68, 42, 4, -18); put("leo2", -20, 64, 2, 24); put("m1151", 16, 104, -16)
put("house2", 24, 150, 180); put("house2", 150, 210, 200); put("house2", -120, 230, 165)
def lamp(x, y, z, e, r, col): l = bpy.data.lights.new("f", "POINT"); l.energy = e; l.shadow_soft_size = r; l.color = col; o = bpy.data.objects.new("f", l); o.location = (x, y, z); sc.collection.objects.link(o)
lamp(46, 124, 24, 60000, 4, (1, .32, .06)); lamp(48, 124, 36, 40000, 4, (1, .36, .08)); lamp(42, 124, 10, 25000, 3, (1, .3, .05))
# куски дома на земле
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); cube = bpy.data.meshes.new("cube"); bm.to_mesh(cube); bm.free()
hx = ("b98a5a", "9a9a96", "7a4a34", "d8d4c8")
for i in range(420):
    a = random.random(); x, y = random.gauss(24, 44), random.uniform(6, 135); s = random.choice((1, 1, 1, 2, 2, 3)); col = random.choice(hx)
    if (x * x + y * y) < 400 or (x - 68) ** 2 + (y - 42) ** 2 < 420 or (x + 20) ** 2 + (y - 64) ** 2 < 420 or (x - 16) ** 2 + (y - 104) ** 2 < 160: continue
    o = bpy.data.objects.new("deb", cube.copy()); o.location = (x, y, s * .3); o.rotation_euler = [random.uniform(0, 6) for _ in range(3)] if random.random() < .5 else (0, 0, random.uniform(0, 6)); o.scale = (s, random.choice((1, 1, s)), 1); sc.collection.objects.link(o)
    k = "deb" + col; m = bpy.data.materials.get(k)
    if not m: m = bpy.data.materials.new(k); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = [(int(col[j:j + 2], 16) / 255) ** 2.2 * .8 for j in (0, 2, 4)] + [1]; m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9
    o.data.materials.append(m)
# дым: два столба и пыльная дымка
def smoke(x, y, z, r, h, dens, col, lean=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, location=(x + lean / 2, y, z + h / 2)); o = bpy.context.object; o.scale = (r * 2.4, r * 2.4, h); m = bpy.data.materials.new("sm"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Anisotropy"].default_value = .3
    ge = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"], sp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .055; no.inputs["Detail"].default_value = 7; no.inputs["Roughness"].default_value = .62; L.new(ge.outputs["Position"], no.inputs[0])
    def ma(op, a, b_): q = N.new("ShaderNodeMath"); q.operation = op; [L.new(w, q.inputs[i]) if hasattr(w, "links") else setattr(q.inputs[i], "default_value", w) for i, w in enumerate((a, b_))]; return q.outputs[0]
    t = ma("DIVIDE", ma("SUBTRACT", sp.outputs[2], z), h); cx = ma("ADD", x, ma("MULTIPLY", ma("POWER", ma("MAXIMUM", t, 0), 1.4), lean)); dx = ma("SUBTRACT", sp.outputs[0], cx); dy = ma("SUBTRACT", sp.outputs[1], y); d = ma("SQRT", ma("ADD", ma("MULTIPLY", dx, dx), ma("MULTIPLY", dy, dy)), 0)
    R = ma("MULTIPLY", r, ma("ADD", .35, ma("MULTIPLY", t, 1.5))); edge = ma("SUBTRACT", 1, ma("DIVIDE", d, R)); w = ma("SUBTRACT", ma("ADD", edge, ma("MULTIPLY", no.outputs[0], 2.0)), 1.12); f = ma("MULTIPLY", ma("MAXIMUM", ma("MINIMUM", w, 1), 0), ma("MAXIMUM", ma("SUBTRACT", 1, ma("POWER", ma("MAXIMUM", t, 0), 3)), 0)); L.new(ma("MULTIPLY", f, dens), v.inputs["Density"]); L.new(v.outputs[0], N["Material Output"].inputs["Volume"]); o.data.materials.append(m)
smoke(46, 130, 40, 12, 150, .6, (.035, .03, .028), 70); smoke(-150, 300, 0, 18, 190, .4, (.05, .045, .04), 85)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 160, 20)); hz = bpy.context.object; hz.scale = (900, 420, 60); m = bpy.data.materials.new("hz"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N["Principled BSDF"]); v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (.9, .72, .56, 1); v.inputs["Density"].default_value = .0007; v.inputs["Anisotropy"].default_value = .5; L.new(v.outputs[0], N["Material Output"].inputs["Volume"]); hz.data.materials.append(m)
# земля: грязь с буграми и камешками
bpy.ops.mesh.primitive_plane_add(size=900); g = bpy.context.object; md = g.modifiers.new("s", "SUBSURF"); md.subdivision_type = "SIMPLE"; md.levels = md.render_levels = 9 if full_ else 8
tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale = 7; tx.noise_depth = 6; dm = g.modifiers.new("d", "DISPLACE"); dm.texture = tx; dm.strength = 1.5; dm.mid_level = .62; dm.texture_coords = "GLOBAL"
gm = bpy.data.materials.new("g"); gm.use_nodes = True; N, L = gm.node_tree.nodes, gm.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; ge = N.new("ShaderNodeNewGeometry"); n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = .09; n1.inputs["Detail"].default_value = 12; L.new(ge.outputs["Position"], n1.inputs[0])
rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .35; rp.color_ramp.elements[0].color = (.03, .024, .016, 1); rp.color_ramp.elements[1].position = .68; rp.color_ramp.elements[1].color = (.17, .125, .075, 1); e = rp.color_ramp.elements.new(.52); e.color = (.075, .07, .034, 1); L.new(n1.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], b.inputs["Base Color"])
n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.9; n2.inputs["Detail"].default_value = 12; L.new(ge.outputs["Position"], n2.inputs[0]); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = .5; L.new(n2.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); g.data.materials.append(gm)
# камера низко перед танком
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (-27, -50, 5.2); t = V((4, 10, 13)); cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 30; cam.data.clip_end = 3000; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 44; cam.data.dof.aperture_fstop = .3
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = ROOT + ("/art/icons/load.png" if full_ else "/shots/load.png"); bpy.ops.render.render(write_still=True); print("ГОТОВО сцена")
