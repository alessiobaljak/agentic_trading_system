"""Prova 081, secondo giro: ritorno alla media (semplice e sui residui dei fattori comuni) e posizioni dei fondi, varianti di finestra, di gruppo e di lentezza."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, VAL, quote, riga, tabella, prezzi
R = []
def fai(nome, s, **k): R.append(riga(nome, quote(s, 11, **k)))
p = prezzi(11)
def residui(col, fin, fatt, mem):
    """Scarto accumulato rispetto ai primi fattori comuni, stimati sulla finestra passata."""
    r = p[col].diff().fillna(0.0).to_numpy(); out = np.full((len(p), len(col)), np.nan)
    for t in range(fin, len(p)):
        x = r[t - fin + 1:t + 1]; sd = x.std(0) + 1e-9; y = x / sd; u, s, vt = np.linalg.svd(y - y.mean(0), full_matrices=False); V = vt[:fatt]; e = (y - y.mean(0)) - (y - y.mean(0)) @ V.T @ V; cum = e[-mem:].cumsum(0); out[t] = (cum[-1] - cum.mean(0)) / (cum.std(0) + 1e-9)
    return pd.DataFrame(out, index=p.index, columns=col)
for g, n in ((G10, "g10"), ([c for c in VAL if c != "TRY"], "senza lira")):
    for k in (20, 40, 60, 90, 130, 190, 260, 390, 520): fai(f"media{k} {n}", -(p - p.rolling(k).mean()), col=g)
    for k in (20, 60, 130, 260): fai(f"media{k} lisciata {n}", -(p - p.rolling(k).mean()), col=g, lisciato=5)
for fin, mem in ((120, 20), (120, 60), (250, 60), (250, 120), (250, 250), (500, 250)):
    for f in (1, 2, 3): fai(f"residui fin{fin} mem{mem} fattori{f}", -residui(G10, fin, f, mem), neutro=False)
c7 = [c for c in G10 if c not in ("SEK", "NOK")]
for n in ("gestori", "veloci", "piccoli"):
    for k in (13, 26, 52, 104):
        f = lambda t: -(t - t.rolling(k, min_periods=min(26, k)).mean()) / t.rolling(k, min_periods=min(26, k)).std()
        fai(f"{n} z{k} con peso", sg.fondi_giorno(n, f)); fai(f"{n} z{k} g7", sg.fondi_giorno(n, f), col=c7); fai(f"{n} z{k} g7 ognuna da sola", sg.fondi_giorno(n, f), col=c7, neutro=False)
print(tabella(R))
