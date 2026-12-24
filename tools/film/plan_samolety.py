# эдит 1 «все самолёты»: 16:9, 60 кадров. Звук finsky 23.47 с ставится два раза подряд: список (тихо), 7 самолётов, 5 бомбардировщиков (тихо), 7 самолётов, Су-57
OUT = "out/voyna_samolety.mp4"; W, H, FPS = 1920, 1080, 60
T = .5045; DROP = 7.255; PASS = 23.47; MUSIC = ("tishina90.wav", 0); HEAD = .02; TAIL = .6; MAXRATE = "32M"
LOOK = dict(contrast=.12, sat=1.1, sharp=.22, glow=.08, vig=.18)
CUTS, TEXTS, CARD = [], [], []; now = [0.0]
def c(f, a, t1, name=None, v=1.0, **k):
    """дубль f с секунды a до момента ролика t1; v — скорость показа"""
    L = t1 - now[0]
    if name: TEXTS.append(dict(s=name, t0=now[0] + .1, t1=t1 - .05, y=.68, size=176, a=.74, edge=.5, step=.05, fade=.28))
    CUTS.append(dict(f=f + "_L", a=a, b=a + L * v, n=L / T, fit=1, **{"zoom": .035, **k})); now[0] = t1
N = ["МиГ-21", "МиГ-23", "МиГ-27", "МиГ-25", "МиГ-31", "МиГ-29", "МиГ-35", "Су-17", "Ф-4 Фантом", "3М", "Ту-160", "Б-2", "SR-71 Чёрный дрозд", "Су-24", "Су-25", "Су-27", "Су-30СМ", "Су-33", "Су-34", "Су-35С", "Су-57"]
F = "mig21_side_1 mig23_nose_-1 mig27_low_1 mig25_tail_-1 mig31_far_1 mig29_top_-1 mig35_nose_1 su17_side_-1 f4_nose_1 m3_far_-1 tu160_side_1 b2_top_1_2.3 sr71_tail_-1 su24_side_1 su25_low_-1 su27_nose_1 su30_far_-1 su33_tail_1 su34_nose_-1 su35_top_1 su57_side_-1".split()
LIST = 5.05  # до этого момента экран со списком
for i, n in enumerate(N): TEXTS.append(dict(s=n, t0=.25 + i * .19, t1=LIST, x=.075 if i < 11 else .30, left=True, y=.115 + (i if i < 11 else i - 11) * .077, size=62, a=.96, edge=0, step=.022, fade=.25))
CARD.append(dict(img="../../art/icons/hud/v_su57.png", t0=.25, t1=LIST, box=(.555, .5, .40), grow=2.6, fill=3.0))
c("kino_mig21_side_1", 0, LIST, dark=1)
q = lambda i: ("kino_" + F[i], .25, )
c("kino_" + F[0], .4, DROP, N[0], fadein=.35)
for i in range(1, 8): c("kino_" + F[i], .4, DROP + i * 4 * T, N[i], flash=.3 if i == 1 else 0)
Q0 = now[0]; Q1 = PASS + DROP
for i in range(8, 13): c("kino_" + F[i], .5, Q0 + (Q1 - Q0) * (i - 7) / 5, N[i])
for i in range(13, 20): c("kino_" + F[i], .4, PASS + DROP + (i - 12) * 4 * T, N[i], flash=.3 if i == 13 else 0)
c("kino_" + F[20], .4, 2 * PASS - .02, N[20], fadeout=.7)
