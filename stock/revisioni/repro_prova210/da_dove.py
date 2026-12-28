"""Revisione della prova 210: da dove viene il guadagno. Per ogni offerta, in logaritmi:
lordo = contratto (quanto vale lo scambio ai prezzi medi con cui la societa' lo fissa) + madre (dall'entrata a quei giorni) + ricevuta (da quei giorni alla vendita); meno lo SPY degli stessi giorni; meno le spese."""
import numpy as np, pandas as pd, rifai as R
UFF = {"MCD06": .95/.9, "PG08": 1/.88, "GE15": 1/.93, "BAX16": 1/.93, "LMT16": 1.0742, "PG16": 1.042, "CBS17": 1/.93, "FTV18": 1/.92, "LLY19": 1/.93, "MCK20": 1.0662, "ECL20": 1.0414, "MMM22": 1/.93, "JNJ23": 1/.93, "CMI24": 1/.93}
# ultimo dei tre giorni di prezzo (data in cui la societa' annuncia il rapporto finale)
U = {"MCD06": "2006-10-03", "HAL07": "2007-03-29", "PG08": "2008-11-03", "PFE13": "2013-06-19", "GE15": "2015-11-12", "BAX16": "2016-05-16", "LMT16": "2016-08-12", "PG16": "2016-09-27", "CBS17": "2017-11-14", "FTV18": "2018-09-21", "LLY19": "2019-03-06", "DHR19": "2019-12-11", "MCK20": "2020-03-05", "ECL20": "2020-06-01", "MMM22": "2022-08-29", "JNJ23": "2023-08-16", "CMI24": "2024-03-11"}
op = pd.read_csv(R.QUI / "operazioni.csv").set_index("nome"); righe = []
for n in op.index:
    p = R.prepara(n); g = R.CAL[R.CAL <= U[n]][-3:]; mP, mR = p["m"][g].mean(), p["v"].reindex(g).mean(); c = p["fin"] * mR / mP; cu = UFF.get(n, c)
    if n in ("PG08",): cu = c if abs(c - 1/.88) > .02 else 1/.88
    x = p["x"]; tot = p["fin"] * p["v"][:x].iloc[-1] / p["pm"]; spy = R.SPYT[x] / R.SPYT[p["e"]]; spyU = R.SPYT[g[1]] / R.SPYT[p["e"]]
    a = np.log(cu); b = np.log(mP / p["pm"]); d = np.log(tot) - a - b
    righe.append(dict(nome=n, all_entrata=p["prem"], stima=c - 1, contratto=cu - 1, L_contr=a, L_madre=b - np.log(spyU), L_ric=d - np.log(spy / spyU), L_tot=np.log(tot / spy), oltre=op.oltre[n], spese=op.oltre[n] - (tot + op.dividendi[n] / (op.azioni[n] * p["pm"]) - spy)))
T = pd.DataFrame(righe).set_index("nome"); print((100 * T).round(1).to_string())
t = lambda x: x.mean() / (x.std() / len(x) ** .5)
for k in ("L_contr", "L_madre", "L_ric", "L_tot", "oltre", "spese"): z = T[k]; s = z.drop(["ECL20", "LMT16"]); print(f"{k:8s} media {100*z.mean():6.2f}% t {t(z):5.2f} | mediana {100*z.median():5.2f}% | senza Ecolab e Lockheed {100*s.mean():5.2f}% t {t(s):5.2f} | per i soldi impegnati {100*np.average(z, weights=op.azioni*0+op.quota):5.2f}%")
T.to_csv(R.QUI / "da_dove.csv", float_format="%.5f")
