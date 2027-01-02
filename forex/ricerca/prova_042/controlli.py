"""Prova 042: calendario delle scadenze, prezzi presenti alle ore della prova, orologio (solo ampiezze, nessun rendimento).

  python3 -m forex.ricerca.prova_042.controlli
"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati

DP = Path(__file__).resolve().parents[1] / "dati" / "p042"
INIZIO, FINE = pd.Timestamp("2000-05-30"), pd.Timestamp("2015-12-31")
ANNI = range(2000, 2016)


def feste():
    d = pd.read_csv(DP / "syukujitsu.csv", encoding="cp932")
    return set(pd.to_datetime(d.iloc[:, 0], format="%Y/%m/%d"))


FESTE = feste()


def lavorativo(g):
    return g.dayofweek < 5 and g not in FESTE and not (g.month == 12 and g.day == 31) and not (g.month == 1 and g.day <= 3)


def indietro(g):
    while not lavorativo(g): g -= pd.Timedelta(days=1)
    return g


def scadenze():
    s = set()
    for m in pd.date_range("2000-05-01", "2016-01-01", freq="MS"):        # gennaio 2016: solo calendario
        s |= {indietro(m.replace(day=k)) for k in (5, 10, 15, 20, 25)}
        s.add(indietro(m + pd.offsets.MonthEnd(0)))
    return pd.DatetimeIndex(sorted(g for g in s if INIZIO <= g <= FINE))


def utc(g, ora):
    """ora di Tokyo (senza ora legale, +9) -> ora di Greenwich"""
    return g + pd.Timedelta(ora + ":00") - pd.Timedelta(hours=9)


def minuti():
    return dati.minuti("USDJPY", ANNI)


if __name__ == "__main__":
    s = scadenze(); m = minuti()
    print("feste lette fra 2000 e 2015:", sum(1 for f in FESTE if 2000 <= f.year <= 2015))
    print("scadenze", len(s), s.year.value_counts().sort_index().to_dict())
    print("minuti", len(m), "dal", m.index[0], "al", m.index[-1])
    for ora in ("08:00", "09:55", "11:00"):
        t = pd.DatetimeIndex([utc(g, ora) for g in s])
        i = m.index.searchsorted(t); dopo = m.index[np.minimum(i, len(m) - 1)]
        manca = pd.Series((dopo - t) > pd.Timedelta(minutes=5), index=s)
        print(ora, "senza prezzo entro 5 minuti:", manca.groupby(s.year).sum().astype(int).tolist())
    tk = m.index + pd.Timedelta(hours=9); mm = tk.hour * 60 + tk.minute
    sel = np.asarray((mm >= 9 * 60 + 45) & (mm <= 10 * 60 + 5))
    x = m[sel]; tk = tk[sel]; mm = mm[sel]
    buoni = np.array([lavorativo(g) for g in tk.normalize()])
    usa = x.index.tz_localize("UTC").tz_convert("America/New_York")
    estate = np.array([bool(v.dst()) for v in usa])
    t = pd.DataFrame({"a": ((x.h - x.l) / x.o * 1e4).to_numpy(), "periodo": 2000 + (tk.year - 2000) // 4 * 4,
                      "estate": estate, "min": [f"{v // 60}:{v % 60:02d}" if v >= 600 else f"0{v // 60}:{v % 60:02d}" for v in mm]})[buoni]
    p = t.pivot_table(index=["periodo", "estate"], columns="min", values="a")
    p.to_csv(DP / "orologio.csv", float_format="%.4f")
    picco = p.idxmax(axis=1)
    esito = pd.DataFrame({"picco": picco, "ampiezza": p.max(axis=1).round(2), "mediana_21_minuti": p.median(axis=1).round(2),
                          "secondo": p.apply(lambda r: r.drop(["09:54", "09:55", "09:56"]).idxmax(), axis=1),
                          "ampiezza_secondo": p.drop(columns=["09:54", "09:55", "09:56"]).max(axis=1).round(2),
                          "giorni": t.groupby(["periodo", "estate"]).size() // 21})
    print(esito.to_string())
    print("ESITO OROLOGIO:", "passa" if picco.isin(["09:54", "09:55", "09:56"]).all() and len(picco) == 8 else "NON PASSA")
