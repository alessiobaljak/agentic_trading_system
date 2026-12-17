"""Prova 32, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «A acquisti|importo_da_50001|tenuta=63|pari».
Importa scarica_rapporti.py, leggi_rapporti.py, eventi.py, motore.py, prova.py e griglia.py SENZA modificarli; cambia solo la fine dei dati (11 dicembre 2026):
rapporti P della Camera depositati nel 2025 e nel 2026 (stesso sito del Clerk, stesse regole: 2 richieste al secondo, User-Agent generico), barre Alpaca fino all'11/12/2026
(il codice scrive «2024-12-31» nelle chiamate: una funzione intermedia sostituisce quella data con l'11/12/2026), tutto in dati/chiuso_g1_alias/ (i file del 2014-2024 vi sono collegati).
Lancio: python3 -m stock.ricerca.prova_032.chiuso_2025_2026 scarica | leggi | calcola"""
from __future__ import annotations

import csv
import os
import sys
import time
import zipfile
from datetime import date, datetime, timezone

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_032 import eventi as evm
from stock.ricerca.prova_032 import leggi_rapporti as lr
from stock.ricerca.prova_032 import motore as mo
from stock.ricerca.prova_032 import prova as p
from stock.ricerca.prova_032 import scarica_rapporti as sc
from stock.ricerca.prova_032.griglia import griglia

VERSIONE = "A acquisti|importo_da_50001|tenuta=63|pari"
ANNI_NUOVI = (2025, 2026)


def prepara():
    g.sposta_fine()
    g.ALIAS.mkdir(exist_ok=True)
    # collegamenti ai file vecchi (sola lettura) e copia del solo file che il codice scrive in aggiunta
    for f in sc.DATI.glob("p32_*"):
        if f.name == "p32_scarico_log.csv":
            continue
        dest = g.ALIAS / f.name
        if dest.exists() or dest.is_symlink():
            continue
        if f.name == "p32_simboli_senza_barre.txt":
            dest.write_bytes(f.read_bytes())
        else:
            os.symlink(f, dest)
    orig = dc.barre_alpaca

    def barre(simbolo, intervallo, inizio, fine, aggiustamento="all"):
        return orig(simbolo, intervallo, inizio, "2026-12-11" if fine == "2024-12-31" else fine, aggiustamento)

    dc.barre_alpaca = barre
    g.universo_alias()                         # dc.DATI -> alias
    sc.DATI = g.ALIAS
    lr.DATI = g.ALIAS
    sc.FINE = date(2026, 12, 11)
    sc.ANNI_INDICE = range(2014, 2027)
    evm.ANNI = range(2015, 2027)
    mo.SENZA_BARRE = g.ALIAS / "p32_simboli_senza_barre.txt"


def scarica() -> None:
    prepara()
    for a in ANNI_NUOVI:
        f = g.ALIAS / f"p32_indice_{a}.zip"
        if not f.exists():
            s, b = sc._scarica(sc.URL_INDICE % (a, "FD"))
            print("indice", a, s, len(b), flush=True)
            if s == 200:
                f.write_bytes(b)
            time.sleep(sc.PAUSA)
    righe = [r for r in sc.tutti_gli_indici() if r["anno"] in ANNI_NUOVI]
    log = g.ALIAS / "p32_scarico_log_chiuso.csv"
    fatti = 0
    with log.open("a", newline="", encoding="utf-8") as lf:
        w = csv.writer(lf)
        for anno in ANNI_NUOVI:
            rr = [r for r in righe if r["anno"] == anno]
            with zipfile.ZipFile(g.ALIAS / f"p32_rapporti_{anno}.zip", "a", zipfile.ZIP_DEFLATED) as z:
                presenti = set(z.namelist())
                for r in rr:
                    nome = f"{r['doc_id']}.pdf"
                    if nome in presenti:
                        continue
                    time.sleep(sc.PAUSA)
                    s, b = sc._scarica(sc.URL_PTR % (anno, r["doc_id"]))
                    stato = s
                    if s == 200 and b.startswith(b"%PDF"):
                        z.writestr(nome, b)
                    elif s == 200:
                        stato = "non_pdf"
                    w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), anno, r["doc_id"], stato, len(b)])
                    lf.flush()
                    fatti += 1
                    if fatti % 100 == 0:
                        print(f"scaricati {fatti} (anno {anno}, su {len(rr)})", flush=True)
    print("fine scarico", fatti, flush=True)


def leggi() -> None:
    prepara()
    for a in ANNI_NUOVI:
        print(lr.leggi_anno(a), flush=True)


def calcola() -> None:
    prepara()
    v = next(x for x in griglia() if x["nome"] == VERSIONE)
    ev, conti = evm.costruisci_eventi()
    P = mo.pannello(sorted(ev["ticker"].unique()))
    e, esclusi = mo.prepara_eventi(ev, P)
    sel = mo.seleziona(v, e, P)
    lato = -1 if v["lato"] == "pari_inverso" else 1
    r = mo.simula(sel, v["tenuta"], lato, P)
    x = r["netta"]
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    sel_n = sel[P.date[sel["f"].to_numpy()] >= g.INI] if "f" in sel else sel
    riga = g.misura(xc, 32, VERSIONE, p.QUI, "E", spy=g.spy_rend(),
                    nota=f"rapporti 2025-2026 e barre Alpaca scaricati il 17/12/2026; scarto massimo dalla serie salvata sul 2016-2024: {scarto:.2e}; eventi scelti totali {len(sel)}, "
                         f"nel 2025-2026 {len(sel_n)}; giorni con rendimento diverso da zero {int((xc != 0).sum())}; conti dei rapporti per anno nel file risultati/chiuso_2025_2026_rapporti.csv")
    conti.to_csv(p.QUI / "risultati" / "chiuso_2025_2026_rapporti.csv")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`eventi.costruisci_eventi`, `motore.pannello`, `prepara_eventi`, `seleziona`, `simula`): si comprano le azioni acquistate da un membro della Camera "
                "(solo operazioni del membro, importo da 50.001 $) alla chiusura del giorno dopo il primo giorno di borsa successivo alla pubblicazione, tenute 63 giorni, in pari con lo SPY; "
                "costi della prova. Serie di tipo E (come in ELENCO_PROVE.md): oltre i contanti = la serie, sul conto = serie + contanti.")
    print(riga)


if __name__ == "__main__":
    {"scarica": scarica, "leggi": leggi, "calcola": calcola}[sys.argv[1]]()
