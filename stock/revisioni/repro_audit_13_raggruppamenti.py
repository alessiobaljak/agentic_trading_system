# La 13 e i raggruppamenti non applicati: notti estreme nell'universo, nelle posizioni e nel segnale (2016-2024 e finestra del paper)
import numpy as np, pandas as pd
from datetime import datetime
from stock.paper import aggiorna as A
def rifai(N, E, sg, colonne, idx, da=252):
    out, pos = {}, []
    for t in range(da, len(idx) - 1):
        k = np.flatnonzero(E[t] & ~np.isnan(sg[t]))
        if len(k) < 100: continue
        o = k[np.argsort(sg[t][k], kind="stable")]; L, S = o[-50:], o[:50]; r = np.nan_to_num(N[t + 1])
        out[idx[t + 1]] = .01 * (r[L].sum() - r[S].sum())
        for j in L[np.abs(r[L]) > .3]: pos.append((idx[t + 1].date(), colonne[j], "lunga", round(float(r[j]), 3)))
        for j in S[np.abs(r[S]) > .3]: pos.append((idx[t + 1].date(), colonne[j], "corta", round(float(r[j]), 3)))
    return pd.Series(out), pos
def esamina(nome, P, u, da):
    notte, elig, _ = A.P6.prepara(P, u); N, E = notte.to_numpy(float), elig.to_numpy(bool)
    sg = notte.rolling(252, min_periods=227).mean().to_numpy()
    grandi = np.argwhere(np.abs(N) > .5); dentro = [(notte.index[i].date(), notte.columns[j], round(N[i, j], 2)) for i, j in grandi if E[max(0, i - 1):i + 253, j].any()]
    x, pos = rifai(N, E, sg, list(notte.columns), notte.index, da)
    puliti = notte.mask(notte.abs() > .5); sg2 = puliti.rolling(252, min_periods=227).mean().to_numpy()
    y, _ = rifai(puliti.to_numpy(float), E, sg2, list(notte.columns), notte.index, da)
    an = lambda z: ((1 + z).prod() ** (252 / len(z)) - 1) * 100
    print(f"{nome}: lordo {an(x):.2f}% | senza le notti oltre 50% (né nel segnale né nel guadagno) {an(y):.2f}% | corr {np.corrcoef(x, y)[0,1]:.4f} | notti oltre 50% di azioni nell'universo: {len(dentro)} su {len(grandi)}")
    print("  le più grandi:", sorted(dentro, key=lambda z: -abs(z[2]))[:10]); print("  posizioni tenute con notte oltre 30%:", len(pos), sorted(pos, key=lambda z: -abs(z[3]))[:12])
P, spy, u = A.P6.carica(); esamina("2016-2024", P, u, 252)
