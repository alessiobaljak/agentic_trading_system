"""Lo Sharpe corretto contato come le crypto dal 27 novembre 2026 (`research/programma6/ASTICELLA.md`, sezione 7), sulle serie giornaliere
delle azioni. Spostato qui da `stock/prove/banco.py` l'8 dicembre 2026, quando il proprietario ha deciso che **decide** anche nelle azioni
(«Se l'abbiamo sistemato sulle crypto perché qui no?», `stock/METODO.md`, sezione 1): la condizione (2) dell'esame da sola
(`p059.esame_da_sola`) usa la probabilità con 20 giorni di borsa di ritardo (`RITARDI_SETTIMANE`, le 4 settimane delle crypto); il
conto di prima (`asticella.sharpe_corretto`) resta accanto, da leggere."""
from __future__ import annotations

import math
from collections.abc import Mapping

import numpy as np
import pandas as pd
from scipy import stats

from stock.simulatore import asticella, confronti

T_FUORI = 3.0             # fuori dalla varianza i gruppi con il t dello Sharpe sotto −3 e sopra +3 (restano nel numero dei gruppi)
RITARDI_SETTIMANE = 20    # le 4 settimane delle crypto in giorni di borsa: il conto che decide
DECIDE = "20 giorni"      # il nome del conto che decide nei risultati di come_le_crypto


def varianza_lunga(x, ritardi: int) -> float:
    """La varianza di lungo periodo di Newey e West (pesi di Bartlett) con `ritardi`; con 0 ritardi è la varianza semplice (divisa per n).
    Come `research/programma6/asticella.varianza_lunga`, qui sui giorni."""
    v = np.asarray(pd.Series(x, dtype=float).dropna(), dtype=float)
    u = v - v.mean()
    n = len(u)
    s = float(u @ u) / n
    for k in range(1, min(int(ritardi), n - 1) + 1):
        s += 2.0 * (1.0 - k / (ritardi + 1.0)) * float(u[k:] @ u[:-k]) / n
    return s


def rapporto_robusto(x, ritardi: int) -> float:
    """Varianza semplice / varianza di lungo periodo: i giorni efficaci sono i giorni per il rapporto (1 con 0 ritardi)."""
    v = np.asarray(pd.Series(x, dtype=float).dropna(), dtype=float)
    lunga = varianza_lunga(v, ritardi)
    return float(v.var() / lunga) if lunga > 0 and v.var() > 0 else 1.0


def come_le_crypto(candidata: pd.Series, tutte_o: Mapping[str, pd.Series], rho: float = 0.5) -> dict:
    """Lo Sharpe corretto della `candidata` (oltre i contanti) contato come le crypto dal 27 novembre 2026 (`research/programma6/
    ASTICELLA.md`, sezione 7), sulle serie giornaliere delle azioni: gli stessi gruppi dell'esame (`asticella.gruppi`); fuori dalla
    varianza i gruppi con il t sotto −3 e sopra +3 (restano nel numero); la probabilità sui giorni efficaci di Newey e West e il t
    robusto, con i ritardi della regola delle azioni e con 20 giorni. Dall'8 dicembre 2026 decide quella con 20 giorni
    (`probabilita_che_decide`)."""
    x = candidata.dropna()
    n = len(x)
    gruppi = asticella.gruppi(dict(tutte_o), rho)
    medie = [pd.DataFrame({k: tutte_o[k] for k in m}).mean(axis=1) for m in gruppi]
    sr_g = [asticella.sharpe(m) for m in medie]
    t_g = [s * math.sqrt(int(m.dropna().shape[0])) for s, m in zip(sr_g, medie)]
    nella_v = [s for s, t in zip(sr_g, t_g) if np.isfinite(t) and -T_FUORI <= t <= T_FUORI]
    v = float(np.var(nella_v, ddof=1)) if len(nella_v) >= 5 else 1.0 / n
    s0 = asticella.soglia_per_caso(len(gruppi), v)
    sh = asticella.sharpe(x)
    g3, g4 = float(stats.skew(x)), float(stats.kurtosis(x, fisher=False))
    den = math.sqrt(max(1 - g3 * sh + (g4 - 1) / 4 * sh ** 2, 1e-12))
    out = {"gruppi": len(gruppi), "in_v": len(nella_v), "fuori_perdenti": sum(1 for t in t_g if t < -T_FUORI),
           "fuori_vincenti": sum(1 for t in t_g if t > T_FUORI), "varianza": v, "soglia_giornaliera": s0, "giorni": n, "conti": {}}
    for nome, q in (("regola delle azioni", confronti.ritardi_newey_west(n)), ("20 giorni", RITARDI_SETTIMANE)):
        r = rapporto_robusto(x, q)
        efficaci = max(3, int(round(n * r)))
        p = float(stats.norm.cdf((sh - s0) * math.sqrt(efficaci - 1) / den))
        t = sh * math.sqrt(n * r)
        out["conti"][nome] = {"ritardi": q, "rapporto": r, "giorni_efficaci": efficaci, "probabilita": p, "t": t,
                              "passerebbe": bool(p >= asticella.SOGLIA and t >= T_FUORI)}
    return out


def probabilita_che_decide(cr: dict) -> float:
    """La probabilità che decide la condizione (2) dall'8 dicembre 2026: quella con 20 giorni di borsa di ritardo."""
    return float(cr["conti"][DECIDE]["probabilita"])
