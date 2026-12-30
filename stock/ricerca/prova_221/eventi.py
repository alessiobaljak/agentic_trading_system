"""Prova 221: dagli 8-K agli eventi ammessi (AMBIGUITA 1-9, 14). Nessun rendimento. Uso: python3 -m stock.ricerca.prova_221.eventi"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_221.pannello import D, spy

QUI = Path(__file__).resolve().parent


def carica():
    cal = spy().index
    u = pd.read_parquet(D / "universo.parquet")
    M = {k: pd.read_parquet(D / f"barre_{k}.parquet") for k in ("C", "O", "CR")}
    assert all(m.index.equals(cal) for m in M.values()) and cal.max() <= pd.Timestamp("2024-12-31")
    return cal, u, M


def eventi(cal, u, M, stampa=False):
    d = pd.read_csv(D / "depositi.csv", dtype=str, keep_default_na=False)
    conta = {"depositi 8-K con società dell'universo": len(d), "senza ora": int((d.accettato == "").sum())}
    d = d[d.accettato != ""].copy()
    d["arrivo"] = pd.to_datetime(d.accettato, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    aperture = (cal + pd.Timedelta(hours=9, minutes=30)).to_numpy()
    d["i"] = np.searchsorted(aperture, (d.arrivo + pd.Timedelta(minutes=2)).to_numpy(), side="left")
    conta["dopo l'ultima apertura"] = int((d.i >= len(cal)).sum()); d = d[d.i < len(cal)]
    x = d.assign(cik=d.cik.str.split()).explode("cik"); x["cik"] = x.cik.astype("int64")
    w = u.dropna(subset=["cik"])[["i", "cik", "j", "sim", "med", "posto"]].astype({"cik": "int64"})
    x = x.merge(w, on=["i", "cik"], how="inner")
    conta["fuori universo il giorno d'entrata"] = len(d) - x.acc.nunique()
    x = x.sort_values(["acc", "med"], ascending=[True, False], kind="stable").drop_duplicates("acc")
    o = M["O"].to_numpy(); ha = np.isfinite(o[x.i.to_numpy(), x.j.to_numpy()])
    conta["senza apertura"] = int((~ha).sum()); x = x[ha]
    x = x.sort_values(["i", "arrivo", "acc"], kind="stable"); ultimo, tieni = {}, []
    for i, c in zip(x.i.to_numpy(), x.cik.to_numpy()):
        ok = c not in ultimo or i - ultimo[c] > 20; tieni.append(ok)
        if ok: ultimo[c] = i
    conta["società già entrata nelle 20 sedute prima"] = len(x) - sum(tieni); x = x[np.array(tieni)].reset_index(drop=True)
    x["entrata"] = cal[x.i.to_numpy()]; x["v202"] = x.voci.str.split().map(lambda v: "2.02" in v)
    conta["eventi ammessi"] = len(x)
    if stampa:
        print(conta); print("per anno", x.entrata.dt.year.value_counts().sort_index().to_dict()); print("con voce 2.02", round(float(x.v202.mean()), 3))
    return x, conta


if __name__ == "__main__":
    cal, u, M = carica()
    x, conta = eventi(cal, u, M, stampa=True)
    x[["acc", "file", "frase", "cik", "sim", "arrivo", "entrata", "v202", "posto", "nome"]].to_csv(QUI / "eventi.csv", index=False)
    pd.Series(conta).to_csv(QUI / "conteggi.csv", header=False)
    x.entrata.dt.year.value_counts().sort_index().rename("eventi").to_csv(QUI / "eventi_per_anno.csv")
