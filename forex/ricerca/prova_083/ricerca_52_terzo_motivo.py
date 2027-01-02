"""Ricerca 52: i gestori che spostano denaro verso le valute rischiose mentre i fondi a leva fanno il contrario, come terzo motivo: gruppi, settimane, ritardo; correlazione con gli altri due."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.comune import *
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import dati
L = lab(9); g = L.g; v = volat(L); SEI = rc.PAESI; BP = (-L.F[SEI] / v[SEI]).clip(-6, 6).mean(axis=1); gg = rc.lavorativi(); A = rc.dopo_fed(gg, (1, 8)).reindex(g); B = rc.sorprese(gg, (20, 40, 60, 90)).reindex(g)
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
def fondi(ks=(2, 4, 8, 13), su=("AUD", "NZD", "CAD", "MXN"), giu=("JPY", "CHF"), ritardo=6, a=1.0, l=1.0, quali=("asset_mgr", "lev_money")):
    q = ar.posizioni(); out = []
    for t, seg in zip(quali, (a, -l)):
        x = ((q[f"{t}_positions_long"] - q[f"{t}_positions_short"]) / q.open_interest_all).to_frame("x").assign(v=q.valuta, d=q.martedi).pivot_table(index="d", columns="v", values="x"); r = x[list(su)].mean(axis=1) - (x[list(giu)].mean(axis=1) if giu else 0)
        for k in ks: y = r - r.shift(k); out.append(seg * (y / y.expanding(20).std()).clip(-2.5, 2.5))
    s = sum(out) / len(out); d = pd.Series(s.index, s.index) + pd.Timedelta(days=ritardo); d[(d.index >= "2018-12-18") & (d.index <= "2019-03-05")] = pd.Timestamp("2019-03-11"); s.index = pd.DatetimeIndex(d); s = s[~s.index.duplicated(keep="last")]; s = s / s.expanding(20).std(); return s.reindex(g, method="ffill", limit=12).fillna(0).clip(-2.5, 2.5)
o = {}
def riga(n, s): p = (s * BP)["2016":]; o[n] = {"sh": sh(p), **{str(y): sh(p[str(y)]) for y in range(2016, 2021)}, "ZAR": sh((s * -L.F.USDZAR / v.USDZAR)["2016":]), "MXN": sh((s * -L.F.USDMXN / v.USDMXN)["2016":]), "SEK": sh((s * -L.F.USDSEK / v.USDSEK)["2016":]), "NOK": sh((s * -L.F.USDNOK / v.USDNOK)["2016":]), "PLN": sh((s * -L.F.USDPLN / v.USDPLN)["2016":]), "SGD": sh((s * -L.F.USDSGD / v.USDSGD)["2016":]), "EUR": sh((s * L.F.EURUSD / v.EURUSD)["2016":])}
S0 = fondi(); riga("base", S0); riga("solo gestori", fondi(l=0)); riga("solo leva", fondi(a=0))
for ks in ((1,), (2,), (4,), (8,), (13,), (1, 2, 4), (4, 8, 13), (1, 2, 4, 8, 13, 26)): riga(f"settimane {ks}", fondi(ks))
for su, gi in ((("AUD", "NZD", "CAD", "MXN"), ()), (("AUD", "CAD", "MXN"), ("JPY",)), (("AUD", "NZD"), ("JPY", "CHF")), (("MXN",), ("JPY",)), (("AUD", "NZD", "CAD", "MXN", "GBP", "EUR"), ("JPY", "CHF")), (("CAD", "MXN"), ("JPY", "CHF")), ((), ("JPY", "CHF"))):
    if su: riga(f"{su}-{gi}", fondi(su=su, giu=gi))
for r in (8, 13, 20, 34): riga(f"ritardo {r}", fondi(ritardo=r))
riga("A dopo Fed", A); riga("B sorprese", B); riga("caso: gestori+leva", fondi(l=-1)); print(pd.DataFrame(o).T.to_string()); X = pd.DataFrame({"A": A * BP, "B": B * BP, "fondi": S0 * BP})["2016":]; print("correlazioni dei guadagni", X.corr().round(2).to_dict()); print("correlazione dei segnali B-fondi", round(B["2016":].corr(S0["2016":]), 2))
