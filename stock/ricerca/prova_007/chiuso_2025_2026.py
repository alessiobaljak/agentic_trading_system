"""Prova 7, periodo chiuso 2025-2026 (17 dicembre 2026): solo serie_v3_scritti = variante 3 (entrata giorno 2 all'apertura, uscita giorno 21
alla chiusura), costi «scritti». Codice di prova.py senza modifiche (candidati, quotazioni, posizioni, serie). Cambiano solo le date:
la fine dei dati e' l'11 dicembre 2026 e la finestra delle quotazioni nuove (FINE di prova.py, 30 giugno 2024, cioe' sei mesi prima della
fine dei dati) diventa il 10 novembre 2026, l'ultima prima quota la cui uscita al giorno 21 sta ancora dentro i dati.
Uso: python3 -m stock.ricerca.prova_007.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import dati_comuni as dc

cg.apri(7)
cg.attiva()
from stock.ricerca.prova_007 import prova as p7  # noqa: E402

FINE_QUOTAZIONI = pd.Timestamp("2026-11-10")
FILE = dc.DATI / "chiuso_p7_giornalieri_candidati.csv.gz"


def barre_giornaliere_est(simboli):
    if FILE.exists():
        return pd.read_csv(FILE, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    righe = []
    for i in range(0, len(simboli), 50):
        righe += dc._barre_molti(simboli[i:i + 50], "1Day", "2016-01-01", "2026-12-12")
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
    d = d[d["ora"] <= cg.FINE]
    d.to_csv(FILE, index=False)
    return d


def main():
    p7.FINE = FINE_QUOTAZIONI
    p7.barre_giornaliere = barre_giornaliere_est
    cand = p7.candidati()
    d = p7.barre_giornaliere(sorted(cand["simbolo"]))
    q = p7.quotazioni(d)
    spy = p7.spy_giornaliero()
    cal = spy
    pv = lambda c: d.pivot_table(index="ora", columns="simbolo", values=c, aggfunc="last").reindex(cal.index)
    cl_all, op_all = pv("Close"), pv("Open")
    cl = cl_all[q["simbolo"].unique()]; op = op_all[q["simbolo"].unique()]
    spy_cl, spy_op = spy["Close"].to_numpy(float), spy["Open"].to_numpy(float)
    nome, ing, tipo, usc = p7.VARIANTI[3]
    pos = p7.posizioni(q, cal, op, cl, ing, tipo, usc)
    x, att, costo = p7.serie(pos, cal, op, cl, spy_op, spy_cl, tipo, p7.COSTI["scritti"])
    inizio = x.index[min(p[2] for p in pos)]
    x = x[x.index >= inizio]
    nuove = [p for p in pos if cal.index[p[2]] >= cg.INIZIO]
    print("candidati", len(cand), "quotazioni", len(q), "posizioni totali", len(pos), "posizioni entrate dal 2025", len(nuove), "ultimo", x.index[-1].date())
    r = cg.scrivi(p7.QUI, "7", "serie_v3_scritti · rendimento_netto (entrata giorno 2, uscita giorno 21, costi scritti)", x, "E",
                  note=f"Quotazioni che passano i filtri nell'intero periodo: {len(q)}; posizioni totali {len(pos)}; entrate dal 2 gennaio 2025: {len(nuove)}. "
                       f"Posizioni medie aperte (2025-26): {float(att[att.index >= cg.INIZIO].mean()):.2f}.")
    print(r)


if __name__ == "__main__":
    main()
