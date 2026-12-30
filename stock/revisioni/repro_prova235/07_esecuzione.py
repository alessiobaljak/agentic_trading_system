"""Passo 7: V1 e V2 con altre esecuzioni (controlli del revisore, non versioni della prova). Uso: python3 07_esecuzione.py <yahoo> <minuti>"""
import sys; sys.dont_write_bytecode = True
import motore as m, pandas as pd, numpy as np
Y, MN = sys.argv[1:3]; g, A, C, K, dv = m.prezzi(Y); _, AB, CB, _, _ = m.prezzi(Y, "barre"); su = m.stato(g); spy = m.spy_tenuto(Y, g, A.SPY.iloc[0]); c = m.contanti(g)
P = {"V1": ((.9, .1, 0), (1, 0, 0)), "V2": ((.8, .2, 0), (1, 0, 0)), "V3": ((0, .3, 0), (0, 0, .3))}
def ore(o):
    X = A.copy()
    for s in ("SPY", "VIXY"):
        d = pd.read_csv(f"{MN}/min_{s}.csv", parse_dates=["g"]); X[s] = d[d.ora == o].set_index("g").o.reindex(g).fillna(C[s])
    return X
def fai(nome, X, **k):
    S, info = {}, {}
    for v, (al, ba) in P.items(): S[v], o, info[v] = m.conto(g, X, C, K, dv, k.get("su", su), al, ba, **{a: b for a, b in k.items() if a != "su"})
    r = [nome]
    for v in ("V1", "V2"):
        z = m.mis(S[v]); a, n, vs, y = m.prob(S, spy, c, v); r += [round(z["tot"], 1), round(z["disc"], 1), round(a, 3), round(p2b(y, vs), 3), round(info[v])]
    x = S["V1"] - c; n, N = m.nw(x); r += [round(m.sh(x) * (n / 252) ** .5, 2), [a for a, q in (x.groupby(x.index.year).mean()).items() if q <= 0]]
    return r
sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.prova_018.conto import sharpe_corretto
def p2b(y, vs):
    n, N = m.nw(y); from scipy import stats
    d = [q for q in vs if abs(q * (N / 252) ** .5) <= 3]; d = d if len(d) >= 2 else vs
    return sharpe_corretto(m.sh(y), min(n, N), stats.skew(y, bias=False), stats.kurtosis(y, bias=False) + 3, d, 3)
sc = np.array([.0002, .0005, .0005])
R = [fai("asta (come la prova)", A), fai("asta, quote decise la sera prima", A, quota_ieri=True), fai("apertura delle barre", AB),
     fai("9:35 senza scarto, quote della sera", ore("09:35"), quota_ieri=True, commissione=0.), fai("9:35 con scarto 0,02/0,05%, quote della sera", ore("09:35"), quota_ieri=True, scarto=sc, commissione=0.),
     fai("15:50 con scarto, quote della sera", ore("15:50"), quota_ieri=True, scarto=sc, commissione=0.), fai("chiusura di t+1 (asta)", C)]
s2 = np.r_[su[:1], su[:-1]]; R.append(fai("un giorno di ritardo (asta di t+2)", A, su=s2)); s3 = np.r_[su[:2], su[:-2]]; R.append(fai("due giorni di ritardo", A, su=s3))
d = pd.DataFrame(R, columns=["esecuzione", "V1 tot", "V1 disc", "V1 2a", "V1 2b", "cassa min", "V2 tot", "V2 disc", "V2 2a", "V2 2b", "V2 cassa min", "t V1", "anni in perdita V1"])
pd.set_option("display.width", 250); print(d.to_string(index=False)); print("SPY", round(m.mis(spy)["tot"], 1), round(m.mis(spy)["disc"], 1))
