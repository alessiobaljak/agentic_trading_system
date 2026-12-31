"""Prova 280: per i 20 rapporti piu' alti, il numero usato accanto al primo numero di frontespizio scritto dopo (serve SOLO a controllare, mai nel calcolo).
Uso: python3 -m stock.ricerca.prova_280.controllo_rapporti"""
import pandas as pd
from stock.ricerca.prova_280.comune import *


def main():
    y = pd.read_csv(QUI / "rapporti_alti.csv").head(20); a = pd.read_parquet(D / "azioni_frontespizio.parquet"); a["data"] = pd.to_datetime(a.data); S = split()
    R = []
    for r in y.itertuples():
        g = pd.Timestamp(r.giorno)
        f = a[(a.cik == r.cik) & (a.data > g) & (a.azioni >= 1e6)].sort_values("data").head(1)
        dopo, quando, molt = float("nan"), "", 1.0
        if len(f):
            dopo, quando = float(f.azioni.iloc[0]), str(f.data.iloc[0].date())
            s = S[(S.sim == r.simbolo) & (S.g > g) & (S.g <= f.data.iloc[0])]
            molt = float(s.molt.prod()) if len(s) else 1.0
        R.append(dict(meta=r.meta, simbolo=r.simbolo, rapporto=round(r.rapporto, 3), usato_M=round(r.azioni / 1e6, 2), dopo_M=round(dopo / molt / 1e6, 2), data_dopo=quando, fonte=r.fonte))
    T = pd.DataFrame(R); T.to_csv(QUI / "controllo_20.csv", index=False); print(T.to_string(index=False))


if __name__ == "__main__":
    main()
