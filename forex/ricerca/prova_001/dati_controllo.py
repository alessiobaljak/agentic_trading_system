"""Controlli prima del calcolo: calendario delle scadenze, prezzi presenti alle ore della prova, orologio (solo ampiezze, nessun rendimento)."""
import numpy as np, pandas as pd
from forex.ricerca import dati

def feste():
    d = pd.read_csv("forex/ricerca/dati/p001/syukujitsu.csv", encoding="cp932")
    return set(pd.to_datetime(d.iloc[:, 0], format="%Y/%m/%d"))

FESTE = feste()

def lavorativo(g):
    return g.dayofweek < 5 and g not in FESTE and not (g.month == 12 and g.day == 31) and not (g.month == 1 and g.day <= 3)

def indietro(g):
    while not lavorativo(g): g -= pd.Timedelta(days=1)
    return g

def scadenze():
    s = set()
    for m in pd.date_range("2016-01-01", "2025-01-01", freq="MS"):        # gennaio 2025: solo calendario (il 5 può cadere a dicembre 2024)
        s |= {indietro(m.replace(day=k)) for k in (5, 10, 15, 20, 25)}
        s.add(indietro(m + pd.offsets.MonthEnd(0)))
    return pd.DatetimeIndex(sorted(g for g in s if pd.Timestamp("2016-01-01") <= g <= pd.Timestamp("2024-12-31")))

def utc(g, ora):
    """ora di Tokyo (senza ora legale, +9) -> ora di Greenwich"""
    return g + pd.Timedelta(ora + ":00") - pd.Timedelta(hours=9)

if __name__ == "__main__":
    s = scadenze(); m = dati.minuti("USDJPY")
    print("scadenze", len(s), s.year.value_counts().sort_index().to_dict())
    print("fuori da calendario():", [str(x.date()) for x in s.difference(dati.calendario())])
    for ora in ("08:00", "09:00", "09:55", "11:00"):
        t = pd.DatetimeIndex([utc(g, ora) for g in s])
        i = m.index.searchsorted(t); prima = m.index[np.minimum(i, len(m) - 1)]
        manca = pd.Series((prima - t) > pd.Timedelta(minutes=5), index=s)
        print(ora, "senza prezzo entro 5 minuti:", manca.groupby(s.year).sum().to_dict())
    amp = (m.h - m.l) / m.o * 1e4; tk = m.index + pd.Timedelta(hours=9); hm = tk.strftime("%H:%M")
    usa = m.index.tz_localize("UTC").tz_convert("America/New_York"); estate = np.array([bool(x.dst()) for x in usa])
    sel = hm.isin(["08:48", "08:50", "09:48", "09:54", "09:55", "09:56", "10:02"])
    x = pd.DataFrame({"a": amp[sel].to_numpy(), "anno": tk.year[sel], "hm": hm[sel], "estate": estate[sel]})
    print("ampiezza media del minuto (punti base), ora di Tokyo")
    print(x.pivot_table(index="anno", columns="hm", values="a").round(2).to_string())
    print(x.pivot_table(index="estate", columns="hm", values="a").round(2).to_string())
