"""Ricerca 15: indici di sorpresa messi insieme, memoria, pesi; valute contro dollaro; 2008-2020 in tre pezzi (cambi BCE, prima delle spese)."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo, sorprese as so
c = so.eventi(); G = mo.lavorativi(); G = G[(G >= "2007-01-01") & (G <= ar.FINE)]
COP = "USDSEK USDNOK USDPLN USDHUF USDCZK USDTRY USDZAR USDMXN USDSGD EURUSD AUDUSD EURSEK EURNOK EURPLN EURHUF EURCZK".split(); z, _ = mo.unita(COP); z = z.reindex(G) * pd.Series({p: 1 if p in ("EURUSD", "AUDUSD") else -1 for p in COP})
def sh(x): return x.mean() / (x.std() + 1e-12) * 16.12
est = ["EUR", "GBP", "CNY", "JPY", "AUD", "CAD", "CHF", "NZD"]; T = {}
def D(aree, tipo, pesi=True): return {a: so.per_giorno(c, G, (c.Currency == a) & (c.tipo == tipo), pesi) for a in aree}
cr, pr, cr0 = D(so.AREE, "cresc"), D(so.AREE, "prez"), D(so.AREE, "cresc", False)
def n(x): return x / x.rolling(500, min_periods=120).std()
def mem(d, hl): return n(d.ewm(halflife=hl).sum())
for hl in (5, 10, 20, 40, 80, 160):
    T[f"est_cresc_eq_{hl}"] = sum(mem(cr[a], hl) for a in est); T[f"est_cresc_eu_{hl}"] = mem(cr["EUR"], hl) + mem(cr["GBP"], hl); T[f"est_prez_{hl}"] = sum(mem(pr[a], hl) for a in est if a != "JPY"); T[f"est_tot_{hl}"] = sum(mem(cr[a], hl) + mem(pr[a], hl) for a in est)
    T[f"somma_cresc_{hl}"] = sum(cr[a] for a in est).ewm(halflife=hl).sum(); T[f"somma_cresc0_{hl}"] = sum(cr0[a] for a in est).ewm(halflife=hl).sum(); T[f"mondo_cresc_{hl}"] = sum(cr[a] for a in so.AREE).ewm(halflife=hl).sum(); T[f"est_meno_usa_{hl}"] = sum(mem(cr[a], hl) for a in est) / 3 - mem(cr["USD"], hl)
out = {}
for k, s in T.items():
    w = n(s).clip(-2.5, 2.5).shift(2).rolling(3).mean(); pn = z.mul(w, axis=0); m = pn[["USDSEK", "USDNOK", "USDPLN", "USDZAR", "USDMXN", "USDSGD"]].mean(axis=1); e = pn[["EURSEK", "EURNOK", "EURPLN", "EURHUF", "EURCZK"]].mean(axis=1)
    out[k] = {**pn["2008":].apply(sh).round(2), "vsEUR": round(sh(e["2008":]), 2), **{f"{a[2:4]}-{b[2:]}": round(sh(m[a:b]), 2) for a, b in (("2008", "2011"), ("2012", "2015"), ("2016", "2020"))}, "sh": round(sh(m["2008":]), 2)}
print(pd.DataFrame(out).T.to_string())
k = "est_cresc_eq_40"; w = n(T[k]).clip(-2.5, 2.5).shift(2).rolling(3).mean(); m = z.mul(w, axis=0)[["USDSEK", "USDNOK", "USDPLN", "USDZAR", "USDMXN", "USDSGD"]].mean(axis=1); print(m.groupby(m.index.year).apply(sh).round(2).to_dict())
