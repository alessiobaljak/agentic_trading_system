"""Prova 305, controllo dei dati prima di ogni rendimento (terza nota della sessione): sedute di Nasdaq già scaricate dal 23/8/2019 (almeno 15), pause uguali nei due versi al 95%
(stesso simbolo, giorno e ora entro 2 minuti). Uso: python3 -m stock.ricerca.prova_305.controllo"""
import json
import numpy as np, pandas as pd
from stock.ricerca.prova_305 import comune as K


def quota(a, b):
    """Quante righe di a hanno in b una pausa con stesso giorno e simbolo e ora entro 2 minuti (righe vere o false)."""
    per = {k: v.to_numpy() for k, v in b.groupby(["g", "s"]).sec}
    return pd.Series([bool(len(per.get((r.g, r.s), [])) and np.abs(per[(r.g, r.s)] - r.sec).min() <= 120) for r in a.itertuples()], index=a.index, dtype=bool)


def pronte(d):
    d = d.assign(s=d.IssueSymbol.map(K.nudo), sec=pd.to_timedelta(d.HaltTime, errors="coerce").dt.total_seconds())
    return d.drop_duplicates(["g", "s", "sec"])[["g", "s", "sec"]]


def main():
    """Terza nota: sedute di Nasdaq già scaricate dal 23/8/2019 (almeno 15), i due versi al 95%."""
    S = [f"{g:%Y-%m-%d}" for g in K.sedute()]
    giorni = [pd.Timestamp(g) for g in S if (K.C / "pause" / f"{g}.csv").exists() and (K.C / "pause_M" / f"{g}.csv").exists()]
    n, y = K.pause_nasdaq(), K.pause_ny()
    n, y = pronte(n[n.g.isin(giorni)]), pronte(y[y.g.isin(giorni)])
    ny_ok, yn_ok = quota(n, y), quota(y, n)
    out = dict(sedute=len(giorni), pause_nasdaq=len(n), pause_new_york=len(y), nasdaq_in_new_york=round(float(ny_ok.mean()), 4), new_york_in_nasdaq=round(float(yn_ok.mean()), 4),
               per_seduta={f"{g:%Y-%m-%d}": [int((n.g == g).sum()), int(ny_ok[n.g == g].sum()), int((y.g == g).sum()), int(yn_ok[y.g == g].sum())] for g in giorni})
    out["passa"] = bool(len(giorni) >= 15 and out["nasdaq_in_new_york"] >= 0.95 and out["new_york_in_nasdaq"] >= 0.95)
    (K.QUI / "controllo.json").write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if k != "per_seduta"})


if __name__ == "__main__":
    main()
