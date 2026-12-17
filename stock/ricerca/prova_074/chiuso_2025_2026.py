"""Prova 74, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V5 (valore contro crescita, IWD/IWF, tassi nominali DGS10),
stesso codice di prova.py (importato, non modificato). Cambia solo la fine dei dati: i 10 fondi da Yahoo («Mozilla/5.0», una richiesta al secondo, stessa funzione
di scarica.py) e le serie FRED (stessa funzione, scaricate con requests o curl) fino all'11/12/2026, in dati/p74_chiuso/; SPY e IEF da Yahoo; DTB3 fino all'11/12/2026.
La serie parte dal primo ordine (come la prova) e si misura dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_074.chiuso_2025_2026"""
from __future__ import annotations

import time

import pandas as pd

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_074 import prova as P
from stock.ricerca.prova_074 import scarica as S

PROVA, NOME = 74, "V5"
NUOVA = DATI / "p74_chiuso"


def scarica() -> None:
    S.PAR = {"period1": 1167782400, "period2": int(pd.Timestamp("2026-12-12", tz="UTC").timestamp()), "interval": "1d"}
    S.URL_F = S.URL_F.replace("coed=2024-12-31", "coed=2026-12-11")
    NUOVA.mkdir(exist_ok=True)
    for s in S.FONDI:
        f = NUOVA / f"{s}.csv"
        if not f.exists():
            S.yahoo(s).to_csv(f); time.sleep(1.1)
    for s in ("DGS10", "DFII10"):
        f = NUOVA / f"fred_{s}.csv"
        if not f.exists():
            S.fred(s).to_csv(f); time.sleep(1.1)


def carica():
    px = {s: vault.taglia(pd.read_csv(NUOVA / f"{s}.csv", index_col=0, parse_dates=True)) for s in P.NOMI}
    date = px["IWD"].index
    for s in P.NOMI:
        assert px[s].index.equals(date), s
    import numpy as np
    ac = np.column_stack([px[s]["AdjClose"].to_numpy(float) for s in P.NOMI])
    fattore = np.column_stack([px[s]["AdjClose"].to_numpy(float) / px[s]["Close"].to_numpy(float) for s in P.NOMI])
    op = np.column_stack([px[s]["Open"].to_numpy(float) for s in P.NOMI]) * fattore
    macro = {}
    for s in ("DFII10", "DGS10"):
        f = vault.taglia(pd.read_csv(NUOVA / f"fred_{s}.csv", index_col=0, parse_dates=True)["valore"])
        v = f.reindex(f.index.union(date)).ffill().shift(1)
        macro[s] = v.reindex(date).to_numpy(float)
    c = A.contanti(date).to_numpy(float)
    return P.Dati(date, op, ac, c, macro)


def spy_ief(date):
    spy = pd.read_csv(DATI / "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].pct_change().reindex(date)
    ief = pd.read_csv(DATI / "chiuso_yahoo_IEF.csv", index_col=0, parse_dates=True)["AdjClose"].pct_change().reindex(date)
    return spy, ief


def main() -> None:
    A.apri(PROVA)
    scarica()
    D = carica()
    gr = P.VARIANTI[NOME][0]
    q, _ = P.quote_mensili(D, NOME)
    sim = P.simula(D, q, gr, P.SCARTO_BASE)
    x = sim["rend"]
    spy, _ = spy_ief(D.date)
    x.to_csv(P.RIS / "chiuso_V5_dal_primo_ordine.csv")
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)[NOME].dropna()
    sv = sv[sv.index >= P.INIZIO_ESAME]
    cs = B.controllo_sviluppo(sv, spy, "C")
    print("sviluppo (lettura C)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1), round(cs["giorni_in_guadagno"] * 100, 1), cs["giorni_con_posizione"])
    lordo = pd.Series(sim["lordo"], index=x.index)
    m = B.misura(x, spy, PROVA, "V5 (valore contro crescita, segnale dai tassi nominali DGS10)", "C", posizione=lordo > 0)
    com = sv.index.intersection(x[x.index <= "2024-12-31"].index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    B.salva(m, P.QUI, "Serie rifatta con `prova.quote_mensili` e `prova.simula` (V5, scarto base); fondi e tassi FRED fino all'11/12/2026; conto con i contanti dentro la serie.",
            f"Cambi di quota in tutto: {len(sim['cambi'])}. Controllo: sul 2016-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.6f} al giorno. "
            f"Giorni con posizione = giorni con esposizione lorda > 0.")


if __name__ == "__main__":
    main()
