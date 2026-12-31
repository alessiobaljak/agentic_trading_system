"""3 e 5. Tutti i 210 eventi, non solo i 91 aperti: resa del corto coperto con IWM, per anno; da dove viene il vantaggio (beta); il guadagno diviso per segni pubblici di prestito difficile (08) e per stato di oggi su Alpaca.
Primo argomento: cartella con prestito.json scritto da 08."""
import json, sys
from pathlib import Path
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd
import motore as M

e, B, A, f, S = M.prepara(); r, info, ops = M.conto(f, S); y = M.sintesi(M.SPY_R); C = M.contanti()
R = []
for x in f.itertuples():
    s = S[x.cik]; i = x.i; k = min(i + 251, s["ultimo"], M.N - 1); z = s["c"] * s["f"]
    corto = 1 - z[k] / (s["ap"][i] * s["f"][i]); iw = M.IWM.c.iloc[k] / M.IWM.o.iloc[i] - 1
    R.append(dict(cik=x.cik, sim=x.sim, d=M.K[i], corto=corto, iwm=iw, tot=corto + iw, giorni=k - i + 1))
t = pd.DataFrame(R); t["aperta"] = t.cik.isin(ops.cik); t["anno"] = t.d.dt.year


def tm(z):
    m = z.groupby(z.d.dt.to_period("Q")).tot.agg(["sum", "size"]); media = z.tot.mean(); u = m["sum"] - media * m["size"]; es = np.sqrt((u ** 2).sum()) / len(z)
    return f"n {len(z)} resa media coperta {media:+.2f} mediana {z.tot.median():+.2f} del solo corto {z.corto.mean():+.2f} in utile {np.mean(z.corto > 0):.2f} t a trimestri {media / es:.2f}"


print("tutti", tm(t)); print("aperti", tm(t[t.aperta])); print("saltati per il tetto", tm(t[~t.aperta]))
for a, z in t.groupby("anno"):
    print("  ", a, f"n {len(z)} resa media coperta {z.tot.mean():+.2f} mediana {z.tot.median():+.2f} in utile {np.mean(z.corto > 0):.2f}")
x = np.column_stack([np.ones(len(r)), M.SPY_R - C, M.IWM.c.pct_change().iloc[1:] - C]); Y = (r - C).to_numpy()
for nome, X in (("SPY", x[:, :2]), ("SPY e IWM", x)):
    b, *_ = np.linalg.lstsq(X, Y, rcond=None); u = Y - X @ b; V = np.linalg.inv(X.T @ X); G = X * u[:, None]; Q = G.T @ G
    for k in range(1, 21): g = G[k:].T @ G[:-k]; Q += (1 - k / 21) * (g + g.T)
    print("regressione su", nome, "pendenze", np.round(b[1:], 3), "parte propria annua", round(b[0] * 252 * 100, 2), "t", round(b[0] / np.sqrt((V @ Q @ V)[0, 0]), 2))
if len(sys.argv) > 1:
    p = pd.DataFrame(json.loads((Path(sys.argv[1]) / "prestito.json").read_text())); p["cik"] = f.cik.to_numpy(); assert (p.sim.to_numpy() == f.sim.to_numpy()).all()
    p["difficile"] = (p.ftd_di_fila >= 5) | (p.elenco_nasdaq == True)
    o = ops.merge(p[["cik", "difficile", "ftd_di_fila", "ftd_max_su_volume", "elenco_nasdaq", "corti", "adv"]], on="cik")
    o["anno"] = M.K[o.i].year
    print("operazioni con segni pubblici di prestito difficile:", int(o.difficile.sum()), "su", len(o), "| guadagno", round(o[o.difficile].pnl.sum()), "contro", round(o[~o.difficile].pnl.sum()), "| resa media", round((o.pnl / o.noz)[o.difficile].mean(), 2), round((o.pnl / o.noz)[~o.difficile].mean(), 2))
    print("   per anno (difficili/tutte)", {a: f"{int(z.difficile.sum())}/{len(z)}" for a, z in o.groupby("anno")})
    print("   le dieci migliori:", [(z.sim, bool(z.difficile), int(z.ftd_di_fila), z.corti) for z in o.nlargest(10, "pnl").itertuples()])
    dif = set(p[p.difficile].cik)
    for q in (.03, .20):
        a = M.sintesi(M.conto(f[~f.cik.isin(dif)], S, prestito=q)[0]); b = M.sintesi(M.conto(f, S, prestito=.03, prestito_di={c: q for c in dif})[0])
        print(f"   solo eventi senza quei segni, prestito {q:.0%}: {a['annuo']*100:.2f} {a['discesa']*100:.2f} | tutti, {q:.0%} solo sui difficili: {b['annuo']*100:.2f} {b['discesa']*100:.2f}")
    for q in (.5, 1.0, 1.5, 2.0):
        b = M.sintesi(M.conto(f, S, prestito=.03, prestito_di={c: q for c in dif})[0]); print(f"   3% sugli altri e {q:.0%} sui difficili: {b['annuo']*100:.2f} {b['discesa']*100:.2f}")
