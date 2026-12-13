"""Prova 14: scarico delle barre da 30 minuti (13 per seduta) a blocchi di 50 simboli, 4 fili in parallelo.
Lanciare dalla radice:  python3 -m stock.ricerca.prova_014.scarica
File: stock/ricerca/dati/p14_blocco_NNN.csv.gz (simbolo, giorno, slot, Open, Close, Volume). Solo fino al 31/12/2024."""
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import FINE_SVILUPPO

DATI = dc.DATI


def blocchi(dimensione=50):
    u = dc.universo_mensile(500)
    g = u.groupby("simbolo")["mese"].agg(["min", "max"]).sort_values(["min", "max"])
    simboli = list(g.index)
    out = []
    for i in range(0, len(simboli), dimensione):
        s = simboli[i:i + dimensione]
        ini = (g.loc[s, "min"].min() - pd.Timedelta(days=40)).strftime("%Y-%m-%d")
        ini = max(ini, "2016-01-01")
        fine = min(g.loc[s, "max"].max() + pd.offsets.MonthEnd(0) + pd.Timedelta(days=2), FINE_SVILUPPO + pd.Timedelta(days=1))
        out.append((i // dimensione, s, ini, fine.strftime("%Y-%m-%d")))
    return out


def scarica_blocco(b):
    n, simboli, ini, fine = b
    f = DATI / f"p14_blocco_{n:03d}.csv.gz"
    if f.exists():
        return n, 0
    righe = dc._barre_molti(simboli, "30Min", ini, fine)
    d = pd.DataFrame(righe)
    if len(d):
        t = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK)
        minuti = t.dt.hour * 60 + t.dt.minute - 570
        ok = (minuti >= 0) & (minuti <= 360) & (minuti % 30 == 0)
        d = d[ok].copy()
        t = t[ok]
        d["slot"] = (minuti[ok] // 30).astype(int)
        d["giorno"] = t.dt.tz_localize(None).dt.normalize()
        d = d[d["giorno"] <= FINE_SVILUPPO]
        d = d[["simbolo", "giorno", "slot", "Open", "Close", "Volume"]]
    tmp = f.with_name(f.name + ".tmp")
    d.to_csv(tmp, index=False, compression="gzip")
    tmp.rename(f)
    return n, len(d)


if __name__ == "__main__":
    bl = blocchi()
    print(len(bl), "blocchi", flush=True)
    with ThreadPoolExecutor(4) as ex:
        for n, k in ex.map(scarica_blocco, bl):
            print("blocco", n, k, flush=True)
