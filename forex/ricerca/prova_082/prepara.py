"""Prova 82: dai minuti (solo `anni_di_ricerca`) alle ore. Una riga per ogni ora di Greenwich: candela, minuti presenti, ampiezza misurata a 5 minuti e prezzo di esecuzione
(primo prezzo dal sesto minuto dell'ora, entro 30 minuti), che serve a chi decide alla fine dell'ora prima. Salva in dati/p082/ore/.
  PYTHONPATH=. python3 -m forex.ricerca.prova_082.prepara [parte] [parti]"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.coppie import TUTTE

D = Path(__file__).parents[1] / "dati" / "p082" / "ore"


def ore(m: pd.DataFrame) -> pd.DataFrame:
    h = m.index.floor("h"); g = m.groupby(h)
    out = g.agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last")); out["n"] = g.size()
    c5 = m["c"].groupby(m.index.floor("5min")).last(); r = np.log(c5).diff(); out["rv"] = (r ** 2).groupby(r.index.floor("h")).sum()
    k = m.index.minute; e = m[(k >= 6) & (k < 36)]; he = e.index.floor("h"); ge = e.groupby(he)
    out["x"] = ge["o"].first(); out["xm"] = pd.Series(e.index.minute, index=e.index).groupby(he).first()
    f = m[(k >= 30)]; hf = f.index.floor("h"); out["x30"] = f["o"].groupby(hf).first()
    return out


if __name__ == "__main__":
    i, n = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (0, 1); D.mkdir(parents=True, exist_ok=True)
    nomi = TUTTE + ["SPXUSD", "XAUUSD", "BCOUSD"]
    for c in nomi[i::n]:
        f = D / f"{c}.parquet"
        if f.exists(): continue
        try: m = ar.minuti(c, ar.STORIA) if c in TUTTE else ar.altri_minuti(c, ar.ANNI)
        except FileNotFoundError as e: print(c, e); m = ar.minuti(c)
        m = m[["o", "h", "l", "c"]] if c in TUTTE else m.rename(columns=str.lower)
        ore(m).to_parquet(f); print(c, len(m), flush=True)
