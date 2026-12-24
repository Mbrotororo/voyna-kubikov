# эдит «всё ломается»: трек ural121 с восьмого удара, вспышка ядерки точно на ударе 47 трека (39 от начала)
OUT = "out/voyna_razrushenie.mp4"; W, H, FPS = 1080, 1920, 60
T = .49588; MUSIC = ("ural121.wav", .5235 + 8 * T); HEAD = .02; TAIL = .9
LOOK = dict(contrast=.14, sat=1.1, sharp=.3, glow=.12, vig=.2)
CUTS = []; now = [0.0]
def c(f, a, b, n, **k): CUTS.append(dict(f=f + "_P", a=round(a, 3), b=round(b, 3), n=n, **k)); now[0] += n
def s(f, a, n, v=1.0, **k): c(f, a, a + n * T * v, n, **k)

# тихое вступление: очередь по стене в замедлении, танк выходит на дом
c("stena_house_v", 1.25, 2.35, 3, flow=True, zoom=.05)
c("tank_dom_cabin", .75, 1.95, 2, ze=.4)
c("tank_dom_cabin", 2.3, 3.2, 2, ramp="out", p=1.5, zoom=.07)
# 7: первый удар
c("tank_dom_cabin", 3.2, 4.4, 2, ramp="in", punch=.12, flash=.45, shake=.8)
c("bomba", 1.2, 1.95, 1)
c("bomba", 2.0, 3.3, 2, ramp="in", punch=.1, shake=.7)
c("dom_izba", .94, 1.62, 1, punch=.1, flash=.25, shake=.7)
c("dom_house", .98, 1.66, 1, punch=.1, flash=.25, shake=.7)
c("obval_izba_z", .96, 1.62, 1, punch=.1, flash=.25, shake=.7)
# 15: сверху
c("voronka", .58, 1.75, 2, ramp="in", punch=.14, flash=.45, shake=.9, rgb=3)
c("t_ogon_kv2", 2.17, 2.62, 1, punch=.1, flash=.3, shake=.8)
c("dom", .94, 1.6, 1, punch=.1, flash=.25, shake=.7)
c("stena_izba", 2.92, 4.15, 2, ramp="io", punch=.08, shake=.6)
c("vert_ah64_2", 2.3, 2.95, 1, punch=.08, shake=.4)
c("obval_b", .96, 1.62, 1, punch=.1, flash=.25, shake=.7)
# 23: дом валится целиком и рассыпается
c("stena_house", 2.86, 4.25, 2, punch=.12, flash=.35, shake=.8, rgb=3)
c("t_ogon_tiger2_1", 2.18, 2.64, 1, punch=.1, flash=.3, shake=.8)
c("dom_b", 1.0, 1.66, 1, punch=.08, shake=.6)
c("zalp2", .9, 2.2, 2, punch=.08, flash=.25, shake=.5)
c("ulica", 2.9, 3.6, 1, punch=.08, shake=.4)
c("t_ogon_maus_4_1", 2.17, 2.62, 1, punch=.1, flash=.3, shake=.8)
# 31: улица целиком
c("ulica", 3.6, 5.0, 2, punch=.12, flash=.35, shake=.6, rgb=3)
c("stena_cabin", 2.95, 3.75, 1, punch=.08, shake=.6)
c("t_ogon_t14", 2.18, 2.64, 1, punch=.1, flash=.3, shake=.8)
c("stena_house_v", 2.9, 4.15, 2, punch=.1, shake=.7, ze=.3)
# 37: тишина, бомбардировщик; 39: ядерный удар
c("samolet_tu160_260", .75, 1.35, 1, zoom=.05)
c("atom", .55, 1.04, 1, zoom=-.03)
c("atom", 1.05, 8.7, 12, ramp="in", p=1.25, punch=.1, flash=.6, shake=1.0, fadeout=1.0)
assert abs(now[0]-51)<1e-6, now
