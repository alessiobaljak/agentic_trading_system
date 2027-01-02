"""Prova 081, diciannovesimo giro: i tre blocchi (ciclo del mese, misto fra valute, scosse) ciascuno a rischio suo, e insieme; legami e anni."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, CAL, prezzi, riga, tabella, quote, z, sh, prova, a_rischio, vol
from forex.ricerca.prova_081.mese import punteggi
from forex.ricerca.prova_081.esplora_18 import scossa
P = prezzi(11); g7 = [c for c in G10 if c not in ("SEK", "NOK")]; V = vol()[G10]
def zt(n, k): return sg.fondi_giorno(n, lambda t: -(t - t.rolling(k, min_periods=26).mean()) / t.rolling(k, min_periods=26).std())[g7]
M = {"gestori": zt("gestori", 26), "veloci": zt("veloci", 26), "media60": -(P - P.rolling(60).mean())[G10] / V, "media130": -(P - P.rolling(130).mean())[G10] / V, "valore3": -sg.valore(3)[G10]}
Z = {k: z(v).clip(-2.5, 2.5).reindex(columns=G10).fillna(0.0) for k, v in M.items()}
def bloccoB(nomi=("gestori", "veloci", "media60", "media130", "valore3"), liscio=8, rischio=.10): return quote(sum(Z[n] for n in nomi), lisciato=liscio, rischio=rischio)
def bloccoA(c=("EUR", "GBP", "CHF"), leva=1.0, **k): a, b = punteggi(**k); return pd.DataFrame({v: (a + b) / len(c) * leva for v in c}).reindex(columns=G10).fillna(0.0)
def bloccoC(so=2.0, L=3, pari=True):
    k = (0.07 / V) if pari else 1.0; a = scossa(P[G10], so, L) * k / 3; dol = -P[G10].mean(axis=1); b = pd.DataFrame({c: -scossa(dol, so, L) for c in G10}).mul(k, axis=0) / 9; g = scossa(sg.materie("XAUUSD"), so, L).reindex(P.index).fillna(0.0); g = pd.DataFrame({c: g * (c in ("EUR", "GBP", "CHF", "JPY")) for c in G10}).mul(k, axis=0) / 4; return a, b, g
if __name__ == "__main__":
    R = []; A, B = bloccoA(), bloccoB()
    for so in (1.5, 2.0, 2.5):
        for L in (2, 3, 4): a, b, g = bloccoC(so, L); R.append(riga(f"C s{so} g{L} sé", a)); R.append(riga(f"C s{so} g{L} tre insieme", (a + b + g) / 3)) if L == 3 or so == 2 else None
    a, b, g = bloccoC(); C = (a + b + g) / 3; sdv = {n: prova(x).std() * 260 ** .5 for n, x in (("A", A), ("B", B), ("C", C))}; print({k: round(v, 4) for k, v in sdv.items()})
    print("legami", np.corrcoef([prova(A), prova(B), prova(C)]).round(2).tolist())
    R.append(riga("A", A)); R.append(riga("B", B)); R.append(riga("C", C)); n = lambda x, k: x / sdv[k]
    for p in ((1, 0, 0), (1, .25, 0), (1, .5, 0), (1, .75, 0), (1, .5, .25), (1, .5, .5), (1, 0, .3), (0, 1, .5)): w = n(A, "A") * p[0] + n(B, "B") * p[1] + n(C, "C") * p[2]; w = w * .12 / (prova(w).std() * 260 ** .5); r = riga(f"rischio A{p[0]} B{p[1]} C{p[2]}", w); x = prova(w); m = x.groupby(x.index.to_period("M")).sum(); r["mesi+"] = (m > 0).mean() * 100; c = (1 + x).cumprod(); r["discesa"] = (c / c.cummax() - 1).min() * 100; R.append(r)
    print(tabella(R))
