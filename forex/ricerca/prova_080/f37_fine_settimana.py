"""Famiglia 37: il salto del fine settimana (venerdi 20:45 - lunedi 0:30 di Londra) e la fine del mese (borsa americana dall'inizio del mese contro il dollaro verso il cambio dell'ultimo giorno)."""
from forex.ricerca.prova_080.f34_abitudini_ottime import *
from forex.ricerca.prova_080.f16_forma import pend, BU
from forex.ricerca.prova_080.f10_altri import SA, pr
from forex.ricerca.prova_080.f6_valute_fix import KV
B = np.zeros(48, bool); B[BU] = True
if __name__ == "__main__":
    lun = (GG.dayofweek.to_numpy() == 0); ieri = lambda x: np.vstack([np.full((1, 48), np.nan), x[:-1]])
    gap = lg(30) - ieri(lg(1230)); ven = ieri(lg(1230) - lg(480)); sett = ieri(lg(1230)) - np.vstack([np.full((5, 48), np.nan), lg(1230)[:-5]])
    for n, x in (("salto", gap), ("venerdi", ven), ("settimana", sett)):
        for u in (120, 240, 420, 540, 720, 962, 1230): y = (lg(u) - lg(30)) / VG; q = (IN & lun)[:, None] & B; print(n, "->", u // 60, [round(float(v), 3) for v in pend(np.clip(x / VG, -3, 3), y, q)], [round(float(pend(np.clip(x / VG, -3, 3), y, q & (GA == a)[:, None])[0]), 2) for a in range(2016, 2021)])
    sp = np.log(pr(SA, posto("LO", 1230))[:, 0]); d = pd.DataFrame({"m": GG.to_period("M"), "sp": sp}, index=GG); d["sp"] = d.sp.ffill(); ini = d.groupby("m").sp.first(); ult = d.groupby("m").apply(lambda x: x.index[-1]); usd = lambda a, b: -np.stack([s * (b - a)[:, j] for j, s in KV], 1)[:, :7].mean(1) * 1e4

    for lag in (1, 2, 3):
        r = []
        for m, g_ in ult.items():
            i = GG.get_loc(g_); 
            if GG[i].year < 2016: continue
            s0 = d.sp.iloc[i - lag] - ini[m]; r.append((GG[i].year, s0, *[usd(lg(a) if k == 0 else np.roll(lg(a), k, 0), lg(b))[i] for k, a, b in ((1, 962, 957), (0, 480, 957), (0, 795, 957), (0, 900, 957))]))
        r = np.array(r); print("fine mese, segnale noto", lag, "giorni prima; dollaro -segno(borsa):", [(round(float(np.nanmean(-np.sign(r[:, 1]) * r[:, c])), 1), round(float(np.nanmean(-np.sign(r[:, 1]) * r[:, c]) / np.nanstd(r[:, c]) * len(r) ** .5), 1)) for c in range(2, 6)], "tutti i mesi, dollaro:", [round(float(np.nanmean(r[:, c])), 1) for c in range(2, 6)])
