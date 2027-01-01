"""Controllo dei dati: giorni completi per anno e coerenza fra incroci e coppie principali alle 8:20 e alle 15:00."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from forex.ricerca.coppie import PRINCIPALI, INCROCI

DATI = Path(__file__).resolve().parents[1] / "dati" / "p032"
T = {c: pd.read_parquet(DATI / f"ore_{c}.parquet") for c in PRINCIPALI + INCROCI}
VALUTE = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "CAD": ("USDCAD", -1)}


def dollari(v, col):
    if v == "USD": return 1.0
    c, s = VALUTE[v]
    return T[c][col] ** s


validi = pd.concat([T[c][["p15", "p1"]].assign(p15=T[c].p15.shift(1)).notna().all(axis=1) for c in PRINCIPALI], axis=1).all(axis=1)
print("giorni validi per anno:", validi.groupby(validi.index.year).sum().to_dict())
for col, t in (("e", "te"), ("x", "tx"), ("p1", None)):
    sc = []
    for c in INCROCI:
        r = (T[c][col] / (dollari(c[:3], col) / dollari(c[3:], col)) - 1).abs()
        if t:
            stesso = np.ones(len(r), bool)
            for v in (c[:3], c[3:]):
                if v != "USD": stesso &= (T[VALUTE[v][0]][t] == T[c][t]).to_numpy()
            r = r[stesso]
        sc.append(r.dropna())
    s = pd.concat(sc)
    print(col, "n", len(s), "mediana %.5f%% 99 su 100 %.4f%% massimo %.3f%% oltre 0,5%%: %d" % (s.median() * 100, s.quantile(.99) * 100, s.max() * 100, (s > .005).sum()))
