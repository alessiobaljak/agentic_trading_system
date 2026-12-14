"""Esame mensile della prova 48: copia di prova_046/p46_esame.py (12 periodi l'anno, 6 ritardi). I file delle altre prove non si toccano.
varianza_lunga e rapporto_robusto si importano da prova_001/esame.py (non dipendono dalla frequenza)."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats

from stock.ricerca.prova_001 import esame as es

PER = 12
RITARDI = 6
SOGLIA_T, SOGLIA_P = 3.0, 0.80


def sharpe(x) -> float:
    x = pd.Series(x).dropna()
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(PER)) if len(x) > 2 and sd > 0 else 0.0


def sr0(sr_prove_annui: list, N: int) -> float:
    """Sharpe di confronto per periodo (come conto.sharpe_corretto): N = numero di prove, V = dispersione degli Sharpe."""
    N = max(2, N)
    sd = float(np.std([x / math.sqrt(PER) for x in sr_prove_annui], ddof=1))
    g = 0.5772156649
    return sd * ((1 - g) * stats.norm.ppf(1 - 1 / N) + g * stats.norm.ppf(1 - 1 / (N * math.e)))


def prob(sh_annuo, n, asim, curt, soglia_per_periodo=0.0) -> float:
    sr = sh_annuo / math.sqrt(PER)
    den = math.sqrt(max(1e-12, 1 - asim * sr + (curt - 1) / 4 * sr * sr))
    return float(stats.norm.cdf((sr - soglia_per_periodo) * math.sqrt(n - 1) / den))


def misure(x: pd.Series, spy: pd.Series | None = None) -> dict:
    x = x.dropna()
    sh = sharpe(x)
    r = es.rapporto_robusto(x, RITARDI)
    n_eff = max(3, int(round(len(x) * r)))
    asim, curt = float(x.skew()), float(x.kurt() + 3)
    anni = x.groupby(x.index.year).sum()
    m = {"mesi": len(x), "media_mensile": float(x.mean()), "sharpe": sh, "rapporto": r, "mesi_efficaci": n_eff,
         "t_robusto": sh * math.sqrt(n_eff / PER), "t_semplice": sh * math.sqrt(len(x) / PER), "asim": asim, "curt": curt,
         "anni_negativi": [int(a) for a, v in anni.items() if not v > 0], "p_senza_sconto": prob(sh, n_eff, asim, curt)}
    if spy is not None:
        s = spy.reindex(x.index).dropna()
        ssh = sharpe(s)
        m["sharpe_spy"] = ssh
        m["p_batte_spy"] = prob(sh, n_eff, asim, curt, ssh / math.sqrt(PER))
        m["sharpe_piu_alto"] = bool(sh > ssh)
    return m
