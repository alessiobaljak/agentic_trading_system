"""Prova 152: barre al minuto complete (con il massimo) 9:30-10:09 dei giorni di evento, per l'ordine limite (AMBIGUITA.md, punto 1).
Nessun rendimento. Riprende da dove era. Lancio: python3 -W ignore -m stock.ricerca.prova_152.scarica
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from stock.ricerca.prova_151 import prova as p151, scarica as sc

QUI = Path(__file__).resolve().parent
CART = QUI / "dati" / "minuti"


def eventi() -> pd.DataFrame:
    e, _, _ = p151.carica()
    return e[(e["salto"] <= -0.04) & e["cik_trovato"] & (e["c_r_prima"] >= 10)]


def main():
    CART.mkdir(parents=True, exist_ok=True)
    x = eventi()
    for anno, a in x.groupby(x["data"].dt.year):
        f = CART / f"{anno}.csv.gz"
        if f.exists():
            continue
        righe = []
        for g, ev in a.groupby("data"):
            ini = pd.Timestamp(f"{g.date()} 09:30", tz=sc.NY).isoformat()
            fin = pd.Timestamp(f"{g.date()} 10:09", tz=sc.NY).isoformat()
            vecchi = sorted(set(ev.loc[ev["ent"] < 0, "simbolo"]) | {"SPY"})
            nuovi = sorted(set(ev.loc[ev["ent"] >= 0, "simbolo"]))
            for lista, asof, fonte in ((vecchi, None, "oggi"), (nuovi, str(g.date()), "asof"), (nuovi, None, "nuovi_oggi")):
                for i in range(0, len(lista), 100):
                    for r in sc.barre(lista[i:i + 100], "1Min", ini, fin, asof=asof):
                        righe.append((str(g.date()), r[0], r[1], r[2], r[3], r[4], r[5], fonte))
        d = pd.DataFrame(righe, columns=["data", "simbolo", "t", "o", "h", "l", "c", "fonte"])
        d["ora"] = pd.to_datetime(d["t"], utc=True).dt.tz_convert(sc.NY).dt.strftime("%H:%M")
        d.drop(columns="t").to_csv(f, index=False)
        print(anno, len(d), flush=True)
    print("FINITO", flush=True)


if __name__ == "__main__":
    main()
