"""Prova 196: dati d'ingresso (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_196.dati prezzi | conti | amministratori | tavola
Tutto quello che vale per la decisione del giorno g è noto alla chiusura di g-1."""
import glob, sys
from fractions import Fraction
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_184.scarica import moduli, simbolo

R = Path("/home/user/agentic_trading_system/stock/ricerca"); DATI = R / "dati"; D = DATI / "p196"
PREZZI = ["r5", "r21", "r63", "r126", "r252_21", "osc21", "osc252", "beta252", "max21", "dist_max", "scambi", "prezzo", "notte252", "giorno252"]
CONTI = ["utili_valore", "patrimonio_valore", "lordo_attivita", "utile_patrimonio", "accantonamenti", "cresc_attivita", "cresc_azioni", "utile_trim", "giorni_bilancio"]
ALTRI = ["ins_compra", "ins_vende", "scoperto5", "scoperto21"]
TUTTE = PREZZI + CONTI + ALTRI
BUCO = 10


def universo():
    a = pd.read_parquet(DATI / "p176_500_sviluppo.parquet", columns=["g", "sim"]).assign(grandi=True)
    b = pd.read_parquet(DATI / "p176_sviluppo.parquet", columns=["g", "sim"]).assign(grandi=False)
    u = pd.concat([a, b], ignore_index=True).drop_duplicates(["g", "sim"]).sort_values(["g", "sim"]).reset_index(drop=True)
    assert u.g.max() <= pd.Timestamp("2024-12-31")
    return u


def spy():
    d = pd.read_csv(DATI / "alpaca_SPY_1Day_2016-01-01_2024-12-31_all.csv.gz")
    d.index = pd.to_datetime(d.ora.str[:10])
    return d[d.index <= "2024-12-31"][["Open", "Close"]].astype("float64")


def barre(S):
    """Barre corrette (tipo «all») e chiusure grezze dei simboli S."""
    col = ["simbolo", "ora", "Open", "Close", "Volume"]
    k = dict(dtype={"simbolo": str}, keep_default_na=False)
    d = [pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", usecols=col, **k)]
    d += [pd.read_csv(f, usecols=col, **k) for f in sorted(glob.glob(str(DATI / "p167" / "all_*.csv.gz")))]
    d = pd.concat(d, ignore_index=True)
    d = d[d.simbolo.isin(S)]
    d["ora"] = pd.to_datetime(d.ora.astype(str).str[:10])
    d = d[d.ora <= "2024-12-31"].drop_duplicates(["ora", "simbolo"])
    g = pd.concat([pd.read_parquet(f) for f in glob.glob(str(DATI / "grezze1500" / "*.parquet"))]).drop_duplicates(["simbolo", "ora"], keep="last")
    g["ora"] = pd.to_datetime(g.ora)
    g = g[g.simbolo.isin(S) & (g.ora <= "2024-12-31")]
    return d, g


def prezzi():
    u = universo()
    s = spy()
    cal = s.index
    S = sorted(u.sim.unique())
    d, g = barre(set(S))
    C, O, V = (d.pivot(index="ora", columns="simbolo", values=c).reindex(index=cal, columns=S).astype("float64") for c in ("Close", "Open", "Volume"))
    C, O = C.where(C > 0), O.where(O > 0)
    CR = g.pivot(index="ora", columns="simbolo", values="Craw").reindex(index=cal, columns=S).astype("float64")
    CR = CR.where(CR > 0)
    print("senza barre corrette", int(C.notna().sum().eq(0).sum()), "senza chiusure grezze", int(CR.notna().sum().eq(0).sum()))
    C, O = correggi(C, O, mercato=s.Close.pct_change())
    # buchi oltre 10 sedute: la parte dopo è un altro titolo («SIM#2»)
    nomi, pezzi, mappa = [], [], []
    A = {k: x.to_numpy() for k, x in (("C", C), ("O", O), ("V", V), ("CR", CR))}
    for j, sim in enumerate(S):
        idx = np.flatnonzero(~np.isnan(A["C"][:, j]))
        if not len(idx):
            continue
        tagli = np.r_[0, np.flatnonzero(np.diff(idx) > BUCO + 1) + 1, len(idx)]
        for k in range(len(tagli) - 1):
            a, b = idx[tagli[k]], idx[tagli[k + 1] - 1]
            nome = sim if k == 0 else f"{sim}#{k + 1}"
            nomi.append(nome)
            pezzi.append((j, a, b))
            if k:
                mappa.append((sim, cal[a], nome))
    M = {}
    for key, x in A.items():
        y = np.full((len(cal), len(nomi)), np.nan)
        for i, (j, a, b) in enumerate(pezzi):
            y[a:b + 1, i] = x[a:b + 1, j]
        M[key] = pd.DataFrame(y, index=cal, columns=nomi)
    for k, x in M.items():
        x.astype("float64").to_parquet(D / f"barre_{k}.parquet")
    pd.DataFrame(mappa, columns=["sim", "da", "nome"]).to_csv(D / "pezzi.csv", index=False)
    print("titoli", len(S), "colonne", len(nomi), "pezzi dopo un buco", len(mappa))


def leggi_barre():
    return {k: pd.read_parquet(D / f"barre_{k}.parquet") for k in ("C", "O", "V", "CR")}


def frazionamenti(C, CR):
    """Frazionamenti: salto di almeno il 15% del rapporto corretto/grezzo vicino (1%) a un rapporto semplice. Restituisce {colonna: [(data, nuove per vecchia)]}."""
    k = np.log(C / CR).ffill(limit=BUCO)
    j = k.diff()
    out = {}
    for nome in j.columns:
        x = j[nome]
        for g, v in x[x.abs() > np.log(1.15)].items():
            r = float(np.exp(v))
            alto = r if r > 1 else 1 / r
            f = Fraction(alto).limit_denominator(4)
            if abs(float(f) / alto - 1) <= 0.01:
                out.setdefault(nome, []).append((g, float(f) if r > 1 else 1 / float(f)))
    return out


def caratteristiche_prezzo(M, s):
    """Tavole sedute x titoli dei dati di prezzo alla chiusura di ogni seduta (poi spostate di una seduta dal chiamante)."""
    C0, O, V, CR = M["C"], M["O"], M["V"], M["CR"]
    C = C0.ffill(limit=BUCO)
    r = C / C.shift(1) - 1
    rs = s.Close / s.Close.shift(1) - 1
    X = {}
    for n in (5, 21, 63, 126):
        X[f"r{n}"] = C / C.shift(n) - 1
    X["r252_21"] = C.shift(21) / C.shift(252) - 1
    X["osc21"] = r.rolling(21, min_periods=19).std()
    X["osc252"] = r.rolling(252, min_periods=227).std()
    ss = pd.DataFrame(np.where(r.notna(), rs.to_numpy()[:, None], np.nan), index=r.index, columns=r.columns)
    m = lambda x: x.rolling(252, min_periods=227).mean()
    X["beta252"] = (m(r * ss) - m(r) * m(ss)) / (m(ss * ss) - m(ss) ** 2)
    del ss
    X["max21"] = r.rolling(21, min_periods=19).max()
    X["dist_max"] = C / C.rolling(252, min_periods=227).max()
    X["scambi"] = (C0 * V).rolling(21, min_periods=19).median()
    X["prezzo"] = CR
    X["notte252"] = (O / C.shift(1) - 1).rolling(252, min_periods=227).mean()
    X["giorno252"] = (C0 / O - 1).rolling(252, min_periods=227).mean()
    return X


# ------------------------------------------------------------------ bilanci
MODULI = ["10-K", "10-Q", "20-F", "40-F", "10-KT", "10-QT"]
T_UT = ["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"]
T_PAT = ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"]
T_RIC = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]
T_COS = ["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold"]
T_CFO = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
T_AZ = ["WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfSharesOutstandingBasic"]


def mese_di(d):
    """«AAAAMMGG» intero -> numero del mese."""
    return (d // 10000) * 12 + (d // 100) % 100 - 1


class Societa:
    """I valori già usciti di una società: {(voce, mese di fine, trimestri): valore}."""

    def __init__(self):
        self.v = {}
        self.fine = -1

    def prendi(self, tag, m, q):
        return self.v.get((tag, m, q))

    def primo(self, tags, m, q):
        for t in tags:
            x = self.v.get((t, m, q))
            if x is not None:
                return x
        return None

    def progressivo(self, t, m):
        for k in (4, 3, 2, 1):
            x = self.v.get((t, m, k))
            if x is not None:
                return x, k
        return None, 0

    def dodici(self, tags, m):
        """Ultimi 12 mesi che finiscono al mese m."""
        for t in tags:
            x, k = self.progressivo(t, m)
            if k == 4:
                return x
            if k:
                prima, anno = self.prendi(t, m - 12, k), self.prendi(t, m - 3 * k, 4)
                if prima is not None and anno is not None:
                    return anno + x - prima
        return None

    def trimestre(self, t, m):
        x = self.prendi(t, m, 1)
        if x is not None:
            return x
        y, k = self.progressivo(t, m)
        if k > 1:
            p = self.prendi(t, m - 3, k - 1)
            if p is not None:
                return y - p
        return None

    def foto(self):
        m = self.fine
        nan = lambda x: np.nan if x is None else float(x)
        ut = self.dodici(T_UT, m)
        lordo = self.dodici(["GrossProfit"], m)
        if lordo is None:
            ric, cos = self.dodici(T_RIC, m), self.dodici(T_COS, m)
            lordo = None if ric is None or cos is None else ric - cos
        cfo = self.dodici(T_CFO, m)
        att, att0 = self.prendi("Assets", m, 0), self.prendi("Assets", m - 12, 0)
        pat = self.primo(T_PAT, m, 0)
        az = az0 = None
        for q in (1, 2, 3, 4):
            az = self.primo(T_AZ, m, q)
            if az is not None:
                az0 = self.primo(T_AZ, m - 12, q)
                break
        dq = None
        for t in T_UT:
            a, b = self.trimestre(t, m), self.trimestre(t, m - 12)
            if a is not None and b is not None:
                dq = a - b
                break
        ok = att is not None and att > 0
        return dict(utile=nan(ut), patrimonio=nan(pat), attivita=nan(att), azioni=nan(az) if az and az > 0 else np.nan,
                    lordo_attivita=nan(lordo) / att if ok else np.nan,
                    utile_patrimonio=nan(ut) / pat if ut is not None and pat is not None and pat > 0 else np.nan,
                    accantonamenti=(ut - cfo) / att if ok and ut is not None and cfo is not None else np.nan,
                    cresc_attivita=att / att0 - 1 if ok and att0 is not None and att0 > 0 else np.nan,
                    cresc_azioni=az / az0 - 1 if az and az0 and az > 0 and az0 > 0 else np.nan,
                    utile_trim=dq / att if ok and dq is not None else np.nan)


def conti():
    ciks = set(moduli().cik)
    F = sorted(glob.glob(str(DATI / "conti" / "*.parquet")))
    assert len(F) == 63, len(F)
    forme = set(MODULI) | {f + "/A" for f in MODULI}
    L = []
    for f in F:
        d = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "form", "period", "accettato"])
        d = d[d.form.isin(forme) & d.cik.isin(ciks)]
        azioni = d.tag.isin(T_AZ)
        d = d[(azioni & (d.uom == "shares")) | (~azioni & (d.uom == "USD"))]
        L.append(d.drop(columns=["uom"]))
    d = pd.concat(L, ignore_index=True)
    assert d.accettato.max() < pd.Timestamp("2025-01-01")
    d = d[d.period.str.len() == 8]
    d["m"] = mese_di(d.ddate.astype(int)).astype("int64")
    d["pm"] = mese_di(d.period.astype(int)).astype("int64")
    d["q"] = d.qtrs.astype("int64")
    d = d.drop_duplicates(["adsh", "tag", "m", "q"]).sort_values(["cik", "accettato", "adsh"], kind="stable")
    print("righe", len(d), "società", d.cik.nunique(), flush=True)
    out = []
    cik0, S = None, None
    col = [d[c].to_numpy() for c in ("cik", "adsh", "tag", "m", "q", "value", "pm", "form")]
    acc = d.accettato.to_numpy()
    inizi = np.flatnonzero(np.r_[True, col[1][1:] != col[1][:-1]])
    fini = np.r_[inizi[1:], len(d)]
    for a, b in zip(inizi, fini):
        cik = col[0][a]
        if cik != cik0:
            cik0, S = cik, Societa()
        for i in range(a, b):
            S.v[(col[2][i], col[3][i], col[4][i])] = col[5][i]
        S.fine = max(S.fine, col[6][a])
        out.append(dict(cik=int(cik), adsh=col[1][a], accettato=acc[a], fine=int(S.fine), **S.foto()))
    out = pd.DataFrame(out)
    out.to_parquet(D / "foto_conti.parquet")
    print("depositi", len(out), "quota piena", out[["utile", "patrimonio", "attivita", "azioni"]].notna().mean().round(3).to_dict())


# ------------------------------------------------------------------ amministratori
def leggi_ins():
    F = sorted(glob.glob(str(D / "ins" / "*.parquet")))
    assert len(F) == 34, len(F)
    return pd.concat([pd.read_parquet(f) for f in F], ignore_index=True)


def legame(g1, sim):
    """Come la 184: società dell'ultimo modulo 3/4/5 con quel simbolo depositato prima di g1 (= g-1), non più vecchio di 540 giorni."""
    m = moduli()
    m = m.groupby(["sim", "data", "cik"]).size().rename("n").reset_index().sort_values(["sim", "data", "n", "cik"], ascending=[True, True, False, True]).drop_duplicates(["sim", "data"])
    z = pd.DataFrame({"g": np.asarray(g1).astype("datetime64[ns]"), "sim": pd.Series(np.asarray(sim)).str.split("#").str[0].str.split("~").str[0].map(simbolo), "i": np.arange(len(g1))}).sort_values("g", kind="stable")
    m["data"] = m.data.astype("datetime64[ns]")
    r = pd.merge_asof(z, m.sort_values("data"), left_on="g", right_on="data", by="sim", allow_exact_matches=False, tolerance=pd.Timedelta(days=540))
    return r.sort_values("i").cik.fillna(-1).to_numpy("int64")


def coppie_sbagliate(Z, CR, ins):
    """AMBIGUITA 17: (simbolo, società) con meno di metà delle operazioni degli amministratori entro il 7% dalla chiusura grezza."""
    cp = Z.loc[Z.cik >= 0, ["sim", "cik"]].drop_duplicates()
    x = ins[(ins.prezzo > 0) & ins.giorno.notna()].drop_duplicates(["cik", "persona", "giorno", "prezzo"])[["cik", "giorno", "prezzo"]]
    x = cp.merge(x, on="cik")
    i, j = CR.index.get_indexer(x.giorno), CR.columns.get_indexer(x.sim)
    ok = (i >= 0) & (j >= 0)
    p = np.full(len(x), np.nan)
    p[ok] = CR.to_numpy()[i[ok], j[ok]]
    x = x.assign(vicino=(np.abs(x.prezzo / p - 1) <= 0.07).astype(float).where(~np.isnan(p)))
    q = x.dropna(subset=["vicino"]).groupby(["sim", "cik"]).vicino.agg(["mean", "size"]).reset_index()
    q.to_csv(D / "identita.csv", index=False)
    return q[(q["size"] >= 5) & (q["mean"] < 0.5)], cp, q


def scoperto_tavola(cal):
    f = sorted(glob.glob(str(DATI / "p184" / "finra" / "*.parquet")))
    q = pd.concat([pd.read_parquet(x).assign(g=pd.Timestamp(Path(x).stem)) for x in f if Path(x).stem <= "20241231"]).drop_duplicates(["g", "sim"])
    return q.pivot(index="g", columns="sim", values="q").reindex(cal).astype("float32")


def carica():
    """Tutte le fonti: universo (con i pezzi dopo un buco), SPY, barre, amministratori, bilanci, scoperto."""
    u = universo()
    s = spy()
    M = leggi_barre()
    for sim, da, nome in pd.read_csv(D / "pezzi.csv", parse_dates=["da"], keep_default_na=False).itertuples(index=False):
        u.loc[(u.sim == sim) & (u.g >= da), "sim"] = nome
    F = pd.read_parquet(D / "foto_conti.parquet")
    F["accettato"] = F.accettato.astype("datetime64[ns]")
    return dict(u=u, s=s, M=M, ins=leggi_ins(), F=F, q=scoperto_tavola(s.index))


def costruisci(u, s, M, ins, F, q, cattive=None, stampa=print):
    """I dati d'ingresso e il bersaglio per le righe di u. Se `cattive` è None fa il controllo di identità (AMBIGUITA 17)."""
    cal = s.index
    gi = cal.get_indexer(u.g)
    assert (gi > 0).all()
    sj = M["C"].columns.get_indexer(u.sim)
    stampa("righe senza colonna di prezzi", int((sj < 0).sum()))
    u, gi, sj = u[sj >= 0].reset_index(drop=True), gi[sj >= 0], sj[sj >= 0]
    u["g1"] = cal[gi - 1]
    pr = M["CR"].to_numpy()[gi - 1, sj]
    tiene = pr >= 5
    stampa("righe", len(u), "fuori per prezzo sotto 5 o mancante", int((~tiene).sum()))
    u, gi, sj = u[tiene].reset_index(drop=True), gi[tiene], sj[tiene]

    # prezzi alla chiusura di g-1
    X = caratteristiche_prezzo(M, s)
    for k in PREZZI:
        u[k] = X[k].to_numpy()[gi - 1, sj].astype("float32" if k != "scambi" else "float64")
    del X
    # bersaglio: chiusura di g -> chiusura di 21 sedute dopo; uscito: ultimo prezzo
    C = M["C"].ffill()
    y = (C.shift(-21) / C - 1).to_numpy()
    u["y"] = y[gi, sj]
    u["fine_y"] = pd.Series(cal).shift(-21).to_numpy()[gi]
    u.loc[u.y.isna(), "fine_y"] = pd.NaT
    # società
    u["cik"] = legame(u.g1, u.sim)
    if cattive is None:
        cattive, cp, qq = coppie_sbagliate(u, M["CR"], ins)
        stampa("coppie simbolo-società", len(cp), "sbagliate", len(cattive), "non verificabili", len(cp) - int((qq["size"] >= 5).sum()))
        cattive.to_csv(D / "coppie_sbagliate.csv", index=False)
    mm = pd.MultiIndex.from_frame(u[["sim", "cik"]]).isin(pd.MultiIndex.from_frame(cattive[["sim", "cik"]]))
    u["identita_sbagliata"] = mm
    u.loc[mm, "cik"] = -1
    stampa("righe con società", round(float((u.cik >= 0).mean()), 3), "righe tolte per identità", int(mm.sum()))

    # bilanci: ultimo deposito accettato entro le 16:00 di g-1
    z = pd.DataFrame({"t": (u.g1 + pd.Timedelta(hours=16)).astype("datetime64[ns]"), "cik": u.cik, "i": np.arange(len(u))}).sort_values("t", kind="stable")
    r = pd.merge_asof(z, F.sort_values("accettato", kind="stable"), left_on="t", right_on="accettato", by="cik").sort_values("i").reset_index(drop=True)
    u["adsh"] = r.adsh.to_numpy()
    u["accettato"] = r.accettato.to_numpy()
    u["giorni_bilancio"] = ((u.g1 - u.accettato.dt.normalize()).dt.days).astype("float32")
    vecchi = u.giorni_bilancio > 400
    for k in ("utile", "patrimonio", "attivita", "azioni", "lordo_attivita", "utile_patrimonio", "accantonamenti", "cresc_attivita", "cresc_azioni", "utile_trim"):
        u[k] = r[k].where(~vecchi.to_numpy()).to_numpy()
    stampa("righe con bilancio più vecchio di 400 giorni", int(vecchi.sum()))
    # frazionamenti dopo il deposito
    fr = frazionamenti(M["C"], M["CR"])
    fatt = np.ones(len(u))
    nomi = M["C"].columns
    acc = u.accettato.to_numpy().astype("datetime64[D]")
    g1 = u.g1.to_numpy().astype("datetime64[D]")
    per_col = {nomi.get_loc(n): v for n, v in fr.items()}
    for j, ev in per_col.items():
        w = np.flatnonzero(sj == j)
        for data, rap in ev:
            d = np.datetime64(data, "D")
            m = w[(acc[w] < d) & (g1[w] >= d)]
            fatt[m] *= rap
    stampa("frazionamenti riconosciuti", sum(len(v) for v in fr.values()), "righe corrette", int((fatt != 1).sum()))
    u["frazionamento"] = fatt
    u["valore"] = u.azioni * fatt * pr[tiene]
    turn = u.scambi / u.valore
    assurdo = u.valore.notna() & ((u.valore < 3e7) | (u.valore > 4e12) | (turn > 0.5))
    stampa("valore di borsa assurdo: righe", int(assurdo.sum()), "titoli", u.sim[assurdo].nunique())
    u["assurdo"] = assurdo
    v = u.valore.where(~assurdo)
    u["utili_valore"] = u.utile / v
    u["patrimonio_valore"] = u.patrimonio / v
    u.loc[assurdo, "cresc_azioni"] = np.nan

    # amministratori: persone diverse con deposito nei 90 giorni fino a g-1, data prima di g-1
    ins = ins.drop_duplicates(["cik", "persona", "deposito", "codice"])
    comp, vend = np.full(len(u), np.nan, "float32"), np.full(len(u), np.nan, "float32")
    da = u.g1 - pd.Timedelta(days=90)
    ok = ((u.cik >= 0) & (da >= "2016-07-01")).to_numpy()
    g1n = u.g1.to_numpy().astype("datetime64[D]").astype("int64")
    righe = pd.Series(np.flatnonzero(ok)).groupby(u.cik.to_numpy()[ok]).indices
    idx_ok = np.flatnonzero(ok)
    ins = ins[ins.cik.isin(list(righe))]
    dep = {c: (x.deposito.to_numpy().astype("datetime64[D]").astype("int64"), x.persona.to_numpy(), x.codice.to_numpy() == "P") for c, x in ins.sort_values("deposito").groupby("cik")}
    for c, pos in righe.items():
        w = idx_ok[pos]
        comp[w], vend[w] = 0, 0
        if c not in dep:
            continue
        t, per, acq = dep[c]
        date, inv = np.unique(g1n[w], return_inverse=True)
        a, b = np.searchsorted(t, date - 90, "left"), np.searchsorted(t, date, "left")
        nc, nv = np.zeros(len(date)), np.zeros(len(date))
        prec = None
        for k in range(len(date)):
            if (a[k], b[k]) != prec:
                p, q_ = per[a[k]:b[k]], acq[a[k]:b[k]]
                val = (len(set(p[q_].tolist())), len(set(p[~q_].tolist())))
                prec = (a[k], b[k])
            nc[k], nv[k] = val
        comp[w], vend[w] = nc[inv], nv[inv]
    u["ins_compra"], u["ins_vende"] = comp, vend

    # scoperto FINRA fino a g-2
    base = u.sim.str.split("#").str[0].map(simbolo)
    qj = q.columns.get_indexer(base)
    for k, n, mi in (("scoperto5", 5, 3), ("scoperto21", 21, 15)):
        A = q.rolling(n, min_periods=mi).mean().to_numpy()
        v = np.full(len(u), np.nan, "float32")
        m = (qj >= 0) & (gi >= 2)
        v[m] = A[gi[m] - 2, qj[m]]
        u[k] = v
    for k in TUTTE:
        u[k] = u[k].astype("float64" if k in ("scambi",) else "float32")
    assert u.g.max() <= pd.Timestamp("2024-12-31") and u.accettato.max() < pd.Timestamp("2025-01-01")
    return u


def tavola():
    A = carica()
    u = costruisci(**A)
    u.to_parquet(D / "tavola.parquet")
    piena = u[["utile", "patrimonio", "attivita"]].notna().all(axis=1)
    cop = pd.DataFrame({"righe": u.groupby(u.g.dt.year).size(), "conti": piena.groupby(u.g.dt.year).mean(), **{k: u[k].notna().groupby(u.g.dt.year).mean() for k in TUTTE}})
    cop.to_csv(R / "prova_196" / "copertura.csv")
    print(cop[["righe", "conti", "utili_valore", "patrimonio_valore", "ins_compra", "scoperto21"]].round(3).to_string())


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    {"prezzi": prezzi, "conti": conti, "amministratori": leggi_ins, "tavola": tavola}[sys.argv[1]]()
