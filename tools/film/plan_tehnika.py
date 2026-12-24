# эдит «техника»: трек tehnika132 с начала; удар 8, акцент 24, тишина 38, главный удар 40, конец 60
OUT = "out/voyna_tehnika.mp4"; W, H, FPS = 1080, 1920, 60
T = .45455; MUSIC = ("tehnika132.wav", 0); HEAD = .02; TAIL = .9
LOOK = dict(contrast=.14, sat=1.1, sharp=.3, glow=.12, vig=.2)
CUTS = []; now = [0.0]
def c(f, a, b, n, **k): CUTS.append(dict(f=f + "_P", a=round(a, 3), b=round(b, 3), n=n, **k)); now[0] += n
c("t_ogon_maus_4_1", .3, 1.5, 3, zoom=.05, punch=.08)
c("t_edet", .9, 2.15, 3, ze=.4)
c("t_ogon", 1.0, 2.19, 2, ramp="out", p=1.5, zoom=.07)
# 8
c("t_ogon", 2.2, 3.0, 2, ramp="in", punch=.12, flash=.5, shake=.9)
c("t_ogon_kv2", 2.17, 2.6, 1, punch=.1, flash=.3, shake=.8)
c("t_ogon_t62_2_-1", 2.18, 2.62, 1, punch=.1, flash=.3, shake=.8)
c("t_edet", 2.15, 3.3, 2, ramp="io", shake=.4)
c("t_edet_btr82_3", 1.6, 2.8, 2, ramp="io", punch=.08, shake=.4)
c("vert", 1.2, 2.35, 2, zoom=.05)
c("vert", 2.4, 3.6, 2, punch=.1, shake=.5)
c("zalp2", .95, 2.2, 2, punch=.1, flash=.3, shake=.5)
c("t_edet_oplot_1", 1.65, 2.75, 2, ramp="io", shake=.4, ze=.4)
# 24
c("samolet", .9, 1.8, 2, ramp="out", p=1.4, punch=.1, flash=.3)
c("vert_ah64_2", 2.0, 3.2, 2, punch=.08, shake=.5)
c("sboku", .05, 1.2, 2, punch=.06)
c("sboku", 2.95, 4.4, 2, punch=.08, shake=.3)
c("samolet_su57_3", .9, 2.2, 2, ramp="io", punch=.08, shake=.4)
c("pvo", 1.08, 1.95, 2, ramp="in", punch=.08, flash=.25, shake=.4)
c("pvo", 2.95, 4.35, 2, punch=.08, ze=.4)
# 38
c("samolet_sr71_2_420", .5, 1.95, 2, ramp="out", p=1.5)
# 40
c("t_ogon_tiger2_1", 2.18, 2.64, 1, punch=.14, flash=.45, shake=.9, rgb=3)
c("t_ogon_t14", 2.18, 2.62, 1, punch=.12, flash=.4, shake=.9)
c("t_ogon_maus_4_1", 2.17, 2.62, 1, punch=.12, flash=.3, shake=.9)
c("zalp2_puls_1.4", 1.9, 2.65, 1, punch=.1, shake=.6)
c("vert_ka50_2", 1.35, 2.5, 2, punch=.08)
c("vert_ka50_2", 2.5, 3.8, 2, punch=.1, shake=.5)
c("tank_dom_cabin", 2.45, 3.2, 1, ze=.2)
c("tank_dom_cabin", 3.2, 4.4, 2, ramp="in", punch=.12, flash=.4, shake=.9)
c("bomba", 1.2, 1.95, 1)
c("bomba", 2.0, 3.4, 2, ramp="in", punch=.1, shake=.7)
c("samolet_su27_2", .95, 1.8, 2, ramp="out", p=1.4, punch=.06)
c("zalp2_tornado_1.5_0.3_2", 1.2, 2.6, 2, punch=.08, shake=.5)
c("samolet_tu160_260", .7, 1.55, 1, punch=.06)
c("atom", .55, 1.04, 1, zoom=-.03)
# 60
c("atom", 1.05, 4.6, 4, punch=.1, flash=.6, shake=1.0, fadeout=.7)
assert abs(now[0]-64)<1e-6, now
