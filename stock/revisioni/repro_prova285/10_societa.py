"""7. Le due società tolte dal ricercatore (SBLK per BTHC X, ATHM per Kaixin) rimesse dentro come nel primo giro: l'esito cambia? E il testo da cui venivano i simboli sbagliati."""
import gzip, re, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd
import motore as M

e, B, A, f, S = M.prepara(); y = M.sintesi(M.SPY_R)
CASI = [(1375685, "SBLK", "2017-02"), (1713539, "ATHM", "2019-05")]
for cik, sim, _ in CASI:
    t = gzip.decompress((M.D / "doc" / f"{cik}.txt.gz").read_bytes()).decode("utf-8", "ignore")
    print(sim, "| nome nel modulo:", " ".join(t.split())[200:420])
    for m in list(re.finditer(r"\b" + sim + r"\b", t))[:3]:
        print("   >", t[max(0, m.start() - 160): m.end() + 60])
g, T = f.copy(), dict(S); B2 = dict(B)
for cik, sim, mese in CASI:
    b = pd.read_parquet(M.D / "barre" / f"{mese}.parquet"); b = b[(b.sim == sim) & (b.v_raw > 0)].assign(cik=cik).drop_duplicates("g").set_index("g").sort_index(); B2[cik] = b
    x = e[e.cik == cik].iloc[0]; cinque = b.reindex(M.K[x.g0: x.g0 + 5]); p, d = float(cinque.c_raw.iloc[-1]), float((cinque.v_raw * cinque.vw_raw).fillna(0).median())
    print(sim, "entrata", M.K[x.g0 + 5].date(), "prezzo", p, "scambi in milioni", round(d / 1e6, 1), "passerebbe", p >= 5 and d >= 1e6)
    if p >= 5 and d >= 1e6:
        g.loc[len(g)] = dict(cik=cik, sim=sim, nome=x.nome, i=int(x.g0 + 5), prezzo=p, dollari=d); T[cik] = M.scheda(cik, B2, None)
g = g.astype({"i": int, "cik": int})
print("eventi con le due società", len(g), "senza", len(f))
for p in (.03, .20):
    for nome, q in (("corretta (com'è)", f), ("con le due società sbagliate", g)):
        r, info, ops = M.conto(q, T, prestito=p); a = M.sintesi(r); x = r - M.contanti()
        print(f"prestito {p:.0%} {nome:32s} annuo {a['annuo']*100:.2f} discesa {a['discesa']*100:.2f} Sharpe {a['sharpe']:.3f} aperte {info['aperte']} t semplice {x.mean()/x.std()*len(x)**.5:.2f} | criterio 1 {a['annuo'] > y['annuo'] and a['discesa'] >= y['discesa']}",
              "| le due:", ops[ops.sim.isin(["SBLK", "ATHM"])][["sim", "pnl"]].round(0).values.tolist())
