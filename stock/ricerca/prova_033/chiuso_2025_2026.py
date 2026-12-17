"""Prova 33, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md). Versione fissata: «B residuo|F=252|P=20|K=1.5|tutte».
Importa prova.py, coppie.py e griglia.py SENZA modificarli e rifa i passi di prova.esegui() per quella sola variante; cambia solo la fine dei dati
(11 dicembre 2026): universo (500 per scambi del mese prima) e barre giornaliere Alpaca 2016-2026 stanno in dati/chiuso_g1_alias/
(preparati da prova_038.chiuso_2025_2026 dati). Lancio: python3 -m stock.ricerca.prova_033.chiuso_2025_2026"""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_018 import fabbrica as fb
from stock.ricerca.prova_033 import coppie as cp
from stock.ricerca.prova_033 import prova as p
from stock.ricerca.prova_033.griglia import griglia

VERSIONE = "B residuo|F=252|P=20|K=1.5|tutte"


def main() -> None:
    g.sposta_fine()
    g.universo_alias()
    dc.DATI = g.ALIAS
    assert (g.ALIAS / "giornalieri_universo_500.csv.gz").exists()
    v = next(x for x in griglia() if x["nome"] == VERSIONE)
    pann = fb.Pannello.da_dati()
    settore = p.carica_settori(pann.simboli)
    partenze = p.giorni_partenza(pann.date)
    t0 = partenze[0]
    C, Cf = pann.C, pann.Cf
    F, P, K, filtro = v["F"], v["P"], v["K"], v["filtro"]
    scelte = {t: cp.scegli_residuo(C, pann.ammessi[t], t, F, 50)[:P] for t in partenze}
    S, ops = cp.costruisci_posizioni(C, Cf, pann.ammessi, partenze, F, P, K, "B", scelte, settore)
    r = fb.simula(S, 1, pann, t0 - 1)
    x = r["netta"]
    vecchia = pd.read_csv(p.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[VERSIONE].dropna()
    com = vecchia.index.intersection(x.index)
    scarto = float((vecchia[com] - x[com]).abs().max())
    corr = float(vecchia[com].corr(x[com]))
    xc = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    assert not xc.isna().any()
    n_ap = sum(1 for o in ops if "entrata" in o and pann.date[o["entrata"]] >= g.INI) if ops and "entrata" in ops[0] else len(ops)
    riga = g.misura(xc, 33, VERSIONE, p.QUI, "E", spy=g.spy_rend(),
                    nota=f"barre Alpaca scaricate il 17/12/2026; scarto massimo dalla serie salvata sul 2017-2024: {scarto:.2e} (correlazione {corr:.4f}); "
                         f"aperture totali (2017-2026) {len(ops)}; giorni con rendimento diverso da zero {int((xc != 0).sum())}")
    g.scrivi_md(riga, p.QUI, "Codice della prova importato (`prova.carica_settori`, `giorni_partenza`, `coppie.scegli_residuo`, `costruisci_posizioni`, `fabbrica.simula`): ogni primo giorno di borsa del mese, "
                "fra i titoli ammessi si scelgono le 20 coppie col residuo piu' piccolo su 252 giorni; si apre quando il residuo supera 1,5 deviazioni, si chiude all'incrocio o a scadenza; costi della fabbrica. "
                "Serie di tipo E (come in ELENCO_PROVE.md): oltre i contanti = la serie, sul conto = serie + contanti. "
                "Limite: l'universo e le barre del 2025-2026 sono ricalcolati con lo stesso codice; per le date vecchie le barre 2016-2024 sono state riscaricate (stesse fonti), quindi lo scarto dalla serie salvata sopra misura la deriva dei dati.")
    print(riga)


if __name__ == "__main__":
    main()
