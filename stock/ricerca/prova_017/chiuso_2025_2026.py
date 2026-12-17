"""Prova 17, periodo chiuso 2025-2026: versione fissata serie_v3_peso1_senza_leva (QQQ, entrata 14:00 del giorno prima, peso 1, senza leva).
Riusa finestre() e netto() di prova.py senza modificarli; cambia solo la fine dei dati (11 dicembre 2026) e le date della Fed (federalreserve.gov,
fomccalendars.htm, riunioni programmate: giorno del comunicato). Lancio: python3 -m stock.ricerca.prova_017.chiuso_2025_2026"""
import pandas as pd

from stock.ricerca import chiuso_misure_a as cm

cm.apri(17)   # PRIMA di ogni lettura di dati del 2025
from stock.ricerca.dati_comuni import barre_alpaca  # noqa: E402
from stock.ricerca.prova_017 import prova as p17  # noqa: E402


def main():
    ev = pd.read_csv(p17.QUI / "date_fomc_2025_2026.csv", parse_dates=["giorno_annuncio"])
    eventi = pd.DatetimeIndex(ev["giorno_annuncio"])
    spyd = barre_alpaca("SPY", "1Day", "2024-12-20", "2026-12-11")
    spyd.index = spyd.index.tz_localize(None).normalize()
    f, problemi = p17.finestre("QQQ", eventi, spyd.index, 1)
    net = p17.netto(f, 1, False)
    giorni = spyd["Close"].pct_change().iloc[1:].index
    serie = pd.Series(0.0, index=giorni)
    serie.loc[net.index.intersection(giorni)] = net.reindex(net.index.intersection(giorni))
    f.to_csv(p17.RIS / "chiuso_finestre_v3.csv")
    serie.to_csv(p17.RIS / "chiuso_serie_v3_peso1_senza_leva.csv", header=["netto"])
    m = cm.misura(serie, cm.spy_tenuto(), 17, "serie_v3_peso1_senza_leva · 0 (QQQ, peso 1, senza leva)", tipo="C0")
    m["riunioni"] = len(net)
    cm.salva(m, p17.QUI)
    come = (f"16 riunioni programmate (8 nel 2025, 8 nel 2026, da `date_fomc_2025_2026.csv`, fonte federalreserve.gov/monetarypolicy/fomccalendars.htm); "
            f"riunioni usate {len(net)}, problemi {problemi}, volume delle 14:00 sotto il doppio della mediana: {int((~f['volume_ok']).sum())}. "
            f"Finestre e costi dalle funzioni `finestre` e `netto` di `prova.py` (costo 0,02% per lato, peso 1). Serie giornaliera: zero fuori dalle finestre. "
            f"Rendimento medio per riunione {net.mean()*100:.3f}%, riunioni positive {(net>0).mean()*100:.0f}%.")
    cm.scrivi_md(m, p17.QUI, come)


if __name__ == "__main__":
    main()
