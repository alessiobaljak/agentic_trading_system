"""Prova 20, periodo chiuso 2025-2026: versione fissata «CAL | vigilia di festa | entrata -5 | uscita +5 | SPY | lungo».
Riusa senza modificarlo prova.py (carica, genera, simula_gambe, calcolo del calendario); cambia solo la fine dei dati (11 dicembre 2026): i giorni di festa
sono quelli che mancano nel calendario dello SPY (calendari() li ricava dalle date, senza elenchi fissi). Il conto gira intero dal 2016 e si tiene dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_020.chiuso_2025_2026"""
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(20)   # PRIMA di ogni lettura di dati del 2025
cg.attiva()
from stock.ricerca.prova_020 import griglia as gr, prova as p20  # noqa: E402

NOME = "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo"


def main():
    v = [x for x in gr.griglia() if x["nome"] == NOME]
    assert len(v) == 1
    v = v[0]
    c = p20.carica()
    fondi = v["famiglia"] not in p20.FAM_STOCK | {"vetrina di fine periodo"}
    assert fondi
    G, start = p20.genera(c, v)
    r = p20.simula_gambe(c, G, fondi)
    netta = r["netta"].iloc[start:]
    vecchia = pd.read_csv(p20.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 2016-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"Sharpe salvata {cm.sharpe(vecchia):.3f} / rifatta {cm.sharpe(netta.reindex(com)):.3f}")
    print(ctl)
    feste = [d for d in c.calendari["_feste_giorni"] if d >= "2025-01-01"]
    serie = netta[netta.index >= cm.INIZIO]
    ris = p20.QUI / "risultati"
    netta.to_csv(ris / "chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", header=["netto"])
    m = cm.misura(serie, cm.spy_tenuto(), 20, "serie_nette · CAL|vigilia di festa|-5|+5|SPY|lungo", tipo="E", alt=True)
    m["giorni_in_posizione"] = int((r["esposizione"].iloc[start:][serie.index[0]:] > 0).sum())
    cm.salva(m, p20.QUI)
    come = (f"Calendario della prova 20: evento = ultimo giorno di borsa prima di un giorno di festa (giorni feriali che mancano nel calendario dello SPY dal 2025: {', '.join(feste)}); "
            f"entrata alla chiusura 5 giorni di borsa prima, uscita alla chiusura 5 giorni dopo, SPY lungo peso 1, costi e scarto di prezzo del motore della prova 18. "
            f"{ctl}. Giorni in posizione nel periodo chiuso: {m['giorni_in_posizione']}. Gli ultimi eventi di fine 2026 non sono entrati (l'uscita sarebbe oltre l'11 dicembre). "
            f"Serie con posizione solo in una parte dei giorni: tipo E come in `prova_076/universo.csv` (anche se la serie e' lunga sullo SPY: vedi la lettura alternativa).")
    cm.scrivi_md(m, p20.QUI, come)


if __name__ == "__main__":
    main()
