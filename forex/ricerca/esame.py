"""L'esame del forex (REGOLE_COMUNI.md sezioni 4 e 5b): netto positivo dopo tutte le spese, nessun anno in perdita, t robusto da 3,
probabilità che non sia fortuna da 0,80 contando solo le versioni di questa prova.

esame(x, sharpe_versioni) con x = rendimenti netti giornalieri del conto su TUTTI i giorni di scambio (0 nei giorni fermi), indice di date.
Metodo di crypto e azioni: t di Newey e West (20 giorni di ritardo), Sharpe corretto di Bailey e López de Prado. Anno = 260 giorni.
Un anno è in perdita se lo è la somma dei giorni oppure il conto composto. I giorni efficaci non superano mai quelli veri."""
from __future__ import annotations
import math
import numpy as np
import pandas as pd
from scipy import stats
from forex.ricerca.dati import calendario
from forex.ricerca.vault import FINE_SVILUPPO, controlla_serie

GIORNI, RITARDI, SOGLIA_P, SOGLIA_T = 260, 20, 0.80, 3.0


def sharpe(x) -> float:
    v = np.asarray(x, float); s = v.std(ddof=1) if len(v) > 2 else 0.0
    return float(v.mean() / s * math.sqrt(GIORNI)) if s > 0 else 0.0


def giorni_efficaci(v: np.ndarray, ritardi: int = RITARDI) -> int:
    n, u = len(v), v - v.mean(); lunga = base = float(u @ u) / n
    for k in range(1, min(ritardi, n - 1) + 1): lunga += 2 * (1 - k / (ritardi + 1)) * float(u[k:] @ u[:-k]) / n
    return n if lunga <= 0 or base <= 0 else max(3, min(n, int(round(n * base / lunga))))


def soglia_versioni(sharpe_versioni: list, giorni: int = 2340) -> float:
    """Lo Sharpe annuo che la migliore di N versioni senza nessun valore avrebbe per caso (0 con una versione sola).
    Come crypto e azioni, la dispersione si misura sulle versioni con il t fra -3 e +3: le perdite sicure (per esempio le coppie con le spese più
    alte) non sono caso. Se ne restano meno di due vale la dispersione del puro caso, radice di 260/giorni. N conta sempre tutte le versioni.
    Dal 2 gennaio 2027 (revisore, prova 1 B): se a uscire è una versione con il t sopra +3 la dispersione non scende sotto quella del puro caso, altrimenti la
    versione migliore cancellerebbe da sola la correzione che la riguarda."""
    n = len(sharpe_versioni)
    if n < 2: return 0.0
    dentro = [v for v in sharpe_versioni if abs(v) * math.sqrt(giorni / GIORNI) <= SOGLIA_T]
    caso = math.sqrt(GIORNI / giorni); sd = float(np.std(dentro, ddof=1)) if len(dentro) >= 2 else caso
    if any(v * math.sqrt(giorni / GIORNI) > SOGLIA_T for v in sharpe_versioni): sd = max(sd, caso)
    g, q = 0.5772156649, stats.norm.ppf
    return sd * float((1 - g) * q(1 - 1 / n) + g * q(1 - 1 / (n * math.e)))


def mesi_in_guadagno(x: pd.Series) -> float:
    """Quanti mesi su cento chiudono in guadagno (conto composto). Informa: l'obiettivo del conto intero è ogni mese quando si può, ogni anno sempre."""
    m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
    return float((m > 0).mean() * 100)


def esame(x: pd.Series, sharpe_versioni: list, periodo_di_sviluppo: bool = True, prova: int | None = None) -> dict:
    """sharpe_versioni = gli Sharpe di tutte le versioni provate, questa compresa. Per il 2025-2026: periodo_di_sviluppo=False e prova=N (aperta)."""
    if x.isna().any() or not x.index.is_unique: raise ValueError("serie con buchi o date doppie: mettere 0 nei giorni fermi")
    if not len(sharpe_versioni): raise ValueError("sharpe_versioni è vuoto: servono gli Sharpe di tutte le versioni provate, questa compresa")
    x = x.sort_index(); motivi = []
    if periodo_di_sviluppo:
        controlla_serie(x)
        cal = calendario()
        if not x.index.equals(cal): raise ValueError(f"la serie deve avere un numero per ogni giorno di calendario(): ne mancano {len(cal.difference(x.index))}, in più {len(x.index.difference(cal))}")
    elif x.index[-1] > FINE_SVILUPPO:
        controlla_serie(x, prova); cal = calendario(prova=prova); cal = cal[cal > FINE_SVILUPPO]
        if not x.index.equals(cal): raise ValueError(f"nel periodo chiuso serve un numero per ogni giorno dal {cal[0].date()} al {cal[-1].date()}: ne mancano {len(cal.difference(x.index))}, in più {len(x.index.difference(cal))}")
    v = x.to_numpy(float); sh, conto = sharpe(v), np.cumprod(1 + v)
    n = giorni_efficaci(v); t = sh * math.sqrt(n / GIORNI)
    r, r0 = sh / math.sqrt(GIORNI), soglia_versioni(sharpe_versioni, len(v)) / math.sqrt(GIORNI)
    den = math.sqrt(max(1e-12, 1 - float(stats.skew(v)) * r + (float(stats.kurtosis(v)) + 2) / 4 * r * r))
    p = float(stats.norm.cdf((r - r0) * math.sqrt(n - 1) / den))
    somma = x.groupby(x.index.year).sum(); comp = (1 + x).groupby(x.index.year).prod() - 1
    neg = [int(a) for a in somma.index if not (somma[a] > 0 and comp[a] > 0)]
    if not (v.sum() > 0 and conto[-1] > 1): motivi.append("netto non positivo")
    if conto.min() <= 0: motivi.append("conto azzerato")
    if neg: motivi.append("anni in perdita " + ", ".join(map(str, neg)))
    if t < SOGLIA_T: motivi.append(f"t robusto {t:.2f} sotto 3")
    if p < SOGLIA_P: motivi.append(f"probabilità {p:.2f} sotto 0,80")
    return {"passa": not motivi, "motivi": motivi, "scritta": "esame intero: passa" if not motivi else "esame intero: no (" + "; ".join(motivi) + ")",
            "sharpe": sh, "t_robusto": t, "probabilita": p, "versioni": len(sharpe_versioni), "giorni": len(v), "giorni_efficaci": n,
            "rendimento_annuo": float(conto[-1] ** (GIORNI / len(v)) - 1) if conto[-1] > 0 else -1.0,
            "discesa_max": float((conto / np.maximum(1, np.maximum.accumulate(conto)) - 1).min()), "per_anno": {int(a): float(c) for a, c in comp.items()}, "anni_in_perdita": neg,
            "mesi_in_guadagno": mesi_in_guadagno(x)}


def giudizio(x: pd.Series, inizio: str = "2021-01-01", soglia: float = 0.95) -> dict:
    """La ricerca nei dati (REGOLE_COMUNI.md sezione 4, 2 gennaio 2027): sugli anni di giudizio da soli, 2021-2024, ogni anno in guadagno e probabilità da 0,95 sulla
    sola serie della ricetta. Si aggiunge all'esame intero sul 2016-2024, non lo sostituisce. x = la serie intera, un numero per ogni giorno di calendario()."""
    controlla_serie(x); x = x.sort_index()[inizio:]; cal = calendario(); cal = cal[cal >= inizio]
    if not x.index.equals(cal) or x.isna().any(): raise ValueError("serve un numero per ogni giorno di calendario() degli anni di giudizio")
    v = x.to_numpy(float); sh = sharpe(v); n = giorni_efficaci(v); r = sh / math.sqrt(GIORNI)
    den = math.sqrt(max(1e-12, 1 - float(stats.skew(v)) * r + (float(stats.kurtosis(v)) + 2) / 4 * r * r)); p = float(stats.norm.cdf(r * math.sqrt(n - 1) / den))
    somma = x.groupby(x.index.year).sum(); comp = (1 + x).groupby(x.index.year).prod() - 1; neg = [int(a) for a in somma.index if not (somma[a] > 0 and comp[a] > 0)]
    motivi = (["anni in perdita " + ", ".join(map(str, neg))] if neg else []) + ([f"probabilità {p:.2f} sotto {soglia:.2f}".replace(".", ",")] if p < soglia else [])
    return {"passa": not motivi, "motivi": motivi, "probabilita": p, "sharpe": sh, "t_robusto": sh * math.sqrt(n / GIORNI), "per_anno": {int(a): float(c) for a, c in comp.items()},
            "rendimento_annuo": float(np.prod(1 + v) ** (GIORNI / len(v)) - 1)}
