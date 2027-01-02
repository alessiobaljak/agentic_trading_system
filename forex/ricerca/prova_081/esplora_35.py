"""Prova 081, trentacinquesimo giro: le valute meno scambiate arrivano in ritardo? Ogni valuta contro la sua àncora, con il movimento di ieri di rischio, dollaro, petrolio e sorelle."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc, segnali as sg, lab
from forex.ricerca.prova_081.lab import VAL, CAL, G10, riga, tabella, prezzi, prova, sh
from forex.ricerca.prova_081.esplora_15 import modello
P = prezzi(11); r = P.diff(); v = r.ewm(halflife=40, min_periods=40).std(); z = (r / v).clip(-4, 4); spx, pet = ((lambda d: (d / d.ewm(halflife=40, min_periods=40).std()).clip(-4, 4).reindex(P.index).fillna(0.0))(sg.materie(n).diff()) for n in ("SPXUSD", "BCOUSD"))
ANC = {"NOK": "EUR", "SEK": "EUR", "HUF": "EUR", "PLN": "EUR", "CZK": "EUR", "NZD": "AUD", "CHF": "EUR", "GBP": "EUR", "ZAR": None, "MXN": None, "CAD": None, "AUD": None, "JPY": None, "TRY": None, "SGD": None, "EUR": None}; R = []
ris = z[["AUD", "NZD", "ZAR", "MXN"]].mean(axis=1) - z[["JPY", "CHF"]].mean(axis=1); F = {"rischio": ris, "dollaro": -z[G10].mean(axis=1), "petrolio": pet, "borsa": spx, "misto": ris / ris.std() + spx / spx.std()}
for c, a in ANC.items():
    for n, f in F.items():
        for k in (1, 3):
            x = f.rolling(k).sum(); x = (x / x.rolling(250, min_periods=60).std()).clip(-2, 2); best = None
            for so in (0.0, 1.0):
                q = x.where(x.abs() >= so, 0.0) / 2; w = pd.DataFrame({c: q}); 
                if a: w[a] = -q
                b = riga(f"{c}/{a or 'USD'} {n} {k}g soglia {so}", w); s_ = 1
                if b["lordo"] < 0: b = riga(f"- {c}/{a or 'USD'} {n} {k}g soglia {so}", -w)
                R.append(b)
d = pd.DataFrame(R); d["anni+"] = (d[[str(y) for y in range(2016, 2021)]] > 0).sum(axis=1); print("provate", len(d), "lordo medio", d.lordo.mean().round(2)); print(d.sort_values("netto", ascending=False).head(20).round(2).set_index("nome").to_string())
o, vv = modello(11, 1, 300., True); S = []
for c in VAL:
    w = pd.DataFrame({c: np.sign(o[c])}); S.append({"valuta": c, **{f"lordo>{t}": round(sh(prova(w.where(o[[c]].abs().to_numpy() > t, 0.0), 11, True)[1].prezzo), 2) for t in (0, .05, .1)}, **{f"netto>{t}": round(sh(prova(w.where(o[[c]].abs().to_numpy() > t, 0.0))), 2) for t in (0, .05, .1)}})
print(pd.DataFrame(S).set_index("valuta").T.to_string())
