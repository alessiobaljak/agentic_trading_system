"""Famiglia 24: il dollaro prima e dopo i cambi di riferimento (Londra 16:00, Banca centrale europea 14:15 di Francoforte, Tokyo 9:55), senza nessun segnale: media della giornata per valuta e anno."""
from forex.ricerca.prova_080.f22_scansione import *
from forex.ricerca.prova_080.f6_valute_fix import KV, VAL
def vd(x): return np.stack([s * x[:, j] for j, s in KV], 1)
if __name__ == "__main__":
    def riga(n, a, b, q=None):
        y = vd(lm(b) - lm(a)) * 1e4; y[np.abs(y) > 500] = np.nan; q = np.ones(len(GG), bool) if q is None else q; m = np.nanmean(y[:, :7], 1); t = np.nanmean(m[IN & q]) / np.nanstd(m[IN & q]) * (IN & q).sum() ** .5
        print(f"{n:30s} paniere {np.nanmean(m[IN & q]):5.2f} t {t:5.2f}", [round(float(np.nanmean(m[(GA == a_) & q])), 1) for a_ in range(2013, 2021)], "valute", {v: round(float(np.nanmean(y[IN & q, i])), 1) for i, v in enumerate(VAL)})
    for u in (980, 1020, 1080, 1200, 1230, 1500, 1620, 1740, 1860, 1920, 1980, 2040, 2100, 2160): riga(f"16:02 -> {u % 1440 // 60}:{u % 60:02d}", 962, u)
    for a, b in ((480, 795), (480, 660), (540, 795), (600, 795), (660, 795), (720, 795), (796, 840), (796, 900), (796, 957), (840, 957), (900, 957), (930, 957), (930, 961)): riga(f"{a // 60}:{a % 60:02d} -> {b // 60}:{b % 60:02d}", a, b)
    for d in range(5): riga(f"16:02 -> 9:00 giorno {d}", 962, 1980, GG.dayofweek.to_numpy() == d)
