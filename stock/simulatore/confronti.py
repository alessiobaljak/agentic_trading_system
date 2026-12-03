"""Tre letture da mettere accanto all'esame dalla prova 61 (`METODO.md`, sezione 1; idee I76, I77 e I78 dell'audit del 27 novembre
2026).

* `alfa_beta`: l'alfa e il beta di una parte contro lo SPY, sui rendimenti giornalieri oltre i contanti, con il t dell'alfa di Newey-West.
  Lo Sharpe conta come bravura anche il premio del mercato: una parte che tiene lo SPY metà del tempo ha uno Sharpe alto solo perché il
  mercato è salito. L'alfa dice quanto resta dopo aver tolto il mercato.
* `differenza_sharpe`: se lo Sharpe di una parte è più alto di quello dello SPY per davvero o per caso. Oggi la condizione (1) chiede solo
  che la stima sia più alta; qui si calcola l'errore della differenza (Jobson e Korkie, 1981, con la correzione di Memmel, 2003), con le due
  serie sugli stessi giorni e la loro correlazione.
* `senza_il_mese_migliore`: lo Sharpe e il t senza il mese migliore della parte, non solo senza marzo 2020 (una parte può vivere di un
  solo mese: la prova 52 di febbraio 2018).

Funzioni pure: le serie si passano già oltre i contanti (`prove/riesame_contanti.oltre_i_contanti`). Non cambiano l'esito di una prova.
"""
from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np
import pandas as pd

GIORNI = 252


def ritardi_newey_west(n: int) -> int:
    """Il numero di ritardi di Newey e West (1994): la parte intera di 4 · (n / 100)^(2/9)."""
    return int(math.floor(4 * (n / 100) ** (2 / 9))) if n > 0 else 0


def alfa_beta(parte: pd.Series, spy: pd.Series, ritardi: int | None = None) -> dict:
    """Regressione della parte sullo SPY sui giorni in comune: parte = α + β · SPY + errore (tutte e due già oltre i contanti).
    Restituisce α al giorno e all'anno (× 252), β, il t dell'α con l'errore di Newey-West (pesi di Bartlett) e i giorni usati."""
    d = pd.concat([parte.rename("p"), spy.rename("s")], axis=1, join="inner").dropna()
    n = len(d)
    if n < 10 or float(d["s"].var(ddof=1)) == 0:
        return {"alfa_giorno": float("nan"), "alfa_anno": float("nan"), "beta": float("nan"), "t_alfa": float("nan"), "giorni": n,
                "ritardi": 0}
    x = np.column_stack([np.ones(n), d["s"].to_numpy(float)])
    y = d["p"].to_numpy(float)
    xtx_inv = np.linalg.inv(x.T @ x)
    b = xtx_inv @ x.T @ y
    e = y - x @ b
    q = ritardi_newey_west(n) if ritardi is None else ritardi
    u = x * e[:, None]
    s = u.T @ u
    for k in range(1, q + 1):
        w = 1 - k / (q + 1)
        g = u[k:].T @ u[:-k]
        s += w * (g + g.T)
    v = xtx_inv @ s @ xtx_inv
    se = math.sqrt(v[0, 0]) if v[0, 0] > 0 else float("nan")
    return {"alfa_giorno": float(b[0]), "alfa_anno": float(b[0] * GIORNI), "beta": float(b[1]),
            "t_alfa": float(b[0] / se) if se and se == se else float("nan"), "giorni": n, "ritardi": q}


def differenza_sharpe(a: pd.Series, b: pd.Series) -> dict:
    """Lo Sharpe di `a` meno quello di `b` sui giorni in comune, con lo z di Jobson e Korkie corretto da Memmel:
    z = (SR_a − SR_b) / √V, V = [2 − 2ρ + ½ (SR_a² + SR_b² − 2 · SR_a · SR_b · ρ²)] / n, con gli Sharpe al giorno e ρ la correlazione
    delle due serie. p a una coda (la probabilità di uno z così alto se i due Sharpe veri fossero uguali)."""
    d = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner").dropna()
    n = len(d)
    if n < 10 or d["a"].std(ddof=1) == 0 or d["b"].std(ddof=1) == 0:
        return {"sr_a": float("nan"), "sr_b": float("nan"), "differenza_anno": float("nan"), "rho": float("nan"), "z": float("nan"),
                "p": float("nan"), "giorni": n}
    sa = float(d["a"].mean() / d["a"].std(ddof=1))
    sb = float(d["b"].mean() / d["b"].std(ddof=1))
    rho = float(np.corrcoef(d["a"], d["b"])[0, 1])
    v = (2 - 2 * rho + 0.5 * (sa * sa + sb * sb - 2 * sa * sb * rho * rho)) / n
    z = (sa - sb) / math.sqrt(v) if v > 0 else float("nan")
    return {"sr_a": sa * math.sqrt(GIORNI), "sr_b": sb * math.sqrt(GIORNI), "differenza_anno": (sa - sb) * math.sqrt(GIORNI), "rho": rho,
            "z": z, "p": 1 - NormalDist().cdf(z) if z == z else float("nan"), "giorni": n}


def senza_il_mese_migliore(g: pd.Series, spy: pd.Series | None = None) -> dict:
    """La robustezza senza il mese di calendario migliore della serie (idea I78): il mese con il guadagno composto più alto, il suo
    guadagno, e lo Sharpe annuo e il t (Sharpe al giorno × √n) della serie senza i giorni di quel mese. Con la serie intera accanto.
    Con `spy`, anche lo Sharpe dello SPY sugli stessi giorni con e senza lo stesso mese (il confronto giusto: senza un mese buono
    scende lo Sharpe di chiunque). Le serie si passano già oltre i contanti, come per l'esame."""
    g = g.dropna()
    if len(g) < 40:
        return {"mese": None, "guadagno_mese": float("nan"), "sr": float("nan"), "sr_senza": float("nan"), "t": float("nan"),
                "t_senza": float("nan"), "sr_spy": float("nan"), "sr_spy_senza": float("nan"), "giorni": len(g)}
    idx = pd.to_datetime(pd.Index(g.index))
    mesi = pd.Series(g.to_numpy(float), index=idx).groupby(idx.to_period("M")).apply(lambda x: float((1 + x).prod() - 1))
    migliore = mesi.idxmax()
    resto = g[~(idx.to_period("M") == migliore)]

    def sr_t(x: pd.Series) -> tuple[float, float]:
        s = x.std(ddof=1)
        if len(x) < 2 or s == 0:
            return float("nan"), float("nan")
        d = float(x.mean() / s)
        return d * math.sqrt(GIORNI), d * math.sqrt(len(x))
    sr, t = sr_t(g)
    sr2, t2 = sr_t(resto)
    s1 = s2 = float("nan")
    if spy is not None:
        s = spy.reindex(g.index).dropna()
        si = pd.to_datetime(pd.Index(s.index))
        s1, s2 = sr_t(s)[0], sr_t(s[~(si.to_period("M") == migliore)])[0]
    return {"mese": str(migliore), "guadagno_mese": float(mesi.max()), "sr": sr, "sr_senza": sr2, "t": t, "t_senza": t2,
            "sr_spy": s1, "sr_spy_senza": s2, "giorni": len(g)}


def righe(parte: pd.Series, spy: pd.Series) -> list[str]:
    """Le due letture in due righe pronte per i risultati (le serie già oltre i contanti)."""
    ab, ds, mm = alfa_beta(parte, spy), differenza_sharpe(parte, spy), senza_il_mese_migliore(parte, spy)
    return [(f"* **L'alfa contro lo SPY** (oltre i contanti, {ab['giorni']} giorni, Newey-West con {ab['ritardi']} ritardi): "
             f"{ab['alfa_anno']:+.2%} l'anno, t {ab['t_alfa']:.2f}; beta {ab['beta']:.2f}."),
            (f"* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, {ds['giorni']} giorni): "
             f"{ds['sr_a']:.2f} contro {ds['sr_b']:.2f}, differenza {ds['differenza_anno']:+.2f}, correlazione {ds['rho']:.2f}, "
             f"z {ds['z']:.2f} (p a una coda {ds['p']:.3f})."),
            (f"* **Senza il mese migliore** ({mm['mese']}, {mm['guadagno_mese']:+.1%}): Sharpe {mm['sr_senza']:.2f} contro {mm['sr']:.2f}, "
             f"t {mm['t_senza']:.2f} contro {mm['t']:.2f}; lo SPY senza lo stesso mese {mm['sr_spy_senza']:.2f} (con {mm['sr_spy']:.2f}).")]
