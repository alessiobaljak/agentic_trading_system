"""Prova 287: universo, eventi, volume normalizzato, limiti. Nessun rendimento. Uso: python3 -m stock.ricerca.prova_287.prepara"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as SC

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_287")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p287"
FINE = pd.Timestamp("2024-12-31")


def calendario():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= "2015-01-02") & (s.Date <= FINE)])


def comunicati():
    """Tutti gli 8-K 2.02 con ora di New York, e la colonna `tenuto` (non doppione entro 60 giorni dal tenuto prima)."""
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet", columns=["cik", "form", "items", "acc", "utc"])
    d = d[(d.form == "8-K") & d["items"].str.contains("2.02", regex=False) & (d.utc >= "2014-06-01")]
    d = d[d["items"].str.split(",").map(lambda x: "2.02" in x)].sort_values(["cik", "utc"]).reset_index(drop=True)
    d["ny"] = d.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    d = d[d.ny < FINE + pd.Timedelta(1, "D")].reset_index(drop=True)
    tenuto, ultimo, cik = [], None, None
    for c, t in zip(d.cik, d.ny):
        ok = c != cik or (t - ultimo).days >= 60
        if ok: cik, ultimo = c, t
        tenuto.append(ok)
    d["tenuto"] = tenuto
    return d[["cik", "acc", "ny", "tenuto"]]


def volumi(B, cal):
    """Azioni scambiate per col (giorni x col), corrette per i soli frazionamenti dell'elenco di Alpaca."""
    V = B.pivot(index="data", columns="col", values="azioni").reindex(cal)
    R = B.pivot(index="data", columns="col", values="c_r").reindex(cal)
    j = json.loads((DATI / "p285" / "splits_tutti.json").read_text())
    nome = B.groupby("col").simbolo.first()
    per_sim = {}
    for c, s in nome.items():
        per_sim.setdefault(s, []).append(c)
    applicati, saltati, fatti = [], 0, set()
    for L in j.values():
        for x in L:
            g, m = pd.Timestamp(x["ex_date"]), x["new_rate"] / x["old_rate"]
            for c in per_sim.get(x["symbol"], []):
                if (c, g) in fatti or g not in cal: continue
                i = cal.get_loc(g)
                prima = R[c].iloc[max(0, i - 10):i].dropna(); dopo = R[c].iloc[i:i + 5].dropna()
                if prima.empty or dopo.empty: continue
                salto = np.log(prima.iloc[-1] / dopo.iloc[0])
                if abs(salto - np.log(m)) > min(np.log(1.35), max(0.6 * abs(np.log(m)), 0.08)):
                    saltati += 1; continue
                V.iloc[:i, V.columns.get_loc(c)] *= m
                fatti.add((c, g)); applicati.append((c, g, m))
    pd.DataFrame(applicati, columns=["col", "g", "molt"]).to_parquet(D / "frazionamenti_applicati.parquet", index=False)
    print("frazionamenti applicati", len(applicati), "non confermati dal prezzo", saltati)
    return V


def universo(B, cal):
    """A fine mese le 1.500 ammesse più scambiate. Restituisce (mese in cui vale, col, cik, posto)."""
    V = B.pivot(index="data", columns="col", values="dollari").reindex(cal).astype("float32")
    n = V.notna().rolling(63, min_periods=1).sum()
    M = V.rolling(63, min_periods=40).median().where(n >= 40)
    fine = pd.Series(cal, index=cal).groupby(cal.to_period("M")).last()
    fine = fine[fine >= "2016-03-01"]
    m = M.loc[fine.to_numpy()].stack().rename("med").reset_index()
    m.columns = ["data", "col", "med"]
    m = m.merge(B[["data", "col", "simbolo", "c_r"]], on=["data", "col"])
    m = m[m.c_r > 5]
    m = SC.attacca_serie(m.reset_index(drop=True))
    m = m[m.cik.notna()].copy()
    m["cik"] = m.cik.astype("int64")
    sic = pd.read_csv(DATI / "p184" / "settori.csv").set_index("cik").sic
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = m.simbolo.map(nomi).fillna("").str.contains(r"\bETF\b|\bETN\b|iShares|ProShares|Direxion|SPDR|Acquisition Corp|Acquisition Co\b", regex=True, flags=re.I)
    fondo |= m.cik.map(sic).isin([6221, 6722, 6726, 6770])
    m = m[~fondo].sort_values(["data", "med"], ascending=[True, False]).drop_duplicates(["data", "cik"])
    m["posto"] = m.groupby("data").cumcount() + 1
    m = m[m.posto <= 1500]
    m["mese"] = m.data.dt.to_period("M") + 1
    return m[["mese", "col", "cik", "simbolo", "posto"]].reset_index(drop=True)


def eventi(C, cal, V, B):
    """Un evento per ogni comunicato tenuto e per ogni serie della società: T, volume, salto, reazione."""
    K = C[C.tenuto].copy()
    K["T"] = K.ny.dt.normalize() + pd.Timedelta(364, "D")
    K = K[K["T"] <= FINE]
    K["iT"] = cal.searchsorted(K["T"].to_numpy())
    K["T"] = cal[K.iT]
    K = K[K["T"] >= "2016-03-01"]
    L = pd.read_parquet(DATI / "legame_serie.parquet")[["col", "cik", "da", "a"]]
    L["cik"] = L.cik.astype("int64")
    E = K[["cik", "T", "iT"]].merge(L, on="cik")
    E = E[(E["T"] >= E.da) & (E["T"] <= E.a + pd.Timedelta(10, "D"))].drop(columns=["da", "a"]).drop_duplicates(["cik", "col", "T"])
    E = E[E.col.isin(V.columns)].reset_index(drop=True)
    X = V.to_numpy(float); ix = {c: k for k, c in enumerate(V.columns)}
    tutti = {c: x.ny.to_numpy() for c, x in C.groupby("cik")}
    sed = cal.to_numpy()
    ultimo = B.groupby("col").data.max()
    R = []
    for r in E.itertuples():
        i, k = r.iT, ix[r.col]
        o = dict(w=np.nan, uscito=False, ireaz=-1, iesce=-1, scarto=np.nan, n_base=0, n_sett=0)
        if i - 71 >= 0:
            base = X[i - 71:i - 8, k]; sett = X[i - 8:i - 3, k]
            o["n_base"] = int((~np.isnan(base)).sum()); o["n_sett"] = int((~np.isnan(sett)).sum())
            if o["n_base"] >= 50 and o["n_sett"] == 5:
                o["w"] = float(sett.mean() / np.nanmedian(base))
        t = tutti[r.cik]
        T = sed[i]
        entra = sed[i - 3] + np.timedelta64(16, "h")
        da = T - np.timedelta64(45, "D")
        o["uscito"] = bool(((t >= da) & (t < entra)).any())
        dopo = t[t >= entra]
        if len(dopo):
            a = dopo[0]; g = a.astype("datetime64[D]").astype("datetime64[ns]")
            j = int(np.searchsorted(sed, g))
            if j < len(sed) and sed[j] == g and a - g >= np.timedelta64(16, "h"): j += 1
            if j < len(sed): o["ireaz"] = j
        o["iesce"] = o["ireaz"] if 0 <= o["ireaz"] <= i + 10 else min(i + 10, len(sed) - 1)
        vicino = t[(t >= da) & (t < T + np.timedelta64(46, "D"))]
        if len(vicino):
            o["scarto"] = float((vicino[0].astype("datetime64[D]") - T.astype("datetime64[D]")).astype(int))
        R.append(o)
    E = pd.concat([E, pd.DataFrame(R)], axis=1)
    E["ultimo"] = E.col.map(ultimo)
    E["sig"] = sed[E.iT - 4]
    E["esce"] = sed[E.iesce]
    return E


def normalizza(E):
    """z = (w - media dei w degli ultimi 4 eventi validi, almeno 3) / deviazione (mai sotto 0,1). Solo eventi con T precedente."""
    E = E.sort_values(["cik", "iT", "col"]).reset_index(drop=True)
    E["valido"] = E.w.notna() & ~E.uscito
    z, media, dev, quanti, ult = (np.full(len(E), np.nan) for _ in range(5))
    storia, cik = [], None
    for n, r in enumerate(E.itertuples()):
        if r.cik != cik: cik, storia = r.cik, []
        P = [(i, w) for i, w in storia if i < r.iT - 20][-4:]
        if r.valido and len(P) >= 3:
            v = np.array([w for _, w in P])
            media[n], dev[n], quanti[n], ult[n] = v.mean(), max(v.std(ddof=1), 0.1), len(v), P[-1][0]
            z[n] = (r.w - media[n]) / dev[n]
        if r.valido and (not storia or storia[-1][0] < r.iT - 20): storia.append((r.iT, r.w))
    E["z"], E["media"], E["dev"], E["n_storia"], E["iT_ultimo"] = z, media, dev, quanti, ult
    return E


def limiti(E):
    """E: eventi dell'universo con z. Limiti dagli eventi conclusi con uscita in [sig-90 giorni, sig]."""
    x = E.sort_values("esce")
    fine, z = x.esce.to_numpy(), x.z.to_numpy()
    R = {}
    for s in np.unique(E.sig.to_numpy()):
        a = np.searchsorted(fine, s - np.timedelta64(90, "D"), "left"); b = np.searchsorted(fine, s, "right")
        R[s] = (np.quantile(z[a:b], .2), np.quantile(z[a:b], .8), b - a) if b - a >= 100 else (np.nan, np.nan, b - a)
    q = np.array([R[s] for s in E.sig.to_numpy()])
    E["lim_basso"], E["lim_alto"], E["n_limiti"] = q[:, 0], q[:, 1], q[:, 2].astype(int)
    E["basso"] = E.z <= E.lim_basso
    E["alto"] = E.z >= E.lim_alto
    return E


def main():
    D.mkdir(parents=True, exist_ok=True)
    cal = calendario()
    B = SC.barre(["col", "simbolo", "data", "c_r", "dollari"])
    B = B[(B.dollari > 0) & (B.c_r > 0) & (B.data <= FINE)].reset_index(drop=True)
    B["azioni"] = B.dollari / B.c_r
    U = universo(B, cal)
    U.assign(mese=U.mese.astype(str)).to_parquet(D / "universo.parquet", index=False)
    C = comunicati()
    V = volumi(B, cal)
    E = eventi(C, cal, V, B)
    E = normalizza(E)
    E["mese"] = E.sig.dt.to_period("M")
    E = E.merge(U, on=["mese", "col", "cik"], how="left")
    E["mese"] = E.mese.astype(str)
    E.to_parquet(D / "eventi_tutti.parquet", index=False)
    N = E[E.posto.notna()]
    A = N[(N["T"] <= pd.Timestamp("2024-11-14"))]
    A = A[A.scarto.notna() | (A.ultimo > A["T"] + pd.Timedelta(45, "D"))]
    sbagliati = A.scarto.isna() | (A.scarto.abs() > 10)
    print(f"DATA ATTESA: eventi {len(A)}, sbagliati oltre 10 giorni {sbagliati.mean():.1%} (di cui senza comunicato {A.scarto.isna().mean():.1%}); entro 3: {(A.scarto.abs()<=3).mean():.1%}, entro 5: {(A.scarto.abs()<=5).mean():.1%}")
    print("per anno", A.assign(s=sbagliati).groupby(A["T"].dt.year).s.mean().round(3).to_dict())
    Z = limiti(N[N.z.notna()].copy())
    Z = Z[Z["T"] >= "2017-01-01"]
    Z.to_parquet(D / "eventi.parquet", index=False)
    via = Z.ultimo < pd.Timestamp("2024-12-20")
    a = Z.assign(anno=Z["T"].dt.year, via=via, con_limiti=Z.lim_basso.notna()).groupby("anno").agg(eventi=("cik", "size"), usciti=("via", "sum"), con_limiti=("con_limiti", "sum"), bassi=("basso", "sum"), alti=("alto", "sum"))
    a["universo_eventi_attesi"] = N.groupby(N["T"].dt.year).size()
    a["usciti_nel_basso"] = Z[Z.basso & via].groupby(Z["T"].dt.year).size()
    a["saltati_gia_usciti"] = N.groupby(N["T"].dt.year).uscito.sum()
    a.to_csv(QUI / "eventi_per_anno.csv")
    print(a.to_string())


if __name__ == "__main__":
    main()
