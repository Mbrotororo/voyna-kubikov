# эдит 3 «зима»: 16:9, 60 кадров, звук «Богдана» 22.33 с, удар .54067 с, первый на .265. Кадры по 4 удара (2.2 с)
OUT = "out/voyna_zima_16x9.mp4"; W, H, FPS = 1920, 1080, 60
T = .54067; END = 22.33; MUSIC = ("tishina90.wav", 0); HEAD = .02; TAIL = .6; MAXRATE = "32M"
LOOK = dict(contrast=.12, sat=1.1, sharp=.22, glow=.06, vig=.18)
CUTS, TEXTS = [], []; now = [0.0]; B = lambda k: .265 + k * T
def c(f, a, t1, name=None, v=1.0, y=.72, late=.1, **k):
    L = t1 - now[0]
    if name: TEXTS.append(dict(s=name, t0=now[0] + late, t1=t1 - .05, y=y, size=168, a=.78, edge=.55, step=.045, fade=.28))
    CUTS.append(dict(f=f + "_L", a=a, b=a + L * v, n=L / T, fit=1, **{"zoom": .03, **k})); now[0] = t1
c("gus_t14_front_1", .5, B(4), "Т-14", fadein=.4)
c("gus_bmpt_trk_1", .4, B(8), "Терминатор")
c("gus_msta_rear_1", .4, B(12), "Мста-С")
c("t_ogon_leo2_2", 2.2 - 3 * T, B(17), "Леопард 2")
c("zalp2_tornado_1.5_.3", .55, B(21), "Торнадо-С", y=.8)
c("vert_uh60", 1.15, B(25), "Чёрный ястреб", y=.8)
c("tank_dom_t14_house", 3.32 - 1.5 * T, B(29))
c("dom_house", 1.0 - T, B(33))
c("obval_izba", 1.0 - T, B(37))
c("kino_tu160_side_1", .4, END, "Ту-160", y=.68, fadeout=.7)
