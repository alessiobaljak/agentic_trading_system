"""F ed E. (a) il codice della prova rilanciato com'è, in sola lettura, contro le serie salvate; (b) il segnale rimescolato rifatto con il motore del revisore, con due gruppi di titoli a caso:
quello delle regole e uno più severo (società quotate da meno di tre anni che si muovono, non uscite da un guscio)."""
import re, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285"); sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
import motore as M
from stock.ricerca.prova_285 import conto as C

s = pd.read_csv(M.D / "risultati" / "serie.csv", index_col=0, parse_dates=True)
ordini, _ = C.carica()
for v, kw in (("V1", {}), ("V2", dict(tenuta=126)), ("V3", dict(peso=.02, tetto=.20))):
    for p in (.03, .20):
        r, st, _ = C.conto(ordini, prestito=p, **kw)
        print("codice della prova rilanciato", v, p, "scarto massimo dalla serie salvata", float((r - s[f"{v}_{int(p*100)}"]).abs().max()))

e, B, A, f, S = M.prepara(); r, info, ops = M.conto(f, S); y = M.sintesi(M.SPY_R)
p = pd.read_parquet(M.RIC / "barre_complete.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
p = p[p.data.isin(M.K)]
L = pd.read_parquet(M.RIC / "legame_serie.parquet")
ev = set(pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/prova_285/eventi_506.csv").cik)
guscio = set(L[L.cik.isin(ev)].col); noti = set(L.col)
nomi = pd.read_csv(M.RIC / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
FONDI = re.compile(r"\b(ETF|ETN|ETFs|Fund|Trust|ProShares|Direxion|iShares|SPDR|Index)\b", re.I)
nome = p.drop_duplicates("col").set_index("col").simbolo
buono = {c for c, z in nome.items() if c in noti and c not in guscio and not FONDI.search(str(nomi.get(z.split("~")[0], "")))}
p = p[p.col.isin(buono)].sort_values(["col", "data"])
p["i"] = M.K.get_indexer(p.data).astype("int32")
p["primo"] = p.groupby("col").i.transform("min")
p["osc"] = p.groupby("col").c_a.pct_change().groupby(p.col).rolling(20, min_periods=15).std().reset_index(level=0, drop=True)
veri = ops[["i"]].copy()
vig = p[p.i.isin(set(veri.i - 1)) & (p.c_r >= 5) & p.dollari.between(1e6, 5e7)]
domani = set(zip(p.col, p.i))
gruppi = {"regole": {}, "giovani": {}}
for i in sorted(set(veri.i)):
    z = vig[vig.i == i - 1]
    gruppi["regole"][i] = [c for c in z.col if (c, i) in domani]
    q = z[(z.primo > 5) & (i - z.primo < 756) & (z.osc > .02)]
    gruppi["giovani"][i] = [c for c in q.col if (c, i) in domani]
usati = {c for g in gruppi.values() for w in g.values() for c in w}
p = p[p.col.isin(usati)]; per = {c: z for c, z in p.groupby("col")}; pronte = {}


def scheda(col):
    if col not in pronte:
        z = per[col]; k = z.i.to_numpy(); b = np.where(np.diff(k) > 20)[0]
        if len(b): z = z.iloc[: b[0] + 1]; k = k[: b[0] + 1]
        t = pd.DataFrame(index=range(M.N), columns=["o", "a", "r"], dtype=float); t.loc[k, "o"] = z.o_a.to_numpy(); t.loc[k, "a"] = z.c_a.to_numpy(); t.loc[k, "r"] = z.c_r.to_numpy()
        ha = t.a.notna().to_numpy(); t["a"] = t.a.ffill(); t["r"] = t.r.ffill(); c = t.r.to_numpy(); fa = (t.a / t.r).to_numpy()
        ap = np.where(np.isfinite(t.o.to_numpy()), t.o.to_numpy() / fa, c)
        pronte[col] = dict(c=c, f=fa, ap=ap, ch=c.copy(), ok_a=np.ones(M.N, bool), ok_c=np.ones(M.N, bool), ha=ha, ultimo=int(k[-1]), offerta=None)
    return pronte[col]


vero = {q: M.sintesi(M.conto(f, S, prestito=q)[0]) for q in (.03, .20)}
rng = np.random.default_rng(2026)
for g, pool in gruppi.items():
    print("gruppo", g, "| titoli per giorno: minimo", min(map(len, pool.values())), "mediano", int(np.median([len(w) for w in pool.values()])))
    X = []
    for _ in range(100):
        o, T = [], {}
        for k, i in enumerate(veri.i):
            w = pool[i]
            if not w: continue
            col = w[rng.integers(len(w))]; c = f"{col}#{k}"; T[c] = scheda(col); o.append(dict(cik=c, sim=col, i=int(i), dollari=1.0))
        o = pd.DataFrame(o); a, b = (M.sintesi(M.conto(o, T, prestito=q, tetto=99)[0]) for q in (.03, .20))
        X.append((a["annuo"], a["discesa"], b["annuo"], b["discesa"]))
    X = np.array(X); c3 = (X[:, 0] > y["annuo"]) & (X[:, 1] >= y["discesa"]); c20 = (X[:, 2] > y["annuo"]) & (X[:, 3] >= y["discesa"])
    print(f"   annuo al 3%: mediano {np.median(X[:,0])*100:.1f} massimo {X[:,0].max()*100:.1f} | più dello SPY {np.mean(X[:,0] > y['annuo']):.2f} | criterio 1 al 3% {c3.sum()} su 100, ai due prestiti {(c3 & c20).sum()} | rendono più della V1 vera {(X[:,0] >= vero[.03]['annuo']).sum()} (3%), {(X[:,2] >= vero[.20]['annuo']).sum()} (20%)")
