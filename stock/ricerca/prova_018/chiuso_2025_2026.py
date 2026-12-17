"""Prova 18 -> 39, periodo chiuso 2025-2026: versione fissata «2 tendenza K252 S21 | H5» con i costi misurati della prova 39 (misurato).
Riusa senza modificarli prova_018/fabbrica.py, segnali.py e prova_039/lancia.py + costi.py; cambia solo la fine dei dati (11 dicembre 2026).
Il conto gira intero sul 2016-2026 (stessa serie del 2016-2024 piu' il seguito) e si tiene dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_018.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(18)   # PRIMA di ogni lettura di dati del 2025 (chiave 18: la 018->039 e' la 18 con i costi misurati)
cg.attiva()
from stock.ricerca.prova_018 import fabbrica as fb, segnali as sg  # noqa: E402
from stock.ricerca.prova_039 import lancia as la  # noqa: E402

QUI = la.QUI.parent / "prova_018"
NOME = "2 tendenza K252 S21"
H = 5


def main():
    la.MODO.update(v="misurato", prova=18)
    fb.simula = la.simula
    fb.Pannello.da_dati = staticmethod(la.da_dati)
    pann = fb.Pannello.da_dati()
    fam, f = sg.tutti()[NOME]
    P, prima = fb.posizioni(f(pann), pann)
    r = fb.simula(P, H, pann, prima)
    netta = r["netta"]
    vecchia = pd.read_csv(la.QUI / "risultati/p18_misurato/serie_nette.csv.gz", index_col=0, parse_dates=True)[f"{NOME} | H{H}"].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 2016-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"correlazione {np.corrcoef(netta.reindex(com), vecchia.reindex(com))[0, 1]:.4f}, Sharpe salvata {cm.sharpe(vecchia):.3f} / rifatta {cm.sharpe(netta.reindex(com)):.3f}")
    print(ctl)
    ris = QUI / "risultati"
    netta.to_csv(ris / "chiuso_serie_K252_S21_H5_completa.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 18, "018->039 · serie_nette · 2 tendenza K252 S21 | H5 (costi misurati)", tipo="E")
    m["costo_bp_giorno"] = float(r["costi"][r["costi"].index >= cm.INIZIO].mean() * 1e4)
    cm.salva(m, QUI)
    come = (f"Segnale «{NOME}» tenuta {H} giorni, pannello delle 500 azioni piu' scambiate (dati Alpaca «all» fino all'11 dicembre 2026, `dati/chiuso_giornalieri_universo_500.csv.gz`), "
            f"costi misurati di `prova_039` (fascia per posto negli scambi del mese, chiusura), SEC e prestito come nella prova 18. Il conto gira intero 2016-2026 e si taglia dal 2 gennaio 2025. "
            f"{ctl}. Costo medio nel periodo chiuso {m['costo_bp_giorno']:.2f} punti base al giorno. Tipo E (lunghi e corti in pari): conto = serie + contanti.")
    cm.scrivi_md(m, QUI, come)


if __name__ == "__main__":
    main()
