"""Conta le scosse dell'indice americano (blocchi di 15 minuti fra le 9:30 e le 15:00 di New York) e misura le spese delle coppie con yen e franco. Nessuna
coppia di valute viene letta, nessun guadagno.
Uso: PYTHONPATH=. python3 forex/ricerca/prova_051/conta.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_051.scarica_indice import minuti_indice

GRUPPO = "USDJPY EURJPY GBPJPY AUDJPY NZDJPY CADJPY USDCHF EURCHF GBPCHF AUDCHF NZDCHF CADCHF".split()


def scosse(multiplo: float = 4.0) -> pd.DataFrame:
    d = pd.concat([minuti_indice(a) for a in range(2016, 2025)])
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York")
    m = np.asarray(ny.hour * 60 + ny.minute)
    k = (m >= 570) & (m < 900) & np.asarray(ny.dayofweek < 5)
    b = d[k].astype(float).groupby([ny[k].tz_localize(None).normalize(), (m[k] - 570) // 15]).agg({"o": "first", "c": "last", "h": "count"})
    b = b[b.h >= 12]
    r = (b.c / b.o - 1).unstack()
    tipico = r.abs().rolling(20, min_periods=15).median().shift(1)
    forte = r.abs() >= multiplo * tipico
    forte = forte[forte.any(axis=1)]
    primo = forte.idxmax(axis=1)
    return pd.DataFrame({"blocco": primo, "verso": [np.sign(r.at[g, x]) for g, x in primo.items()], "mossa": [abs(r.at[g, x]) for g, x in primo.items()]})


if __name__ == "__main__":
    s = scosse()
    t = s.groupby(s.index.year).agg(casi=("verso", "size"), giu=("verso", lambda x: int((x < 0).sum())), mossa_mediana=("mossa", "median"))
    t.to_csv(Path(__file__).with_name("conteggio_scosse.csv"), float_format="%.5f")
    print(t.to_string())
    i = pd.date_range("2016-01-04", "2024-12-31", freq="B") + pd.Timedelta(hours=16)
    v = {c: float(np.median(spese.differenza(c, i))) + 2 * spese.scarto(c) for c in GRUPPO}
    print("spesa media di un giro", round(np.mean(list(v.values())), 6))
    for c in ("AUDUSD", "NZDUSD"):
        j = pd.date_range("2016-01-04", "2024-12-31", freq="B") + pd.Timedelta(hours=1, minutes=20)
        print(c, "spesa di un giro alle 9:20 di Pechino", round(float(np.median(spese.differenza(c, j))) + 2 * spese.scarto(c), 6))
