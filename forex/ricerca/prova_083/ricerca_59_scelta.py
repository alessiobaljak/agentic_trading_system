"""Ricerca 59: scelta finale dei pesi: quota fuori dalla finestra, sorprese, fondi, interessi, conferma; conto esatto 2016-2020 e conto lungo 2008-2015."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
from forex.ricerca.prova_083.ricerca_57_ricette_prima import prima
from forex.ricerca.prova_083.lungo import sh
B = {**rc.BASE, "fuori": .27}; V = {"fuori .27": {}}
for x in (.2, .5, .65, .8): V[f"sorprese {x}"] = dict(sorprese=x)
for x in (0, 1.0, 3.0): V[f"interessi {x}"] = dict(interessi=x)
for x in (0, .5): V[f"conferma {x}"] = dict(conferma=x)
for x in (1.5, 2.5): V[f"fed {x}"] = dict(fed=x)
for x in (.2, .35, .5): V[f"fondi {x}"] = dict(fondi=x); V[f"fondi {x} sorprese .5"] = dict(fondi=x, sorprese=.5)
for x in (3, 10): V[f"ogni {x}"] = dict(ogni=x)
for n, c in {"senza rand": ["USDSEK", "USDNOK", "USDPLN", "USDMXN", "USDSGD"], "senza peso": ["USDSEK", "USDNOK", "USDPLN", "USDZAR", "USDSGD"], "senza SGD": ["USDSEK", "USDNOK", "USDPLN", "USDZAR", "USDMXN"], "con fiorino e corona ceca": rc.PAESI + ["USDHUF", "USDCZK"]}.items(): V[n] = dict(coppie=c)
o = {}
for k, v in V.items():
    C = {**B, **v}; r = riga(C)
    if set(C["coppie"]) <= set(rc.PAESI): n = prima(C)["2008":"2015"]; y = n.groupby(n.index.year).sum() * 100; r |= {"prima08-15": sh(n), "peggio": round(y.min()), "persi": int((y < 0).sum())}
    o[k] = r
print(pd.DataFrame(o).T.to_string())
