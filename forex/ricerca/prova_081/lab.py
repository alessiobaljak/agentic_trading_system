"""Prova 081: il banco della ricerca, a livello di valuta contro dollaro (veloce); i finalisti passano da `conto.py`."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_081.base import istanti_new_york, tavola

G10 = "EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
EM = "MXN ZAR TRY PLN HUF CZK SGD".split()
VAL = G10 + EM
CAL = ar.calendario()


def contro_dollaro(t: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({v: t[v + "USD"] if v + "USD" in t else 1 / t["USD" + v] for v in VAL})


@lru_cache(None)
def prezzi(ora: int = 11) -> pd.DataFrame:
    """Logaritmo del valore in dollari di ogni valuta, ultimo prezzo prima dell'ora dello scambio (segnale), dal 2013."""
    return np.log(contro_dollaro(tavola(f"s{ora}")).ffill())


@lru_cache(None)
def mercato(ora: int = 11) -> dict:
    e = np.log(contro_dollaro(tavola(f"e{ora}").fillna(tavola(f"s{ora}"))).ffill()); avanti = (e.shift(-1) - e).reindex(CAL).fillna(0.0)
    ist = istanti_new_york(CAL, ora); c, n = {}, {}
    for v in VAL:
        k, s = (v + "USD", 1) if v + "USD" in TUTTE else ("USD" + v, -1)
        c[v] = spese.differenza(k, ist) / 2 + spese.scarto(k)
        a, b = spese.notte(k, CAL, 1), spese.notte(k, CAL, -1); n[v] = ((a - b) / 2 * s, (a + b) / 2)      # interesse puro di chi ha la valuta, margine che si paga sempre
    return {"avanti": avanti, "costo": pd.DataFrame(c, index=CAL), "interesse": pd.DataFrame({v: x[0] for v, x in n.items()}, index=CAL), "margine": pd.DataFrame({v: x[1] for v, x in n.items()}, index=CAL)}


def prova(w: pd.DataFrame, ora: int = 11, tutto: bool = False):
    """w = quota per valuta contro dollaro decisa all'ora di quel giorno e tenuta fino alla stessa ora del giorno dopo."""
    m = mercato(ora); col = list(w.columns); w = w.reindex(CAL).fillna(0.0)
    lordo = (w * m["avanti"][col]).sum(axis=1); i = (w * m["interesse"][col]).sum(axis=1); mg = (w.abs() * m["margine"][col]).sum(axis=1)
    sp = -((w - w.shift(1).fillna(0.0)).abs() * m["costo"][col]).sum(axis=1); netto = lordo + i + mg + sp
    return (netto, pd.DataFrame({"prezzo": lordo, "interesse": i, "margine": mg, "scambi": sp})) if tutto else netto


def sh(x) -> float:
    s = x.std(); return float(x.mean() / s * np.sqrt(260)) if s > 0 else 0.0


def vol(ora: int = 11, giorni: int = 60) -> pd.DataFrame:
    return prezzi(ora).diff().ewm(halflife=giorni / 2, min_periods=40).std() * np.sqrt(260)


def z(s: pd.DataFrame, col=None) -> pd.DataFrame:
    """Punteggio fra valute nello stesso giorno: differenza dalla media divisa per la dispersione."""
    s = s[col] if col is not None else s; return s.sub(s.mean(axis=1), axis=0).div(s.std(axis=1).replace(0, np.nan), axis=0)


def quote(s: pd.DataFrame, ora: int = 11, rischio: float = 0.10, col=None, neutro: bool = True, dollaro: bool = False, lisciato: int = 0) -> pd.DataFrame:
    """Da un punteggio per valuta a quote inverse alla volatilità, portate al rischio annuo detto con le covarianze passate."""
    s = (s[col] if col is not None else s); s = s.reindex(prezzi(ora).index).ffill(limit=5)
    if neutro: s = z(s)
    v = vol(ora)[s.columns]; w = (s / v)
    if neutro and not dollaro: w = w.sub(w.mean(axis=1), axis=0)
    if lisciato: w = w.fillna(0.0).ewm(halflife=lisciato).mean()
    return a_rischio(w.fillna(0.0), ora, rischio)


def a_rischio(w: pd.DataFrame, ora: int = 11, rischio: float = 0.10, tetto: float = 5.0, giorni: int = 120) -> pd.DataFrame:
    r = prezzi(ora)[w.columns].diff().fillna(0.0); pf = pd.DataFrame(index=w.index)
    C = np.stack([(r.mul(r[c], axis=0)).ewm(halflife=giorni / 2, min_periods=60).mean().to_numpy() for c in w.columns], axis=2); a = w.to_numpy()
    var = np.einsum("ti,tij,tj->t", a, np.nan_to_num(C), a) * 260; k = rischio / np.sqrt(np.where(var > 1e-10, var, np.nan))
    g = np.abs(a).sum(1); k = np.fmin(k, tetto / np.where(g > 0, g, np.nan)); return pd.DataFrame(a * np.nan_to_num(k)[:, None], index=w.index, columns=w.columns)


def riga(nome: str, w: pd.DataFrame, ora: int = 11) -> dict:
    n, d = prova(w, ora, True); lordo = d["prezzo"] + d["interesse"]; w = w.reindex(CAL).fillna(0.0)
    return {"nome": nome, "lordo": sh(lordo), "netto": sh(n), **{str(a): float(x) * 100 for a, x in n.groupby(n.index.year).sum().items()}, "anno": n.mean() * 26000, "prezzo": d["prezzo"].mean() * 26000,
            "inter": d["interesse"].mean() * 26000, "spese": (d["margine"] + d["scambi"]).mean() * 26000, "leva": w.abs().sum(axis=1).mean(), "giro": (w - w.shift(1)).abs().sum(axis=1).mean()}


def tabella(righe: list) -> str:
    return pd.DataFrame(righe).set_index("nome").round(2).to_string()
