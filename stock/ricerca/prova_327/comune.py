"""Prova 327: prezzi, universo e casi che passano il filtro (nessun rendimento di strategia). Letture in AMBIGUITA.md."""
import re
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.prova_309.dati import NON_AZIONE
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import taglia

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"; D = DATI / "p327"; TMP = D / "tmp"
FINE = pd.Timestamp("2024-12-31")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
MODULI_FONDI = {"N-CSR", "N-CSRS"}


def prezzi():
    """Come prova_309/dati.py, ma le rettifiche degli scorpori passano su TUTTE le serie di un simbolo, non solo sulla prima."""
    p = pd.read_parquet(DATI / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.c_a > 0) & (p.c_r > 0) & (p.o_a > 0) & (p.data <= FINE) & (p.data >= "2015-01-01")]
    nome = p.groupby("col").simbolo.first()
    T = {k: taglia(p.pivot(index="data", columns="col", values=k)).astype("float64" if k in ("o_a", "c_a") else "float32") for k in ("o_a", "c_a", "c_r", "dollari")}
    del p
    serie = {}
    for s in pd.read_csv(ELENCO, keep_default_na=False).simbolo.unique():
        cc = nome.index[nome == {"UTX": "RTX"}.get(s, s)]
        for n, c in enumerate(cc): serie.setdefault(n, {})[s] = c
    for giro in serie.values():
        a, o = correggi(pd.DataFrame({s: T["c_a"][c] for s, c in giro.items()}), pd.DataFrame({s: T["o_a"][c] for s, c in giro.items()}))
        for s, c in giro.items(): T["c_a"][c] = a[s]; T["o_a"][c] = o[s]
    return T, nome


def carica():
    T, nome = prezzi(); K = T["c_a"].index; cols = np.array(T["c_a"].columns)
    med = T["dollari"].rolling(60, min_periods=40).mean().to_numpy("float32")
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    brutti = {s for s, n in tit.items() if NON_AZIONE.search(n)}
    fondi = set(pd.read_parquet(D / "fondi.parquet").cik)
    L = pd.read_parquet(DATI / "legame_tutte.parquet"); L = L[L.col.isin(cols)].copy()
    ind = {c: i for i, c in enumerate(cols)}; L["j"] = L.col.map(ind)
    fondo_col = np.array([nome[c] in brutti for c in cols])
    return dict(T=T, K=K, cols=cols, nome=nome, med=med, L=L, fondi=fondi, fondo_col=fondo_col,
                C=T["c_a"].ffill(limit=5).to_numpy(float), R=T["c_r"].to_numpy(float))


def universo(G, v, memo={}):
    """Le 1.500 società più scambiate alla seduta v: DataFrame j, cik (o -1), med, r12; e la soglia del terzo peggiore."""
    if v in memo: return memo[v]
    K, L = G["K"], G["L"]; g = K[v]
    vivi = np.where((G["R"][v] >= 5) & ~np.isnan(G["med"][v]) & ~G["fondo_col"])[0]
    q = L[(L.da <= g) & (L.a >= g)].drop_duplicates("j").set_index("j").cik
    u = pd.DataFrame(dict(j=vivi, med=G["med"][v, vivi])); u["cik"] = q.reindex(u.j).fillna(-1).astype("int64").to_numpy()
    u = u[~u.cik.isin(G["fondi"])].sort_values("med", ascending=False)
    u = u[(u.cik < 0) | ~u.cik.duplicated()].head(1500).copy()
    u["r12"] = G["C"][v, u.j] / G["C"][v - 252, u.j] - 1 if v >= 252 else np.nan
    memo[v] = (u, float(u.r12.quantile(1 / 3)) if v >= 252 else np.nan)
    return memo[v]


def casi(G):
    """Un rigo per ogni DEF 14A 2016-2024 di una società con una serie: stato del filtro."""
    d = pd.read_parquet(D / "def14a.parquet").drop_duplicates(["cik", "data"]).sort_values(["data", "cik"])
    K = G["K"]; conosciute = set(G["L"].cik); R = []
    for x in d.itertuples():
        r = dict(cik=int(x.cik), data=x.data, percorso=x.percorso, societa=x.nome)
        v = int(K.searchsorted(x.data, side="right")) - 1
        if x.cik not in conosciute or v < 0: r["stato"] = "senza serie"
        elif x.cik in G["fondi"]: r["stato"] = "fondo"
        else:
            u, soglia = universo(G, v); q = u[u.cik == x.cik]
            if q.empty: r["stato"] = "fuori universo"
            else:
                j = int(q.j.iloc[0]); r.update(j=j, col=G["cols"][j], simbolo=G["nome"][G["cols"][j]], r12=float(q.r12.iloc[0]), v=v, med=float(q.med.iloc[0]))
                if v < 252: r["stato"] = "12 mesi non calcolabili"
                elif np.isnan(r["r12"]): r["stato"] = "titolo senza 12 mesi"
                else: r["stato"] = "passa" if r["r12"] <= soglia else "non fra i peggiori"
        R.append(r)
    return pd.DataFrame(R)
