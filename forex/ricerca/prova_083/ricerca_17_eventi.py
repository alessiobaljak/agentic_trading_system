"""Ricerca 17: giorni attorno agli appuntamenti fissi (Federal Reserve, Banca centrale europea, occupati americani, prezzi americani), t per pezzo 2007-2020."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
c = ar.calendario_economico(); G = mo.lavorativi(); G = G[(G >= "2007-01-01") & (G <= ar.FINE)]
def quando(v, testo): return pd.DatetimeIndex(sorted(set(c[(c.Currency == v) & c.Event.str.contains(testo, case=False, regex=True)].giorno)))
E = {"fed": quando("USD", "^Federal Funds Rate"), "bce": quando("EUR", "^Minimum Bid Rate|^Main Refinancing Rate"), "occupati": quando("USD", "^Non-Farm Employment Change"), "prezzi": quando("USD", "^CPI m/m"), "pil_usa": quando("USD", "^Advance GDP q/q"), "ism": quando("USD", "^ISM Manufacturing PMI"), "boe": quando("GBP", "^Official Bank Rate"), "boj": quando("JPY", "^Monetary Policy Statement|^BOJ Policy Rate|^Overnight Call Rate")}
COP = "USDSEK USDNOK USDPLN USDHUF USDCZK USDTRY USDZAR USDMXN USDSGD EURUSD EURSEK EURNOK EURPLN EURHUF EURCZK".split(); z, _ = mo.unita(COP); z = z.reindex(G) * pd.Series({p: 1 if p == "EURUSD" else -1 for p in COP})
z["DOLLARO6"] = z[["USDSEK", "USDNOK", "USDPLN", "USDZAR", "USDMXN", "USDSGD"]].mean(axis=1); z["EUROPA"] = z[["EURPLN", "EURHUF", "EURCZK"]].mean(axis=1); z = z - z.rolling(500, min_periods=100).mean()
pz = [("2007", "2011"), ("2012", "2015"), ("2016", "2020")]; righe = []
for e, d in E.items():
    i0 = G.searchsorted(d); i0 = i0[i0 < len(G)]; print(e, len(i0), end="; ")
    for a, b in ((-8, -3), (-5, -1), (-3, 0), (-1, 2), (0, 3), (1, 4), (1, 6), (2, 7), (3, 8), (5, 10), (1, 10)):
        for p in z:
            t, m = [], []
            for u, w in pz:
                q = [z[p].to_numpy()[i + a:i + b + 1].sum() for i in i0 if u <= str(G[i].year) <= w and i + a >= 0 and i + b < len(G)]; q = np.array(q); q = q[~np.isnan(q)]; t.append(q.mean() / q.std() * np.sqrt(len(q)) if len(q) > 8 else 0); m.append(q.mean() if len(q) else 0)
            righe.append((e, a, b, p, *np.round(t, 1), *np.round(m, 2), round(sum(t) / 1.732, 1), round(min(np.abs(t)) if abs(np.sign(t).sum()) == 3 else 0, 1)))
d = pd.DataFrame(righe, columns="ev da a cop t1 t2 t3 m1 m2 m3 som min".split()); print(len(d)); print(d.reindex(d.som.abs().sort_values(ascending=False).index).head(40).to_string())
