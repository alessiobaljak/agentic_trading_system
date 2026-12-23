"""Prova 157: le entrate negli S&P 400 e 600 (righe delle tabelle Wikipedia gia' salvate dalle prove 67 e 78). Solo date, simboli, nomi e motivi: nessun prezzo.
Regole: REGOLE.md; letture: AMBIGUITA.md."""
from __future__ import annotations

import re
from datetime import date

import pandas as pd

from stock.ricerca.prova_067 import scarica as S67, tabella as T67
from stock.ricerca.prova_067.tabella import SITI, data_testo
from stock.ricerca.prova_078 import scarica as S78, tabella as T78

INIZIO_E, FINE_E = pd.Timestamp("2017-01-01"), pd.Timestamp("2024-12-31")
ORDINE = {"500": 3, "400": 2, "600": 1}


def piu_tardi(refs: list, A):
    primo = next(x for x in refs if any(s in x["url"] for s in SITI) and x["date"] and data_testo(x["date"]))
    m = re.search(r"announcements/(\d{4})(\d{2})(\d{2})-", primo["url"])
    if m:
        u = date(int(m[1]), int(m[2]), int(m[3]))
        if u > A:
            return u, "indirizzo (dopo date=)"
    return A, "date="


def tabelle() -> pd.DataFrame:
    righe = []
    t5 = T67.leggi(S67.pagina())
    for _, r in t5[t5["effettiva"].notna()].iterrows():
        righe.append({"indice": "500", "E": pd.Timestamp(r["effettiva"]), "A": pd.NaT, "fonte_A": "", "entra": r["entra"], "nome_entra": r["nome_entra"],
                      "esce": r["esce"], "motivo": r["motivo"]})
    for ind in ("400", "600"):
        for _, r in T78.leggi(S78.pagina(ind)).iterrows():
            if r["n_celle"] != 6 or r["E"] is None or pd.isna(r["E"]):
                righe.append({"indice": ind, "E": pd.NaT, "A": pd.NaT, "fonte_A": "", "entra": "", "nome_entra": "", "esce": "",
                              "motivo": "riga illeggibile: " + str(r.get("grezza", ""))[:80]})
                continue
            A, fonte, _ = T78.annuncio(r["riferimenti"])
            if fonte == "date=":                      # se l'indirizzo dello stesso riferimento ha una data PIU' TARDI, vale quella (AMBIGUITA.md 3)
                A, fonte = piu_tardi(r["riferimenti"], A)
            righe.append({"indice": ind, "E": pd.Timestamp(r["E"]), "A": pd.Timestamp(A) if A else pd.NaT, "fonte_A": fonte,
                          "entra": r["entra"], "nome_entra": r["nome_entra"], "esce": r["esce"], "motivo": r["motivo"]})
    return pd.DataFrame(righe)


def candidati() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(candidati con titolo entrato e A, tutte le righe). Classe: pura / migrazione_basso / migrazione_alto."""
    tutte = tabelle()
    x = tutte[tutte["indice"].isin(["400", "600"]) & tutte["E"].between(INIZIO_E, FINE_E) & (tutte["entra"] != "") & tutte["A"].notna()].copy()
    x = x.drop_duplicates(["indice", "E", "entra"])
    classe, da = [], []
    for _, r in x.iterrows():
        c = tutte[(tutte["esce"] == r["entra"]) & (tutte["indice"] != r["indice"]) & ((tutte["E"] - r["E"]).abs() <= pd.Timedelta(days=1))]
        if not len(c):
            classe.append("pura"); da.append("")
        else:
            orig = sorted(set(c["indice"]), key=lambda i: -ORDINE[i])[0]
            classe.append("migrazione_basso" if ORDINE[orig] > ORDINE[r["indice"]] else "migrazione_alto"); da.append(orig)
    x["classe"], x["da"] = classe, da
    return x.sort_values(["E", "indice", "entra"]).reset_index(drop=True), tutte
