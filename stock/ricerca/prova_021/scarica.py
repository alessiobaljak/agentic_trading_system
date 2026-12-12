"""Prova 21: scarica le barre giornaliere delle 2.912 azioni nuove (gruppi da 50, come giornalieri_universo), tagliate da vault.
Un file compresso per gruppo in stock/ricerca/dati/ (p21_gruppo_NNN.csv.gz), poi uno unico. Riprende dove si era fermato."""
from __future__ import annotations
import time
import pandas as pd
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_021.universo import universo_piccole

D = dc.DATI


def main() -> None:
    u = universo_piccole()
    g500 = pd.read_csv(D / "giornalieri_universo_500.csv.gz", usecols=["simbolo"], dtype={"simbolo": str}, keep_default_na=False)["simbolo"].unique()
    nuove = sorted(set(u["simbolo"]) - set(g500))
    finale = D / "p21_giornalieri_nuove.csv.gz"
    if finale.exists():
        print("gia' fatto"); return
    t0 = time.time()
    for k, i in enumerate(range(0, len(nuove), 50)):
        f = D / f"p21_gruppo_{k:03d}.csv.gz"
        if f.exists():
            continue
        righe = dc._barre_molti(nuove[i:i + 50], "1Day", "2016-01-01", "2024-12-31")
        d = pd.DataFrame(righe, columns=["simbolo", "ora", "Open", "High", "Low", "Close", "Volume", "PrezzoMedio"])
        if len(d):
            d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
            d = d[d["ora"] <= vault.FINE_SVILUPPO]
        d.to_csv(f, index=False)
        print(k, len(d), round(time.time() - t0), "s", flush=True)
    tutti = pd.concat([pd.read_csv(D / f"p21_gruppo_{k:03d}.csv.gz", dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
                       for k in range((len(nuove) + 49) // 50)])
    vault.controlla_serie(pd.DatetimeIndex(pd.to_datetime(tutti["ora"])))
    tutti.to_csv(finale, index=False)
    print("righe", len(tutti), "simboli", tutti["simbolo"].nunique(), "su", len(nuove))


if __name__ == "__main__":
    main()
