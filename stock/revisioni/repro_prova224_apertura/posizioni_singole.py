"""Domanda 3: le posizioni delle undici strategie nel 2025-2026 (2/1/2025-30/11/2026), strategia per strategia, in tre modi:
 (a) le mie (conto_mio.py) contro quelle usate dal conto insieme (stock/insieme/posizioni.py sui file prolungati);
 (b) contro la serie giornaliera che la singola prova ha salvato nel suo 2025-2026 (rifatta con le SUE spese);
 (c) contro le funzioni di segnale che usa il paper (stock/paper/aggiorna.py), solo quelle senza blocco del periodo chiuso: nessun rendimento dal paper.
Sola lettura.   python3 -W ignore posizioni_singole.py"""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import conto_mio as M

D = M.dati()
P, info = M.posizioni(D)
cal = D["cal"]
per = (cal >= M.INI) & (cal <= M.FIN)
C = cal[per]
rn, ri = M.rend(D)
R = {s: pd.Series((1 + rn[:, j]) * (1 + ri[:, j]) - 1, index=cal) for j, s in enumerate(M.ST)}
gg = pd.Series(cal, index=cal).diff().dt.days.fillna(1).to_numpy(float)
SEC = 0.0000206

# ------------------------------------------------ (a)
from stock.insieme import apertura_224 as A24, calcolo_224 as K   # noqa: E402
A24.attacca(A24.FINE_DATI)
DD = K.carica()
c2 = DD["cal"]
print("(a) mie posizioni contro posizioni.py, 2025-2026 (giorni con differenza sopra 1e-9; scarto massimo)")
for k in M.NOMI:
    a = np.stack([np.stack([P[k][s][z][per] for s in M.ST], 1) for z in (0, 1)])
    h = c2.isin(C)
    b = np.stack([DD["H"][k][0][h], DD["H"][k][1][h]])
    d = np.abs(a - b)
    print(f"  {k:>4}: giorni diversi {int((d.max((0, 2)) > 1e-9).sum())}, scarto {d.max():.1e}")
pd.read_csv = A24._read_csv                      # si rimette la lettura normale

# ------------------------------------------------ (b)
r_ = M.RIC
g = "risultati/chiuso_2025_2026_giornaliero.csv"


def leggi(p, col):
    d = pd.read_csv(r_ / p, index_col=0, parse_dates=True)
    return d[col].astype(float).reindex(C)


def chiusura(w, s, lato, extra=0.0):
    """rendimento con ordini in chiusura; costo nel giorno dell'ordine"""
    w = pd.Series(w, index=cal)
    dv = w.shift(-1).fillna(w) - w
    return w * R[s] - (lato * dv.abs() + SEC * (-dv).clip(lower=0)) + extra


W = {k: {s: P[k][s] for s in M.ST} for k in M.NOMI}
f = {}
f["20"] = (chiusura(W["20"]["SPY"][1], "SPY", 2e-4), leggi("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"))
n_, d_ = W["35"]["QQQ"]
j = M.ST.index("QQQ")
x = pd.Series(np.where((n_ == 1) & (d_ == 1), (1 + rn[:, j]) * (1 + ri[:, j]) - 1, np.where(d_ == 1, ri[:, j], 0.0)), index=cal)
x -= 2e-4 * ((d_ == 1) & (n_ == 0)) + 2e-4 * ((d_ == 1) & (np.r_[n_[1:], 0] == 0))
f["35"] = (x, leggi("prova_035/" + g, "netto"))
f["50"] = (chiusura(W["50"]["SPY"][1], "SPY", 1.5e-4), leggi("prova_050/" + g, "netto"))
f["56"] = (chiusura(W["56"]["SPY"][1], "SPY", 1e-4), leggi("prova_056/" + g, "netto"))
f["VIX"] = (chiusura(W["VIX"]["SPY"][1], "SPY", 1e-4), leggi("prova_034/" + g, "netto"))
w88 = W["88"]["IEF"][1]
f["88"] = (chiusura(w88, "IEF", 1e-4), leggi("prova_088/" + g, "netto"))
w96 = W["96"]["SPY"]
f["96"] = (pd.Series(w96[0] * rn[:, 0] + w96[1] * ri[:, 0] + (1 - (w96[0] + w96[1]) / 2) * D["c"].to_numpy() - np.abs(w96[1] - w96[0]) * 6e-4, index=cal), leggi("prova_096/" + g, "netto"))
print("(b) rendimento della singola strategia rifatto con le SUE spese contro la serie salvata dalla prova nel 2025-2026 (479 giorni)")
for k, (mio, salv) in f.items():
    d = (mio.reindex(C) - salv).abs()
    print(f"  {k:>4}: correlazione {np.corrcoef(mio.reindex(C), salv)[0, 1]:.6f}, scarto massimo {d.max():.1e} il {d.idxmax().date()}, giorni sopra 1e-5: {int((d > 1e-5).sum())}, "
          f"annuo {((1 + mio.reindex(C)).prod() ** (252 / 479) - 1) * 100:.2f}% contro {((1 + salv).prod() ** (252 / 479) - 1) * 100:.2f}%")
q60 = leggi("prova_060/risultati/chiuso_V1.csv", "quota")             # quota della riga t = tenuta dall'apertura di t-1 a quella di t = la mia di notte
d = np.abs(q60.to_numpy() - W["60"]["SPY"][0][per])
print(f"    60: quota salvata contro la mia (di notte): scarto massimo {d.max():.1e}, giorni sopra 1e-4: {int((d > 1e-4).sum())}")
q116 = leggi("prova_116/risultati/chiuso_2025_2026_serie_completa.csv", "quota")
d = np.abs(q116.to_numpy() - W["116"]["SPY"][1][per])
print(f"   116: quota salvata contro la mia (di giorno): scarto massimo {d.max():.1e}")
v = pd.read_csv(r_ / "prova_153/risultati/chiuso_2025_2026_V1.csv", index_col=0, parse_dates=True).reindex(C)
sal = (v["titoli"].abs() > 0).to_numpy()
print(f"   153: giorni con IEF nella serie salvata {int(sal.sum())}, nelle mie {int((W['153']['IEF'][1][per] > 0).sum())}, giorni diversi {int((sal != (W['153']['IEF'][1][per] > 0)).sum())}")
s61 = leggi("prova_061/risultati/chiuso_V1.csv", "gamba_lorda")
mia = sum(W["61"][s][0] * rn[:, M.ST.index(s)] + W["61"][s][1] * ri[:, M.ST.index(s)] for s in ("TLT", "GLD", "DBC", "UUP"))[per]
print(f"    61: gamba lorda salvata contro la mia: scarto massimo {np.abs(s61.to_numpy() - mia).max():.1e}, correlazione {np.corrcoef(s61, mia)[0, 1]:.6f}")

# ------------------------------------------------ (c) funzioni di segnale del paper (quelle senza blocco)
from stock.paper import aggiorna as PA   # noqa: E402
print("(c) funzioni di segnale importate dal paper, sui file del periodo chiuso, contro le mie posizioni")
spy = D["px"]["SPY"]
sp = pd.DataFrame({"AdjClose": spy["adjclose"], "AdjOpen": spy["open"] * spy["adjclose"] / spy["close"], "Open": spy["open"], "Close": spy["close"]})
i_ = {d: i for i, d in enumerate(cal)}


def diff(nome, w_paper, mia_):
    a, b = np.asarray(w_paper)[per], np.asarray(mia_)[per]
    print(f"  {nome:>4}: giorni diversi {int((np.abs(np.nan_to_num(a) - b) > 1e-9).sum())}, vuoti nel paper {int(np.isnan(a).sum())}")


# 20: finestre_20
date16 = cal[cal >= pd.Timestamp("2016-01-04")]
G, _ = PA.finestre_20(date16, {"calendario": "vigilia di festa", "entrata": -5, "uscita": 5, "strumento": "SPY", "segno": "lungo"})
w = pd.Series(0.0, index=date16)
fin = [(date16[e], date16[u]) for e, u in zip(G.e, G.x)]
for e, u in zip(G.e, G.x):
    w.iloc[e + 1:u + 1] = 1
diff("20", w.reindex(cal).fillna(0), W["20"]["SPY"][1])
print("       finestre 2025-2026:", "; ".join(f"{a.date()}>{b.date()}" for a, b in fin if b >= M.INI and a <= M.FIN))
# 35: la funzione importata dal paper
qq = D["px"]["QQQ"]
q = pd.DataFrame({"Open": qq["open"], "High": qq["high"], "Low": qq["low"], "Close": qq["close"], "AdjClose": qq["adjclose"], "AdjOpen": qq["open"] * qq["adjclose"] / qq["close"]})
q = q[q.index >= "2007-06-01"]
o = PA.P35.simula_ibs(q, 0.1, 2)["operazioni"]
w = pd.Series(0.0, index=q.index)
for z in o:
    w.iloc[z["entrata"]:z["uscita"] + 1] = 1
diff("35", w.reindex(cal).to_numpy(), W["35"]["QQQ"][1])
print("       operazioni entrate nel 2025-2026:", sum(1 for z in o if M.INI <= q.index[z["entrata"]] <= M.FIN))
# 50 (VIX di Yahoo come la prova; accanto quello del Cboe non e' in casa)
seg = PA.P50.segnale({"VIX9D": PA.P50.su_calendario(D["vix9d"], cal), "VIX": PA.P50.su_calendario(D["vix"], cal)}, {"segnale": "VIX9D/VIX"})
diff("50", seg.shift(2).to_numpy(), W["50"]["SPY"][1])
# 56: stesse funzioni che chiama linea_56
with PA._Periodo("2016-01-04", cal[-1]):
    dec = PA.P56.giorni_decisione(cal)
e5 = PA.P56.serie_e5(D["epu"])
le, lv = np.log(e5), np.log(PA.P56.v5_vix(D["vix"].dropna()))
ev = PA.P56.eventi(4, dec, {d: PA.P56.segnali(PA.P56.giorno_dati(d), le, lv, e5) for d in dec})
diff("56", ev.reindex(cal).ffill().shift(1).to_numpy(), W["56"]["SPY"][1])
print("       decisioni nel 2025-2026:", int(((ev.index >= M.INI) & (ev.index <= M.FIN)).sum()), "fuori:", ", ".join(str(d.date()) for d, x in ev.items() if M.INI <= d <= M.FIN and x == 0))
# 60
q6, _ = PA.quote_60(sp, PA.P60.VARIANTI[1], date16[date16 <= "2016-01-08"][-1])
w = pd.Series(np.nan, index=cal)
for d, e in q6.items():
    if i_[d] + 1 < len(cal):
        w.iloc[i_[d] + 1] = e
diff("60", w.ffill().to_numpy(), W["60"]["SPY"][1])
# 61
idx = cal[cal >= "2007-06-01"]
fondi = {}
for s in ("TLT", "GLD", "DBC", "UUP"):
    d = D["px"][s]
    fondi[s] = pd.DataFrame({"AdjClose": d["adjclose"]})
sp7 = sp[sp.index >= "2007-01-03"]
lungo = fondi["TLT"].index
sp61 = sp.reindex(lungo)
primo = [t for t in PA.P61.fine_mese(lungo)][14 - 1 + 0]
for t in PA.P61.fine_mese(lungo):               # la prima fine mese con tutti i dati
    try:
        b61, od = PA.ordini_61(sp61, fondi, PA.P61.VARIANTI[1], t)
        break
    except ValueError:
        continue
for s in ("TLT", "GLD", "DBC", "UUP"):
    w = pd.Series(np.nan, index=cal)
    for d, rr in od.iterrows():
        if d in i_ and i_[d] + 1 < len(cal):
            w.iloc[i_[d] + 1] = rr[s]
    diff("61" + s, w.ffill().to_numpy(), W["61"][s][1])
print("       partenza della gamba:", b61.index[0].date(), " cambi nel 2025-2026:", int((od.diff().abs().sum(axis=1) > 0)[(od.index >= "2024-12-31") & (od.index <= M.FIN)].sum()))
# 88 e 153
p88 = PA.P88.posizione(PA.P88.finestre("V3", cal), len(cal))
diff("88", p88, W["88"]["IEF"][1])
diff("153", p88, W["153"]["IEF"][1])
# 96
rr = sp["AdjClose"].pct_change().to_numpy(float)
seg = {i: PA.P96.segnale_soglia(rr, i) for i in range(len(cal)) if cal[i] >= pd.Timestamp("2015-12-01") and (i + 1 == len(cal) or cal[i + 1].month != cal[i].month)}
diff("96", PA.P96.posizioni(cal, seg, PA.P96.PESO["V4"])[:, 0], W["96"]["SPY"][1])
# 116
c116 = cal[(cal >= "2016-01-04")]
qd, _ = PA.quote_116(D["dix"][D["dix"].index <= "2026-12-11"], c116)
diff("116", qd["quota"].reindex(cal).to_numpy(), W["116"]["SPY"][1])
f_ = qd["fonte"].reindex(C)
print("       giorni di borsa fra la riga del DIX e l'ordine:", pd.Series([int(((cal > a) & (cal <= b)).sum()) for a, b in zip(f_, C)]).value_counts().to_dict())
# VIX (demo 1): la regola del servizio
print("riepilogo mie posizioni 2025-2026: giorni dentro",
      {k: int((sum(np.abs(W[k][s][1]) for s in M.ST)[per] > 0).sum()) for k in M.NOMI})
for k in ("50", "96", "VIX"):
    z = W[k]["SPY"][1][per]
    print(f"  {k}: giorni fuori {int((z == 0).sum())}, cambi {int((np.diff(z) != 0).sum())}")
