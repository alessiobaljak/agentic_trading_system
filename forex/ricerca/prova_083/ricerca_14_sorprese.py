"""Ricerca 14: indice delle sorprese economiche per area (uscito meno previsto, in unita' delle sorprese passate), effetto sulle valute dei giorni dopo, cambi BCE 2007-2020 in tre pezzi."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.base import TMP
c = ar.calendario_economico()
def num(s):
    s = s.astype(str).str.replace(",", "").str.strip(); m = s.str.extract(r"^(-?\d+\.?\d*)\s*([KMBT%]?)")
    return pd.to_numeric(m[0], errors="coerce") * m[1].map({"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}).fillna(1)
c["a"], c["f"] = num(c.Actual), num(c.Forecast); c = c[c.a.notna() & c.f.notna()].sort_values("giorno"); c["s"] = c.a - c.f
inv = c.Event.str.contains("Unemployment|Jobless|Claimant|Claims|Insolvenc|Delinquen", case=False); c["s"] = np.where(inv, -c.s, c.s)
prezzi = c.Event.str.contains("CPI|PPI|Price|Inflation|Earnings|Wage|Hourly|HPI|Deflator|RPI", case=False); tass = c.Event.str.contains("Rate Statement|Official|Funds Rate|Refinancing|Interest|Auction|Bank Rate|Cash Rate|Overnight|Repo", case=False) & ~c.Event.str.contains("Unemployment", case=False)
c["sd"] = c.groupby(["Currency", "Event"]).s.transform(lambda x: x.expanding(8).std().shift(1)); c = c[c.sd > 0]; c["z"] = (c.s / c.sd).clip(-3, 3); c["peso"] = c.Impact.map({"High Impact Expected": 1.0, "Medium Impact Expected": .5, "Low Impact Expected": .25}).fillna(0)
print(c.groupby("Currency").size().to_dict())
G = mo.lavorativi(); G = G[(G >= "2007-01-01") & (G <= ar.FINE)]; S = {}
for v in ("USD", "EUR", "CNY", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD"):
    for t, k in {"cresc": ~prezzi & ~tass, "prez": prezzi}.items():
        x = c[(c.Currency == v) & k]; d = (x.z * x.peso).groupby(x.giorno).sum(); i = G.searchsorted(d.index); ok = i < len(G); d = pd.Series(d.to_numpy()[ok], G[i[ok]]).groupby(level=0).sum().reindex(G).fillna(0)
        for hl in (2, 10, 40): S[f"{v}_{t}_{hl}"] = d.ewm(halflife=hl).sum()
S = pd.DataFrame(S); S.to_parquet(TMP / "tmp/sorprese.parquet")
COP = "EURSEK EURNOK EURPLN EURHUF EURCZK USDSEK USDNOK USDPLN USDTRY USDZAR USDMXN USDSGD EURUSD AUDUSD USDJPY".split(); z, _ = mo.unita(COP); z = z.reindex(G); segno = pd.Series({p: 1 if p in ("EURUSD", "AUDUSD") else -1 for p in COP}); z = z * segno      # positivo = la valuta straniera si rafforza
def sh(x): return x.mean() / (x.std() + 1e-12) * 16.12
out = {}
for n in S:
    w = (S[n] / S[n].rolling(500, min_periods=120).std()).clip(-2.5, 2.5).shift(2).rolling(3).mean()            # uscito nel giorno d, si compra d+1 dopo il cambio di riferimento
    pn = z.mul(w, axis=0); m = pn[["EURSEK", "EURNOK", "USDSEK", "USDNOK", "USDZAR", "USDMXN", "USDPLN", "USDSGD"]].mean(axis=1)
    out[n] = {**pn["2008":].apply(sh).round(2), **{f"{a[:4]}-{b[2:]}": round(sh(m[a:b]), 2) for a, b in (("2008", "2011"), ("2012", "2015"), ("2016", "2020"))}, "sh": round(sh(m["2008":]), 2)}
d = pd.DataFrame(out).T; print(d.to_string())
