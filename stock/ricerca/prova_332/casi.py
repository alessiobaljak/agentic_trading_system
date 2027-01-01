"""Prova 332: universo, difficoltà, casi e loro numero per anno (secondo la «Nota della sessione» delle regole). NESSUN RENDIMENTO.
Uso: python3 -m stock.ricerca.prova_332.casi"""
import glob, re
import numpy as np, pandas as pd

import json, time
import requests
from stock.ricerca.serie_complete import attacca_serie, pulito
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_332.dati import D, QUI, R, FINE

DATI = R / "dati"
NOMI = (r"\bETF|\bETN|\bETP\b|\bFunds?\b|iShares|ProShares|Direxion|SPDR|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange|Closed.?End|"
        r"Preferred|Depositary|\bADRs?\b|\bADS\b|\bNotes\b|Debentures|Warrant|\bRights?\b|When.?Issued")
SOCI = r"\bL\.\s?P\b|\bL P\b|\bLP\b|\bLIMITED PARTNERSHIP\b"
# società di credito alle imprese riconoscibili dal nome (oltre all'elenco SEC del 2024)
CREDITO = (r"\bBDC\b|SPECIALTY LENDING|DIRECT LENDING|\bLENDING CORP|APOLLO INVESTMENT|SOLAR SENIOR|MEDLEY CAPITAL|TRIANGLE CAPITAL|AMERICAN CAPITAL,? ?(?:LTD|SENIOR)|"
           r"ALCENTRA CAPITAL|GARRISON CAPITAL|KCAP FINANCIAL|THL CREDIT|TCP CAPITAL|CORPORATE CAPITAL TRUST|FULL CIRCLE CAPITAL|TICC CAPITAL|FIFTH STREET (?:FINANCE|SENIOR)|"
           r"GOLUB CAPITAL|NEW MOUNTAIN FINANCE|MAIN STREET CAPITAL|HERCULES (?:CAPITAL|TECHNOLOGY GROWTH)")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def accomandanti(cik):
    """Come la prova 296 (copiata): vero se i dati dei 10-K hanno voci di capitale degli accomandanti."""
    f = D / "accomandanti.json"
    m = json.loads(f.read_text()) if f.exists() else {}
    if str(cik) not in m:
        time.sleep(2.0)
        r = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", headers=UA, timeout=180)
        if r.status_code == 404: m[str(cik)] = []
        else:
            r.raise_for_status()
            voci = [n for s in r.json().get("facts", {}).values() for n, v in s.items() if "LimitedPartner" in n and any(str(x.get("form", "")).startswith("10-K") for L in v["units"].values() for x in L)]
            m[str(cik)] = voci[:5]
        f.write_text(json.dumps(m))
    return bool(m[str(cik)])


def calendario():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-04") & (s.Date <= FINE)])


def barre():
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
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
    rag = u.ragione.str.upper(); sic = u.sic.astype(str).str[:4]
    immobiliare = sic == "6798"; credito = u.cik.isin(bdc) | rag.str.contains(CREDITO, regex=True)
    lp = rag.str.contains(SOCI, regex=True)
    forse = rag.str.contains(r"\bPARTNERS\b", regex=True) & ~lp & ~rag.str.contains(r"\b(?:INC|CORP|CORPORATION)\b", regex=True) & (u.cik != 1777835)
    si = {c for c in sorted(set(u.cik[forse])) if accomandanti(int(c))}
    altro = (sic == "6792") | lp | (forse & u.cik.isin(si)) | u.simbolo.map(titoli).fillna("").str.contains(NOMI, case=False, regex=True)
    u["gruppo"] = np.where(immobiliare | credito, "immobiliari_credito", "azioni")
    u = u[~altro]
    u[u.gruppo == "immobiliari_credito"].drop_duplicates("col")[["col", "simbolo", "ragione", "sic"]].to_csv(QUI / "immobiliari_e_credito.csv", index=False)
    print("coppie con società:", tot, "| con 10-K degli ultimi 2 anni:", americane, "| azioni:", int((u.gruppo == "azioni").sum()), "| «Partners» con accomandanti", len(si),
          "| serie di credito riconosciute dal solo nome", u[rag.reindex(u.index).str.contains(CREDITO, regex=True) & ~u.cik.isin(bdc)].col.nunique())
    return u[["data", "col", "cik", "simbolo", "gruppo"]]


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
    az_ = u.gruppo == "azioni"
    u["rango"] = u[az_].groupby("data")["diff"].rank(pct=True)
    soglia = u[az_ & (u.rango > 0.9)].groupby("data")["diff"].min()
    u["alta"] = (u["diff"] >= u.data.map(soglia)) & (u["diff"] > 0)          # serve solo al controllo su immobiliari e credito
    # frazionamento fra il periodo del file e la decisione: il rapporto corretto / non corretto cambia di oltre il 10%
    R_ = rapporto(b, K)
    inizio = {m: pd.Timestamp(m[:4] + "-" + m[4:6] + ("-01" if m[-1] == "a" else "-16")) for m in u.meta.unique()}
    prima = K[np.clip(K.searchsorted(pd.DatetimeIndex(u.meta.map(inizio))), 0, len(K) - 1)]
    r0 = R_.ffill().bfill()
    ir, ic = r0.index.get_indexer(prima), r0.columns.get_indexer(u.col); jr = r0.index.get_indexer(u.data)
    v = r0.to_numpy(); u["frazionato"] = np.abs(v[jr, ic] / v[ir, ic] - 1) > 0.10
    return u


def rapporto(b, K):
    """c_a (passato da correggi) / c_r per serie e giorno."""
    A = b.pivot(index="data", columns="col", values="c_a").reindex(K); O = b.pivot(index="data", columns="col", values="o_a").reindex(K)
    P = b.pivot(index="data", columns="col", values="c_r").reindex(K)
    nome = b.groupby("col").simbolo.first(); giro = nome.groupby(nome).cumcount()
    voluti = set(pd.read_csv(R / "rettifiche_sbagliate.csv", keep_default_na=False).simbolo)
    for k in range(int(giro.max()) + 1):
        cols = [c for c in A.columns if giro[c] == k and nome[c] in voluti]
        if not cols: continue
        s = [nome[c] for c in cols]
        C_, O_ = correggi(A[cols].set_axis(s, axis=1), O[cols].set_axis(s, axis=1))
        A[cols] = C_.to_numpy()
    return (A / P).where(P > 0).astype("float64")


def cedole_ordinarie():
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
    return c.assign(oggi=[oggi(s, t) for s, t in zip(c.symbol, c.ex_date)])


def eventi(u, c, K, indietro):
    """Cedole dell'universo, con la riga dell'universo del giorno di decisione (X-indietro) e le 3 cedole nei 400 giorni prima (data di stacco)."""
    cand = pd.concat([c.assign(simbolo=c.oggi, ordine=0), c.assign(simbolo=c.symbol, ordine=1)])[["symbol", "simbolo", "ex_date", "ordine"]]
    pos = K.get_indexer(cand.ex_date); ok = pos >= indietro
    cand = cand[ok].copy(); cand["data"] = K[pos[ok] - indietro].astype("datetime64[ns]"); cand["entrata"] = K[pos[ok] - indietro + 1]; cand["uscita"] = K[pos[ok] - 1]
    z = u.merge(cand, on=["data", "simbolo"]).sort_values(["symbol", "ex_date", "ordine"]).drop_duplicates(["symbol", "ex_date"]).drop_duplicates(["col", "ex_date"])
    tutte = {k: np.sort(g.ex_date.to_numpy()) for k, g in c.groupby("oggi")}
    tre = []
    for r in z.itertuples():
        h = tutte.get(r.simbolo)
        if h is None: h = np.sort(z.ex_date[z.col == r.col].to_numpy())
        t = np.datetime64(r.data)
        tre.append(((h <= t) & (h > t - np.timedelta64(400, "D"))).sum() >= 3)
    return z[np.array(tre)].reset_index(drop=True)


def scelte(e, versione):
    """I casi che passano il filtro di difficoltà."""
    base = e[(e.gruppo == "azioni") & ~e.frazionato]
    if versione in ("V1", "V2"): return base[(base.rango > 0.9) & (base["diff"] > 0)]
    if versione == "V3": return base[(base.rango > 0.8) & (base["diff"] > 0)]
    if versione == "meta_bassa": return base[base.rango <= 0.5]
    if versione == "immobiliari_credito": return e[(e.gruppo == "immobiliari_credito") & e.alta & ~e.frazionato]
    raise ValueError(versione)


def main():
    K = calendario(); b = barre()
    legame = lega(b, K); print("CUSIP legati", legame.cusip.nunique(), "| serie", legame.col.nunique())
    u = difficolta(universo(b, K), b, K, legame)
    u.to_parquet(D / "universo.parquet", index=False)
    c = cedole_ordinarie()
    e5, e10 = eventi(u, c, K, 6), eventi(u, c, K, 11)
    e5.to_parquet(D / "eventi_x5.parquet", index=False); e10.to_parquet(D / "eventi_x10.parquet", index=False)
    anni = lambda x: x.groupby(x.entrata.dt.year).size()
    t = pd.DataFrame(dict(universo_al_giorno=u[u.gruppo == "azioni"].groupby("data").size().pipe(lambda s: s.groupby(s.index.year).median()),
                          cedole_in_universo=anni(e5[e5.gruppo == "azioni"]), saltati_frazionamento=anni(e5[(e5.gruppo == "azioni") & e5.frazionato & (e5.rango > 0.9)]),
                          casi_V1=anni(scelte(e5, "V1")), casi_V2=anni(scelte(e10, "V2")), casi_V3=anni(scelte(e5, "V3")), immob_credito_alte=anni(scelte(e5, "immobiliari_credito"))))
    t.to_csv(QUI / "conteggio_casi.csv", index_label="anno")
    print(t.fillna(0).to_string()); print("prima operazione possibile (V1):", scelte(e5, "V1").entrata.min().date(), "| V2", scelte(e10, "V2").entrata.min().date(), "| V3", scelte(e5, "V3").entrata.min().date())


if __name__ == "__main__":
    main()
