"""Prova 332: primo controllo delle regole (copertura e numero di casi per anno). NESSUN RENDIMENTO: si contano solo i casi.
Il conto dei casi usa due ripieghi non scritti nelle regole (data di stacco al posto della data di pagamento; elenco del 2024 per le società di credito): è solo un'informazione.
Uso: python3 -m stock.ricerca.prova_332.casi"""
import glob, re
import numpy as np, pandas as pd

from stock.ricerca.serie_complete import attacca_serie, pulito
from stock.ricerca.prova_332.dati import D, QUI, R, FINE

DATI = R / "dati"
NOMI = (r"\bETF|\bETN|\bETP\b|\bFunds?\b|iShares|ProShares|Direxion|SPDR|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange|Closed.?End|"
        r"Preferred|Depositary|\bADRs?\b|\bADS\b|\bNotes\b|Debentures|Warrant|\bRights?\b|When.?Issued")
SOCI = r"\bL\.\s?P\b|\bL P\b|\bLP\b|\bLIMITED PARTNERSHIP\b"


def calendario():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-04") & (s.Date <= FINE)])


def barre():
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
    b = b[b.data <= FINE]
    prova = b.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((b.simbolo == "IBO") & (b.data.dt.year <= 2018))
    return b[~prova]


def lega(b, K):
    """CUSIP della SEC -> serie, col prezzo del giorno prima scritto nel file (metodo di prova_280/lega.py, su barre_tutte)."""
    dopo = pd.Series(K[1:], index=K[:-1])
    x = b[["col", "simbolo", "data", "c_r"]].copy(); x["g"] = x.data.map(dopo); x = x.dropna(subset=["g"])
    x["sim"] = x.simbolo.map({s: pulito(s) for s in x.simbolo.unique()}); x["cent"] = (x.c_r * 100).round().astype("int32")
    x = x[["col", "sim", "g", "c_r", "cent"]]
    F = glob.glob(str(DATI / "p280" / "c_*.parquet")) + glob.glob(str(D / "c_*.parquet"))
    c = pd.concat([pd.read_parquet(f) for f in F], ignore_index=True)
    c = c[c.g.isin(K) & (c.p > 0)].drop_duplicates(["cusip", "sim", "g"]).reset_index(drop=True)
    c["cent"] = (c.p * 100).round().astype("int32"); c["i"] = np.arange(len(c), dtype="int32")
    S, Q = [], []
    for a in range(2016, 2025):
        ca, xa = c[c.g.dt.year == a], x[x.g.dt.year == a]
        s = ca.merge(xa[["col", "sim", "g", "c_r"]], on=["sim", "g"])
        S.append(s[(s.c_r / s.p - 1).abs() <= 0.005][["cusip", "col"]].drop_duplicates())
        Q.append(ca[ca.p >= 3][["cusip", "g", "cent", "i"]].merge(xa[["col", "g", "cent"]], on=["g", "cent"]).groupby(["cusip", "col"]).size().rename("n").reset_index())
    s = pd.concat(S).drop_duplicates(); s["stesso"] = True
    t = pd.concat(Q).groupby(["cusip", "col"]).n.sum(); t = t[t >= 5].reset_index()[["cusip", "col"]]; t["stesso"] = False
    cand = pd.concat([s, t]).drop_duplicates(["cusip", "col"], keep="first")
    y = cand.merge(c[["cusip", "g", "p"]], on="cusip").merge(x[["col", "g", "c_r"]], on=["col", "g"])
    y["ok"] = (y.c_r / y.p - 1).abs() <= 0.005
    r = y.groupby(["cusip", "col", "stesso"]).ok.agg(["sum", "size"]).reset_index(); r["q"] = r["sum"] / r["size"]
    r = r[(r.stesso & (r.q >= 0.5)) | ((r["sum"] >= 5) & (r.q >= 0.9))]
    r.to_parquet(D / "legame_cusip.parquet", index=False)
    return r


def universo(b, K):
    """Coppie (giorno di decisione, serie) delle azioni ordinarie americane con prezzo e scambi minimi."""
    P = b.pivot(index="data", columns="col", values="c_r").reindex(K).astype("float32")
    V = b.pivot(index="data", columns="col", values="dollari").reindex(K)
    med = V.rolling(20, min_periods=10).median()
    ok = (P >= 5) & (med >= 1e6)
    u = ok.stack(); u = u[u].index.to_frame(index=False); u.columns = ["data", "col"]
    u = attacca_serie(u, L=pd.read_parquet(DATI / "legame_tutte.parquet"))
    u = u[u.cik.notna()].copy(); u["cik"] = u.cik.astype("int64"); u["data"] = u.data.astype("datetime64[ns]")
    S = pd.concat([pd.read_parquet(f, columns=["cik", "name", "sic", "filed"]) for f in sorted(glob.glob(str(DATI / "p250" / "sub_*.parquet")))])
    S["cik"] = S.cik.astype("int64"); S["filed"] = pd.to_datetime(S.filed.astype(str), format="%Y%m%d").astype("datetime64[ns]")
    S = S.sort_values("filed")
    x = u[["cik", "data"]].assign(_r=np.arange(len(u))).sort_values("data")
    z = pd.merge_asof(x, S, left_on="data", right_on="filed", by="cik", allow_exact_matches=False).sort_values("_r")
    u["depositato"], u["sic"], u["ragione"] = z.filed.to_numpy(), z.sic.to_numpy(), z["name"].fillna("").to_numpy()
    tot = len(u)
    u = u[u.depositato.notna() & ((u.data - u.depositato).dt.days <= 730)]
    americane = len(u)
    nome = b.groupby("col").simbolo.first(); u["simbolo"] = u.col.map(nome)
    titoli = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    bdc = set(pd.read_csv(D / "credito_bdc.csv").cik.astype(int))
    fuori = (u.sic.astype(str).str[:4].isin(["6798", "6792"]) | u.cik.isin(bdc) | u.ragione.str.upper().str.contains(SOCI, regex=True)
             | u.simbolo.map(titoli).fillna("").str.contains(NOMI, case=False, regex=True))
    u = u[~fuori]
    print("coppie con società:", tot, "| con 10-K degli ultimi 2 anni:", americane, "| dopo le esclusioni:", len(u), "| serie", u.col.nunique())
    return u[["data", "col", "cik", "simbolo"]]


def difficolta(u, b, K, legame):
    """Media dei saldi di mancate consegne dell'ultimo file pubblicato / media a 20 sedute delle azioni scambiate."""
    F = glob.glob(str(DATI / "p280" / "a_*.parquet")) + glob.glob(str(D / "a_*.parquet"))
    a = pd.concat([pd.read_parquet(f, columns=["cusip", "sim", "q", "meta", "giorni"]) for f in F], ignore_index=True)
    a = a.merge(legame[["cusip", "col"]].drop_duplicates(), on="cusip")
    a = a.groupby(["meta", "col"], as_index=False).agg(q=("q", "sum"), giorni=("giorni", "first"))
    a["ftd"] = a.q / a.giorni
    def usabile(m):
        inizio = pd.Timestamp(m[:4] + "-" + m[4:6] + "-01") + pd.DateOffset(months=1)
        return inizio if m[-1] == "a" else inizio + pd.Timedelta(15, "D")
    quando = {m: usabile(m) for m in a.meta.unique()}
    V = b.pivot(index="data", columns="col", values="dollari").reindex(K); P = b.pivot(index="data", columns="col", values="c_r").reindex(K)
    az = (V / P).rolling(20, min_periods=10).mean()
    date = pd.Series(sorted(quando.items(), key=lambda z: z[1]))
    d = u.data.unique(); ultimo = {}
    for g in d:
        prima = [m for m, q in date if q <= g]
        ultimo[g] = prima[-1] if prima else None
    u = u.assign(meta=u.data.map(ultimo))
    u = u[u.meta.notna()].merge(a[["meta", "col", "ftd"]], on=["meta", "col"], how="left")
    u["ftd"] = u.ftd.fillna(0.0)
    m = az.stack(); m.index.names = ["data", "col"]
    u["scambiate"] = m.reindex(pd.MultiIndex.from_frame(u[["data", "col"]])).to_numpy()
    u["diff"] = u.ftd / u.scambiate
    u["rango"] = u.groupby("data")["diff"].rank(pct=True)
    return u


def main():
    K = calendario(); b = barre()
    legame = lega(b, K); print("CUSIP legati", legame.cusip.nunique(), "| serie", legame.col.nunique())
    u = difficolta(universo(b, K), b, K, legame)
    u.to_parquet(D / "universo.parquet", index=False)
    c = pd.read_parquet(D / "cedole.parquet")
    c = c[~c.foreign.astype(bool) & ~c.special.astype(bool) & (c.rate > 0)].drop_duplicates(["symbol", "ex_date"])
    cambi = {}
    for r in pd.read_csv(DATI / "p296" / "cambi_simbolo.csv", keep_default_na=False).itertuples():
        cambi.setdefault(r.old_symbol, []).append((pd.Timestamp(r.process_date), r.new_symbol))
    def oggi(s, t):
        for _ in range(6):
            dopo = [(g, n) for g, n in cambi.get(s, []) if g >= t]
            if not dopo: break
            t, s = min(dopo)
        return s
    c = c.assign(oggi=[oggi(s, t) for s, t in zip(c.symbol, c.ex_date)])
    cand = pd.concat([c.assign(simbolo=c.oggi, ordine=0), c.assign(simbolo=c.symbol, ordine=1)])[["symbol", "simbolo", "ex_date", "ordine"]]
    # X-6: sei sedute prima dello stacco
    pos = K.get_indexer(cand.ex_date); cand = cand[pos >= 6].copy(); cand["data"] = K[pos[pos >= 6] - 6].astype("datetime64[ns]")
    z = u.merge(cand, on=["data", "simbolo"]).sort_values(["symbol", "ex_date", "ordine"]).drop_duplicates(["symbol", "ex_date"]).drop_duplicates(["col", "ex_date"])
    # almeno 3 cedole nei 400 giorni prima (qui: data di STACCO, perché la data di pagamento manca)
    z = z.sort_values(["col", "ex_date"])
    storia = {k: g.ex_date.to_numpy() for k, g in z.groupby("col")}
    tutte = {k: g.ex_date.to_numpy() for k, g in c.groupby("oggi")}
    tre = []
    for r in z.itertuples():
        h = tutte.get(r.simbolo, storia[r.col]); t = np.datetime64(r.data)
        tre.append(((h <= t) & (h > t - np.timedelta64(400, "D"))).sum() >= 3)
    y = z[np.array(tre)]
    v1 = y[(y.rango > 0.9) & (y["diff"] > 0)]; v3 = y[(y.rango > 0.8) & (y["diff"] > 0)]
    t = pd.DataFrame(dict(universo_al_giorno=u.groupby([u.data.dt.year, "data"]).size().groupby(level=0).median(),
                          cedole_in_universo=z.groupby(z.data.dt.year).size(), con_3_cedole=y.groupby(y.data.dt.year).size(),
                          casi_V1=v1.groupby(v1.data.dt.year).size(), casi_V3=v3.groupby(v3.data.dt.year).size(),
                          quota_con_mancate_consegne=u.assign(s=u.ftd > 0).groupby(u.data.dt.year).s.mean().round(3)))
    t.to_csv(QUI / "conteggio_casi.csv", index_label="anno")
    print(t.to_string())


if __name__ == "__main__":
    main()
