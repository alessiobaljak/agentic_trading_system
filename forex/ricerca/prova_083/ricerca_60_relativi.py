"""Ricerca 60: scommesse senza dollaro: sorprese dell'Europa contro quelle dell'Asia e delle materie prime, sulle valute europee contro le altre; ogni area sulle differenze fra valute; 2008-2020 in tre pezzi."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo, sorprese as so
c = so.eventi(); G = mo.lavorativi(); G = G[(G >= "2007-01-01") & (G <= ar.FINE)]; COP = "USDSEK USDNOK USDPLN USDHUF USDCZK USDZAR USDMXN USDSGD EURUSD AUDUSD USDJPY USDCAD GBPUSD USDTRY".split(); z, _ = mo.unita(COP); z = z.reindex(G) * pd.Series({p: 1 if p in ("EURUSD", "AUDUSD", "GBPUSD") else -1 for p in COP}); z.columns = [x.replace("USD", "") for x in COP]
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
B = {"Europa-resto": z[["SEK", "NOK", "PLN", "HUF", "CZK"]].mean(axis=1) - z[["ZAR", "MXN", "SGD", "AUD"]].mean(axis=1), "SEK-EUR": z.SEK - z.EUR, "NOK-EUR": z.NOK - z.EUR, "NOK-SEK": z.NOK - z.SEK, "PLN-EUR": z.PLN - z.EUR, "CE-EUR": z[["PLN", "HUF", "CZK"]].mean(axis=1) - z.EUR, "ZAR-AUD": z.ZAR - z.AUD, "MXN-CAD": z.MXN - z.CAD, "MXN-ZAR": z.MXN - z.ZAR, "SGD-EUR": z.SGD - z.EUR, "ZAR-EUR": z.ZAR - z.EUR, "MXN-EUR": z.MXN - z.EUR, "rischio-yen": z[["ZAR", "MXN", "SEK", "NOK", "PLN"]].mean(axis=1) - z.JPY, "TRY-ZAR": z.TRY - z.ZAR}
n = lambda s: (s / s.rolling(750, min_periods=200).std()).clip(-2.5, 2.5)
A = {"EUR": ["EUR"], "GBP": ["GBP"], "Europa": ["EUR", "GBP", "CHF"], "CNY": ["CNY"], "Asia e materie": ["CNY", "AUD", "NZD", "CAD", "JPY"], "CAD": ["CAD"], "AUD NZD": ["AUD", "NZD"], "USA": ["USD"], "JPY": ["JPY"]}; r = []
for t in ("cresc", "prez"):
    d = {k: so.per_giorno(c, G, c.Currency.isin(v) & (c.tipo == t)) for k, v in A.items()}; d["Europa-Asia"] = None; d["estero-USA"] = None
    for h in (10, 40, 90):
        m = {k: n(v.ewm(halflife=h).sum()) for k, v in d.items() if v is not None}; m["Europa-Asia"] = n(m["Europa"] - m["Asia e materie"]); m["estero-USA"] = n(m["Europa"] + m["Asia e materie"] - 2 * m["USA"])
        for k, s in m.items():
            for b, y in B.items(): p = (s.shift(2) * y)["2008":]; r.append((t, h, k, b, sh(p), sh(p[:"2011"]), sh(p["2012":"2015"]), sh(p["2016":])))
d = pd.DataFrame(r, columns="tipo mem area bers tutto p1 p2 p3".split()); d["k"] = np.where(np.abs(np.sign(d.p1) + np.sign(d.p2) + np.sign(d.p3)) == 3, d[["p1", "p2", "p3"]].abs().min(axis=1), 0); print(len(d)); print(d.reindex(d.tutto.abs().sort_values(ascending=False).index).head(25).to_string()); print(d.sort_values("k", ascending=False).head(20).to_string())
