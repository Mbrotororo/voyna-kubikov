# эдит 2 «техника»: 16:9, 60 кадров, звук d34thboy 31.4 с, удар .47562 с, первый на .325, взрыв музыки на 34-м ударе (16.5 с). Кадры по 2-2.5 с
OUT = "out/voyna_tehnika_16x9.mp4"; W, H, FPS = 1920, 1080, 60
T = .47562; END = 31.4; MUSIC = ("tishina90.wav", 0); HEAD = .02; TAIL = .6; MAXRATE = "32M"
LOOK = dict(contrast=.12, sat=1.1, sharp=.22, glow=.08, vig=.18)
CUTS, TEXTS = [], []; now = [0.0]; B = lambda k: .325 + k * T
def c(f, a, t1, name=None, v=1.0, y=.72, late=.1, **k):
    L = t1 - now[0]
    if name: TEXTS.append(dict(s=name, t0=now[0] + late, t1=t1 - .05, y=y, size=168, a=.74, edge=.5, step=.045, fade=.28))
    CUTS.append(dict(f=f + "_L", a=a, b=a + L * v, n=L / T, fit=1, **{"zoom": .03, **k})); now[0] = t1
c("gus_t90m_front_1", .5, B(5), "Т-90М", fadein=.4)
c("gus_tiger2_trk_-1", .4, B(10), "Королевский тигр")
c("gus_btr82_rear_-1_22", .6, B(15), "БТР-82А")
c("gus_abramsx_trk_1", .4, B(20), "AbramsX")
c("gus_tunguska_front_-1", .6, B(25), "Тунгуска")
c("gus_m1a2_front_-1_2", .5, B(29.5), "Абрамс")
c("t_ogon_tiger2_-1", 2.2 - 4.5 * T, B(36))  # выстрел ровно на взрыв музыки
c("zalp2_bm13", .55, B(41), "Катюша", y=.8)
c("vert_mi24", 1.15, B(46), "Ми-24", y=.8)
c("tank_dom_abramsx", 3.32 - 2 * T, B(51), "Каждый дом можно сломать", y=.84)
c("bomba_su34", 1.0, B(56), "Су-34", y=.84)
c("atom", 1 - 1.25 * T, END, "Ядерный удар", v=1.25, y=.84, late=1.0, fadeout=.7)
