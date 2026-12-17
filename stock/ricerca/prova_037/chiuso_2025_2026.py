"""Prova 37, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «1_di_serie» (la skill di serie: obiettivo 2R,
nessun filtro, nessuna macchina del tempo). Importa prova.py, motore.py e scarica.py SENZA modificarli; cambia solo la fine dei dati (11 dicembre 2026):
l'universo (100 titoli piu' scambiati del mese prima, da universo_mensile(500)) e i minuti di Alpaca del 2025-2026 stanno in dati/chiuso_g1_alias/
(gli scaricamenti usano scarica.scarica_giorno, solo i titoli T; la storia a 5 minuti H serve alla sola variante 4 e non si scarica).
Lancio: python3 -m stock.ricerca.prova_037.chiuso_2025_2026 scarica | calcola"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_037 import prova as p
from stock.ricerca.prova_037 import scarica as sc

VERSIONE = "1_di_serie"


def prepara():
    g.sposta_fine()
    g.universo_alias()
    dc.DATI = g.ALIAS
    return g.giorni_top(sc.N_TOP)


def scarica() -> None:
    lv = [(d, T, []) for d, T in prepara() if T]
    t0 = time.time()
    fatti = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        for d, n in ex.map(sc.scarica_giorno, lv):
            fatti += 1
            if fatti % 25 == 0 or fatti == len(lv):
                print(f"{fatti}/{len(lv)} {d.date()} richieste {sc.STAT['richieste']} (429: {sc.STAT['429']}) {time.time() - t0:.0f}s", flush=True)
    print("finito", fatti, f"{time.time() - t0:.0f}s", flush=True)


def calcola() -> None:
    lv = prepara()
    v = next(x for x in p.VARIANTI if x["nome"] == VERSIONE)
    storia = p.Storia()                                  # non usata dalla variante 1 (macchina = False)
    trades, mancanti_tot, early_giorni, giorni = [], 0, [], []
    for d, T in lv:
        if not T:
            continue
        barre, b5g, mancanti = p.carica_giorno(d, T, [])
        mancanti_tot += len(mancanti)
        early = bool(len(T)) and p.mezza_giornata(barre)
        if early:
            early_giorni.append(str(d.date()))
        giorni.append(d)
        nomi_b5 = np.stack([b5g.get(s, np.full((78, 5), np.nan)) for s in T])
        seg = p.mt.segnali(nomi_b5, v["volume"], 35 if early else p.mt.SLOT_ULTIMO)
        prese, _ = p.giorno_variante(v, d, T, barre, b5g, storia, early, seg)
        trades += prese
    idx = pd.DatetimeIndex(giorni)
    df = pd.DataFrame(trades)
    df["data"] = pd.to_datetime(df["data"])
    x = (df.groupby("data")["netto"].sum() / p.CAPITALE).reindex(idx).fillna(0.0)
    nt = len(df)
    vinti = float((df["netto"] > 0).mean()) if nt else float("nan")
    riga = g.misura(x, 37, VERSIONE, p.QUI, "E", spy=g.spy_rend(),
                    nota=f"minuti Alpaca (feed SIP) scaricati il 17/12/2026; operazioni {nt}, quota vinte (netto) {vinti:.3f}, R medio netto {df['R_netto'].mean():.3f}; "
                         f"titoli senza dati {mancanti_tot}; mezze giornate riconosciute {len(early_giorni)}; giorni con operazioni {int((x != 0).sum())}")
    df.to_csv(p.QUI / "risultati" / "chiuso_2025_2026_operazioni.csv.gz", index=False)
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.carica_giorno`, `mezza_giornata`, `giorno_variante`, `motore.segnali`): intervallo d'apertura dei primi 15 minuti, entrata alla prima chiusura "
                "di barra da 5 minuti sopra il massimo (09:45-15:30), stop a meta' intervallo, obiettivo 2R, uscita alle 15:55, conto 5.000 $, rischio 50 $, al massimo 3 trade e perdita massima 150 $; "
                "costi 0,02% per lato + tasse. 100 titoli piu' scambiati del mese prima da universo_mensile(500) (barre mensili Alpaca fino a novembre 2026). "
                "Serie di tipo E (come in ELENCO_PROVE.md): oltre i contanti = la serie, sul conto = serie + contanti.")
    print(riga)


if __name__ == "__main__":
    {"scarica": scarica, "calcola": calcola}[sys.argv[1]]()
