"""Prova 296, secondo e ultimo controllo con Yahoo: universo corretto, 50 titoli mai estratti, seme 2961. Uso: python3 -m stock.ricerca.prova_296.controllo2"""
import numpy as np, pandas as pd

from stock.ricerca.serie_complete import barre
from stock.ricerca.prova_296.controllo import yahoo
from stock.ricerca.prova_296.dati import D, QUI

SALTATI_PRIMA = "TIER ARCH RMP PXD SC EEQ DLPH ELME HT CBL ISCA HOT RMAX ETP NTI CYS MINI BRCD".split()


def main():
    u = pd.read_parquet(D / "universo_corretto.parquet"); v1 = u[(~u.spezzata) & (u.ordinaria / u.prima >= 0.005)]
    gia = set(pd.read_csv(QUI / "controllo_yahoo.csv", keep_default_na=False).simbolo) | set(SALTATI_PRIMA)
    nomi = v1.groupby("col").simbolo.first(); nomi = nomi[~nomi.isin(gia)]
    cols = np.random.default_rng(2961).permutation(sorted(nomi.index))
    b = barre(["col", "data", "c_r"])
    righe, saltati, presi = [], [], 0
    for col in cols:
        if presi == 50: break
        x = u[(u.col == col) & (u.cassa > 0)]; s = x.simbolo.iloc[0]
        c, d = yahoo(s)
        raw = b[b.col == col].set_index("data").c_r
        k = (raw / c).dropna() if c is not None else pd.Series(dtype=float)
        if c is None or len(k) < 100 or not len(d): saltati.append(s); continue
        presi += 1
        for r in x.itertuples():
            prima = k[k.index < r.data]; f = prima.iloc[-1] if len(prima) else np.nan
            y = d.get(r.data, np.nan) * f
            ok = bool(abs(y - r.cassa) <= max(0.005, 0.01 * r.cassa)) if y == y else False
            vic = d[(d.index >= r.data - pd.Timedelta(days=7)) & (d.index <= r.data + pd.Timedelta(days=7))]
            righe.append((s, int(r.cik), r.data.date(), r.cassa, round(float(y), 4) if y == y else np.nan, ok, round(float(f), 4), " ".join(f"{i.date()}={v:.4f}" for i, v in vic.items())))
    t = pd.DataFrame(righe, columns=["simbolo", "cik", "stacco", "alpaca", "yahoo", "torna", "fattore", "yahoo_vicine"]); t.to_csv(QUI / "controllo2_yahoo.csv", index=False)
    n = len(t); no = int((~t.torna).sum())
    print("titoli", presi, "saltati", len(saltati), saltati)
    print("cedole", n, "non tornano col solo Yahoo", no, round(no / n, 4))
    print(t[~t.torna].groupby("simbolo").size().to_dict())


if __name__ == "__main__":
    main()
