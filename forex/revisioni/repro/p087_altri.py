"""Revisione prova 87, ricetta 1: seconda fonte dei prezzi (cambi ufficiali BCE), parte fissa contro parte che cambia, ritardi a caso fondo per fondo, esame rifatto, anni prima del 2016, dati.
   python3 -m forex.revisioni.repro.p087_altri"""
import numpy as np, pandas as pd
from scipy import stats
from forex.revisioni.repro import p087_conti as k

G = {a: k.flusso_gruppo(f) for a, f in k.GRUPPI.items()}; prev, pesi, _ = k.impara(G); x = k.conto(k.voluto(prev), dettaglio=True); s, Q = x["serie"], x["quote"]; g = s.index
print("== giorni senza prezzo alle 8:05, per anno (coppie-giorno su 11 x giorni)"); m = pd.DataFrame({c: k.prezzi(c).p805.reindex(g).isna() for c in k.NOMI}); print(m.sum(axis=1).groupby(g.year).sum().to_dict())
print("== stesso segnale, guadagni ai cambi ufficiali della BCE delle 14:15 (altra fonte), senza spese ne' interessi"); u = k.bce(); r = (u.shift(-1) / u - 1)
R = pd.DataFrame({c: (r[a] - r[b]) * v for c, (v, a, b, _) in k.COPPIE.items()}).reindex(g).fillna(0); e = (Q * R).sum(axis=1); print("BCE, somma per anno     ", (e.groupby(e.index.year).sum() * 100).round(1).to_dict()); print("HistData, somma per anno", (x["lordo"].sum(axis=1).groupby(g.year).sum() * 100).round(1).to_dict())
print("== parte fissa (media delle posizioni x media dei movimenti) e parte che cambia, punti")
for n, q in (("2016-24", g.year >= 2016), ("2016-20", g.year <= 2020), ("2021-24", g.year >= 2021)): a, b = Q[q], R[q]; f = float((a.mean() * b.mean()).sum() * len(a) * 100); t = float((a * b).sum().sum() * 100); print(n, "fissa", round(f, 1), "che cambia", round(t - f, 1))
print("== esame rifatto: t di Newey e West a 20 giorni, probabilita' con una serie sola")
def nw(v): v = np.asarray(v); d = v - v.mean(); n = len(v); l = d @ d / n + 2 * sum((1 - j / 21) * (d[j:] @ d[:-j]) / n for j in range(1, 21)); return v.mean() / np.sqrt(l / n)
for n, v in (("2016-24", s), ("2016-20", s[:"2020"]), ("2021-24", s["2021":])):
    t = nw(v); sh = k.sharpe(v); ne = min(len(v), (t / sh) ** 2 * 260); rr = sh / np.sqrt(260); den = np.sqrt(1 - stats.skew(v) * rr + (stats.kurtosis(v) + 2) / 4 * rr ** 2); print(n, "Sharpe", round(sh, 3), "t", round(t, 2), "probabilita'", round(float(stats.norm.cdf(rr * np.sqrt(ne - 1) / den)), 3))
rg = np.random.default_rng(87); v = s["2021":].to_numpy(); B = np.array([np.concatenate([np.take(v, range(i, i + 40), mode="wrap") for i in rg.integers(0, len(v), 26)])[:len(v)].mean() * 26000 for _ in range(5000)]); print("2021-24, blocchi di 40 giorni ripescati: guadagno l'anno (5, 50, 95 su 100)", np.percentile(B, [5, 50, 95]).round(1), "sopra zero", round(float((B > 0).mean()), 3))
print("== ogni fondo in ritardo a caso, da 0 a 5 giorni in piu'"); S = []; vera = k.quote
for i in range(30):
    d = {n: int(rg.integers(0, 6)) for f in k.GRUPPI.values() for n in f}; k.quote = lambda n, d=d: vera(n).shift(d.get(n, 0)).bfill() if n in d else vera(n); H = {a: k.flusso_gruppo(f) for a, f in k.GRUPPI.items()}; k.quote = vera; z = k.conto(k.voluto(k.impara(H)[0])); S.append((k.sharpe(z), k.sharpe(z["2021":])))
print("Sharpe 2016-24 e 2021-24, minimo mediana massimo", np.percentile(np.array(S), [0, 50, 100], axis=0).round(2).tolist())
print("== pesi: somma per gruppo x1000", {a: [round(float(w[i * 6:i * 6 + 6].sum() * 1000)) for i in range(3)] for a, w in pesi.items()}); print("pesi di segno contrario:", sum(int((np.sign(w) != np.repeat([1, -1, -1], 6)).sum()) for w in pesi.values()), "su", 18 * 9)
print("== insegnando una volta sola, a fine 2015 o a fine 2020")
for a0 in (2016, 2021):
    q, _, _ = k.impara(G); w = pesi[a0]; F = {a: k.sommati(z, g, 2, False) for a, z in G.items()}; u2 = pd.DataFrame({c: np.hstack([F[a] * (a in chi) for a in F]).dot(w) * v for c, (v, _, _, chi) in k.COPPIE.items()}, index=g); sc = {c: 1 for c in u2}; rap = prev[u2.columns].abs().mean().mean() / u2.abs().mean().mean(); print("pesi di inizio", a0, k.riga(k.conto(k.voluto(u2 * rap))))
