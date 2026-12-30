"""Il segnale della prova 260, trimestre per trimestre dal 1994. Nessun rendimento della strategia."""
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
GIORNI = 252


def carica():
    d = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    d = d[d.index <= "2024-12-31"]
    f = d["Adj Close"] / d["Close"]
    div = d["Close"].shift(1) * (1 - f.shift(1) / f)
    d["dividendo"] = div.where(div > 0.01, 0.0).fillna(0.0)
    r = pd.read_csv(DATI / "p260" / "fred_DTB3_1992_2024.csv")
    r.columns = ["data", "tasso"]
    r = pd.Series(pd.to_numeric(r["tasso"], errors="coerce").values, index=pd.to_datetime(r["data"])).dropna()
    tasso = r.reindex(r.index.union(d.index)).ffill().shift(1)          # come contanti.py
    d["contanti"] = tasso.reindex(d.index) / 100.0 / GIORNI
    assert d["contanti"].notna().all()
    return d


def segnale(d):
    notte = (d["Open"] + d["dividendo"]) / d["Close"].shift(1) - 1 - d["contanti"]
    n = notte.rolling(252, min_periods=252).mean()
    fine = d.groupby(d.index.to_period("Q")).tail(1).index
    righe, passati, stato = [], [], False
    for g in fine:
        if g.year < 1994 or np.isnan(n[g]):
            continue
        passati.append(float(n[g]))
        soglia = float(np.median(passati))
        vicino = abs(n[g] - soglia) * GIORNI < 0.001
        if not vicino:
            stato = bool(n[g] > soglia)
        righe.append({"deciso": g.date(), "vale_dal_trimestre": str(g.to_period("Q") + 1), "N_annuo": n[g] * GIORNI, "soglia_annua": soglia * GIORNI,
                      "vicino": bool(vicino), "notti_alte": stato})
    return pd.DataFrame(righe)


if __name__ == "__main__":
    t = segnale(carica())
    (QUI / "risultati").mkdir(exist_ok=True)
    t.to_csv(QUI / "risultati" / "segnale.csv", index=False)
    s = t[t.vale_dal_trimestre <= "2024Q4"].set_index("vale_dal_trimestre")["notti_alte"]
    cambio = s.ne(s.shift(1)) & s.shift(1).notna()
    dentro = cambio[(cambio.index >= "2016Q1")]
    print("trimestri eseguiti:", len(s), s.index[0], s.index[-1], "| cambi 2016-2024:", int(dentro.sum()), list(dentro[dentro].index))
    print("cambi 1994-2015:", int(cambio[cambio.index < "2016Q1"].sum()), "| vicini alla soglia:", int(t.vicino.sum()))
    for a in range(2016, 2025):
        print(a, " ".join("ALTE " if s[f"{a}Q{q}"] else "basse" for q in range(1, 5)))
    print("trimestri notti alte 2016-2024:", int(s[s.index >= "2016Q1"].sum()), "su 36")
