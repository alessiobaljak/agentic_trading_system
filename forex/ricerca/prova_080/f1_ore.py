"""Famiglia 1: ora fissa d'entrata e durata fissa, ogni coppia, comprare o vendere. Uso: f1_ore FUSO"""
import sys
from forex.ricerca.prova_080.comune import *
z = sys.argv[1]; T = FUSI[z]; D, fo, sc = spese_pannello(); P = carica("P", False)
d0 = T.tz_localize(None).normalize(); tutti = pd.DatetimeIndex(sorted(set(d0[(g >= "2016-01-01")]))); pos = pd.Series(np.arange(len(g)), index=T.tz_localize(None)); pos = pos[~pos.index.duplicated()]
ore = list(range(0, 1440, 30)); durate = [30, 60, 120, 180, 240, 360, 480, 720, 1440]; righe = []
def q(min_): return pos.reindex(tutti + pd.Timedelta(minutes=min_)).to_numpy()
notte = {k: (spese.notte(k, tutti, 1), spese.notte(k, tutti, -1)) for k in TUTTE}
rng = np.random.default_rng(1); segni = rng.choice([-1, 1], (200, len(tutti)))
A = tutti.year.to_numpy(); W = tutti.dayofweek.to_numpy(); mx = np.zeros(200)
for e in ore:
    a = q(e)
    for h in durate:
        if (e % 60) and h in (720, 1440): continue
        b = q(e + h); ok = ~np.isnan(a) & ~np.isnan(b); ia, ib = np.where(ok, a, 0).astype(int), np.where(ok, b, 0).astype(int)
        R = np.where(ok[:, None], P[ib] / P[ia] - 1, np.nan); cv = D[ib] + sc[ia] + sc[ib]; cc = D[ia] + sc[ia] + sc[ib]; vietato = ((mny[ia] >= 1000) & (mny[ia] < 1110)) | ((mny[ib] >= 1000) & (mny[ib] < 1110)); R[vietato] = np.nan
        R[~(np.abs(R) < .2)] = np.nan
        n = np.sum(~np.isnan(R), 0); m = np.nanmean(R, 0); s = np.nanstd(R, 0); cl = np.nanmean(np.where(np.isnan(R), np.nan, cc), 0); cs = np.nanmean(np.where(np.isnan(R), np.nan, cv), 0); c = np.where(m > 0, cl, cs)
        if z == "NY":
            sg = segni @ np.nan_to_num(R); mx = np.maximum(mx, np.nanmax((np.abs(sg) / n - c) / s * np.sqrt(n), 1))
        an = np.stack([np.nanmean(R[A == y], 0) if (A == y).any() else np.full(48, np.nan) for y in range(2016, 2021)])
        for j, k in enumerate(TUTTE):
            if n[j] < 300: continue
            l = np.sign(m[j]); righe.append((z, k, e // 60 + e % 60 / 100, h, int(l), n[j], m[j] * l * 1e4, c[j] * 1e4, (m[j] * l - c[j]) * 1e4, m[j] * l / s[j] * np.sqrt(n[j]), (m[j] * l - c[j]) / s[j] * np.sqrt(n[j]), *(an[:, j] * l * 1e4)))
t = pd.DataFrame(righe, columns="fuso coppia ora durata lato n lordo costo netto t_lordo t_netto a16 a17 a18 a19 a20".split()); t.to_csv(DOVE / f"f1_{z}.csv", index=False)
print(t.sort_values("t_netto", ascending=False).head(40).round(2).to_string(index=False)); print(len(t), "t netto massimo su segni a caso: mediana, 95", np.quantile(mx, [.5, .95]).round(2))
