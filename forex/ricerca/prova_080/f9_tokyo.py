"""Famiglia 9: attorno al cambio di riferimento di Tokyo (9:55), nei giorni che finiscono per 5 e 0 (pagamenti) e negli altri; e il percorso medio della giornata delle coppie più economiche."""
from forex.ricerca.prova_080.motore import *
d = GG; fer = pd.bdate_range("2012-12-01", "2021-01-31")
def gotobi(d):
    out = set()
    for a in range(2013, ar.FINE.year + 1):
        for m in range(1, 13):
            fm = pd.Timestamp(a, m, 1) + pd.offsets.MonthEnd(0)
            for x in (5, 10, 15, 20, 25, 30):
                t = pd.Timestamp(a, m, min(x, fm.day))
                while t.dayofweek > 4: t -= pd.Timedelta(days=1)
                out.add(t)
            t = fm
            while t.dayofweek > 4: t -= pd.Timedelta(days=1)
            out.add(t)
    return d.isin(list(out))
if __name__ == "__main__":
    go = gotobi(GG); j = ix["USDJPY"]; prezzi = {m: prendi(P, posto("TK", m))[:, j] for m in range(450, 960, 15)}
    for a, u in ((480, 590), (480, 595), (510, 595), (540, 595), (570, 595), (595, 630), (595, 660), (595, 720), (595, 900), (600, 720), (600, 900)):
        x = prendi(P, posto("TK", u))[:, j] / prendi(P, posto("TK", a))[:, j] - 1; r = []
        for n, q in (("pagamenti", go & IN), ("altri", ~go & IN)):
            y = x[q] * 1e4; r.append((n, round(np.nanmean(y), 2), round(np.nanmean(y) / np.nanstd(y) * np.isfinite(y).sum() ** .5, 1), [round(np.nanmean(y[GA[q] == k]), 1) for k in range(2016, 2021)]))
        print(f"{a // 60}:{a % 60:02d}-{u // 60}:{u % 60:02d}", r)
    for c in ("EURUSD", "USDJPY", "GBPUSD", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD", "EURGBP", "EURJPY", "USDNOK", "USDSEK", "USDMXN", "USDZAR", "USDTRY"):
        base = np.log(prendi(S, posto("LO", 0))[:, ix[c]]); r = [round(float(np.nanmean((np.log(prendi(S, posto("LO", m))[:, ix[c]]) - base)[IN]) * 1e4), 1) for m in range(60, 1261, 60)]; print(c, r)
