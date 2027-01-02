"""Famiglia 36: dopo i dati economici americani delle 8:30 di New York (e britannici): la sorpresa (pubblicato meno previsto) o la prima reazione annunciano il seguito?"""
from forex.ricerca.prova_080.f6_valute_fix import *
import re
US830 = {"Non-Farm Employment Change": 1, "Unemployment Rate": -1, "Average Hourly Earnings m/m": 1, "Core CPI m/m": 1, "CPI m/m": 1, "Core Retail Sales m/m": 1, "Retail Sales m/m": 1, "Advance GDP q/q": 1, "Prelim GDP q/q": 1, "Final GDP q/q": 1, "Unemployment Claims": -1, "PPI m/m": 1, "Core PPI m/m": 1,
         "Core Durable Goods Orders m/m": 1, "Durable Goods Orders m/m": 1, "Trade Balance": 1, "Empire State Manufacturing Index": 1, "Philly Fed Manufacturing Index": 1, "Building Permits": 1, "Housing Starts": 1, "Core PCE Price Index m/m": 1, "Personal Spending m/m": 1, "Employment Cost Index q/q": 1}
def num(x):
    if not isinstance(x, str): return float(x) if x == x and x is not None else np.nan
    m = re.match(r"^<?\s*(-?[\d.]+)\s*([%KMBT]?)", x.replace(",", "")); return float(m.group(1)) * {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}.get(m.group(2), 1) if m else np.nan
def sorprese(valuta="USD", eventi=US830):
    c = ar.calendario_economico(); c = c[(c.Currency == valuta) & c.Event.isin(eventi)].copy(); c["s"] = c.Actual.map(num) - c.Forecast.map(num); c = c.dropna(subset=["s"]).sort_values("giorno"); c["sd"] = c.groupby("Event").s.transform(lambda x: x.abs().expanding(8).mean().shift(1)); c["z"] = (c.s / c.sd).clip(-4, 4) * c.Event.map(eventi); c = c.dropna(subset=["z"]); return c
def quando(z, m, dg=0): return posto(z, m, dg)
if __name__ == "__main__":
    c = sorprese(); print(len(c), c[c.giorno >= "2016"].Event.value_counts().head(8).to_dict()); z = c.groupby("giorno").z.sum().reindex(GG).to_numpy(); nfp = GG.isin(c[c.Event == "Non-Farm Employment Change"].giorno); cpi = GG.isin(c[c.Event == "Core CPI m/m"].giorno); ret = GG.isin(c[c.Event == "Core Retail Sales m/m"].giorno)
    pr = lambda m, dg=0, M=P: np.log(valute(prendi(M, posto("NY", m, dg))) if False else np.stack([s * np.log(prendi(M, posto("NY", m, dg)))[:, j] for j, s in KV], 1)) if False else np.stack([s * np.log(prendi(M, posto("NY", m, dg))[:, j]) for j, s in KV], 1)
    a0 = pr(510, 0, S); usd = lambda x: -np.nanmean(x[:, [0, 1, 2, 3, 4, 5, 6]], 1)
    rea = usd(pr(515, 0, S) - a0) * 1e4
    for nome, q in (("tutti", np.isfinite(z) & (z != 0)), ("occupati", nfp), ("prezzi", cpi), ("vendite", ret), ("sorpresa>2", np.abs(z) > 2)):
        q = q & IN; print(nome, q.sum(), "prima reazione nel verso della sorpresa", round(np.nanmean(np.sign(z[q]) * rea[q]), 1))
        for e in (515, 520, 540):
            for u, dg in ((540, 0), (570, 0), (660, 0), (780, 0), (960, 0), (480, 1)):
                if u <= e and dg == 0: continue
                f = usd(pr(u, dg) - pr(e)) * 1e4; r = []
                for s in (np.sign(z), np.sign(rea), np.sign(rea) * (np.abs(rea) > 15)):
                    x = (s * f)[q & (s != 0)]; x = x[np.isfinite(x)]; r.append((len(x), round(x.mean(), 1), round(x.mean() / x.std() * len(x) ** .5, 1)))
                print("   ", e // 60, e % 60, "->", u // 60, u % 60, dg, "sorpresa", r[0], "reazione", r[1], "reazione forte", r[2])
