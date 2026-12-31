"""Prova 296: date e importi delle cedole di Alpaca contro Yahoo su 50 titoli presi a caso (seme 296). Uso: python3 -m stock.ricerca.prova_296.controllo"""
import time
import numpy as np, pandas as pd, requests

from stock.ricerca.serie_complete import barre
from stock.ricerca.prova_296.dati import D, QUI


def yahoo(s):
    time.sleep(1.0)
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s.replace('.', '-')}",
                     params=dict(period1=1451606400, period2=1735689600, interval="1d", events="div"), headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
    if r.status_code != 200: return None, None
    j = r.json()["chart"]["result"]
    if not j or "timestamp" not in j[0]: return None, None
    j = j[0]; z = j["meta"].get("exchangeTimezoneName", "America/New_York")
    g = lambda t: pd.to_datetime(t, unit="s", utc=True).tz_convert(z).tz_localize(None).normalize()
    c = pd.Series(j["indicators"]["quote"][0]["close"], index=g(j["timestamp"]), dtype=float)
    d = {g([v["date"]])[0]: v["amount"] for v in (j.get("events", {}).get("dividends") or {}).values()}
    return c, pd.Series(d, dtype=float)


def main():
    u = pd.read_parquet(D / "universo.parquet"); v1 = u[(~u.spezzata) & (u.ordinaria / u.prima >= 0.005)]
    cols = np.random.default_rng(296).permutation(sorted(set(v1.col)))
    b = barre(["col", "data", "c_r"])
    righe, saltati, presi = [], [], 0
    for col in cols:
        if presi == 50: break
        x = u[(u.col == col) & (u.cassa > 0)]; s = x.simbolo.iloc[0]
        c, d = yahoo(s)
        raw = b[b.col == col].set_index("data").c_r
        k = (raw / c).dropna() if c is not None else pd.Series(dtype=float)
        if c is None or len(k) < 100 or not len(d): saltati.append(s); continue
        presi += 1
        for r in x.itertuples():
            prima = k[k.index < r.data]; f = prima.iloc[-1] if len(prima) else np.nan
            y = d.get(r.data, np.nan) * f
            ok = bool(abs(y - r.cassa) <= max(0.005, 0.01 * r.cassa)) if y == y else False
            righe.append((s, r.data.date(), r.cassa, round(float(y), 4) if y == y else np.nan, ok))
    t = pd.DataFrame(righe, columns=["simbolo", "stacco", "alpaca", "yahoo", "torna"]); t.to_csv(QUI / "controllo_yahoo.csv", index=False)
    n = len(t); no = int((~t.torna).sum())
    print("titoli", presi, "saltati perché Yahoo non li ha", len(saltati), saltati[:30])
    print("cedole confrontate", n, "non tornano", no, round(no / n, 4), "| di cui data assente in Yahoo", int((~t.torna & t.yahoo.isna()).sum()))
    print(t[~t.torna].head(15).to_string(index=False))


if __name__ == "__main__":
    main()
