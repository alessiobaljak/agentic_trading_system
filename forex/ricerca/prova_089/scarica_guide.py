"""Guide a un minuto da HistData, anno per anno, una richiesta alla volta, solo fino al 2024. Ora di Greenwich (scarica.ora_vera)."""
import time
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import scarica

DOVE = Path(__file__).resolve().parents[1] / "dati" / "p089"
GUIDE = ["SPXUSD", "JPXJPY", "GRXEUR", "UKXGBP", "AUXAUD", "HKXHKD", "BCOUSD", "XAUUSD"]


def uno(s, a):
    assert a <= 2024
    f = DOVE / f"{s}_{a}.parquet"
    if f.exists():
        return "c'era"
    b = scarica._prendi(f"{scarica.BASE}/1-minute-bar-quotes/{s.lower()}/{a}",
                        {"date": a, "datemonth": a, "platform": "ASCII", "timeframe": "M1", "fxpair": s})
    if b is None:
        return "manca"
    d = scarica._csv(b, ["t", "o", "h", "l", "c", "v"], ";")
    d.index = scarica.ora_vera(pd.to_datetime(d.pop("t"), format="%Y%m%d %H%M%S"))
    d = d[d.index.notna()]
    d = d[~d.index.duplicated()]
    d.drop(columns="v").astype(np.float32).sort_index().rename_axis("utc").to_parquet(f, compression="zstd")
    return f"{len(d)} minuti"


if __name__ == "__main__":
    for a in range(2016, 2025):
        for s in GUIDE:
            for giro in range(3):
                try:
                    print(time.strftime("%H:%M:%S"), s, a, uno(s, a), flush=True)
                    break
                except Exception as e:
                    print("ERRORE", s, a, repr(e)[:150], flush=True)
                    time.sleep(60)
            time.sleep(3)
    for a in range(2013, 2016):
        for s in GUIDE:
            try:
                print(time.strftime("%H:%M:%S"), s, a, uno(s, a), flush=True)
            except Exception as e:
                print("ERRORE", s, a, repr(e)[:150], flush=True)
            time.sleep(3)
    print("finito")
