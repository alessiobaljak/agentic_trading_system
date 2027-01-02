"""Famiglia 3: dopo un movimento (di k minuti, misurato contro quello normale a quell'ora) il prezzo continua o torna indietro? Per ora d'entrata, k, durata, soglia; tutte le coppie insieme."""
import sys
from forex.ricerca.prova_080.comune import *
P, S = carica("P", False), carica("S", False); D, fo, sc = spese_pannello()
gruppi = {"v28": i28, "scand": [ix[c] for c in SCANDINAVE if c not in LEGATE], "emerg": [ix[c] for c in EMERGENTI]}
loc = NY.tz_localize(None); pos = pd.Series(np.arange(len(g)), index=loc); pos = pos[~pos.index.duplicated()]
tutti = pd.DatetimeIndex(sorted(set(giorno[giorno >= "2015-06-01"]))); tutti = tutti[tutti.dayofweek < 5]
def idx(m): p = pos.reindex(tutti - pd.Timedelta(hours=7) + pd.Timedelta(minutes=m)).to_numpy(); return p      # m = minuti dalle 17:00 di New York
def prezzo(M, p): x = np.full((len(tutti), 48), np.nan); ok = ~np.isnan(p); x[ok] = M[p[ok].astype(int)]; return x
nt = {s: np.stack([spese.notte(c, tutti.where(tutti >= "2015-12-30", pd.Timestamp("2015-12-30")), s) for c in TUTTE], 1) for s in (1, -1)}
righe = []; A = tutti.year.to_numpy()
for m in range(120, 1440, 60):                       # entrata dalle 19:00 alle 16:00 di New York
    p0 = idx(m); E = prezzo(P, p0); S0 = prezzo(S, p0); De, Se = prezzo(D, p0), prezzo(sc, p0)
    for k in (30, 60, 120, 240, 480, 1440):
        q = m - k
        pk = idx(q) if q >= 0 else None
        if q >= 0: Sk = prezzo(S, pk) if not (q < 90) else prezzo(S, idx(90))
        else: Sk = np.vstack([np.full((1, 48), np.nan), prezzo(S, idx(q + 1440))[:-1]])
        r = np.log(S0 / Sk); v = pd.DataFrame(r).rolling(60, min_periods=40).std().shift(1).to_numpy(); z = r / v
        for h in (30, 60, 120, 240, 480, 720, 1440):
            u = m + h
            if 1410 <= u < 1440 + 90 and h != 1440: continue
            if u < 1440: pu = idx(u); U, Du, Su = prezzo(P, pu), prezzo(D, pu), prezzo(sc, pu); ng = 0
            else:
                pu = idx(u - 1440); sposta = lambda x: np.vstack([x[1:], np.full((1, 48), np.nan)]); U, Du, Su = [sposta(prezzo(M, pu)) for M in (P, D, sc)]; ng = 1
            f = U / E - 1; f[np.abs(f) > .2] = np.nan
            for nome, J in gruppi.items():
                for lo, hi in ((1, 2), (2, 99)):
                    s = np.sign(z[:, J]) * ((np.abs(z[:, J]) >= lo) & (np.abs(z[:, J]) < hi)); ok = (s != 0) & ~np.isnan(f[:, J]) & (A >= 2016)[:, None]
                    if ok.sum() < 200: continue
                    x = np.where(ok, s * f[:, J], 0); g1 = x.sum(1); n1 = ok.sum(1); per = g1 / np.maximum(n1, 1); gg_ = n1 > 0; lor = x[ok].mean()
                    lato = np.sign(lor); c = np.where(s * lato > 0, De[:, J], Du[:, J]) + Se[:, J] + Su[:, J] - ng * np.where(s * lato > 0, nt[1][:, J], nt[-1][:, J]); cm = np.nanmean(c[ok])
                    cl = np.nansum(np.where(ok, x * lato - c, 0), 1) / np.sqrt(np.maximum(n1, 1)); cg = np.nansum(np.where(ok, x * lato, 0), 1) / np.sqrt(np.maximum(n1, 1)); B = A >= 2016
                    an = [np.nansum(np.where(ok, x * lato - c, 0)[A == y]) / max(1, ok[A == y].sum()) * 1e4 for y in range(2016, 2021)]
                    righe.append((nome, (17 + m // 60) % 24, k, h, lo, "segue" if lato > 0 else "torna", ok.sum(), lor * lato * 1e4, cm * 1e4, (lor * lato - cm) * 1e4, cg[B].mean() / cg[B].std() * B.sum() ** .5, cl[B].mean() / cl[B].std() * B.sum() ** .5, *an))
t = pd.DataFrame(righe, columns="gruppo ora k h z verso n lordo costo netto t_lordo t_netto a16 a17 a18 a19 a20".split()); t.to_csv(DOVE / "f3.csv", index=False)
print(len(t)); print(t.sort_values("t_netto", ascending=False).head(25).round(2).to_string(index=False)); print(t.sort_values("t_lordo", ascending=False).head(25).round(2).to_string(index=False))
print((t.t_lordo > 3).groupby([t.gruppo, t.verso]).agg(["mean", "size"]).round(3))
