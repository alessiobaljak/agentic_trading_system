"""Prova 78: gli eventi (uscite da S&P 500, 400, 600) e la loro classe. Solo date, simboli, motivi, prezzo e volume di ieri: NESSUN rendimento.
Regole: REGOLE.md; letture scelte: VERIFICA.md. Il codice della 67 (eventi del 500, calendario, controllo dei simboli) e' riusato senza modifiche."""
from __future__ import annotations

import re
from functools import lru_cache

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import barre_alpaca
from stock.ricerca.prova_067 import eventi as V67
from stock.ricerca.prova_078 import scarica, tabella

INIZIO_E, FINE_E = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")
N_MIN, N_MAX = 1, 15
QUOTA_MIN_DATE = 0.50
PREZZO_MIN, VOLUME_MIN, FINESTRA_VOL = 5.0, 100_000, 20
CHIAVI_ESCLUSA = ("acquir", "merg", "spin", "bankrupt", "delist", "reorgan", "privat")
FRASI_PURA = ("no longer representative", "market capitalization")           # + la parola intera «moved» (VERIFICA.md)
ETF = {"500": "SPY", "400": "IJH", "600": "IJR"}
PRESTITO = {"500": 0.03, "400": 0.03, "600": 0.05}
INDICI_ORDINE = {"500": 3, "400": 2, "600": 1}                              # grande -> piccolo


def calendario() -> pd.DatetimeIndex:
    return V67.calendario()


def tabelle() -> pd.DataFrame:
    """Tutte le righe dei tre indici (E, A, titoli, motivo) senza alcun filtro tranne la finestra di E; 500 dal codice della 67, 400 e 600 dalla tabella.py della 78."""
    righe = []
    t5 = V67.costruisci()
    for _, r in t5.iterrows():
        righe.append({"indice": "500", "E": r["E"], "A": r["A"], "fonte_A": "date=" if pd.notna(r["A"]) else "", "entra": r["entra"], "nome_entra": r["nome_entra"],
                      "esce": r["esce"], "nome_esce": r["nome_esce"], "motivo": r["motivo"]})
    for ind in ("400", "600"):
        t = tabella.leggi(scarica.pagina(ind))
        for _, r in t.iterrows():
            if r["n_celle"] != 6 or r["E"] is None or pd.isna(r["E"]):
                righe.append({"indice": ind, "E": pd.NaT, "A": pd.NaT, "fonte_A": "", "entra": "", "nome_entra": "", "esce": "", "nome_esce": "", "motivo": "riga illeggibile: " + str(r.get("grezza", ""))[:80]})
                continue
            A, fonte, _m = tabella.annuncio(r["riferimenti"])
            righe.append({"indice": ind, "E": pd.Timestamp(r["E"]), "A": pd.Timestamp(A) if A else pd.NaT, "fonte_A": fonte, "entra": r["entra"], "nome_entra": r["nome_entra"],
                          "esce": r["esce"], "nome_esce": r["nome_esce"], "motivo": r["motivo"]})
    d = pd.DataFrame(righe)
    return d


def quote_con_data(d: pd.DataFrame) -> dict:
    """Quota di righe con A per (indice, anno), nella finestra di E (per l'esclusione degli anni sotto il 50%)."""
    x = d[d["E"].between(INIZIO_E, FINE_E)]
    out = {}
    for (ind, anno), g in x.groupby(["indice", x["E"].dt.year]):
        out[(ind, int(anno))] = (int(g["A"].notna().sum()), int(len(g)))
    return out


def anni_esclusi(d: pd.DataFrame) -> set:
    return {k for k, (c, n) in quote_con_data(d).items() if n and c / n < QUOTA_MIN_DATE}


def motivo_pura(motivo: str) -> bool:
    m = motivo.lower()
    return any(k in m for k in FRASI_PURA) or re.search(r"\bmoved\b", m) is not None


def classe(riga: pd.Series, tutte: pd.DataFrame) -> tuple[str, str]:
    """(classe, indice_arrivo) con classe in 'pura', 'migrazione_basso', 'migrazione_alto', 'esclusa: motivo'. Regola meccanica di REGOLE.md."""
    m = riga["motivo"].lower()
    for k in CHIAVI_ESCLUSA:
        if k in m:
            return f"esclusa: il motivo contiene «{k}»", ""
    cand = tutte[(tutte["entra"] == riga["esce"]) & (tutte["indice"] != riga["indice"]) & ((tutte["E"] - riga["E"]).abs() <= pd.Timedelta(days=1))]
    if len(cand):
        da = INDICI_ORDINE[riga["indice"]]
        if any(INDICI_ORDINE[i] > da for i in cand["indice"]):
            return "migrazione_alto", ""
        arrivi = sorted(set(cand["indice"]), key=lambda i: -INDICI_ORDINE[i])
        return "migrazione_basso", arrivi[0]
    if riga["indice"] in ("400", "600") and motivo_pura(riga["motivo"]):
        return "pura", ""
    if riga["indice"] == "500" and motivo_pura(riga["motivo"]) or (riga["indice"] == "500" and any(k in m for k in ("midcap", "smallcap"))):
        return "pura", ""
    return "esclusa: motivo non riconosciuto (ne' fusione ne' uscita per dimensione)", ""


@lru_cache(maxsize=None)
def barre_raw(simbolo: str) -> pd.DataFrame:
    try:
        d = barre_alpaca(simbolo, "1Day", "2015-01-01", "2024-12-31", "raw")
    except Exception:
        return pd.DataFrame()
    if d is None or len(d) == 0:
        return pd.DataFrame()
    d = vault.taglia(d)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    return d[~d.index.duplicated()].sort_index()


def prezzo_volume(simbolo: str, iA: int, cal: pd.DatetimeIndex) -> str:
    """'' se chiusura non aggiustata >= 5 $ e volume medio a 20 giorni >= 100.000 azioni al giorno iA (nessun dato dopo A); altrimenti il motivo."""
    b = barre_raw(simbolo)
    if len(b) == 0:
        return "senza barre non aggiustate"
    gA = cal[iA]
    b = b[b.index <= gA]
    if len(b) == 0:
        return "senza barre non aggiustate fino ad A"
    ultimo = b.iloc[-1]
    if (gA - b.index[-1]).days > 10:
        return "ultima barra non aggiustata troppo vecchia"
    if not ultimo["Close"] >= PREZZO_MIN:
        return f"chiusura {ultimo['Close']:.2f} sotto 5 $"
    vol = b["Volume"].iloc[-FINESTRA_VOL:].mean()
    if not vol >= VOLUME_MIN:
        return f"volume medio a 20 giorni {vol:,.0f} sotto 100.000"
    return ""


def costruisci() -> pd.DataFrame:
    cal = calendario()
    tutte = tabelle()
    esclusi_anni = anni_esclusi(tutte)
    ev = tutte[tutte["E"].between(INIZIO_E, FINE_E) & (tutte["esce"] != "")].copy()
    righe = []
    for _, r in ev.iterrows():
        e = r.to_dict()
        e.update({"classe": "", "indice_arrivo": "", "esito_evento": "", "n": np.nan, "iA": -1, "iE": -1, "dopo5": -1, "motivo_titolo": ""})
        anno = int(r["E"].year)
        if (r["indice"], anno) in esclusi_anni:
            e["esito_evento"] = f"escluso: anno {anno} del {r['indice']} con meno del 50% di righe con data"
            righe.append(e); continue
        if r["indice"] == "600" and anno < 2020:
            e["esito_evento"] = "escluso: S&P 600 prima del 2020"
            righe.append(e); continue
        cl, arr = classe(r, tutte)
        e["classe"], e["indice_arrivo"] = cl, arr
        if cl.startswith("esclusa"):
            e["esito_evento"] = "escluso: " + cl
            righe.append(e); continue
        if pd.isna(r["A"]):
            e["esito_evento"] = "escluso: senza data d'annuncio"
            righe.append(e); continue
        p = V67.posizioni(r["A"], r["E"], cal)
        e.update({"n": p["n"], "iA": p["iA"], "iE": p["iE"], "dopo5": p["dopo5"]})
        if not (N_MIN <= p["n"] <= N_MAX):
            e["esito_evento"] = f"escluso: E-A = {p['n']} giorni di borsa (fuori da 1-15)"
        elif p["n"] == 1:
            e["esito_evento"] = "escluso: E-A = 1 giorno di borsa (nessun giorno di tenuta)"
        elif cl == "migrazione_alto":
            e["esito_evento"] = "escluso: migrazione verso l'alto (non si vende allo scoperto)"
        else:
            m = V67.controllo_simbolo(r["esce"], r["nome_esce"], p["iA"], cal)
            if m == "":
                m = prezzo_volume(r["esce"], p["iA"], cal)
            e["motivo_titolo"] = m
            e["esito_evento"] = "tenuto" if m == "" else "scartato: " + m[:60]
        righe.append(e)
    return pd.DataFrame(righe).sort_values(["E", "indice", "esce"]).reset_index(drop=True)
