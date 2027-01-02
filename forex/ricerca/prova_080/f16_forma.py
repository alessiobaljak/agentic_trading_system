"""Famiglia 16: la forma del ritorno: pendenza anno per anno, per ampiezza, con i movimenti della sera e del giorno; tutte le coppie."""
from forex.ricerca.prova_080.f15_fix_coppie import *
BU = [ix[c] for c in TUTTE if c not in LEGATE + ["USDTRY", "EURTRY", "EURCZK"]]
def pend(x, y, q):
    q = q & np.isfinite(x) & np.isfinite(y); num = np.where(q, x * y, 0).sum(1); den = np.where(q, x * x, 0).sum(1); b = num.sum() / den.sum(); e = num - b * np.where(q, x * x, 0).sum(1); return b, num.sum() / np.sqrt((e ** 2).sum())
if __name__ == "__main__":
    vg = pd.DataFrame(np.log(p(960))).diff().rolling(60, min_periods=40).std().shift(1).to_numpy(); y9 = np.log(np.vstack([p(540)[1:], np.full((1, 48), np.nan)]) / p(962)) / vg
    B = np.zeros(48, bool); B[BU] = True; lg = lambda m: np.log(p(m))
    seg = {"15:30-16:01": lg(961) - lg(930), "15:45-16:01": lg(961) - lg(945), "15:55-16:01": lg(961) - lg(955), "15:30-15:55": lg(955) - lg(930), "15:00-15:30": lg(930) - lg(900), "13:30-15:00": lg(900) - lg(810), "12-13:30": lg(810) - lg(720), "8-12": lg(720) - lg(480), "0-8": lg(480) - lg(5)}
    for n, r in seg.items():
        x = np.clip(r / vg, -3, 3); print(f"{n:12s}", "tutti", [round(v, 3) for v in pend(x, y9, IN[:, None] & B)], "anni", [round(pend(x, y9, (GA == a)[:, None] & B)[0], 3) for a in range(2013, 2021)], "t", [round(pend(x, y9, (GA == a)[:, None] & B)[1], 1) for a in range(2013, 2021)])
    x = seg["15:30-16:01"] / vg; q0 = IN[:, None] & B
    for a, b in ((0, .1), (.1, .2), (.2, .3), (.3, .45), (.45, .6), (.6, .9), (.9, 9)): q = q0 & (np.abs(x) >= a) & (np.abs(x) < b); print("ampiezza", a, b, q.sum(), [round(v, 3) for v in pend(x, y9, q)])
    print("-- entrata piu tardi, segnale = movimento fino a quell'ora dalle 16:02")
    for e in (1020, 1065, 1080, 1140, 1200, 1230):
        yy = np.log(np.vstack([p(540)[1:], np.full((1, 48), np.nan)]) / p(e)) / vg
        for a in (962, e - 30, e - 60, 930): x = np.clip((lg(e - 1) - lg(a)) / vg, -3, 3); print(e // 60, e % 60, "da", a // 60, a % 60, [round(v, 3) for v in pend(x, yy, q0)], [round(pend(x, yy, (GA == k)[:, None] & B)[0], 3) for k in range(2013, 2021)])
    print("-- uscita"); x = np.clip(seg["15:30-16:01"] / vg, -3, 3)
    for u, dg in ((970, 0), (990, 0), (1020, 0), (1080, 0), (1140, 0), (1200, 0), (60, 1), (180, 1), (300, 1), (420, 1), (480, 1), (540, 1), (600, 1), (660, 1), (720, 1), (780, 1), (840, 1), (900, 1), (960, 1), (1080, 1)):
        U = p(u) if dg == 0 else np.vstack([p(u)[1:], np.full((1, 48), np.nan)]); yy = np.log(U / p(962)) / vg; print(u // 60, dg, [round(v, 3) for v in pend(x, yy, q0)], [round(pend(x, yy, (GA == k)[:, None] & B)[0], 3) for k in range(2013, 2021)])
