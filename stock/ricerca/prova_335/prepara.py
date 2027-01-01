"""Prova 335, passo 1: prezzi, universo mensile, casi delle due gambe (solo segnali, nessun rendimento di operazioni).
Uso: python3 -m stock.ricerca.prova_335.prepara  ->  dati/p335/{tavole.pkl, casi.parquet, giorni.parquet}"""
import re
import numpy as np, pandas as pd
from pathlib import Path
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.vault import controlla_serie

DATI = Path(__file__).resolve().parent.parent / "dati"; D = DATI / "p335"; FINE = pd.Timestamp("2024-12-31")
CORTI = ["2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"]
NY = "America/New_York"


def calendario():
    k = pd.to_datetime(pd.read_csv(DATI / "SPY.csv", usecols=["Date"]).Date)
    return pd.DatetimeIndex(k[(k >= "2016-01-04") & (k <= FINE)])


def prima_seduta(ny, K, soglia):
    """Indice (in K) della prima seduta in cui un comunicato accettato all'ora ny (senza fuso) si può scambiare; soglia in minuti dalla mezzanotte."""
    g = ny.dt.normalize(); m = ny.dt.hour * 60 + ny.dt.minute
    lim = np.where(g.isin(pd.to_datetime(CORTI)), soglia - 180, soglia)
    i = K.searchsorted(g)
    oggi = (i < len(K)) & (K[np.minimum(i, len(K) - 1)] == g)
    return np.where(oggi & (m.to_numpy() >= lim), i + 1, i)


def prezzi(K):
    b = pd.read_parquet(DATI / "barre_tutte.parquet")
    b = b[(b.data <= FINE) & (b.dollari > 0) & (b.c_a > 0) & (b.c_r > 0)]
    prova = b.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((b.simbolo == "IBO") & (b.data <= "2018-12-31"))
    b = b[~prova & b.data.isin(K)]
    return b.drop_duplicates(["col", "data"])


def universo(b, A):
    """Ogni fine mese le prime 1.500 società per mediana degli scambi in dollari del mese."""
    b = b.assign(mese=b.data.dt.to_period("M"))
    u = b.sort_values("data").groupby(["mese", "col"], as_index=False, sort=False).agg(simbolo=("simbolo", "last"), med=("dollari", "median"), n=("dollari", "size"), c_r=("c_r", "last"), data=("data", "last"))
    u = u[(u.n >= 10) & (u.c_r >= 5)]
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    u = attacca_serie(u, L=L); u = u[u.cik.notna()].copy(); u["cik"] = u.cik.astype("int64")
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    fondo = u.simbolo.map(t.nome).fillna("").str.contains(r"\bETF\b|\bETN\b|ProShares|Direxion|iShares|SPDR|Index Fund|\bFund\b", regex=True)
    via = fondo & ~u.cik.isin(A.cik)
    print("righe di fondi tolte:", int(via.sum()))
    u = u[~via].sort_values(["mese", "med"], ascending=[True, False]).drop_duplicates(["mese", "cik"])
    return u.groupby("mese").head(1500)[["mese", "col", "simbolo", "cik"]].reset_index(drop=True)


def main():
    D.mkdir(exist_ok=True); K = calendario(); n = len(K)
    A = pd.read_parquet(DATI / "p334" / "annunci.parquet", columns=["cik", "acc", "ny"]).sort_values(["cik", "ny"])
    A["ny"] = A.ny.dt.tz_localize(None); A = A[(A.ny < "2025-01-01") & ~A.cik.between(1068125, 1068128)].reset_index(drop=True)
    b = prezzi(K); U = universo(b, A); cols = sorted(set(U.col)); b = b[b.col.isin(cols)]
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(K) for k in ("o_a", "c_a", "c_r")}
    # giorni in cui Alpaca corregge nel verso sbagliato: correggi() colonna per colonna, col simbolo della serie
    R = pd.read_csv(ELENCO, keep_default_na=False); nome = b.groupby("col").simbolo.first(); fatte = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g in K:
            for c in nome.index[nome == s]:
                if T["c_r"].at[g, c] > 0: fatte[c] = s
    import contextlib, io
    for c, s in fatte.items():
        with contextlib.redirect_stdout(io.StringIO()):
            cc, oo = correggi(T["c_a"][[c]].rename(columns={c: s}), T["o_a"][[c]].rename(columns={c: s}))
        T["c_a"][c] = cc[s]; T["o_a"][c] = oo[s]
    print("serie con correzioni:", len(fatte)); controlla_serie(T["c_a"])
    C = T["c_a"][cols]; Cf = C.ffill(limit=5).to_numpy(float); ha = C.notna().to_numpy()
    primo = ha.argmax(axis=0); ret = np.full(Cf.shape, np.nan)
    ret[252:] = Cf[252:] / Cf[:-252] - 1
    base = C.to_numpy(float)[primo, np.arange(len(cols))]
    for i in range(min(252, int((K.year == 2016).sum()))):
        if K[i].year == 2016:
            ok = (i - primo) >= 126
            ret[i, ok] = Cf[i, ok] / base[ok] - 1
    # rango nell'universo per ogni giorno di segnale
    num = {c: j for j, c in enumerate(cols)}; mesi = U.mese.unique(); M = {m: x for m, x in U.groupby("mese")}
    fine_mese = pd.Series(np.arange(n), index=K.to_period("M")).groupby(level=0).last()
    rango = [dict() for _ in range(n)]
    for i in range(n):
        m = K[i].to_period("M"); m = m if fine_mese[m] == i else m - 1
        if m not in M: continue
        x = M[m]; j = np.array([num[c] for c in x.col]); r = ret[i, j]; ok = ~np.isnan(r)
        j, r, cik = j[ok], r[ok], x.cik.to_numpy()[ok]; o = np.argsort(-r, kind="stable"); tot = len(o)
        rango[i] = {int(cik[k]): (int(j[k]), float(r[k]), pos + 1, tot) for pos, k in enumerate(o)}
    # comunicati: primo di ogni gruppo di 40 giorni
    primi = []
    for cik, x in A.groupby("cik"):
        ult = None
        for t in x.ny:
            if ult is None or (t - ult).days >= 40: primi.append((cik, t)); ult = t
    P1 = pd.DataFrame(primi, columns=["cik", "ny"]); tutti = {c: x.ny.to_numpy() for c, x in A.groupby("cik")}
    casi = []
    # gamba prima dei conti
    P1["R"] = prima_seduta(P1.ny, K, 960)
    # per le R del 2015 serve il giorno di calendario, non l'indice
    r_giorno = np.where(P1.ny < K[0], P1.ny.dt.normalize().where(P1.ny.dt.hour < 16, P1.ny.dt.normalize() + pd.offsets.BDay(1)), K[np.minimum(P1.R.to_numpy(), n - 1)])
    P1["Pg"] = pd.to_datetime(r_giorno) + pd.Timedelta(364, "D")
    corto = set(pd.to_datetime(CORTI))

    def ora_ordine(i, minuti=945):
        return K[i] + pd.Timedelta(minutes=minuti - (180 if K[i] in corto else 0))

    for cik, g in zip(P1.cik, P1.Pg):
        if g > FINE: continue
        p = int(K.searchsorted(g))
        if p - 6 < 0 or p - 5 >= n: continue
        s, e, x = p - 6, p - 5, p - 1
        v = rango[s].get(cik)
        if v is None: continue
        ordine = ora_ordine(e); a = tutti[cik]
        if ((a >= np.datetime64(ordine - pd.Timedelta(45, "D"))) & (a < np.datetime64(ordine))).any(): continue
        dopo = a[a >= np.datetime64(ordine)]; prima = False; usc = x
        if len(dopo):
            r = int(prima_seduta(pd.Series(pd.to_datetime(dopo[:1])), K, 945)[0])
            r = max(r, e + 1)
            if r < x: usc, prima = r, True
        casi.append(("prima", cik, cols[v[0]], s, e, usc, v[1], v[2], v[3], prima))
    # gamba dopo i conti
    P1["Rd"] = prima_seduta(P1.ny, K, 945)
    for cik, t, r in zip(P1.cik, P1.ny, P1.Rd):
        r = int(r)
        if t < K[0] or r < 2 or r >= n: continue
        v = rango[r - 1].get(cik)
        if v is None: continue
        casi.append(("dopo", cik, cols[v[0]], r - 1, r, r + 5, v[1], v[2], v[3], False))
    c = pd.DataFrame(casi, columns=["gamba", "cik", "col", "is_", "ie", "iu", "ret12", "rango", "quanti", "anticipo"]).drop_duplicates(["gamba", "col", "ie"])
    c["simbolo"] = c.col.map(nome)
    c["v5"] = c.rango <= np.round(0.05 * c.quanti); c["v10"] = c.rango <= np.round(0.10 * c.quanti)
    c.to_parquet(D / "casi.parquet", index=False)
    usati = sorted(set(c.col))
    pd.to_pickle({"K": K, "c_a": T["c_a"][usati], "c_r": T["c_r"][usati]}, D / "tavole.pkl")
    print("casi", c.groupby("gamba").size().to_dict(), "| vincenti 5%", c[c.v5].groupby("gamba").size().to_dict(), "| 10%", c[c.v10].groupby("gamba").size().to_dict())
    print("vincenti 5% per anno", c[c.v5].groupby(K[c[c.v5].ie].year).size().to_dict())
    print("universo per mese: min", int(U.groupby("mese").size().min()), "max", int(U.groupby("mese").size().max()), "| con rendimento, mediana", int(np.median([len(x) and next(iter(x.values()))[3] for x in rango if x])))


if __name__ == "__main__":
    main()
