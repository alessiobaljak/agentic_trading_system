"""Revisione prova 87, ricetta 1: flussi spostati nel tempo (il programma reimpara ogni volta), su 2016-2024 e 2021-2024.
   python3 -m forex.revisioni.repro.p087_mescolati VOLTE SEME"""
import sys
import numpy as np, pandas as pd
from forex.revisioni.repro import p087_conti as k

if __name__ == "__main__":
    volte, seme = int(sys.argv[1]), int(sys.argv[2]); r = np.random.default_rng(seme); G = {a: k.flusso_gruppo(f) for a, f in k.GRUPPI.items()}; out = []
    vero = k.conto(k.voluto(k.impara(G)[0]))
    for i in range(volte):
        n = None; z = {}
        v = {a: x["2000-06":] for a, x in G.items()}; n = len(next(iter(v.values()))); s = int(r.integers(260, n - 260))
        for a, x in v.items(): z[a] = pd.Series(np.roll(x.fillna(0).to_numpy(), s), index=x.index)                                          # stesso spostamento per i tre gruppi: il legame fra loro resta
        c = k.conto(k.voluto(k.impara(z)[0])); a = k.anni(c); out.append((s, k.sharpe(c), k.sharpe(c["2021":]), k.sharpe(c[:"2020"]), (c["2021":]).sum() * 100, *a))
    d = pd.DataFrame(out, columns=["spostamento", "s", "s2124", "s1620", "punti2124", *range(2016, 2025)]); d.to_csv(k.REV / f"mescolati_{seme}.csv", index=False)
    for col, v in (("s", k.sharpe(vero)), ("s2124", k.sharpe(vero["2021":])), ("s1620", k.sharpe(vero[:"2020"]))): print(col, "vero", round(v, 2), "| mescolati media", round(d[col].mean(), 2), "95 su 100", round(d[col].quantile(.95), 2), "massimo", round(d[col].max(), 2), "| quota sopra il vero", round(float((d[col] >= v).mean()), 3))
