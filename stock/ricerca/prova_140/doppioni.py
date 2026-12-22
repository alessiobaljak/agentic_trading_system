"""Prova 140: nello stesso mese dell'universo, una colonna aggiunta ripete un'altra? (rese giornaliere dei singoli titoli, nessun portafoglio).
Uso: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_140.doppioni sviluppo|chiuso"""
import sys

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg, dati_comuni as dc
from stock.ricerca.prova_140 import comune as co


def main(periodo):
    if periodo == "chiuso":
        cg.attiva()
    b, s = co.aggiunti(periodo)
    u = co.universo(periodo, co.righe_mensili(s))
    d = dc.giornalieri_universo(500)
    col = set(u[u.simbolo.str.contains("~")].simbolo)
    n = b[b.col.isin(col)].pivot(index="data", columns="col", values="c_a")
    C = pd.concat([d.pivot(index="ora", columns="simbolo", values="Close"), n], axis=1).sort_index()
    R = C.pct_change(fill_method=None)
    R = R.where(R != 0)
    fuori = []
    for m, g in u.groupby("mese"):
        x = R[R.index.to_period("M") == m.to_period("M")].reindex(columns=list(g.simbolo)).dropna(axis=1, thresh=10)
        nuovi = [c for c in x.columns if "~" in c]
        if not nuovi:
            continue
        v = x.to_numpy()
        for c in nuovi:
            diff = np.abs(v - x[c].to_numpy()[:, None])
            comuni = (~np.isnan(diff)).sum(0)
            uguali = (diff < 0.001).sum(0)
            for j in np.flatnonzero((comuni >= 10) & (uguali >= 0.6 * np.maximum(comuni, 1))):
                if x.columns[j] != c:
                    fuori.append((str(m.date())[:7], c, x.columns[j]))
    f = pd.DataFrame(fuori, columns=["mese", "aggiunta", "uguale_a"])
    f.to_csv(co.QUI / "risultati" / f"doppioni_{periodo}.csv", index=False)
    print("coppie-mese doppie", len(f), "coppie", len(f[["aggiunta", "uguale_a"]].drop_duplicates()))
    print(f.groupby(["aggiunta", "uguale_a"]).size().head(15).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
