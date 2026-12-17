"""Prova 31 (versione 031->039), periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «1 rimbalzo K3|tenuta=5» con i costi
misurati della prova 39 (codice di prova_039/lancia.py e costi.py, non modificato). Importa prova_018, prova_031 e prova_039 SENZA modificarli; cambia solo la fine
dei dati (11 dicembre 2026), tutto in dati/chiuso_g1_alias/:
  * barre giornaliere e universo per scambi (preparati da prova_038.chiuso_2025_2026 dati);
  * prezzi «non aggiustato» e «solo frazionamenti» riscaricati con la funzione di prova_020/scarica.py (`barre`, copiata con la sola data di fine cambiata, perche' scritta dentro la funzione);
  * azioni in circolazione dei fatti EDGAR (data.sec.gov, come prova_031/scarica_azioni.py con il filtro «depositato entro» spostato all'11/12/2026);
  * l'universo per valore di borsa ricostruito con prova_031/universo.py (stesso bacino = simboli del pannello; i simboli senza CIK nella mappa della prova restano fuori, come nella prova).
Lancio: python3 -m stock.ricerca.prova_031.chiuso_2025_2026 dati20 | sec | universo | calcola"""
from __future__ import annotations

import gzip
import json
import sys
import time

import numpy as np
import pandas as pd
import requests

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_018 import fabbrica as fb, segnali as sg
from stock.ricerca.prova_031 import pannello31 as pm, prova as p, scarica_azioni as sa, universo as un
from stock.ricerca.prova_039 import costi as cs, lancia as lc

VERSIONE = "1 rimbalzo K3|tenuta=5"
NOME_SEGNALE, H = "1 rimbalzo K3", 5
SEC_NUOVO = g.ALIAS / "p31_sec"


def prepara():
    g.sposta_fine()
    g.universo_alias()
    dc.DATI = g.ALIAS


def barre(simboli, aggiustamento):
    """Come prova_020/scarica.py `barre`, con la fine al 12 dicembre 2026."""
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": "2016-01-01", "end": "2026-12-12", "limit": 10000,
               "adjustment": aggiustamento, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(5)
            continue
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], aggiustamento) + barre(simboli[m:], aggiustamento)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for b in bb:
                righe.append({"simbolo": s, "ora": b["t"], "Open": b["o"], "Close": b["c"]})
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def dati20() -> None:
    prepara()
    simboli = sorted(dc.universo_mensile(500)["simbolo"].unique())
    for agg in ("raw", "split"):
        f = g.ALIAS / f"p20_{agg}_universo.csv.gz"
        if f.exists():
            continue
        righe = []
        for i in range(0, len(simboli), 50):
            righe += barre(simboli[i:i + 50], agg)
        d = pd.DataFrame(righe)
        d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
        d = d[d["ora"] <= g.FIN]
        d.to_csv(f, index=False)
        print(agg, d.shape, flush=True)


def riduci_nuovo(j):
    out = []
    for ns, lista in sa.CONC.items():
        for c in lista:
            for u, voci in j.get("facts", {}).get(ns, {}).get(c, {}).get("units", {}).items():
                for v in voci:
                    if v.get("form") in ("10-K", "10-Q") and v["filed"] <= "2026-12-11":
                        out.append([c, v["end"], v["val"], v["filed"], v["form"], v.get("accn", ""), v.get("start", "")])
    return out


def sec() -> None:
    prepara()
    SEC_NUOVO.mkdir(exist_ok=True)
    simboli = set(dc.universo_mensile(500)["simbolo"].unique())
    mappa = json.loads((un.SEC / "simboli_cik.json").read_text())
    ciks = sorted({int(c) for s, c in mappa.items() if s in simboli})
    print("CIK da scaricare", len(ciks), flush=True)
    for n, c in enumerate(ciks):
        f = SEC_NUOVO / f"azioni_{c:010d}.json.gz"
        if f.exists():
            continue
        j = sa.prendi(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json")
        with gzip.open(f, "wt") as fh:
            json.dump(riduci_nuovo(j) if j else [], fh)
        if n % 100 == 0:
            print(n, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO", flush=True)


def universo() -> None:
    prepara()
    un.DATI = g.ALIAS
    pann = fb.Pannello.da_dati()
    rango, valore, conti, info = un.universo(list(pann.simboli), pann.date)
    np.savez_compressed(g.ALIAS / "universo.npz", rango=rango, valore=valore, date=pann.date.to_numpy("datetime64[D]"), simboli=pann.simboli)
    conti.to_csv(g.ALIAS / "p31_conti_universo.csv", index=False)
    print("simboli", len(pann.simboli), "mesi con meno di 400 in classifica:", int((conti.in_classifica < 400).sum()), "su", len(conti))
    print(conti.tail(3).to_string())


def calcola() -> None:
    prepara()
    un.DATI = g.ALIAS
    pm.RIS = g.ALIAS                       # universo.npz della prova = quello dell'alias
    pann = pm.pannello31()
    z = np.load(g.ALIAS / "universo.npz", allow_pickle=True)
    R = np.where(z["rango"] >= 0, z["rango"], np.nan).astype(float)
    pann.extra["lato"] = cs.costo_da_rango(R, "chiusura")                 # costi misurati (prova 39)
    f = sg.tutti()[NOME_SEGNALE][1]
    P, prima = fb.posizioni(f(pann), pann)
    r = lc.simula(P, H, pann, prima)
    x = r["netta"]
    vecchia = pd.read_csv(lc.QUI / "risultati" / "p31_misurato" / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    corr = float(vecchia[com].corr(x[com]))
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    amm = int(pann.ammessi[pann.date >= g.INI].sum(1).mean())
    riga = g.misura(xc, "031->039", VERSIONE, lc.QUI.parent / "prova_031", "E", spy=g.spy_rend(),
                    nota=f"barre Alpaca, prezzi raw/split e fatti EDGAR scaricati il 17/12/2026; scarto massimo dalla serie salvata sul 2016-2024: {scarto:.2e} (correlazione {corr:.4f}); "
                         f"titoli ammessi in media nel 2025-2026: {amm}; giorni con rendimento diverso da zero {int((xc != 0).sum())}")
    g.scrivi_md(riga, lc.QUI.parent / "prova_031", "Codice importato: prova_018 (`fabbrica.posizioni`, segnali `1 rimbalzo K3` = meno la somma dei rendimenti degli ultimi 3 giorni), prova_031 (`pannello31` con l'universo per valore di borsa, 500 titoli) e "
                "prova_039 (`lancia.simula` con costo per lato misurato dal posto per valore di borsa, momento «chiusura»): compra il 10% piu' ribassato e vende il 10% piu' rialzato, in pari, tenuta 5 giorni a portafogli sovrapposti, tassa SEC, prestito 3%. "
                "Serie di tipo E (come in ELENCO_PROVE.md): oltre i contanti = la serie, sul conto = serie + contanti. "
                "Differenze dichiarate rispetto alla prova: il bacino e' l'insieme dei simboli del pannello 2016-2026 (1.608), non i 1.472 della prova; i simboli senza CIK nella mappa della prova (nata nel 2024) restano fuori; "
                "i dati 2016-2024 sono stati riscaricati (barre aggiustate al dicembre 2026).")
    print(riga)


if __name__ == "__main__":
    {"dati20": dati20, "sec": sec, "universo": universo, "calcola": calcola}[sys.argv[1]]()
