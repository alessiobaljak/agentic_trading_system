"""Barre giornaliere (raw e all) dei candidati che non sono in casa."""
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from stock.ricerca.prova_215.comune import *

(D / "barre").mkdir(parents=True, exist_ok=True)
S = (D / "mancanti.txt").read_text().split()


def uno(a):
    g, t = a
    da = [s for s in g if not cache_file(s, t)]
    if not da: return 0
    d = pd.DataFrame(barre(da, "1Day", "2016-01-01", t), columns=["sim", "ora", "Open", "Close", "Volume", "vw"])
    for s, x in d.groupby("sim"): x[["ora", "Open", "Close", "Volume"]].to_csv(D / "barre" / f"{s}_{t}.csv.gz", index=False)
    return len(d)


A = [(S[i:i + 10], t) for i in range(0, len(S), 10) for t in ("raw", "all")]
with ThreadPoolExecutor(4) as ex:
    n = sum(ex.map(uno, A))
print("righe", n, "simboli ancora senza barre", [s for s in S if not cache_file(s, "all")][:20])
