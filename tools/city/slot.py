"""Не больше двух тяжёлых расчётов города сразу: компьютер от перегрузки выключался. Подключается само из ckit.py и ctex.py, ждёт свободного места.
Место отпускается само, когда программа закончилась. CITY_SLOT=1 в окружении: место уже занято родителем (cpack.py)."""
import os, sys, time, tempfile
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "1")
MANY = 2; _f = None
def take():
    global _f
    if _f or os.environ.get("CITY_SLOT"): return
    import msvcrt
    d = os.path.join(tempfile.gettempdir(), "voyna_city"); os.makedirs(d, exist_ok=True); t = time.time()
    while True:
        for i in range(MANY):
            f = open(os.path.join(d, f"slot{i}"), "a+")
            try: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); _f = f; break
            except OSError: f.close()
        if _f: break
        time.sleep(.4)
    os.environ["CITY_SLOT"] = "1"
    if time.time() - t > 5: print(f"ждал очереди {time.time() - t:.0f} с", file=sys.stderr)
take()
