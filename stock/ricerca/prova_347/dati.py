"""Prova 347: moduli 3/4/5 -> coppie madre-figlia -> giorni validi e segnali 2016-2024. Nessun rendimento di strategia.
Riusa il codice del conteggio (`dati/p347/tmp/conta.py`) e le letture di `AMBIGUITA.md`. Uso: python3 -m stock.ricerca.prova_347.dati moduli | giorni"""
import contextlib, glob, io, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
P = DATI / "p347"
PROVA = {"CBX", "IGZ", "ZBZX"}                                                    # titoli di prova della borsa (e IBO fino al 2018)


def tsv(z, nome, col):
    with z.open(nome) as f:
        return pd.read_csv(f, sep="\t", usecols=col, dtype=str, on_bad_lines="warn")


def legame():
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    L = L[L.cik.notna()].copy()
    L["cik"] = L.cik.astype(float).astype(int)
    return L[~L.simbolo.isin(PROVA)]


def moduli():
    quotate = set(legame().cik)
    righe = []
    for f in sorted(glob.glob(str(P / "form345" / "*.zip"))):
        z = zipfile.ZipFile(f)
        s = tsv(z, "SUBMISSION.tsv", ["ACCESSION_NUMBER", "FILING_DATE", "ISSUERCIK", "ISSUERTRADINGSYMBOL", "ISSUERNAME"])
        o = tsv(z, "REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNERNAME", "RPTOWNER_RELATIONSHIP"])
        o = o[o.RPTOWNER_RELATIONSHIP.str.contains("TenPercent", na=False)].copy()
        o["madre"] = o.RPTOWNERCIK.astype(int)
        m = s.merge(o[o.madre.isin(quotate)], on="ACCESSION_NUMBER")
        m = m[(m.ISSUERCIK.astype(int) != m.madre) & m.ISSUERCIK.astype(int).isin(quotate)]
        acc = set(m.ACCESSION_NUMBER)
        q = []
        for n, sk in (("NONDERIV_TRANS.tsv", "NONDERIV_TRANS_SK"), ("NONDERIV_HOLDING.tsv", "NONDERIV_HOLDING_SK")):
            t = tsv(z, n, ["ACCESSION_NUMBER", sk, "SECURITY_TITLE", "DIRECT_INDIRECT_OWNERSHIP", "SHRS_OWND_FOLWNG_TRANS"])
            t = t[t.ACCESSION_NUMBER.isin(acc)].copy()
            t["sk"] = pd.to_numeric(t[sk], errors="coerce")
            q.append(t.drop(columns=sk))
        q = pd.concat(q)
        q["quote"] = pd.to_numeric(q.SHRS_OWND_FOLWNG_TRANS, errors="coerce")
        q = q.sort_values("sk").drop_duplicates(["ACCESSION_NUMBER", "SECURITY_TITLE", "DIRECT_INDIRECT_OWNERSHIP"], keep="last")
        u = tsv(z, "NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_SHARES", "TRANS_ACQUIRED_DISP_CD", "SHRS_OWND_FOLWNG_TRANS"])
        u = u[u.ACCESSION_NUMBER.isin(acc)].copy()
        u["n"] = pd.to_numeric(u.TRANS_SHARES, errors="coerce")
        u["dopo"] = pd.to_numeric(u.SHRS_OWND_FOLWNG_TRANS, errors="coerce")
        massimo = u.groupby("ACCESSION_NUMBER").dopo.max()
        usc = u[(u.TRANS_ACQUIRED_DISP_CD == "D") & (u.dopo == 0)]
        usc = usc[usc.n >= 0.9 * usc.ACCESSION_NUMBER.map(massimo)]
        q.loc[q.ACCESSION_NUMBER.isin(set(usc.ACCESSION_NUMBER)), "quote"] = 0
        m = m.merge(q.groupby("ACCESSION_NUMBER").quote.max().reset_index(), on="ACCESSION_NUMBER")
        righe.append(m)
        print(Path(f).stem, len(m), flush=True) if f.endswith("q4.zip") else None
    m = pd.concat(righe)
    m["figlia"] = m.ISSUERCIK.astype(int)
    m = m[m.quote >= 0].copy()
    m["giorno"] = pd.to_datetime(m.FILING_DATE, format="%d-%b-%Y")
    m = m.sort_values("ACCESSION_NUMBER").groupby(["madre", "figlia", "giorno"]).agg(quote=("quote", "last"), nm=("RPTOWNERNAME", "first"), nf=("ISSUERNAME", "first")).reset_index()
    m.to_parquet(P / "moduli.parquet", index=False)
    print("righe", len(m), "coppie", len(m[["madre", "figlia"]].drop_duplicates()))


def barre(cols):
    """Barre di barre_tutte per le serie date, con le rettifiche (o_a e c_a)."""
    B = pd.read_parquet(DATI / "barre_tutte.parquet", filters=[("col", "in", list(cols))])
    B["data"] = pd.to_datetime(B.data)
    R = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/rettifiche_sbagliate.csv")
    rotte = set(R.simbolo)
    out = []
    for col, g in B.groupby("col", sort=False):
        s = g.simbolo.iloc[0]
        if s in rotte:
            g = g.sort_values("data").set_index("data")
            with contextlib.redirect_stdout(io.StringIO()):
                C, O = correggi(g[["c_a"]].rename(columns={"c_a": s}), g[["o_a"]].rename(columns={"o_a": s}))
            g = g.assign(c_a=C[s], o_a=O[s]).reset_index()
        out.append(g)
    return pd.concat(out).sort_values(["col", "data"])


def spy():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2015-12-01") & (s.index <= "2024-12-31")]


def giorni():
    m = pd.read_parquet(P / "moduli.parquet")
    L = legame()
    Lx = L[L.cik.isin(set(m.madre) | set(m.figlia))]
    B = barre(Lx.col.unique())
    B = B[~((B.simbolo == "IBO") & (B.data < "2019-01-01"))]
    v = B.merge(Lx[["col", "cik", "da", "a"]], on="col")
    v = v[(v.data >= pd.to_datetime(v.da)) & (v.data <= pd.to_datetime(v.a))].drop_duplicates(["cik", "col", "data"]).sort_values(["col", "cik", "data"])
    v["med"] = v.groupby(["cik", "col"]).dollari.transform(lambda x: x.rolling(20).median())
    princ = v.sort_values(["med", "dollari"], ascending=False, na_position="last").drop_duplicates(["cik", "data"])[["cik", "data", "col"]]
    px = {k: g.set_index("data") for k, g in v.groupby(["cik", "col"])}
    serie = {}
    for c, k in px:
        serie.setdefault(c, []).append(k)
    princ = {c: g.set_index("data").col for c, g in princ.groupby("cik")}
    S = spy()["Adj Close"]
    A = pd.read_parquet(DATI / "azioni_frontespizio.parquet")
    A["dep"] = pd.to_datetime(A.depositato).astype("datetime64[ns]")
    A = A[(A.azioni > 1e6) & A.dep.notna()].sort_values("dep")
    az = {c: g for c, g in A.groupby("cik")}
    m["giorno"] = m.giorno.astype("datetime64[ns]")
    out, nomi = [], []
    for (ma, fi), g in m.groupby(["madre", "figlia"]):
        if ma not in serie or fi not in serie or ma not in az:
            continue
        g = g.sort_values("giorno")
        for cm in serie[ma]:
            for cf in serie[fi]:
                if cm == cf:
                    continue
                d = px[(ma, cm)][["c_a", "c_r", "dollari"]].join(px[(fi, cf)][["c_a", "c_r", "dollari"]], rsuffix="_f", how="inner")
                if len(d) < 66:
                    continue
                giorni = pd.DataFrame({"data": d.index.astype("datetime64[ns]")})
                k = pd.merge_asof(giorni, g[["giorno", "quote"]], left_on="data", right_on="giorno", allow_exact_matches=False)
                n = pd.merge_asof(giorni, az[ma][["dep", "azioni"]], left_on="data", right_on="dep", allow_exact_matches=False)
                eta = (k.data - k.giorno).dt.days
                w = pd.Series(k.quote.values * d.c_r_f.values / (n.azioni.values * d.c_r.values), index=d.index)
                ok = (pd.Series((eta <= 730).values, index=d.index) & (w >= 0.20) & (w <= 3) & (d.c_r >= 5) & (d.c_r_f >= 5)
                      & (d.dollari.rolling(20).median() >= 1e6) & (d.dollari_f.rolling(20).median() >= 1e6))
                if not ok.any():
                    continue
                wc = w.clip(upper=1)
                s = S.reindex(d.index)
                e1 = d.c_a.pct_change() - (wc * d.c_a_f.pct_change() + (1 - wc) * s.pct_change())
                e5 = d.c_a.pct_change(5) - (wc * d.c_a_f.pct_change(5) + (1 - wc) * s.pct_change(5))
                z = e5 / (e1.rolling(60).std().shift(5) * np.sqrt(5))
                sel = ok & z.notna() & (princ[ma].reindex(d.index) == cm) & (princ[fi].reindex(d.index) == cf)
                if sel.any():
                    out.append(pd.DataFrame(dict(data=d.index[sel], madre=ma, figlia=fi, cm=cm, cf=cf, w=w[sel].values, e5=e5[sel].values, z=z[sel].values)))
                    nomi.append((ma, fi, g.nm.iloc[-1], g.nf.iloc[-1]))
    o = pd.concat(out).sort_values(["madre", "figlia", "data"]).drop_duplicates(["madre", "figlia", "data"])
    o.to_parquet(P / "giorni.parquet", index=False)
    pd.DataFrame(nomi, columns=["madre", "figlia", "nm", "nf"]).drop_duplicates(["madre", "figlia"]).to_csv(P / "nomi.csv", index=False)
    seg = o[(o.z.abs() >= 2) & (o.e5.abs() >= 0.03)]
    print("giorni validi", len(o), "coppie", len(o[["madre", "figlia"]].drop_duplicates()), "segnali grezzi", len(seg), "coppie con segnali", len(seg[["madre", "figlia"]].drop_duplicates()))


if __name__ == "__main__":
    {"moduli": moduli, "giorni": giorni}[sys.argv[1]]()
