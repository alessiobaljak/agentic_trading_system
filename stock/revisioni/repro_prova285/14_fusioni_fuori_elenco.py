"""2 ter. Nove fusioni famose che la regola «voce 5.06 e trust account nello stesso deposito» non prende (date dei depositi lette da 04_mancanti.py): l'elenco incompleto gonfia il risultato?
Si aggiungono agli eventi con i prezzi del file comune e si rifà la versione fissata. Più impronta delle regole e correzioni dei prezzi dichiarate dalla prova."""
import hashlib, json, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd
import motore as M

print("impronte di REGOLE.md", {k: getattr(hashlib, k)(open("/home/user/agentic_trading_system/stock/ricerca/prova_285/REGOLE.md", "rb").read()).hexdigest()[:12] for k in ("sha256", "sha1", "md5")})
print("correzioni di prezzo dichiarate", json.loads((M.D / "risultati" / "risultati.json").read_text())["correzioni_prezzi"])
# simbolo, giorno del primo deposito della fusione (tutti dopo le 16 di New York: si conta dalla seduta dopo)
CASI = {"SOFI": "2021-06-04", "DNA": "2021-09-20", "UWMC": "2021-01-22", "UTZ": "2020-09-03", "RMO": "2021-01-05", "XL": "2020-12-23", "SPIR": "2021-08-20", "LCID": "2021-07-26", "MP": "2020-11-17"}
p = pd.read_parquet(M.RIC / "barre_complete.parquet", filters=[("simbolo", "in", list(CASI))])
e, B, A, f, S = M.prepara(); g, T = f.copy(), dict(S); y = M.sintesi(M.SPY_R)
for n, (s, d) in enumerate(CASI.items()):
    z = p[p.simbolo == s]
    g0 = int(M.K.searchsorted(pd.Timestamp(d), side="right")); i = g0 + 5
    z = z[z.data.isin(M.K)].drop_duplicates("data").set_index("data").sort_index()
    if M.K[i] not in z.index or M.K[g0 + 4] not in z.index:
        print(s, "senza prezzi nel file comune"); continue
    q = z.reindex(M.K); u = int(np.where(q.c_a.notna())[0][-1]); c = q.c_r.ffill().to_numpy(); fa = (q.c_a.ffill() / q.c_r.ffill()).to_numpy()
    ap = np.where(q.o_a.notna(), q.o_a.to_numpy() / fa, c)
    cik = -(n + 1); T[cik] = dict(c=c, f=fa, ap=ap, ch=c.copy(), ok_a=np.ones(M.N, bool), ok_c=np.ones(M.N, bool), ha=q.c_a.notna().to_numpy(), ultimo=u, offerta=None)
    dol = float(q.dollari.iloc[g0: g0 + 5].fillna(0).median()); k = min(i + 251, u)
    resa = 1 - c[k] * fa[k] / (ap[i] * fa[i]); iw = M.IWM.c.iloc[k] / M.IWM.o.iloc[i] - 1
    print(s, "entrata", M.K[i].date(), "prezzo", round(c[g0 + 4], 2), "scambi in milioni", round(dol / 1e6), "| corto", round(resa, 2), "coperto", round(resa + iw, 2))
    if c[g0 + 4] >= 5 and dol >= 1e6:
        g.loc[len(g)] = dict(cik=cik, sim=s, nome=s, i=i, prezzo=c[g0 + 4], dollari=dol)
g = g.astype({"i": int, "cik": int})
for q in (.03, .20):
    for nome, h in (("elenco della prova", f), ("più le fusioni fuori elenco", g)):
        r, info, ops = M.conto(h, T, prestito=q); a = M.sintesi(r)
        print(f"prestito {q:.0%} {nome:30s} annuo {a['annuo']*100:.2f} discesa {a['discesa']*100:.2f} aperte {info['aperte']} | criterio 1 {a['annuo'] > y['annuo'] and a['discesa'] >= y['discesa']}", ops[ops.cik < 0][["sim", "pnl"]].round(0).values.tolist())
