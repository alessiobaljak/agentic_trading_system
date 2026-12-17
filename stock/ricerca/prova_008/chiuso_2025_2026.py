"""Prova 8, periodo chiuso 2025-2026 (17 dicembre 2026): solo rendimenti_3_ufficiale = variante 3 (r1 sopra la mediana dei 252 giorni), uscita alla
chiusura ufficiale (barra 1Day). Codice di prova.py senza modifiche (giorni_validi, serie_variante); cambiano solo i file dei dati, che
prima del 1 ottobre 2024 sono quelli vecchi e dopo sono scaricati di nuovo (stessa fonte, stesso filtro 09:30-15:59), cosi' ogni giorno ha
minuti e chiusura ufficiale sulla stessa base di aggiustamento.
Uso: python3 -m stock.ricerca.prova_008.chiuso_2025_2026"""
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca.dati_comuni import DATI

cg.apri(8)
cg.attiva()
from stock.ricerca.prova_008 import prova as p8  # noqa: E402

TAGLIO = pd.Timestamp("2024-10-01")
RTH = DATI / "chiuso_p8_seduta.csv.gz"
GIORN = DATI / "chiuso_p8_1day.csv"


def costruisci_dati():
    if RTH.exists() and GIORN.exists():
        return
    vecchio = pd.read_csv(p8.RTH, index_col=0)
    vecchio.index = pd.to_datetime(vecchio.index, utc=True).tz_convert("America/New_York")
    vecchio = vecchio[vecchio.index.tz_localize(None) < TAGLIO]
    pezzi = []
    ini = TAGLIO
    while ini <= pd.Timestamp("2026-12-11"):
        fin = min(ini + pd.DateOffset(months=3), pd.Timestamp("2026-12-12"))
        d = cg._orig_barre("SPY", "1Min", ini.strftime("%Y-%m-%d"), fin.strftime("%Y-%m-%d"))
        if len(d):
            mi = d.index.hour * 60 + d.index.minute
            pezzi.append(d[(mi >= 9 * 60 + 30) & (mi <= 15 * 60 + 59)][["Open", "Close"]])
        ini = fin
    m = pd.concat([vecchio] + pezzi)
    m = m[~m.index.duplicated()].sort_index()
    m.to_csv(RTH)
    g_old = pd.read_csv(p8.GIORNALIERE, index_col=0, parse_dates=True)
    g_old = g_old[g_old.index < TAGLIO]
    g = cg._orig_barre("SPY", "1Day", TAGLIO.strftime("%Y-%m-%d"), "2026-12-12")[["Open", "Close"]]
    g.index = g.index.tz_localize(None).normalize()
    g = g[~g.index.duplicated()]
    pd.concat([g_old, g]).sort_index().to_csv(GIORN)


def main():
    costruisci_dati()
    p8.RTH, p8.GIORNALIERE = RTH, GIORN
    t, ok = p8.giorni_validi()
    netto, lordo, lato, v = p8.serie_variante(t, ok, "3", "ufficiale")
    netto = netto.dropna()
    nuovi = netto[netto.index >= cg.INIZIO]
    op = int((lato.reindex(nuovi.index) != 0).sum())
    print("giorni con barre", len(t), "validi", int(ok.sum()), "ultimo", netto.index[-1].date(), "operazioni 2025-26", op)
    r = cg.scrivi(p8.QUI, "8", "rendimenti_3_ufficiale · netto (variante 3, uscita ufficiale)", netto, "E",
                  note=f"Giorni validi nel 2025-2026: {int((ok & (t.index >= cg.INIZIO)).sum())}; giorni con operazione (lungo o corto): {op}. "
                       f"Giorni saltati per motivo (intero periodo): {t.loc[~ok, 'motivo'].value_counts().to_dict()}.")
    print(r)


if __name__ == "__main__":
    main()
