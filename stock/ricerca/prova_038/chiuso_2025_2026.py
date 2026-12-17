"""Prova 38, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «5_oversold_bounce» (solo lo schema oversold_bounce
dello scanner della skill). Importa prova.py, segnali.py, schemi.py, scarica.py e motore.py SENZA modificarli; cambia solo la fine dei dati (11 dicembre 2026):
universo (500 per scambi del mese prima), barre giornaliere (Alpaca, 2016-2026 per tutti i simboli entrati almeno una volta nell'universo) e minuti dei titoli
con segnale stanno in dati/chiuso_g1_alias/. I minuti dei 100 piu' scambiati sono quelli gia' scaricati per la 37 (stessa cartella).
Lancio: python3 -m stock.ricerca.prova_038.chiuso_2025_2026 dati | segnali | scarica | calcola"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_037 import scarica as sc37
from stock.ricerca.prova_038 import prova as p
from stock.ricerca.prova_038 import scarica as sc
from stock.ricerca.prova_038 import schemi as schemi
from stock.ricerca.prova_038 import segnali as sg

VERSIONE = "5_oversold_bounce"
FILE_SEGNALI = g.ALIAS / "p38_segnali_chiuso.csv.gz"


def prepara():
    g.sposta_fine()
    g.universo_alias()
    dc.DATI = g.ALIAS
    cal = vault_cal()
    sg.calendario = lambda: cal                    # stessa funzione della prova, con la fine dei dati spostata
    return cal


def vault_cal():
    from stock.ricerca import vault
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2026-12-11")
    return vault.taglia(spy).index.tz_localize(None).normalize()


def dati() -> None:
    f = g.ALIAS / "giornalieri_universo_500.csv.gz"
    if f.exists():
        return
    simboli = sorted(dc.universo_mensile(500)["simbolo"].unique())
    righe = []
    for i in range(0, len(simboli), 50):
        righe += dc._barre_molti(simboli[i:i + 50], "1Day", "2016-01-01", "2026-12-11")
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
    d = d[d["ora"] <= g.FIN]
    d.to_csv(f, index=False)
    print("simboli", len(simboli), "barre", len(d))


def segnali() -> None:
    t = sg.tabella()
    t = t[t["g"] >= g.INI]
    qualcuno = t[schemi.SCHEMI].any(axis=1)
    t = t[qualcuno].copy()
    t["ordine"] = t.groupby("g")["dollari"].rank(ascending=False, method="first")
    t = t.sort_values(["g", "dollari"], ascending=[True, False])
    t.to_csv(FILE_SEGNALI, index=False)
    print("righe", len(t), "giorni", t["g"].nunique())


def _leggi():
    t = pd.read_csv(FILE_SEGNALI, parse_dates=["g"], keep_default_na=False, na_values=[""], dtype={"simbolo": str})
    return t[t["liquido"]]


def scarica() -> None:
    # solo i titoli-giorno con lo schema della versione fissata (la prova scarica quelli di tutti e cinque gli schemi, ma serve solo alle altre varianti)
    t = _leggi()
    t = t[t[VERSIONE.split("_", 1)[1]]]
    lv = [(d, sorted(set(x["simbolo"]))) for d, x in t.groupby("g")]
    print("giorni", len(lv), "titoli-giorno", sum(len(s) for _, s in lv), flush=True)
    t0, fatti = time.time(), 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        for d, n in ex.map(sc.scarica_giorno, lv):
            fatti += 1
            if fatti % 50 == 0 or fatti == len(lv):
                print(f"{fatti}/{len(lv)} {d.date()} richieste {sc37.STAT['richieste']} (429: {sc37.STAT['429']}) {time.time() - t0:.0f}s", flush=True)


def calcola() -> None:
    cal = prepara()
    seg_tab = _leggi()
    for s in schemi.SCHEMI:
        seg_tab[s] = seg_tab[s].astype(bool)
    cal = cal[(cal >= g.INI) & (cal <= g.FIN)]
    v = next(x for x in p.VARIANTI if x["nome"] == VERSIONE)
    gruppi = {d: x for d, x in seg_tab.groupby("g")}
    trades, early_giorni = [], []
    for d in cal:
        righe = gruppi.get(d)
        if righe is None or not len(righe):
            continue
        blocchi = p.carica_minuti(d, sorted(set(righe["simbolo"])))
        nomi = list(blocchi)
        b5 = {}
        if nomi:
            a5 = p.mt.agg5(np.stack([blocchi[s] for s in nomi]))
            b5 = {s: a5[i] for i, s in enumerate(nomi)}
        early = p.mezza_giornata(np.stack([blocchi[s] for s in nomi])) if nomi else False
        if early:
            early_giorni.append(str(d.date()))
        T, seg, barre, senza = p.candidati(d, righe, blocchi, b5, v["schemi"], early)
        if not len(T):
            continue
        prese, _ = p.giorno_variante(d, T, barre, early, seg)
        trades += prese
    df = pd.DataFrame(trades)
    df["data"] = pd.to_datetime(df["data"])
    x = (df.groupby("data")["netto"].sum() / p.CAPITALE).reindex(cal).fillna(0.0)
    nt = len(df)
    vinti = float((df["netto"] > 0).mean()) if nt else float("nan")
    riga = g.misura(x, 38, VERSIONE, p.QUI, "E", spy=g.spy_rend(),
                    nota=f"barre giornaliere e minuti Alpaca scaricati il 17/12/2026; operazioni {nt}, quota vinte (netto) {vinti:.3f}, R medio netto {df['R_netto'].mean():.3f}; "
                         f"mezze giornate riconosciute {len(early_giorni)}; giorni con operazioni {int((x != 0).sum())}")
    df.to_csv(p.QUI / "risultati" / "chiuso_2025_2026_operazioni.csv.gz", index=False)
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`segnali.tabella`, `schemi`, `scarica.scarica_giorno`, `prova.carica_minuti`, `candidati`, `giorno_variante`): scanner giornaliero con lo schema "
                "oversold_bounce (prezzo almeno 5 $, volume almeno 1 milione) sui 500 titoli dell'universo del mese; poi entrata e uscita in giornata come nella 37 (stop a meta' intervallo, obiettivo 2R, uscita 15:55, "
                "conto 5.000 $, rischio 50 $, al massimo 3 trade, perdita massima 150 $). Serie di tipo E (come in ELENCO_PROVE.md): oltre i contanti = la serie, sul conto = serie + contanti.")
    print(riga)


if __name__ == "__main__":
    prepara()
    {"dati": dati, "segnali": segnali, "scarica": scarica, "calcola": calcola}[sys.argv[1]]()
