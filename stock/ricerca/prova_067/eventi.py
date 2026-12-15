"""Prova 67: gli eventi (cambi dell'S&P 500) e la validita' di ogni gamba. Solo date, simboli e presenza dei prezzi: NESSUN rendimento.
Regole: REGOLE.md; letture scelte: VERIFICA.md."""
from __future__ import annotations

import re
from functools import lru_cache

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI, barre_alpaca
from stock.ricerca.prova_067 import scarica, tabella

INIZIO_E, FINE_E = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")
INIZIO_DATI = pd.Timestamp("2016-01-04")           # primo giorno dei prezzi Alpaca (VERIFICA.md)
FINESTRA, VUOTO_MAX = 120, 10
N_MIN, N_MAX = 1, 15
MOTIVI_USCITA = ("market capitalization", "midcap", "smallcap")     # + la parola intera «moved» (non «removed»)
CAL_DA = pd.Timestamp("2015-01-02")


@lru_cache(maxsize=1)
def calendario() -> pd.DatetimeIndex:
    s = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    return s.index[s.index >= CAL_DA]


@lru_cache(maxsize=1)
def elenco() -> pd.DataFrame:
    return pd.read_csv(DATI / "p64_elenco.csv", dtype=str, keep_default_na=False)


@lru_cache(maxsize=None)
def barre(simbolo: str) -> pd.DataFrame:
    """Barre Alpaca giornaliere (aggiustate) del simbolo, indice in date di borsa senza fuso, fino al 31/12/2024."""
    try:
        d = barre_alpaca(simbolo, "1Day", "2015-01-01", "2024-12-31")
    except Exception:
        return pd.DataFrame()
    if d is None or len(d) == 0:
        return pd.DataFrame()
    d = vault.taglia(d)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    d = d[~d.index.duplicated()].sort_index()
    return d[(d["Open"] > 0) & (d["Close"] > 0)]


def posizioni(A, E, cal: pd.DatetimeIndex) -> dict:
    """iA = ultimo giorno di borsa <= A (l'annuncio e' dopo la chiusura); iE = primo giorno di borsa >= E; n = iE - iA."""
    iA = int(cal.searchsorted(pd.Timestamp(A), side="right")) - 1
    iE = int(cal.searchsorted(pd.Timestamp(E), side="left"))
    e_in_borsa = iE < len(cal) and cal[iE] == pd.Timestamp(E)
    j = int(cal.searchsorted(pd.Timestamp(E), side="right"))       # primo giorno di borsa DOPO E
    return {"iA": iA, "iE": iE, "n": iE - iA, "e_in_borsa": e_in_borsa, "dopo5": j + 4}


def prima_parola(nome: str) -> str:
    parole = [p for p in re.sub(r"\s+", " ", nome).strip().split(" ") if p]
    if parole and parole[0].lower() == "the" and len(parole) > 1:
        parole = parole[1:]
    return re.sub(r"[^a-z0-9]", "", parole[0].lower()) if parole else ""


def nomi_alpaca(simbolo: str) -> list[str]:
    e = elenco()
    return list(e.loc[e["simbolo"] == simbolo, "nome"])


def motivo_uscita_valido(motivo: str) -> bool:
    m = motivo.lower()
    return any(k in m for k in MOTIVI_USCITA) or re.search(r"\bmoved\b", m) is not None


def controllo_simbolo(simbolo: str, nome_riga: str, iA: int, cal: pd.DatetimeIndex) -> str:
    """'' se il simbolo vale; altrimenti il motivo (simbolo riusato / senza prezzi / storia insufficiente). Solo date e nomi."""
    if not simbolo:
        return "gamba assente nella riga"
    nomi = [n for n in nomi_alpaca(simbolo) if n.strip()]      # simbolo assente o senza nome nell'elenco di oggi: nessun nome contro cui confrontare (VERIFICA.md 6)
    p = prima_parola(nome_riga)
    flat = [re.sub(r"[^a-z0-9]", "", n.lower()) for n in nomi]
    if nomi and (not p or not all(p in f for f in flat)):
        return f"simbolo riusato: nome Alpaca {nomi} senza «{p}»"
    b = barre(simbolo)
    if len(b) == 0:
        return "senza prezzi Alpaca"
    iniz = max(iA - FINESTRA + 1, int(cal.searchsorted(INIZIO_DATI)))
    ok = cal[iniz:iA + 1].isin(b.index)
    corsa = mx = 0
    for v in ok:
        corsa = 0 if v else corsa + 1
        mx = max(mx, corsa)
    cl = b["Close"]; rap = (cl / cl.shift(1)).dropna()
    if ((rap > 50) | (rap < 1 / 50)).any():
        return "simbolo riusato: salto di prezzo oltre 50 volte in un giorno"
    if mx > VUOTO_MAX:
        return f"simbolo riusato o storia insufficiente: vuoto di {mx} giorni di borsa nei {FINESTRA} giorni prima di A"
    return ""


def costruisci() -> pd.DataFrame:
    cal = calendario()
    t = tabella.leggi(scarica.pagina())
    t = t[(t["effettiva"].notna())]
    t = t[(pd.to_datetime(t["effettiva"]) >= INIZIO_E) & (pd.to_datetime(t["effettiva"]) <= FINE_E)].copy()
    righe = []
    for _, r in t.iterrows():
        A, mA = tabella.annuncio(r["riferimenti"])
        ev = {"E": pd.Timestamp(r["effettiva"]), "A": pd.Timestamp(A) if A else pd.NaT, "entra": r["entra"], "nome_entra": r["nome_entra"], "esce": r["esce"],
              "nome_esce": r["nome_esce"], "motivo": r["motivo"], "esito_evento": "", "n": np.nan, "iA": -1, "iE": -1, "dopo5": -1,
              "motivo_entra": "", "motivo_esce": "", "uscita_tipo": ""}
        if A is None:
            ev["esito_evento"] = "escluso: senza data (" + mA + ")"
        else:
            p = posizioni(A, r["effettiva"], cal)
            ev.update({"n": p["n"], "iA": p["iA"], "iE": p["iE"], "dopo5": p["dopo5"]})
            if not (N_MIN <= p["n"] <= N_MAX):
                ev["esito_evento"] = f"escluso: E-A = {p['n']} giorni di borsa (fuori da 1-15)"
            elif p["n"] == 1:
                ev["esito_evento"] = "escluso: E-A = 1 giorno di borsa (l'ordine all'apertura dopo A cade in E, l'uscita e' alla chiusura prima di E)"
            else:
                ev["esito_evento"] = "tenuto"
                ev["motivo_entra"] = controllo_simbolo(r["entra"], r["nome_entra"], p["iA"], cal)
                if r["esce"] and not motivo_uscita_valido(r["motivo"]):
                    ev["motivo_esce"] = "motivo non valido per il corto: " + r["motivo"][:80]
                else:
                    ev["motivo_esce"] = controllo_simbolo(r["esce"], r["nome_esce"], p["iA"], cal)
        righe.append(ev)
    return pd.DataFrame(righe).sort_values(["E", "entra", "esce"]).reset_index(drop=True)
