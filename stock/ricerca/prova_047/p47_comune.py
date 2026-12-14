"""Prova 47: funzioni comuni (miscele). Regole: REGOLE.md; letture: VERIFICA.md."""
from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_046 import p46_esame as pe

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
VERSIONI = {"V-A": "ex_nyse_p20_me", "V-B": "deciles_vw"}
SC_INI, SC_FIN = pd.Timestamp("1995-01-01"), pd.Timestamp("2015-12-31")
MIN_MESI = 180
VOL_OBIETTIVO = 0.10
FINESTRA, MIN_FINESTRA = 36, 24
MISCELE = ["M1", "M2", "M3", "M4", "M5"]


def carica(nome: str) -> pd.DataFrame:
    """Matrice mesi x segnali (decimali, lordi), portafoglio LS, tagliata al 2024 dal vault subito dopo la lettura."""
    d = pd.read_csv(DATI / f"p46_{nome}.csv.gz", parse_dates=["date"])
    d = d[d.port == "LS"].set_index("date")
    d = vault.taglia(d)
    w = d.reset_index().pivot(index="date", columns="signalname", values="ret") / 100.0
    return w.sort_index()


def miscela_lorda(R: pd.DataFrame, pesi: pd.Series | None, dinamica: bool = False):
    """Rendimento lordo mensile e somma dei pesi usati (1 se c'e' almeno un segnale, 0 altrimenti).
    dinamica=True -> M5: pesi uguali, acceso se la media dei 36 mesi che finiscono a t-1 e' > 0."""
    if dinamica:
        base = pd.Series(1.0, index=R.columns)
        mm = R.rolling(FINESTRA, min_periods=MIN_FINESTRA).mean().shift(1)
        valido = R.notna() & (mm > 0)
    else:
        base = pesi.reindex(R.columns).fillna(0.0)
        valido = R.notna() & (base > 0)
    W = valido.mul(base, axis=1)
    somma = W.sum(axis=1)
    lordo = (W * R.fillna(0.0)).sum(axis=1) / somma.where(somma > 0)
    return lordo.fillna(0.0), (somma > 0).astype(float)


def scegli(R: pd.DataFrame, versione: str) -> pd.DataFrame:
    """Pesi e scala di ogni miscela. Usa SOLO i mesi 1995-2015: taglia subito, qualunque sia il dato in ingresso."""
    R = R[(R.index >= SC_INI) & (R.index <= SC_FIN)]
    cont = R.notna().sum()
    media = R.mean()
    amm = [s for s in R.columns if cont[s] >= MIN_MESI and media[s] > 0]
    t = {s: pe.misure(R[s].dropna())["t_robusto"] for s in amm}
    ordine = sorted(amm, key=lambda s: (-t[s], s))
    inv = pd.Series({s: 1 / R[s].dropna().std(ddof=1) for s in amm})
    inv = inv / inv.sum()
    pesi = {"M1": pd.Series(1 / len(amm), index=amm), "M2": pd.Series(1 / 20, index=ordine[:20]),
            "M3": pd.Series(1 / 50, index=ordine[:50]), "M4": inv, "M5": pd.Series(1 / len(amm), index=amm)}
    righe = []
    for m in MISCELE:
        if m == "M5":
            lordo, _ = miscela_lorda(R[amm], None, dinamica=True)
            lordo = lordo[lordo.index >= pd.Timestamp("1998-01-01")]
        else:
            lordo, _ = miscela_lorda(R[amm], pesi[m])
        k = VOL_OBIETTIVO / (lordo.std(ddof=1) * math.sqrt(12))
        for s, p in pesi[m].items():
            righe.append({"versione": versione, "miscela": m, "segnale": s, "peso": p, "scala_k": k,
                          "mesi_scelta": int(cont[s]), "t_robusto_scelta": t[s]})
    return pd.DataFrame(righe)
