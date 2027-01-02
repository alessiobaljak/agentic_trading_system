"""Ricerca 18: altre letture degli stessi dati economici (uscito meno precedente, previsto meno precedente, solo gli importanti, solo indagini, larghezza), incrocio col prezzo; 2008-2020, sei valute contro dollaro e Europa centrale contro euro."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo, sorprese as so
c = so.eventi(); c["p"] = so._num(c.Previous); G = mo.lavorativi(); G = G[(G >= "2007-01-01") & (G <= ar.FINE)]; c = c.sort_values("giorno", kind="stable")
inv = c.Event.str.contains("Unemployment|Jobless|Claimant|Claims|Insolvenc|Delinquen", case=False); sg = np.where(inv, -1, 1)
for n, x in {"ap": c.a - c.p, "fp": c.f - c.p}.items():
    x = x * sg; sd = x.groupby([c.Currency, c.Event]).transform(lambda y: y.expanding(8).std().shift(1)); c[n] = (x / sd).clip(-3, 3).where(sd > 0)
COP = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD USDHUF USDCZK USDTRY EURUSD AUDUSD EURPLN EURHUF EURCZK EURSEK EURNOK USDJPY".split(); z0, _ = mo.unita(COP); z = z0.reindex(G) * pd.Series({p: 1 if p in ("EURUSD", "AUDUSD") else -1 for p in COP}); SEI = COP[:6]; CE = ["EURPLN", "EURHUF", "EURCZK"]
def sh(x): return x.mean() / (x.std() + 1e-12) * 16.12
est = c.Currency != "USD"; cr = c.tipo == "cresc"; ind = c.Event.str.contains("PMI|Sentiment|Confidence|Climate|Survey|ZEW|Ifo|Tankan|Expectations|Optimism|KOF", case=False)
def gior(m, col="z", p=None): k = c[m & c[col].notna()]; w = k.peso if p is None else p; d = (k[col] * w).groupby(k.giorno).sum(); i = G.searchsorted(d.index); ok = i < len(G); return pd.Series(d.to_numpy()[ok], G[i[ok]]).groupby(level=0).sum().reindex(G).fillna(0)
F = {"base": gior(est & cr), "uscito-prec": gior(est & cr, "ap"), "prev-prec": gior(est & cr, "fp"), "solo alti": gior(est & cr & (c.peso == 1)), "solo medi": gior(est & cr & (c.peso == .5)), "solo bassi": gior(est & cr & (c.peso == .25)), "indagini": gior(est & cr & ind), "duri": gior(est & cr & ~ind), "EUR+GBP": gior(c.Currency.isin(["EUR", "GBP"]) & cr), "altri": gior(est & cr & ~c.Currency.isin(["EUR", "GBP"])),
     "usa": gior(~est & cr), "usa alti": gior(~est & cr & (c.peso == 1)), "usa uscito-prec": gior(~est & cr, "ap"), "usa indagini": gior(~est & cr & ind), "prezzi est": gior(est & (c.tipo == "prez")), "prezzi usa": gior(~est & (c.tipo == "prez")), "tassi est": gior(est & (c.tipo == "tasso")), "tassi usa": gior(~est & (c.tipo == "tasso")), "prezzi EUR+GBP": gior(c.Currency.isin(["EUR", "GBP"]) & (c.tipo == "prez"))}
out = {}
def riga(w): 
    pn = z.mul(w, axis=0); m = pn[SEI].mean(axis=1); e = pn[CE].mean(axis=1); s = pn[["EURSEK", "EURNOK"]].mean(axis=1); return {**{f"{a[2:4]}-{b[2:]}": round(sh(m[a:b]), 2) for a, b in (("2008", "2011"), ("2012", "2015"), ("2016", "2020"))}, "sei": round(sh(m["2008":]), 2), "CE": round(sh(e["2008":]), 2), "CE1620": round(sh(e["2016":]), 2), "SC": round(sh(s["2008":]), 2), "TRY": round(sh(pn.USDTRY["2008":]), 2), "MXN": round(sh(pn.USDMXN["2008":]), 2), "JPY": round(sh(pn.USDJPY["2008":]), 2)}
def norm(s): return (s / s.rolling(750, min_periods=250).std()).clip(-2.5, 2.5).shift(2)
for n, d in F.items():
    for hl in (10, 40, 120): out[f"{n} {hl}"] = riga(norm(d.ewm(halflife=hl).sum()))
s = norm(F["base"].ewm(halflife=40).sum()); ind6 = z[SEI].mean(axis=1).fillna(0); ind6 = ind6 / ind6.rolling(250, min_periods=60).std()
for k in (5, 10, 20, 60, 120):
    t = (ind6.rolling(k).sum() / np.sqrt(k)).shift(1); out[f"concorde {k}"] = riga(s.where(np.sign(s) == np.sign(t), 0)); out[f"discorde {k}"] = riga(s.where(np.sign(s) != np.sign(t), 0)); out[f"s+t {k}"] = riga(s + t); out[f"s-t {k}"] = riga(s - t)
print(pd.DataFrame(out).T.to_string())
