"""Prova 23, periodo chiuso 2025-2026: versione fissata «RIACQUISTI_PULITI | tenuta 63 | quota 0,1 | copertura pari».
Riusa senza modificarli prova_023/prova.py (matrici_prezzi, Cap, numeratore_riacquisti, controllo_date), prova_022 (segnali22, simula_variante) e prova_018/fabbrica.py;
cambia solo la fine dei dati (11 dicembre 2026): prezzi Alpaca estesi, fatti SEC estesi (`dati/chiuso_p22_sec/`) e prezzi «non aggiustato» e «solo frazionamenti»
riscaricati con la stessa funzione di prova_020/scarica.py (`barre`, copiata nella parte «scarica» con la sola data di fine cambiata, perche' scritta dentro la funzione)
in `dati/chiuso_p20_raw_universo.csv.gz` e `dati/chiuso_p20_split_universo.csv.gz`.
Lancio: python3 -m stock.ricerca.prova_023.chiuso_2025_2026 scarica   (poi, senza argomenti, il calcolo)"""
import sys
import time

import numpy as np
import pandas as pd
import requests

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(23)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()
from stock.ricerca import dati_comuni as dc  # noqa: E402
from stock.ricerca.prova_018 import fabbrica as fb  # noqa: E402
from stock.ricerca.prova_022 import prova as p22, segnali22 as s22  # noqa: E402
from stock.ricerca.prova_023 import prova as p23  # noqa: E402
from stock.ricerca.prova_023.griglia import griglia  # noqa: E402

D = dc.DATI
NOME = "RIACQUISTI_PULITI|tenuta=63|quota=0.1|copertura=pari"
s22.SEC = s22.SEC.parent / "chiuso_p22_sec"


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


def scarica():
    simboli = sorted(dc.universo_mensile(500)["simbolo"].unique())
    for agg in ("raw", "split"):
        f = D / f"chiuso_p20_{agg}_universo.csv.gz"
        if f.exists():
            continue
        righe = []
        for i in range(0, len(simboli), 50):
            righe += barre(simboli[i:i + 50], agg)
        d = pd.DataFrame(righe)
        d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
        d = d[d["ora"] <= cm.FINE]
        tmp = f.with_name(f.name + ".tmp")
        d.to_csv(tmp, index=False, compression="gzip")
        tmp.rename(f)
        print(agg, d.shape, flush=True)


def main():
    v = [x for x in griglia() if x["nome"] == NOME]
    assert len(v) == 1
    v = v[0]
    pann = fb.Pannello.da_dati()
    dati = s22.carica(pann)
    letto = pd.read_csv

    def rileggi(percorso, *a, **k):   # i due file di prezzi grezzi: stessi nomi con il prefisso chiuso_
        for n in ("p20_raw_universo", "p20_split_universo"):
            if str(percorso) == str(D / f"{n}.csv.gz"):
                percorso = D / f"chiuso_{n}.csv.gz"
        return letto(percorso, *a, **k)

    pd.read_csv = rileggi
    try:
        raw, spl = p23.matrici_prezzi(pann)
    finally:
        pd.read_csv = letto
    cap = p23.Cap(pann, dati, raw, spl)
    num, F_riac, _ = p23.numeratore_riacquisti(dati, pann)
    segnale = num / np.where(cap.M > 0, cap.M, np.nan)
    ctrl = p23.controllo_date(pann, segnale, cap, F_riac)
    r, info = p22.simula_variante(segnale, v, pann)
    netta = r["netta"]
    vecchia = pd.read_csv(p23.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 2016-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"correlazione {np.corrcoef(netta.reindex(com), vecchia.reindex(com))[0, 1]:.4f}, Sharpe salvata {cm.sharpe(vecchia):.3f} / rifatta {cm.sharpe(netta.reindex(com)):.3f}")
    print(ctl, ctrl)
    netta.to_csv(p23.QUI / "risultati/chiuso_serie_RIACQUISTI_PULITI_63_completa.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 23, "serie_nette · RIACQUISTI_PULITI|tenuta=63|quota=0.1|copertura=pari", tipo="E")
    m["costo_bp_giorno"] = float(r["costi"][r["costi"].index >= cm.INIZIO].mean() * 1e4)
    cm.salva(m, p23.QUI)
    come = (f"Riacquisti / capitalizzazione calcolata con azioni della copertina x chiusura non aggiustata del giorno di deposito, mossa dai soli frazionamenti (prova 23); 10% piu' alto comprato, 10% piu' basso venduto, tenuta 63 giorni. "
            f"Fatti SEC e prezzi riscaricati fino all'11 dicembre 2026. Controllo delle date (nessun deposito dopo t-1): {ctrl}. {ctl}. "
            f"Costo medio nel periodo chiuso {m['costo_bp_giorno']:.2f} punti base al giorno. Tipo E (lunghi e corti in pari): conto = serie + contanti.")
    cm.scrivi_md(m, p23.QUI, come)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "scarica":
        scarica()
    else:
        main()
