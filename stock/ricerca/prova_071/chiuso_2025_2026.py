"""Prova 71, periodo chiuso 2025-2026 (decisione del proprietario del 17 dicembre 2026): solo V2 (fondi chiusi comprati a sconto, non coperti), stesso codice
di prova.py (importato, non modificato). Cambia solo la fine dei dati: gli stessi fondi candidati (elenco e stato della prova, 263 con NAV su Yahoo e
almeno 500 giorni), NAV (simbolo X<simbolo>X) e prezzi da Yahoo («Mozilla/5.0», una richiesta al secondo) fino all'11/12/2026 in dati/p71_chiuso/;
AGG e SPY da Yahoo; DTB3 con i tassi fino all'11/12/2026. I fondi nati dopo il 2024 non entrano (elenco della prova: lettura dichiarata nel rapporto).
Fasi: scarica / calcola:  python3 -m stock.ricerca.prova_071.chiuso_2025_2026 [scarica|calcola]"""
from __future__ import annotations

import shutil
import sys

import pandas as pd

from stock.ricerca import chiuso_misure_a as A
from stock.ricerca import chiuso_misure_b as B
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_071 import prova as P
from stock.ricerca.prova_071 import scarica as S

PROVA = 71
NUOVA = DATI / "p71_chiuso"


def scarica() -> None:
    A.apri(PROVA)
    NUOVA.mkdir(exist_ok=True)
    S.PAR = {"period1": 1420070400, "period2": int(pd.Timestamp("2026-12-12", tz="UTC").timestamp()), "interval": "1d"}
    for f in ("stato.csv", "candidati.csv"):
        if not (NUOVA / f).exists():
            shutil.copy(S.D / f, NUOVA / f)
    st = pd.read_csv(S.D / "stato.csv")
    buoni = st[(st["esito"] == "ok") & (st["righe"] >= S.MIN_NAV)]["simbolo"].tolist()
    for i, s in enumerate(buoni):
        for nome, sim in (("nav", "X" + s + "X"), ("prezzo", s)):
            f = NUOVA / f"{nome}_{s}.csv"
            if f.exists() or (NUOVA / f"{nome}_{s}.assente").exists():
                continue
            d, info = S.chiedi(sim)
            if d is None:
                (NUOVA / f"{nome}_{s}.assente").write_text(info)
            else:
                d.to_csv(f)
        if i % 25 == 0:
            print(i, len(buoni), flush=True)
    f = NUOVA / "prezzo_AGG.csv"
    if not f.exists():
        d, info = S.chiedi("AGG")
        d.to_csv(f)
    print("FINITO", flush=True)


def carica():
    stato = pd.read_csv(NUOVA / "stato.csv", dtype={"simbolo": str}, keep_default_na=False)
    cand = pd.read_csv(NUOVA / "candidati.csv", dtype=str, keep_default_na=False).set_index("simbolo")
    ok = stato[(stato["esito"] == "ok")]
    navs, prezzi = {}, {}
    for s in ok["simbolo"]:
        fn, fp = NUOVA / f"nav_{s}.csv", NUOVA / f"prezzo_{s}.csv"
        if int(ok.loc[ok["simbolo"] == s, "righe"].iloc[0]) >= 500 and fp.exists() and fn.exists():
            navs[s] = vault.taglia(pd.read_csv(fn, index_col=0, parse_dates=True))
            prezzi[s] = vault.taglia(pd.read_csv(fp, index_col=0, parse_dates=True))
    spy = pd.read_csv(DATI / "chiuso_yahoo_SPY.csv", index_col=0, parse_dates=True)
    spy = vault.taglia(spy)
    agg = vault.taglia(pd.read_csv(NUOVA / "prezzo_AGG.csv", index_col=0, parse_dates=True))
    return stato, cand, navs, prezzi, spy, agg


def calcola() -> None:
    A.apri(PROVA)
    P.contanti_giornalieri = A.contanti
    stato, cand, navs, prezzi, spy_df, agg = carica()
    tn, tp, tab = P.scarta_fondi(stato, cand, navs, prezzi)
    cal = spy_df.index[(spy_df.index >= "2015-01-01")]
    ultimo_dato = max(p.index.max() for p in tp.values())
    cal = cal[cal <= ultimo_dato]
    c = A.contanti(cal)
    D = P.costruisci(cal, tp, tn, spy_df, agg, c)
    sim = P.simula(D, P.VARIANTI["V2"], P.LIVELLI["base"][0], P.LIVELLI["base"][1])
    x = sim["rend"]
    x.to_csv(P.RIS / "chiuso_V2_2016_2026.csv")
    spy = spy_df["AdjClose"].pct_change().reindex(cal)
    sv = pd.read_csv(P.RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)["V2"].dropna()
    cs = B.controllo_sviluppo(sv, spy, "C")
    print("sviluppo (lettura C)", round(cs["sharpe_oltre_contanti"], 2), round(cs["annuo_conto"] * 100, 1), round(cs["discesa_max"] * 100, 1), round(cs["giorni_in_guadagno"] * 100, 1), cs["giorni_con_posizione"])
    pos = sim["in_pos"]
    m = B.misura(x[x.index >= P.INIZIO], spy, PROVA, "V2 (fondi chiusi comprati a sconto, non coperti)", "C", posizione=pos)
    com = sv.index.intersection(x[x.index <= "2024-12-31"].index)
    scarto = float((sv.reindex(com) - x.reindex(com)).abs().max())
    ops25 = [o for o in sim["ops"] if pd.Timestamp(o["ingresso"]) >= pd.Timestamp("2025-01-02")] if sim.get("ops") and "ingresso" in sim["ops"][0] else []
    B.salva(m, P.QUI, "Serie rifatta con `prova.costruisci` e `prova.simula` (V2, costi base); fondi, NAV e prezzi Yahoo fino all'11/12/2026; i contanti rendono dentro la serie.",
            f"Fondi nel conto: {D.F}. Operazioni con ingresso dal 2/1/2025: {len(ops25)}. Controllo: sul 2016-2024 la serie rifatta differisce dalla salvata al massimo di {scarto:.6f} al giorno. "
            f"Giorni con posizione = giorni con almeno un fondo in portafoglio (in_pos). Fondi nati dopo il 2024 non entrano: l'elenco dei candidati e' quello della prova.")


if __name__ == "__main__":
    {"scarica": scarica, "calcola": calcola}[sys.argv[1]]()
