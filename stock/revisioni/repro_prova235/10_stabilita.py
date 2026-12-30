"""Passo 10: V1 e V2 con ogni segnale alternativo e con soglia, sedute minime e peso spostati (controlli del revisore, non versioni). Uso: python3 10_stabilita.py <yahoo> <stime>"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import motore as m, pandas as pd, numpy as np
sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_018.conto import sharpe_corretto
from scipy import stats
Y, ST = sys.argv[1], Path(sys.argv[2]); g, A, C, K, dv = m.prezzi(Y); spy = m.spy_tenuto(Y, g, A.SPY.iloc[0]); c = m.contanti(g)
P = {"V1": ((.9, .1, 0), (1, 0, 0)), "V2": ((.8, .2, 0), (1, 0, 0)), "V3": ((0, .3, 0), (0, 0, .3))}
def p2b(y, vs):
    n, N = m.nw(y); d = [q for q in vs if abs(q * (N / 252) ** .5) <= 3]; d = d if len(d) >= 2 else vs
    return sharpe_corretto(m.sh(y), min(n, N), stats.skew(y, bias=False), stats.kurtosis(y, bias=False) + 3, d, 3)
def riga(nome, su, pesi=P):
    S = {v: m.conto(g, A, C, K, dv, su, *pesi[v])[0] for v in pesi}; r = [nome, int(su.sum()), int((su & ~np.r_[False, su[:-1]]).sum())]
    for v in ("V1", "V2"): z = m.mis(S[v]); a, n, vs, y = m.prob(S, spy, c, v); r += [round(z["tot"], 1), round(z["disc"], 1), round(a, 3), round(p2b(y, vs), 3)]
    x = S["V1"] - c; n, N = m.nw(x); an = (x.groupby(x.index.year).mean()); r += [round(m.sh(x) * (n / 252) ** .5, 2), [int(a) for a, q in an.items() if q <= 0]]; return r
COL = ["segnale", "giorni", "episodi", "V1 tot", "V1 disc", "V1 2a", "V1 2b", "V2 tot", "V2 disc", "V2 2a", "V2 2b", "t V1", "anni in perdita V1"]
seg = pd.read_csv(m.SEG, parse_dates=["g"]).set_index("g")
def da_p(p): s = p.shift(1).reindex(g); return (s < 0).to_numpy()
R = [riga("PROVA (consegnata)", da_p(seg.p))]
for f in sorted(ST.glob("*.csv")):
    if f.stem != "consegnata": R.append(riga(f.stem, da_p(pd.read_csv(f, parse_dates=["g"]).set_index("g").p)))
pd.set_option("display.width", 250); print(pd.DataFrame(R, columns=COL).to_string(index=False)); R = []
for q in (-.5, -.25, -.1, .1, .25, .5): R.append(riga(f"soglia p < {q} punti di VIX", da_p(seg.p - q)))
for q in (.98, .99, 1.01, 1.02): R.append(riga(f"F contro previsione x {q}", da_p(seg.F - q * seg.previsione)))
su = da_p(seg.p)
for w in (.08, .09, .11, .12): R.append(riga(f"peso VIXY {w:.0%} (V2 il doppio)", su, {"V1": ((1 - w, w, 0), (1, 0, 0)), "V2": ((1 - 2*w, 2*w, 0), (1, 0, 0)), "V3": P["V3"]}))
print(pd.DataFrame(R, columns=COL).to_string(index=False))
