"""Prova 266: controllo indipendente del segnale (numpy.cov) e del conto (moltiplicatori giornalieri, senza spese)."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_266.segnale import universo
from stock.ricerca.prova_266.prova import Mercato, VERSIONI, USCITA

QUI = Path(__file__).resolve().parent

if __name__ == "__main__":
    prezzi, _ = universo()
    r = prezzi.pct_change().iloc[1:]
    seg = pd.read_csv(QUI / "segnale.csv", index_col=0, parse_dates=True)
    peggio = 0.0
    for g in seg.index[[0, 500, 1500, 2500, -1]]:
        W = r.loc[:g].tail(500).to_numpy()
        C = np.cov(W.T, aweights=0.5 ** (np.arange(len(W))[::-1] / 250), bias=True)
        v = np.sort(np.linalg.eigvalsh(C))[::-1]
        peggio = max(peggio, abs(v[:6].sum() / np.trace(C) - seg.AR[g]))
    ar = seg.AR
    g = seg.S.dropna().index[1000]
    a = ar.loc[:g]
    s_mano = (a.tail(15).mean() - a.tail(252).mean()) / a.tail(252).std()
    print("scarto massimo AR:", f"{peggio:.2e}", "scarto S:", f"{abs(s_mano - seg.S[g]):.2e}")
    m = Mercato()
    d = pd.read_csv(USCITA / "serie_giornaliere.csv", index_col=0, parse_dates=True)
    prima = json.loads((USCITA / "riepilogo.json").read_text())["prima"]
    for n, quote in VERSIONI.items():
        stato, w = prima, np.array(quote[prima])
        eq = 1.0
        for i, nuovo in enumerate(d.stato.astype(int)):
            t = i + 1
            cassa = (1 - w.sum()) * (1 + m.cont.iloc[i])
            if nuovo != stato:
                v = w * np.array([m.apertura[j][t] / m.chiusura[j][t - 1] for j in (0, 1)])
                tot = cassa + v.sum()
                w_n = np.array(quote[nuovo])
                v = w_n * tot * np.array([m.chiusura[j][t] / m.apertura[j][t] for j in (0, 1)])
                cassa = (1 - w_n.sum()) * tot
                stato = nuovo
            else:
                v = w * np.array([m.chiusura[j][t] / m.chiusura[j][t - 1] for j in (0, 1)])
            tot = cassa + v.sum()
            eq *= tot
            w = v / tot
        print(n, "senza spese:", f"{eq - 1:.1%}", "col conto:", f"{(1 + d[n]).prod() - 1:.1%}")
