"""Il conto delle prove della prova 18 (adattato da research/programma6/asticella.py e terza.sharpe_corretto ai giorni di borsa, 252 l'anno).
Le crypto non si toccano: qui solo copie adattate.

* `sharpe_corretto`: sconto di Bailey e Lopez de Prado (come terza.sharpe_corretto), N = numero di prove, V = dispersione degli Sharpe.
* `gruppi`: le famiglie per correlazione (come asticella.gruppi, TAGLIO 0,5), sulle serie giornaliere.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

GIORNI = 252
TAGLIO = 0.5            # come asticella.TAGLIO
MIN_COMUNI = 252        # un anno di giorni in comune (asticella: 52 settimane)
T_PERDENTI = 3.0


def sharpe_corretto(sr_annuo: float, n: int, asim: float, curt: float, sr_prove: list, n_prove: int) -> float:
    """Probabilita' che non sia fortuna: stessa formula di terza.sharpe_corretto con 252 periodi l'anno."""
    sr = sr_annuo / math.sqrt(GIORNI)
    N = max(2, n_prove)
    var = float(np.var([x / math.sqrt(GIORNI) for x in sr_prove], ddof=1))
    g = 0.5772156649
    sr0 = math.sqrt(var) * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e)))
    den = math.sqrt(max(1e-12, 1 - asim * sr + (curt - 1) / 4 * sr * sr))
    return float(stats.norm.cdf((sr - sr0) * math.sqrt(n - 1) / den))


def soglia_sharpe(sr_prove: list, n_prove: int) -> float:
    """Lo Sharpe annuo di confronto (sr0 annuo) con quella V e quel N."""
    N = max(2, n_prove)
    sd = float(np.std([x / math.sqrt(GIORNI) for x in sr_prove], ddof=1))
    g = 0.5772156649
    return sd * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e))) * math.sqrt(GIORNI)


def sharpe(x: pd.Series) -> float:
    x = x.dropna()
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(GIORNI)) if len(x) > 2 and sd > 0 else 0.0


def gruppi(serie: dict, taglio: float = TAGLIO) -> list:
    """Come asticella.gruppi: correlazione sui giorni in cui almeno una delle due serie ha operato, legame medio, taglio sulla distanza."""
    nomi = list(serie)
    X = pd.concat([serie[n] for n in nomi], axis=1, keys=nomi)
    n = len(nomi)
    R = np.zeros((n, n))
    ok_tutti = (X.abs() > 0)
    for i in range(n):
        for j in range(i + 1, n):
            ok = (ok_tutti.iloc[:, i] | ok_tutti.iloc[:, j]) & X.iloc[:, i].notna() & X.iloc[:, j].notna()
            a, b = X.iloc[:, i][ok], X.iloc[:, j][ok]
            rho = float(np.corrcoef(a, b)[0, 1]) if ok.sum() >= MIN_COMUNI and a.std() > 0 and b.std() > 0 else 0.0
            R[i, j] = R[j, i] = rho if np.isfinite(rho) else 0.0
    np.fill_diagonal(R, 1.0)
    D = np.sqrt(np.clip((1 - R) / 2, 0, None))
    Z = linkage(squareform(D, checks=False), method="average")
    et = fcluster(Z, t=math.sqrt((1 - taglio) / 2), criterion="distance")
    out = []
    for g in sorted(set(et)):
        membri = [nomi[i] for i in np.flatnonzero(et == g)]
        media = X[membri].mean(axis=1, skipna=True).dropna()
        out.append({"membri": membri, "sharpe": sharpe(media), "giorni": int(len(media))})
    return out


def v_simmetrica(gr: list) -> list:
    """Gli Sharpe dei gruppi che entrano in V: fuori quelli con |t| sopra 3 (come asticella.per_v con simmetrica=True: restano in N)."""
    return [g["sharpe"] for g in gr if abs(g["sharpe"] * math.sqrt(g["giorni"] / GIORNI)) <= T_PERDENTI]
