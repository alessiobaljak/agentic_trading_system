"""Prova 29, periodo chiuso 2025-2026: versione fissata «b media dei segni | banda 20%».
Riusa senza modificarli prova.py (punteggi_modello/finale: carica_settori, registro dei punteggi), combinazione.py (prepara, punteggi, pesi_portafoglio, simula_pesi),
le 37 segnali di prova_018/segnali.py e il motore di prova_018/fabbrica.py (costi della stima, come la prova 29); cambia solo la fine dei dati (11 dicembre 2026):
prezzi Alpaca estesi e, per i settori (SIC), il file dei CIK esteso con i titoli entrati nell'universo dopo il 2024 (SIC letto da data.sec.gov/submissions, 3 richieste al secondo);
i titoli senza SIC valgono «altro», come nella prova. Il conto gira intero dal 2016 (modello rifatto mese per mese solo col passato) e si tiene dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_029.chiuso_2025_2026"""
import csv
import json
import time

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(29)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()
from stock.ricerca import dati_comuni as dc  # noqa: E402
from stock.ricerca.prova_018 import fabbrica as fb, segnali as sg  # noqa: E402
from stock.ricerca.prova_022 import scarica_sec as ss  # noqa: E402
from stock.ricerca.prova_029 import combinazione as cb, prova as p29  # noqa: E402

D = dc.DATI
CART = D / "chiuso_p29_dati"
NOME = "b media dei segni | banda 20%"


def prepara_settori() -> None:
    """Crea chiuso_p29_dati/{p22_sec/simboli_cik.json, sec_sic.csv}: i file della prova 29 con i CIK nuovi (SIC dalle submissions)."""
    (CART / "p22_sec").mkdir(parents=True, exist_ok=True)
    sc = json.loads((D / "chiuso_p22_sec" / "simboli_cik.json").read_text())
    (CART / "p22_sec" / "simboli_cik.json").write_text(json.dumps(sc))
    with (D / "sec_sic.csv").open(encoding="utf-8") as f:
        righe = list(csv.DictReader(f))
    noti = {int(r["cik"]) for r in righe}
    nuovi = sorted(set(sc.values()) - noti)
    ss.PAUSA = 0.34
    inv = {}
    for s, c in sc.items():
        inv.setdefault(c, []).append(s)
    for c in nuovi:
        j = ss.prendi(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
        sic = str((j or {}).get("sic", "") or "").strip()
        righe.append({"cik": f"{c:010d}", "sic": sic, "descrizione": str((j or {}).get("sicDescription", "") or ""), "tickers": ",".join(inv.get(c, []))})
    with (CART / "sec_sic.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["cik", "sic", "descrizione", "tickers"])
        w.writeheader()
        w.writerows(righe)
    print("CIK nuovi senza SIC noto:", len(nuovi), "di cui con SIC trovato:", sum(1 for r in righe[-len(nuovi):] if r["sic"]) if nuovi else 0, flush=True)


def main():
    t0 = time.time()
    prepara_settori()
    p29.DATI = CART   # carica_settori legge DATI/p22_sec/simboli_cik.json e DATI/sec_sic.csv
    pann = fb.Pannello.da_dati()
    sett = p29.carica_settori(pann.simboli)
    X, ok, nomi = cb.prepara(pann, {n: f for n, (_, f) in sg.tutti().items()}, sett)
    sc, peso = cb.punteggi(pann, X, ok, "b", log=None)
    W = cb.pesi_portafoglio(sc, pann, sett, True)
    r = cb.simula_pesi(W, pann)
    netta = r["netta"]
    vecchia = pd.read_csv(p29.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 2018-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"correlazione {np.corrcoef(netta.reindex(com), vecchia.reindex(com))[0, 1]:.4f}, Sharpe salvata {cm.sharpe(vecchia):.3f} / rifatta {cm.sharpe(netta.reindex(com)):.3f}")
    print(ctl)
    netta.to_csv(p29.QUI / "risultati/chiuso_serie_b_banda20_completa.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 29, "serie_nette · b media dei segni | banda 20%", tipo="E")
    m["costo_bp_giorno"] = float(r["costi"][r["costi"].index >= cm.INIZIO].mean() * 1e4)
    m["rotazione_giorno"] = float(r["scambio"][r["scambio"].index >= cm.INIZIO].mean())
    cm.salva(m, p29.QUI)
    come = (f"Combinazione «media dei segni» dei 37 segnali della prova 18 (peso = segno della correlazione media nel passato, rifatto con i soli giorni fino a R-22), neutralizzata per settore, "
            f"10% piu' alto comprato e 10% piu' basso venduto con banda del 20%. Prezzi Alpaca fino all'11 dicembre 2026; settori (SIC) con i CIK nuovi letti da data.sec.gov. "
            f"{ctl}. Costo medio nel periodo chiuso {m['costo_bp_giorno']:.2f} punti base al giorno, rotazione {m['rotazione_giorno']:.2f} al giorno. Tipo E (lunghi e corti in pari): conto = serie + contanti. "
            f"Tempo di calcolo {time.time()-t0:.0f} s.")
    cm.scrivi_md(m, p29.QUI, come)


if __name__ == "__main__":
    main()
