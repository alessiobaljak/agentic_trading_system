"""Prova 284: universo, comunicati, S e soglia. Nessun rendimento. Uso: python3 -m stock.ricerca.prova_284.prepara"""
import re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as SC

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_284")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p284"
NY = "America/New_York"
FINE = pd.Timestamp("2024-12-31")
INIZIO = pd.Timestamp("2016-01-04")
G45 = pd.Timedelta(45, "D")


def calendario():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= INIZIO) & (s.Date <= FINE)])


def fondi(B):
    """Società che non depositano bilanci, settori dei fondi, nomi da fondo."""
    sic = {}
    for f in sorted((DATI / "conti").glob("*.parquet")):
        d = pd.read_parquet(f, columns=["cik", "sic"]).drop_duplicates("cik")
        sic.update(dict(zip(d.cik, d.sic)))
    no_sic = {c for c, s in sic.items() if str(s) in ("6221", "6722", "6726")}
    n = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
    nomi = set(n.simbolo[n.nome.str.contains(r"\bETF\b|\bETN\b|iShares|ProShares|Direxion|SPDR", regex=True, flags=re.I)])
    return set(sic), no_sic, nomi


def universo(B, cal):
    """Per ogni seduta: le 1.000 più scambiate fra le ammesse. Restituisce (data, col, cik, c_r, med, posto)."""
    V = B.pivot(index="data", columns="col", values="dollari").reindex(cal).astype("float32")
    n = V.notna().rolling(63, min_periods=1).sum()
    M = V.rolling(63, min_periods=5).median()
    primo_trim = pd.Series(cal < pd.Timestamp("2016-04-01"), index=cal)
    M = M.where((n >= 40) | pd.DataFrame(np.repeat(primo_trim.to_numpy()[:, None], V.shape[1], 1), index=cal, columns=V.columns))
    del V, n
    m = M.stack().rename("med").reset_index()
    m.columns = ["data", "col", "med"]
    del M
    m = B[["data", "col", "simbolo", "c_r"]].merge(m, on=["data", "col"])
    m = m[m.c_r >= 5]
    m = SC.attacca_serie(m.reset_index(drop=True))
    m = m[m.cik.notna()]
    soc, no_sic, nomi = fondi(B)
    fuori = (~m.cik.isin(soc)) | m.cik.isin(no_sic) | m.simbolo.isin(nomi)
    e = m[fuori].drop_duplicates(["col", "cik"])[["col", "simbolo", "cik"]]
    e.to_csv(QUI / "fondi_esclusi.csv", index=False)
    m = m[~fuori].sort_values(["data", "med"], ascending=[True, False])
    m = m.drop_duplicates(["data", "cik"])
    m["posto"] = m.groupby("data").cumcount() + 1
    return m[m.posto <= 1000].reset_index(drop=True)


def comunicati(U, cal):
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet")
    d = d[(d.form == "8-K") & d["items"].str.split(",").map(lambda x: "2.02" in x)]
    d = d.sort_values(["cik", "utc"]).reset_index(drop=True)
    gap = d.groupby("cik").utc.diff()
    d = d[gap.isna() | (gap >= pd.Timedelta(60, "D"))].copy()
    ny = d.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)
    d["ora_ny"] = ny
    d["giorno"] = ny.dt.normalize()
    d = d[(d.giorno > INIZIO) & (d.giorno <= FINE)]
    prima = ((d.ora_ny - d.giorno) < pd.Timedelta("09:30:00"))
    i = cal.searchsorted(d.giorno.to_numpy(), side="left")
    seduta = (i < len(cal)) & (cal[np.minimum(i, len(cal) - 1)] == d.giorno.to_numpy())
    j = np.where(seduta & ~prima.to_numpy(), i + 1, i)
    d["i_r0"] = j
    d["i_prima"] = i - 1
    d = d[(d.i_r0 < len(cal)) & (d.i_prima >= 0)].copy()
    d["r0"] = cal[d.i_r0]
    d["prima"] = cal[d.i_prima]
    u = U.rename(columns={"data": "prima"})[["prima", "cik", "col", "simbolo", "c_r", "med", "posto"]].copy()
    u["cik"] = u.cik.astype("int64")
    return d[["cik", "acc", "ora_ny", "giorno", "prima", "r0"]].merge(u, on=["prima", "cik"]).sort_values(["giorno", "cik"]).reset_index(drop=True)


def leggi(cartella, voci, colonne=("cik", "tag", "ddate", "qtrs", "uom", "value", "filed", "accettato", "form", "adsh")):
    R = [pd.read_parquet(f, columns=list(colonne), filters=[("tag", "in", voci)]) for f in sorted((DATI / cartella).glob("*.parquet"))]
    d = pd.concat(R, ignore_index=True)
    d["dd"] = pd.to_datetime(d.ddate.astype(str), format="%Y%m%d", errors="coerce")
    d["fil"] = pd.to_datetime(d.filed.astype(str), format="%Y%m%d", errors="coerce")
    d["qtrs"] = d.qtrs.astype("float").fillna(-1).astype(int)
    return d.dropna(subset=["dd", "fil"])


def ttm(x, giorno):
    """x: righe della società depositate prima del giorno. Restituisce (valore, dettaglio) o None."""
    x = x.sort_values(["fil", "accettato"]).drop_duplicates(["dd", "qtrs"], keep="last")
    a = x[x.qtrs == 4]
    if a.empty: return None
    a = a.loc[a.dd.idxmax()]
    if a.dd < giorno - pd.DateOffset(months=15): return None
    anno = dict(valore=float(a.value), anno=float(a.value), anno_fine=a.dd, prog=np.nan, prog_prima=np.nan, trim=0, modo="anno")
    y = x[x.qtrs.isin([1, 2, 3]) & (x.dd > a.dd + G45)]
    if len(y):
        mesi = ((y.dd - a.dd).dt.days / 30.44).to_numpy()
        y = y[np.abs(mesi - 3 * y.qtrs.to_numpy()) <= 1.5]
    if y.empty: return anno
    y = y.sort_values(["dd", "qtrs"]).iloc[-1]
    z = x[(x.qtrs == y.qtrs) & ((x.dd - (y.dd - pd.DateOffset(years=1))).abs() <= G45)]
    if z.empty: return anno
    z = z.sort_values("dd").iloc[-1]
    return dict(valore=float(a.value + y.value - z.value), anno=float(a.value), anno_fine=a.dd, prog=float(y.value), prog_prima=float(z.value), trim=int(y.qtrs), modo="quattro trimestri")


def segnale(C):
    ciks = set(C.cik)
    sbc = leggi("conti_voci", ["ShareBasedCompensation"])
    sbc = sbc[(sbc.uom == "USD") & sbc.cik.isin(ciks)]
    az = leggi("conti", ["CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"])
    az = az[(az.uom == "shares") & az.cik.isin(ciks)]
    wa = {k: v for k, v in az[az.tag == "WeightedAverageNumberOfSharesOutstandingBasic"].groupby("cik")}
    cs = {k: v for k, v in az[(az.tag != "WeightedAverageNumberOfSharesOutstandingBasic") & (az.qtrs == 0)].groupby("cik")}
    fr = pd.read_parquet(DATI / "azioni_frontespizio.parquet")
    fr["data"] = pd.to_datetime(fr.data)
    dep = pd.to_datetime(fr.depositato)
    fr["noto"] = dep.dt.normalize().fillna(fr.data + pd.Timedelta(75, "D"))
    fr = {k: v for k, v in fr[fr.cik.isin(ciks)].groupby("cik")}
    sb = {k: v for k, v in sbc.groupby("cik")}
    R = []
    for r in C.itertuples():
        g = r.giorno
        o = dict(stato="", sbc=np.nan, azioni=np.nan, media_pesata=np.nan, fonte="", S=np.nan)
        x = sb.get(r.cik)
        t = None if x is None else (ttm(x[x.fil < g], g) if (x.fil < g).any() else None)
        if t is None:
            o["stato"] = "senza spesa in azioni"; R.append(o); continue
        o.update(t); o["sbc"] = o.pop("valore")
        vecchio = g - pd.DateOffset(months=15)
        f = fr.get(r.cik)
        if f is not None:
            f = f[(f.noto < g) & (f.data >= vecchio)]
            if len(f):
                f = f.sort_values(["data", "noto"]).iloc[-1]
                o.update(azioni=float(f.azioni), fonte="frontespizio", azioni_data=f.data)
        if not o["fonte"]:
            f = cs.get(r.cik)
            if f is not None:
                f = f[(f.fil < g) & (f.dd >= vecchio)]
                if len(f):
                    f = f.sort_values(["dd", "fil"]).iloc[-1]
                    o.update(azioni=float(f.value), fonte="stato patrimoniale", azioni_data=f.dd)
        if not o["fonte"]:
            o["stato"] = "senza numero di azioni"; R.append(o); continue
        w = wa.get(r.cik)
        if w is not None:
            w = w[w.fil < g]
            if len(w):
                w = w[w.fil == w.fil.max()].sort_values(["dd", "qtrs"], ascending=[False, True])
                o["media_pesata"] = float(w.value.iloc[0])
        n, m = o["azioni"], o["media_pesata"]
        if n < 1e6 or (m == m and m < 1e6):
            o["stato"] = "sotto 1 milione"
        elif m == m and max(n / m, m / n) > 2:
            o["stato"] = "distano oltre 2 volte"
        else:
            o["S"] = o["sbc"] / (n * r.c_r)
            if o["S"] > 1: o["stato"] = "S sopra 100%"; o["S"] = np.nan
        R.append(o)
    return pd.concat([C, pd.DataFrame(R)], axis=1)


def soglia(C):
    C["trim"] = C.giorno.dt.to_period("Q")
    v = C[C.S.notna()].groupby("trim").S
    q8, q2 = v.quantile(0.8), v.quantile(0.2)
    C["soglia"] = C.trim.map(lambda t: q8.get(t - 1, np.nan))
    C["soglia_bassa"] = C.trim.map(lambda t: q2.get(t - 1, np.nan))
    C["alto"] = C.S.notna() & (C.S > C.soglia)
    C["trim"] = C.trim.astype(str)
    return C


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    cal = calendario()
    B = SC.barre(["col", "simbolo", "data", "c_r", "dollari"])
    B = B[(B.dollari > 0) & (B.data <= FINE)].reset_index(drop=True)
    U = universo(B, cal)
    del B
    U[["data", "col", "cik", "posto", "med"]].to_parquet(D / "universo.parquet", index=False)
    C = comunicati(U, cal)
    C = soglia(segnale(C))
    C.to_parquet(D / "comunicati.parquet", index=False)
    a = C.groupby(C.giorno.dt.year).agg(comunicati=("cik", "size"), con_S=("S", "count"), quinto_alto=("alto", "sum"))
    a["universo_medio"] = U.groupby(U.data.dt.year).size() / U.groupby(U.data.dt.year).data.nunique()
    a.to_csv(QUI / "conti_per_anno.csv")
    print(a.round(0).to_string())
    print(C.stato.value_counts().to_dict())
    k = C[C.S.notna()]
    print("con S:", len(k), "senza media pesata:", int(k.media_pesata.isna().sum()), "fonte:", k.fonte.value_counts().to_dict(), "modo:", k.modo.value_counts().to_dict())
