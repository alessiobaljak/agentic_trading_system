"""Domanda 4: buchi, dividendi, frazionamenti, tassi e giunture dei file prolungati. Sola lettura."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np
import pandas as pd
import conto_mio as M
D = M.dati(); cal = D["cal"]
C = cal[(cal >= "2024-12-01") & (cal <= "2026-12-11")]
fer = pd.bdate_range("2024-12-01", "2026-12-11")
print("giorni feriali senza borsa:", [d.date().isoformat() for d in fer if d not in cal])
print("righe doppie nel calendario:", int(cal.duplicated().sum()), " sabati e domeniche:", int((cal.dayofweek > 4).sum()), " in ordine:", cal.is_monotonic_increasing)
for s in M.ST:
    d = D["px"][s].reindex(C)
    st = d["adjclose"].pct_change() - d["close"].pct_change()
    div = (st * d["close"].shift(1))[st.abs() > 0.0003]
    salto = d["close"].pct_change().abs().max()
    fuori = int(((d["open"] > d["high"] + 1e-6) | (d["open"] < d["low"] - 1e-6) | (d["close"] > d["high"] + 1e-6) | (d["close"] < d["low"] - 1e-6)).sum())
    print(f"{s}: vuoti {int(d[['open', 'close', 'adjclose']].isna().sum().sum())}, prezzo massimo di un giorno {salto*100:.1f}%, apertura o chiusura fuori da minimo-massimo {fuori}, "
          f"rapporto corretto/grezzo dopo il 31/12/2024 min {float((d['adjclose']/d['close'])['2025':].min()):.4f}, stacchi:", ", ".join(f"{i.date()} {v:.3f}" for i, v in div.items()))
# giuntura: p224 contro i file grezzi
print("p224 contro grezzi (rendimenti corretti e apertura/chiusura) dal 2016:")
for s, f in {"SPY": "SPY.csv", "QQQ": "yahoo_QQQ.csv", "IEF": "p28_yahoo_IEF.csv", "TLT": "p61_yahoo_TLT.csv", "GLD": "p61_yahoo_GLD.csv", "DBC": "p61_yahoo_DBC.csv", "UUP": "p61_yahoo_UUP.csv"}.items():
    a, b = M.grezzo("p224/" + f), D["px"][s]
    k = a.index.intersection(b.index); k = k[k >= "2016-01-04"]
    e1 = (a["adjclose"].pct_change() - b["adjclose"].pct_change())[k].abs().max()
    e2 = ((a["open"] / a["close"]) - (b["open"] / b["close"]))[k].abs().max()
    print(f"  {s}: righe {len(k)} (grezzo {int((b.index >= '2016-01-04').sum())}), rendimento {e1:.1e}, apertura/chiusura {e2:.1e}; il 2/1/2025: {a['adjclose'].pct_change()['2025-01-02']:.6f} contro {b['adjclose'].pct_change()['2025-01-02']:.6f}")
# tassi
t = D["dtb3"]
print("DTB3: buchi oltre 5 giorni dal 2024-12:", t["2024-12":].index.to_series().diff().dt.days.max(), " valori", t["2025-01-02"], t["2025-12-31"], t[:"2026-11-30"].iloc[-1], " contanti medi l'anno nel periodo",
      round(float(D["c"][(cal >= M.INI) & (cal <= M.FIN)].mean() * 252 * 100), 2), "%")
v = D["vix"].reindex(C); v9 = D["vix9d"].reindex(C); v3 = M.grezzo("chiuso_g1_yahoo_VIX3M.csv")["close"].reindex(C)
print("VIX vuoti", int(v.isna().sum()), "VIX9D vuoti", int(v9.isna().sum()), " minimo/massimo VIX", v.min(), v.max(), " VIX9D", v9.min(), v9.max())
print("giorni con VIX9D e VIX a meno di 0,10 (segnale della 50 al limite):", [(d.date().isoformat(), round(v9[d] - v[d], 2)) for d in C if abs(v9[d] - v[d]) < 0.10])
x = D["dix"]
print("DIX: ultima riga", x.index[-1].date(), " righe del file che non sono giorni di borsa:", [str(d.date()) for d in x.index[(x.index >= "2024-12-01") & (x.index <= "2026-12-11")] if d not in cal],
      " giorni di borsa senza riga:", [str(d.date()) for d in C if d not in x.index])
e = D["epu"]
print("indice dei giornali: vuoti", int(e.asfreq("D").isna().sum()), " ultimo", e.index[-1].date())
