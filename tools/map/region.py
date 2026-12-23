"""python region.py карта имя x z полуразмер: высоты, покров и растения куска карты, посчитанные кодом игры (для view.sh)"""
import sys, json, os; ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME + "/../studio"); from luapy import *; import numpy as np
kind, name, cx, cz, R = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6]); g = Game(); Map = g.shared("Map"); Gr = g.shared("Ground"); Map["load"](kind, 1)
H = Gr["height"]; far = Gr["Far"][kind]; far = far if far else Gr["Paint"][kind]; K = lambda c: (96, 88, 80) if c == 'road' else far[c][2]; s = 7.; n = int(2 * R / s) + 1; X = cx - R + np.arange(n) * s; Z = cz - R + np.arange(n) * s
A = np.array([[H(float(x), float(z)) for x in X] for z in Z]); gz, gx = np.gradient(A, s); sl = np.sqrt(gx ** 2 + gz ** 2)
cov = [[Gr["cover"](float(X[i]), float(Z[j]), float(A[j, i]), float(sl[j, i])) for i in range(n)] for j in range(n)]; col = np.array([[K(c) for c in r] for r in cov], np.uint8); free = np.array([[bool(Gr["free"](float(x), float(z), 2.)) for x in X] for z in Z])
Pr = g.shared("MapProps"); L = []; Pr["each"](cx - R, cz - R, cx + R, cz + R, lambda p: L.append([p["kind"], int(p["var"]), p["x"], p["y"], p["z"], p["s"], p["rot"]]))
I = [[i["kind"], int(i["var"]), i["rot"], i["at"].X, i["at"].Y, i["at"].Z, i["size"].X, i["size"].Z] for i in Map["Items"].arr() if abs(i["at"].X - cx) < R and abs(i["at"].Z - cz) < R]
np.savez(f"{ME}/_out/reg_{name}.npz", A=A, col=col, X=X, Z=Z, cov=np.array(cov), free=free); json.dump(dict(props=L, items=I, h0=H(cx, cz)), open(f"{ME}/_out/reg_{name}.json", "w")); print(name, "растений", len(L), "построек", len(I), "высота", round(H(cx, cz)))
