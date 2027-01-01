"""Prima del calcolo intero: nessuno sguardo avanti nel segnale, tassi uguali alle tabelle comuni, controllo a mano (solo in dati/p027/tmp).
  python3 -m forex.ricerca.prova_027.controlli"""
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_027 import segnale as sg
from forex.ricerca.prova_027.prezzi import coppia_di


def main():
    c, p, t = sg.cambi(), sg.prezzi(), sg.tassi()
    seg = sg.giorni_segnale(c, "2015-12-01", "2024-11-30")
    diversi = 0
    for g in seg:
        for valute in (sg.G10, sg.DICIASSETTE):
            a = sg.punteggi(g, valute, c, p, t)
            b = sg.punteggi(g, valute, c.loc[:g], p.loc[:g.to_period("M") - 4], t.loc[:g])
            diversi += int(not a.equals(b))
    print("mesi controllati", len(seg), "punteggi cambiati togliendo il futuro:", diversi)
    # tassi dal file lungo contro le tabelle comuni negli anni in comune
    d = pd.read_csv(sg.DATI / "bis_tassi.csv.gz", dtype=str)
    d = d[d.FREQ.str.startswith("D")]
    d = d.assign(v=d.REF_AREA.str[:2].map(sg.PAESI), x=pd.to_numeric(d.OBS_VALUE, errors="coerce")).dropna(subset=["v", "x"])
    mio = d.pivot_table(index="TIME_PERIOD", columns="v", values="x")
    mio.index = pd.to_datetime(mio.index)
    mio = mio.reindex(pd.date_range("2016-01-01", "2024-12-31")).ffill().shift(1) / 100
    nostro = spese.tassi().reindex(mio.index)
    for v in sg.G10:
        if v == "EUR":
            continue
        k = int(((mio[v] - nostro[v]).abs() > 0.0005).sum())
        if k:
            print("tasso diverso dalle tabelle comuni:", v, k, "giorni")
    e = pd.read_csv(sg.DATI / "bce.csv", index_col=0)
    print("ultima data dei cambi", e.index.max(), "dei prezzi al consumo", p.index.max(), "dei tassi", t.index.max().date())


if __name__ == "__main__":
    main()
