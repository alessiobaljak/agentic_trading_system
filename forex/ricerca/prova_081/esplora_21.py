"""Prova 081, ventunesimo giro: altre misure lente fra valute (forma dei rendimenti, legame con borsa, oro e petrolio, distanza dai massimi, flussi e cambi dei fondi, tassi reali, volatilità), quote a rischio uguale e lisciate."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi, riga, tabella, quote, z, sh, prova
P = prezzi(11); r = P.diff(); R = []; spx, oro, pet = (sg.materie(n).diff().reindex(P.index) for n in ("SPXUSD", "XAUUSD", "BCOUSD")); dol = -r[G10].mean(axis=1); V = lab.vol()
def beta(x, k, c=VAL): x = x.fillna(0.0); return r[c].mul(x, axis=0).ewm(halflife=k, min_periods=40).mean().div((x ** 2).ewm(halflife=k, min_periods=40).mean(), axis=0)
F = {"vol": V, "camb vol": np.log(V / V.shift(21)), "asimmetria60": r.rolling(60).skew(), "asimmetria250": r.rolling(250).skew(), "massimo21": r.rolling(21).max() / V, "minimo21": r.rolling(21).min() / V, "dal massimo 250": P - P.rolling(250).max(), "dal minimo 250": P - P.rolling(250).min(),
     "beta borsa": beta(spx, 60), "beta oro": beta(oro, 60), "beta petrolio": beta(pet, 60), "beta dollaro": beta(dol, 60), "interessi/vol": sg.interessi() / V, "interessi meno inflazione nota": sg.interessi() - sg.interessi().rolling(250, min_periods=60).mean()}
for k in (5, 21, 63):
    for n, x in (("borsa", spx), ("oro", oro), ("petrolio", pet)): m = x.fillna(0).rolling(k).sum(); F[f"{n}{k} per beta"] = beta(x, 60).mul(m, axis=0); F[f"ritardo da {n}{k}"] = beta(x, 60).mul(m, axis=0) - (P - P.shift(k))
for k in (21, 63, 126): F[f"borsa propria in dollari{k}"] = (sg.borse() - sg.borse().shift(k)).reindex(columns=[c for c in VAL if c in sg.borse()]) + (P - P.shift(k))[[c for c in VAL if c in sg.borse()]]; F[f"momento residuo{k}"] = (r - beta(dol, 120).mul(dol, axis=0)).rolling(k).sum() / V
for n in ("gestori", "veloci", "piccoli"): t = sg.fondi()[n]; F[f"fondi {n} accelerazione"] = sg.fondi_giorno(n, lambda t: (t - t.shift(4)) - (t.shift(4) - t.shift(8)))
F["fondi veloci contro gestori"] = sg.fondi_giorno("veloci") - sg.fondi_giorno("gestori"); F["fondi e prezzo"] = -sg.fondi_giorno("veloci", lambda t: (t - t.shift(13)) / t.rolling(52, min_periods=26).std()) - ((P - P.shift(63)) / V / .5)[["EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD"]]
for k in (21, 63): s = sg.indice_sorprese(k); F[f"cambio dati{k}"] = sg.indice_sorprese(k, 1, "cambio"); F[f"inflazione sorprese{k}"] = sg.indice_sorprese(k, 1, "sorpresa", r"CPI|PPI|Price"); F[f"lavoro sorprese{k}"] = sg.indice_sorprese(k, 1, "sorpresa", r"Employment|Unemployment|Claim|Payroll|Wage|Earnings"); F[f"fiducia sorprese{k}"] = sg.indice_sorprese(k, 1, "sorpresa", r"PMI|ISM|Confidence|Sentiment|ZEW|Ifo"); F[f"sorprese{k} meno prezzo"] = z(s[[c for c in G10 if c in s]]) - z((P - P.shift(k))[[c for c in G10 if c in s]])
for n, f in F.items():
    for cn, c in (("g10", G10), ("tutte", [x for x in VAL if x != "TRY"])):
        cc = [x for x in c if x in f and f[x].notna().sum() > 300 and f[x].abs().sum() > 0]
        if len(cc) < 5 or (cn == "tutte" and len(cc) <= 9 and set(cc) <= set(G10)): continue
        a = riga(f"{n} {cn}", quote(f[cc], lisciato=5)); b = riga(f"- {n} {cn}", -quote(f[cc], lisciato=5)); R.append(a if a["lordo"] > 0 else b)
d = pd.DataFrame(R); d["anni+"] = (d[[str(y) for y in range(2016, 2021)]] > 0).sum(axis=1); d.to_csv("/home/user/agentic_trading_system/forex/ricerca/dati/p081/esplora_21.csv", index=False)
print("misure", len(d), "lordo medio", round(d.lordo.mean(), 2)); print(d.sort_values("netto", ascending=False).head(28).round(2).set_index("nome").to_string())
