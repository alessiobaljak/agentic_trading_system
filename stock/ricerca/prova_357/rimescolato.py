"""Prova 357: segnale rimescolato. Stesse entrate e uscite della versione A, al posto di ogni titolo una società a caso della stessa fascia di scambi. 1.000 giri, seme 357."""
import contextlib, io, json, sys
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_357")
sys.path.insert(0, str(QUI))
import conto as C
from stock.ricerca.rettifiche import correggi

R = C.RIC
d = pd.read_parquet(R / "dati" / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
d = d[d.data.isin(C.CAL) & (d.dollari > 0)]
L = pd.read_parquet(R / "dati" / "legame_tutte.parquet")[["col", "cik", "da", "a"]]
fondi = set(pd.read_parquet(C.DATI / "fondi.parquet").cik)
L = L[L.cik.notna() & ~L.cik.isin(fondi)]
nomi = pd.read_csv(R / "dati" / "titoli_alpaca.csv")
da_fondo = set(nomi[nomi.nome.str.contains(r"\bETF\b|\bETN\b|\bFUND\b|PROSHARES|DIREXION|ISHARES|\bINDEX\b", case=False, na=False)].simbolo) | {"CBX", "IGZ", "ZBZX"}
d = d[d.col.isin(set(L.col)) & ~d.simbolo.isin(da_fondo) & ~((d.simbolo == "IBO") & (d.data < "2019-01-01"))]
cols = pd.Index(sorted(d.col.unique()))
simbolo = d.drop_duplicates("col").set_index("col").simbolo.reindex(cols).to_numpy()
i, j = C.CAL.get_indexer(d.data), cols.get_indexer(d.col)
M = {}
for k in ("o_a", "c_a", "c_r", "dollari"):
    M[k] = np.full((C.N, len(cols)), np.nan)
    M[k][i, j] = d[k].to_numpy()
legato = np.zeros((C.N, len(cols)), bool)
for col, cik, da, a in L.itertuples(index=False):
    if col in cols:
        legato[C.CAL.searchsorted(pd.Timestamp(da)):C.CAL.searchsorted(pd.Timestamp(a), side="right"), cols.get_loc(col)] = True
del d

casi, iwm = C.carica_casi()
base = C.conto(casi, iwm, C.TENUTE["A"])
operazioni = base["fatte"]
fascia = lambda x: 0 if x < 3 else (1 if x < 10 else 2)
scelte = []
for f in operazioni:
    t = f["entrata"]
    o, c, cr, dl = M["o_a"], M["c_a"], M["c_r"], M["dollari"]
    med = np.median(dl[t - 5:t], axis=0) / 1e6
    with np.errstate(invalid="ignore"):
        ok = legato[t] & ~np.isnan(o[t]) & (cr[t - 1] >= 3) & (c[t - 1] / c[t - 2] - 1 > -0.10) & (o[t] / c[t - 1] - 1 > -0.10) & (med >= (1, 3, 10)[fascia(f["k"]["dol"])])
        if fascia(f["k"]["dol"]) < 2:
            ok &= med < (3, 10)[fascia(f["k"]["dol"])]
    scelte.append((np.flatnonzero(ok), med, t, f["uscita"] if not f["forzata"] else min(t + C.TENUTE["A"], C.N - 1)))
rett = set(pd.read_csv(R / "rettifiche_sbagliate.csv").simbolo)
memo = {}


def titolo(n):
    if n not in memo:
        o, c, cr = M["o_a"][:, n].copy(), M["c_a"][:, n].copy(), M["c_r"][:, n].copy()
        ro = o * cr / c
        s = simbolo[n]
        if s in rett:
            with contextlib.redirect_stdout(io.StringIO()):
                A, B = correggi(pd.DataFrame({s: c}, C.CAL), pd.DataFrame({s: o}, C.CAL))
            c, o = A[s].to_numpy(), B[s].to_numpy()
        ok = np.flatnonzero(~np.isnan(c))
        memo[n] = dict(o=o, c=c, ro=ro, rc=cr, cf=C.avanti(c), rcf=C.avanti(cr), ultima=int(ok[-1]), sim=s)
    return memo[n]


spy = C.spy_misure()
g = np.random.default_rng(357)
annui, discese, passa, quante = [], [], 0, []
for giro in range(1000):
    finti = []
    for pool, med, t, x in scelte:
        n = int(g.choice(pool))
        finti.append(dict(titolo(n), q=t - 1, x=x, dol=float(med[n]), cik=0))
    z = C.conto(finti, iwm)
    m = C.misure(z["E"])
    annui.append(m["annuo"]); discese.append(m["discesa"]); quante.append(len(z["fatte"]))
    passa += m["annuo"] > spy["annuo"] and m["discesa"] >= spy["discesa"]
annui = np.array(annui)
vero = C.misure(base["E"])
out = dict(giri=1000, passano=int(passa), annuo_mediano=float(np.median(annui)), annuo_p05=float(np.quantile(annui, 0.05)), annuo_p95=float(np.quantile(annui, 0.95)),
           discesa_mediana=float(np.median(discese)), sopra_la_vera=float((annui >= vero["annuo"]).mean()), operazioni_mediane=float(np.median(quante)),
           pool_minimo=int(min(len(s[0]) for s in scelte)))
(C.DATI / "rimescolato.json").write_text(json.dumps(out, indent=1))
print(out)
