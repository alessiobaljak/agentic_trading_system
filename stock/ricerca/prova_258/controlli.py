"""Prova 258: controlli 2, 3 e 4 (REGOLE.md). Uso: python3 -m stock.ricerca.prova_258.controlli 2 | 3 | 4"""
import json
import sys
import joblib
import numpy as np
import pandas as pd
from stock.ricerca.prova_258 import comune as co
from stock.ricerca.prova_175 import prova as T


def due():
    Z = pd.read_parquet(co.D / "righe.parquet", columns=["g"] + T.F)
    V = pd.read_parquet(co.DATI / "p176d" / "tavola.parquet", columns=["V2"]).V2.to_numpy()
    p = np.full(len(Z), np.nan)
    for a in co.ANNI:
        r = (Z.g.dt.year == a).to_numpy()
        X = Z.loc[r, T.F].to_numpy("float32")
        p[r] = sum(m.predict(X) for m in joblib.load(co.DATI / "p176" / f"v2_{a}.joblib")) / 5
    np.save(co.D / "annuali_salvati.npy", p)
    d = float(np.abs(p - V).max())
    pd.DataFrame([dict(righe=len(p), differenza_massima=d)]).to_csv(co.RIS / "controllo2.csv", index=False)
    print("controllo 2: differenza massima", d)
    assert d < 1e-6, "controllo 2 FALLITO"


def tre():
    g = pd.read_parquet(co.D / "righe.parquet", columns=["g"]).g
    p = np.load(co.D / "annuali_salvati.npy")
    R = []
    for a in co.ANNI:
        d = pd.read_parquet(co.PRED / f"g1_{a}-01.parquet")
        d = d[(g.iloc[d.i.to_numpy()] < pd.Timestamp(a, 4, 1)).to_numpy()]
        attese = int(((g >= pd.Timestamp(a, 1, 1)) & (g < pd.Timestamp(a, 4, 1))).sum())
        R.append(dict(anno=a, righe=len(d), attese=attese, differenza_massima=float(np.abs(d.p.to_numpy() - p[d.i.to_numpy()]).max())))
    R = pd.DataFrame(R)
    R.to_csv(co.RIS / "controllo3.csv", index=False)
    print("controllo 3: differenza massima", R.differenza_massima.max(), "righe", int(R.righe.sum()))
    assert (R.righe == R.attese).all() and (R.differenza_massima < 1e-6).all(), "controllo 3 FALLITO"


def quattro():
    cal = pd.DatetimeIndex(pd.read_parquet(co.D / "calendario.parquet").g)
    R = []
    for gr, s in co.lavori():
        j = json.loads((co.PRED / f"g{gr}_{s:%Y-%m}.json").read_text())
        u = pd.Timestamp(j["ultima_notte"])
        primo = cal[cal >= s][0]
        R.append({**j, "primo_giorno": str(primo.date()), "sedute_in_mezzo": int(((cal > u) & (cal < primo)).sum())})
    R = pd.DataFrame(R)
    R.to_csv(co.RIS / "controllo4_ultime_notti.csv", index=False)
    print("controllo 4: modelli", len(R), "sedute in mezzo minimo", R.sedute_in_mezzo.min(), "massimo", R.sedute_in_mezzo.max())
    assert (R.sedute_in_mezzo >= 5).all(), "controllo 4 FALLITO"


if __name__ == "__main__":
    {"2": due, "3": tre, "4": quattro}[sys.argv[1]]()
