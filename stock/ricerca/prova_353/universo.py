"""Universo e segnale a ogni cambio. Nessun rendimento: solo conteggi e cancellazioni/scambi.
Uso: universo.py [trimestre ...]"""
import contextlib, io, json, sys
import numpy as np
import pandas as pd
from stock.ricerca import rettifiche
from stock.ricerca.serie_complete import attacca_serie

R = "/home/user/agentic_trading_system/stock/ricerca/dati/"
D = R + "p353/"
S = D + "somme/"
FINE = "2024-12-31"
TUTTI = [f"{a}q{q}" for a in range(2015, 2025) for q in range(1, 5) if (a, q) >= (2015, 3) and (a, q) <= (2024, 3)]
NYSE_DIRETTO = "2017q3"     # primo trimestre intero con la NYSE dai flussi diretti (nota dentro il file: da maggio 2017)
NOME_FONDO = (r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco .*(Trust|Income)|Vanguard|\b[23]X\b|"
              r"Leveraged|VelocityShares|Select Sector|Municipal|(Nuveen|BlackRock|Eaton Vance|PIMCO|Gabelli|Calamos).*(Trust|Fund)")


def giorni_borsa():
    d = pd.to_datetime(pd.read_csv(R + "SPY.csv").Date)
    return pd.DatetimeIndex(d[d <= FINE])


def entrata(q, cal):
    a, n = int(q[:4]), int(q[-1])
    m = 3 * n + 2
    inizio = pd.Timestamp(year=a + (m > 12), month=(m - 1) % 12 + 1, day=1)
    return cal[cal >= inizio][0]


def prezzi():
    b = pd.read_parquet(R + "barre_tutte.parquet")
    b["data"] = pd.to_datetime(b["data"])
    b = b[(b.dollari > 0) & (b.data <= FINE) & (b.c_r > 0) & (b.c_a > 0)]
    b = b.sort_values(["col", "data"]).reset_index(drop=True)
    el = pd.read_csv(rettifiche.ELENCO, keep_default_na=False)
    for s in sorted(set(el.simbolo) & set(b.simbolo)):
        for col, x in b[b.simbolo == s].groupby("col"):
            C = pd.DataFrame({s: x.c_a.to_numpy()}, index=pd.DatetimeIndex(x.data))
            O = pd.DataFrame({s: x.o_a.to_numpy()}, index=C.index)
            if not (el[el.simbolo == s].giorno.astype("datetime64[ns]").isin(C.index)).any():
                continue
            with contextlib.redirect_stdout(io.StringIO()):
                C2, O2 = rettifiche.correggi(C, O)
            b.loc[x.index, "c_a"] = C2[s].to_numpy()
            b.loc[x.index, "o_a"] = O2[s].to_numpy()
    return b


def esclusi_di_nome(b):
    n = pd.read_csv(R + "titoli_alpaca.csv", keep_default_na=False)
    fondi = set(n[n.nome.str.contains(NOME_FONDO, case=False, regex=True)].simbolo)
    ultimo = b.groupby("col").agg(simbolo=("simbolo", "first"), data=("data", "max"))
    # il nome e' quello di oggi: vale solo per le serie ancora vive a fine 2024
    return set(ultimo[(ultimo.data >= "2024-12-01") & ultimo.simbolo.isin(fondi)].index)


def un_trimestre(q, b, L, fondi, cal, log):
    p = pd.Period(q.replace("q", "Q"), freq="Q")
    ini, fin = p.start_time.normalize(), p.end_time.normalize()
    e = entrata(q, cal)
    prima = cal[cal < e][-1]
    x = b[(b.data >= ini) & (b.data <= fin)]
    info = dict(trimestre=q, entrata=str(e.date()), serie=int(x.col.nunique()))
    if not len(x):
        info.update(idonei=0, legati=0, trovati=0)
        log.append(info)
        return None
    r = np.log(x.c_a / x.groupby("col").c_a.shift())
    s = x.assign(r=r).groupby("col").agg(simbolo=("simbolo", "first"), n=("data", "size"), prezzo=("c_r", "last"),
                                        dollari=("dollari", "median"), vol=("r", "std"))
    vive = set(b[b.data == prima].col)
    s = s[(s.n >= 40) & (s.prezzo >= 5) & (s.dollari >= 5e6) & s.index.isin(vive)]
    info["con_prezzo_e_scambi"] = len(s)
    prova = s.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((s.simbolo == "IBO") & (p.year <= 2018))
    s = s[~prova & ~s.index.isin(fondi)]
    d = s.reset_index().assign(data=x.data.max())
    s = attacca_serie(d, L=L).set_index("col")
    s = s[s.cik.notna()]
    s = s.sort_values("dollari", ascending=False)
    s = s[~s.cik.duplicated()]
    info["legati"] = len(s)

    g = pd.read_parquet(S + f"giorni_{q}.parquet")
    g = g.dropna(subset=["Date"])
    g["data"] = pd.to_datetime(g.Date.astype("int64").astype(str), format="%Y%m%d")
    M = g.pivot_table(index="data", columns="Ticker", values="vol", aggfunc="sum") * 1000.0
    M = M.where(M > 0)
    M = M.loc[:, M.notna().sum() >= 40]
    y = x[x.col.isin(s.index)]
    V = y.assign(v=y.dollari / y.c_r).pivot(index="data", columns="col", values="v")

    def quota(col, t):
        comune = V[col].notna() & M[t].reindex(V.index).notna()
        return float(M[t].reindex(V.index)[comune].sum() / V[col][comune].sum()) if comune.sum() >= 40 else np.nan

    trovati, fuori_quota = {}, 0
    for col, t in s.simbolo.items():
        if t in M.columns:
            k = quota(col, t)
            if 0.15 <= k <= 1.0:
                trovati[col] = (t, "sigla", k)
            else:
                fuori_quota += 1
    usate = {v[0] for v in trovati.values()} | set(s.simbolo)
    liberi = [t for t in M.columns if t not in usate]
    resto = [c for c in s.index if c not in trovati and s.simbolo[c] not in M.columns]

    def unita(A):
        A = np.nan_to_num(A)
        A = A - A.mean(axis=0)
        n = np.sqrt((A * A).sum(axis=0))
        return A / np.where(n > 0, n, 1)

    if resto and liberi:
        C = unita(V[resto].to_numpy(float)).T @ unita(M[liberi].reindex(V.index).to_numpy(float))
        cand = sorted(((C[i].max(), c, liberi[int(C[i].argmax())]) for i, c in enumerate(resto)), reverse=True)
        prese = set()
        for corr, col, t in cand:
            if corr < 0.95 or t in prese:
                continue
            k = quota(col, t)
            if 0.15 <= k <= 1.0:
                trovati[col] = (t, "volumi", k)
                prese.add(t)
    info["trovati_per_volumi"] = sum(1 for v in trovati.values() if v[1] == "volumi")
    info["saltati_quota_volume"] = fuori_quota

    bb = pd.read_parquet(S + f"borse_{q}.parquet")
    tot = bb.groupby("Ticker")["TradeVol('000)"].sum()
    ny = bb[bb.Exchange.isin(["NYSE", "Amex"])].groupby("Ticker")["TradeVol('000)"].sum().reindex(tot.index).fillna(0) / tot
    fuori = (["Amex"] if True else []) + ([] if q >= NYSE_DIRETTO else ["NYSE"])
    c = bb[~bb.Exchange.isin(fuori)].groupby("Ticker")[["Cancels", "LitTrades"]].sum()
    c = c[(c.Cancels > 0) & (c.LitTrades > 0)]
    u = s.loc[[k for k in s.index if k in trovati and trovati[k][0] in c.index]].copy()
    u["sigla"] = [trovati[k][0] for k in u.index]
    u["come"] = [trovati[k][1] for k in u.index]
    u["quota"] = [trovati[k][2] for k in u.index]
    u["canc"] = c.Cancels.reindex(u.sigla).to_numpy()
    u["lit"] = c.LitTrades.reindex(u.sigla).to_numpy()
    u["qt"] = u.canc / u.lit
    u["nyse"] = (ny.reindex(u.sigla).to_numpy() >= 0.08).astype(int)
    info["trovati"] = len(u)
    info["idonei"] = len(s)
    info["borse"] = sorted(bb.Exchange.unique())
    info["quota_volume_mediana"] = round(float(u.quota.median()), 3) if len(u) else None
    log.append(info)
    u = u.reset_index()
    u["trimestre"] = q
    u["entrata"] = e
    return u[["trimestre", "entrata", "col", "simbolo", "sigla", "come", "cik", "prezzo", "dollari", "vol", "nyse", "canc", "lit", "qt", "quota"]]


if __name__ == "__main__":
    quali = sys.argv[1:] or TUTTI
    cal = giorni_borsa()
    b = prezzi()
    L = pd.read_parquet(R + "legame_tutte.parquet")
    L["da"], L["a"] = pd.to_datetime(L.da), pd.to_datetime(L.a)
    fondi = esclusi_di_nome(b)
    log, tutti = [], []
    for q in quali:
        u = un_trimestre(q, b, L, fondi, cal, log)
        if u is not None:
            tutti.append(u)
    pd.concat(tutti).to_parquet(D + "universo.parquet", index=False)
    json.dump(log, open(D + "conteggi.json", "w"), indent=1)
    for i in log:
        print(i["trimestre"], i["entrata"], "pr", i.get("con_prezzo_e_scambi"), "leg", i.get("legati"), "trov", i.get("trovati"),
              "volumi", i.get("trovati_per_volumi"), "quota", i.get("saltati_quota_volume"), i.get("quota_volume_mediana"))
