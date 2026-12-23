"""Prova 155: diagnosi aggiunta DOPO aver visto i numeri (non è una variante e non giudica): dove sta il vantaggio di V1.
PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_155.diagnosi (dopo prova.py)"""
from pathlib import Path

import numpy as np
import pandas as pd

RIS = Path(__file__).resolve().parent / "risultati"


def annuo(z):
    return float((1 + z).prod() ** (252 / len(z)) - 1)


if __name__ == "__main__":
    d = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    out = []
    for a in ("2016", "2019", "2021"):
        x = d[a:]
        out.append(f"dal {a}: V1 {annuo(x.V1):.4f} SPY {annuo(x.SPY):.4f}")
        if a != "2021":
            scarto = (np.log1p(x.V1) - np.log1p(x.SPY)).groupby(x.index.to_period("M")).sum()
            top = scarto.sort_values(ascending=False).index[:3]
            for k in (1, 2, 3):
                y = x[~x.index.to_period("M").isin(top[:k])]
                out.append(f"  senza i {k} mesi col vantaggio più grande ({', '.join(map(str, top[:k]))}): V1 {annuo(y.V1):.4f} SPY {annuo(y.SPY):.4f}")
    (RIS / "diagnosi.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
