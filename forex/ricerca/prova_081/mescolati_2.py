"""Prova 081: la ricerca fra valute rifatta uguale e in automatico (tutte le misure, verso scelto dai dati, le sei migliori messe insieme a pesi uguali) sulle misure vere
e sulle stesse misure con le valute scambiate a caso, che non possono sapere niente. Si sceglie su tutto il 2016-2020, e anche su un pezzo per misurare sull'altro."""
import sys
import numpy as np, pandas as pd, contextlib, io
n, seme = int(sys.argv[1]), int(sys.argv[2])
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, CAL, prezzi, quote, z, sh, prova
with contextlib.redirect_stdout(io.StringIO()): from forex.ricerca.prova_081.esplora_21 import F as F1
P = prezzi(11); V = lab.vol(); F = dict(F1)
for k in (5, 10, 21, 42, 63, 126, 252): F[f"mom{k}"] = P - P.shift(k)
for k in (20, 60, 130, 260): F[f"media{k}"] = (P - P.rolling(k).mean()) / V
for a in (1, 3, 5): F[f"valore{a}"] = sg.valore(a)
for k in (5, 21, 63): F[f"borsa{k}"] = sg.borse() - sg.borse().shift(k); F[f"dueanni{k}"] = sg.due_anni() - sg.due_anni().shift(k); F[f"sorprese{k}"] = sg.indice_sorprese(k)
F["interessi"] = sg.interessi()
for m in ("gestori", "veloci", "piccoli"):
    for k in (26, 52): F[f"{m}{k}"] = sg.fondi_giorno(m, lambda t: (t - t.rolling(k, min_periods=26).mean()) / t.rolling(k, min_periods=26).std())
def zz(f):
    c = [x for x in G10 if x in f and f[x]["2016":].notna().sum() > 300]
    return z(f[c]).clip(-2.5, 2.5).reindex(index=P.index, columns=G10).fillna(0.0) if len(c) >= 5 else None
Z = {k: q for k, f in F.items() if (q := zz(f)) is not None}; meta = CAL <= "2018-06-30"
def giro(Z):
    x = {k: (prova(quote(q, lisciato=5)), prova(-quote(q, lisciato=5))) for k, q in Z.items()}; out = []
    for da, su in ((slice(None), slice(None)), (meta, ~meta), (~meta, meta)):
        s = {k: (sh(a[da]), sh(b[da])) for k, (a, b) in x.items()}; top = sorted(s, key=lambda k: -max(s[k]))[:6]; w = quote(sum(Z[k] * (1 if s[k][0] >= s[k][1] else -1) for k in top), lisciato=5); y = prova(w); out.append(sh(y[su])); out.append(max(s[top[0]]))
    return out, top
vero, top = giro(Z); print("misure", len(Z), "vero: tutto", round(vero[0], 2), "migliore da sola", round(vero[1], 2), "prima->dopo", round(vero[2], 2), "dopo->prima", round(vero[4], 2), flush=True)
g = np.random.default_rng(seme); R = []
for i in range(n):
    Y = {}
    for k, q in Z.items():                                                     # ogni misura perde la sua valuta: colonne scambiate a caso, diverse per misura (spostarle nel tempo riporterebbe indietro prezzi futuri nelle misure lunghe)
        o = g.permutation(9)
        while (o == np.arange(9)).any(): o = g.permutation(9)
        Y[k] = pd.DataFrame(q.to_numpy()[:, o], index=q.index, columns=q.columns)
    R.append(giro(Y)[0]); pd.DataFrame(R, columns=["tutto", "sola", "pd", "s2", "dp", "s3"]).to_csv(f"/home/user/agentic_trading_system/forex/ricerca/dati/p081/mescolati_2_{seme}.csv", index=False)
R = np.array(R); print("mescolate", n, "media tutto", R[:, 0].mean().round(2), "95 su 100", np.quantile(R[:, 0], .95).round(2), "max", R[:, 0].max().round(2), "prima->dopo media", R[:, 2].mean().round(2), "dopo->prima media", R[:, 4].mean().round(2))
