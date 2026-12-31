"""Prova 273: pannello dei prezzi, classifica per scambi, bilanci al loro giorno e segnale G. Niente rendimenti. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_273.dati"""
import os, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.legame import attacca
from stock.ricerca.prova_272.dati import lungo

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_273")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p273"
FINE = pd.Timestamp("2024-12-31")
FONDO = re.compile(r"\bETF|\bETN|\bFund\b|iShares|ProShares|Direxion|SPDR|Vanguard|Invesco|WisdomTree|VanEck|Global X|First Trust|Grayscale|Bitwise|\bShares\b.*\bTrust\b|\bTrust Shares|T-Rex|GraniteShares|Defiance|YieldMax|Roundhill|Tradr|Leverage Shares|2X |3X |Bitcoin Trust|Ether\b|Preferred|Depositary Shares|Notes|Warrant|Rights?\b|Units?\b|When.?Issued|Schwab .* (Bond|Equity)", re.I)
MODULI = {"10-K", "10-Q", "20-F", "40-F", "10-KT", "10-QT", "10-K/A", "10-Q/A", "20-F/A", "40-F/A", "10-KT/A", "10-QT/A"}
ANT = ["ContractWithCustomerLiability", "ContractWithCustomerLiabilityCurrent", "ContractWithCustomerLiabilityNoncurrent", "DeferredRevenue", "DeferredRevenueCurrent", "DeferredRevenueNoncurrent"]
RICAVI = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]


def spy():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    s = s[(s.index >= "2016-01-01") & (s.index <= FINE)]
    return pd.DataFrame({"o": s.Open * s["Adj Close"] / s.Close, "c": s["Adj Close"], "o_r": s.Open, "c_r": s.Close})


def prezzi():
    f = C / "lungo.parquet"
    if f.exists():
        return pd.read_parquet(f)
    p = lungo()
    p = p[p.data.isin(spy().index)][["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"]]
    assert not p.duplicated(["col", "data"]).any() and p.data.max() <= FINE
    p.to_parquet(f)
    return p


def classifica(p):
    """Per ogni fine mese: serie con prezzo almeno 5 $, non fondo, legata a una società; una per società; le prime 1500 per scambi a 63 sedute."""
    K = spy().index
    V = p.pivot(index="data", columns="col", values="dollari").reindex(K).fillna(0.0)
    s63 = V.rolling(63).sum() / 63.0
    R = p.pivot(index="data", columns="col", values="c_r").reindex(K)
    nome = p.groupby("col").simbolo.first()
    ultimo = p.groupby("col").data.max()
    T = pd.Series(K, index=K).groupby(K.to_period("M")).max()
    T = [t for t in T if pd.Timestamp("2016-04-01") <= t <= pd.Timestamp("2024-11-30")]
    righe = []
    for t in T:
        d = pd.DataFrame({"col": R.columns, "s63": s63.loc[t].values, "prezzo": R.loc[t].values})
        d = d[(d.prezzo >= 5) & (d.s63 > 0)]
        d = d.assign(g=t, sim=nome.reindex(d.col).values, ultimo=ultimo.reindex(d.col).values)
        righe.append(d.nlargest(2600, "s63"))
    U = pd.concat(righe, ignore_index=True)
    U = attacca(U, g="g", sim="sim")
    e = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    U["nome"] = U.sim.map(e).fillna("")
    U["fondo"] = U.nome.str.contains(FONDO)
    senza = U[U.cik.isna() & ~U.fondo]
    senza.groupby("sim").agg(mesi=("g", "size"), s63=("s63", "max"), nome=("nome", "first")).sort_values("s63", ascending=False).to_csv(QUI / "senza_societa.csv")
    U = U[~U.fondo & U.cik.notna()].sort_values(["g", "s63", "ultimo"], ascending=[True, False, False])
    U = U.drop_duplicates(["g", "cik"])
    U = U.groupby("g").head(1500).reset_index(drop=True)
    U["cik"] = U.cik.astype("int64")
    return U


def leggi(cartella, tags, cik):
    L = []
    for f in sorted((D / cartella).glob("*.parquet")):
        d = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "name", "sic", "form", "period", "accettato"],
                            filters=[("tag", "in", tags), ("cik", "in", cik)])
        d = d[(d.uom == "USD") & d.form.isin(MODULI) & (d.accettato < pd.Timestamp("2025-01-01"))]
        L.append(d.drop(columns="uom"))
    d = pd.concat(L, ignore_index=True)
    d["data"] = pd.to_datetime(d.ddate, format="%Y%m%d", errors="coerce")
    d["periodo"] = pd.to_datetime(d.period, format="%Y%m%d", errors="coerce")
    return d[d.data.notna()].drop(columns=["ddate", "period"])


def valore(x):
    """x = dizionario voce -> valore di un deposito a una data. Rende (totale, metodo, ha la parte non corrente)."""
    if "ContractWithCustomerLiability" in x:
        return x["ContractWithCustomerLiability"], "A", None
    if "ContractWithCustomerLiabilityCurrent" in x:
        n = x.get("ContractWithCustomerLiabilityNoncurrent")
        return x["ContractWithCustomerLiabilityCurrent"] + (n or 0), "B", n is not None
    if "DeferredRevenue" in x:
        return x["DeferredRevenue"], "C", None
    if "DeferredRevenueCurrent" in x:
        n = x.get("DeferredRevenueNoncurrent")
        return x["DeferredRevenueCurrent"] + (n or 0), "D", n is not None
    return None


def bilanci(cik):
    """anticipi: (cik, data) -> (valore, metodo, nc, adsh, accettato). attivo: (cik, data) -> valore. depositi: un bilancio per (cik, periodo), il primo."""
    a = leggi("conti_voci", ANT, cik)
    a = a[(a.qtrs == 0) & (a.value >= 0)]
    primo = a.sort_values(["accettato", "adsh"]).drop_duplicates(["cik", "data"])[["cik", "data", "adsh"]]
    a = a.merge(primo, on=["cik", "data", "adsh"]).drop_duplicates(["cik", "data", "tag"])
    ant = {}
    for (c, g), x in a.groupby(["cik", "data"]):
        v = valore(dict(zip(x.tag, x.value)))
        if v is not None:
            ant.setdefault(c, {})[g] = v + (x.adsh.iloc[0], x.accettato.iloc[0])
    t = leggi("conti", ["Assets"], cik)
    t = t[t.qtrs == 0].sort_values(["accettato", "adsh"])
    att = {}
    for c, g, v in t.drop_duplicates(["cik", "data"])[["cik", "data", "value"]].itertuples(index=False):
        att.setdefault(c, {})[g] = v
    dep = t[t.data == t.periodo].drop_duplicates(["cik", "periodo"])[["cik", "periodo", "accettato", "adsh", "sic", "name", "form"]]
    return ant, att, dep


def vicina(diz, d):
    bersaglio = d - pd.DateOffset(years=1)
    c = [g for g in diz if abs((g - bersaglio).days) <= 20]
    return min(c, key=lambda g: abs((g - bersaglio).days)) if c else None


def segnale(U, ant, att, dep):
    per = {c: x for c, x in dep.groupby("cik")}
    R = []
    for r in U.itertuples():
        x = per.get(r.cik)
        o = dict(motivo="nessun bilancio", sic="", nome_sec="", G=np.nan)
        R.append(o)
        if x is None:
            continue
        x = x[x.accettato < r.g]                       # accettato in un giorno precedente: g è a mezzanotte
        if x.empty:
            continue
        u = x.loc[x.periodo.idxmax()]
        o.update(sic=u.sic, nome_sec=u["name"], data_bil=u.periodo, adsh=u.adsh, depositato=u.accettato)
        if not str(u.sic).isdigit():
            o["motivo"] = "SIC mancante"; continue
        if 6000 <= int(u.sic) <= 6999:
            o["motivo"] = "finanziaria"; continue
        if (r.g - u.accettato.normalize()).days > 130:
            o["motivo"] = "bilancio vecchio"; continue
        a = ant.get(r.cik, {}); d = u.periodo
        if d not in a or not a[d][4] < r.g:
            o["motivo"] = "niente anticipi"; continue
        p = vicina({k: v for k, v in a.items() if v[4] < r.g}, d)
        if p is None:
            o["motivo"] = "niente anticipi un anno prima"; continue
        (v1, m1, n1, ad1, _), (v0, m0, n0, ad0, _) = a[d], a[p]
        t = att.get(r.cik, {}); tp = vicina(t, d)
        if d not in t or tp is None or not t[d] > 0 or not t[tp] > 0:
            o["motivo"] = "niente attivo"; continue
        o.update(A1=v1, A0=v0, m1=m1, m0=m0, adsh0=ad0, data0=p, T1=t[d], T0=t[tp])
        if n1 is not None and n0 is not None and n1 != n0:
            o["motivo"] = "non corrente solo da una parte"; continue
        if v1 < 0.02 * t[d]:
            o["motivo"] = "anticipi sotto il 2%"; continue
        if t[d] / t[tp] - 1 > 0.25:
            o["motivo"] = "attivo cresciuto oltre il 25%"; continue
        o.update(motivo="ammessa", G=(v1 - v0) / ((t[d] + t[tp]) / 2))
    return pd.concat([U.reset_index(drop=True), pd.DataFrame(R)], axis=1)


def main():
    C.mkdir(exist_ok=True)
    p = prezzi()
    n = p.groupby("data").size()
    print("pannello: giorni", len(n), "di", len(spy()), "| titoli al giorno", int(n.min()), "-", int(n.max()), "| serie", p.col.nunique(), "| ultimo", p.data.max().date())
    for c in ("conti", "conti_voci"):
        R = [len(pd.read_parquet(f, columns=["cik"])) for f in sorted((D / c).glob("20*.parquet")) if f.stem >= "2012q1"]
        print(c, "trimestri dal 2012:", len(R), "| righe min-max", min(R), max(R))
    U = classifica(p)
    g = U.groupby("g").size()
    print("classifica: mesi", len(g), "| titoli", int(g.min()), "-", int(g.max()))
    cik = sorted(int(x) for x in U.cik.unique())
    ant, att, dep = bilanci(cik)
    S = segnale(U, ant, att, dep)
    S.to_parquet(C / "segnale.parquet")
    am = S[S.motivo == "ammessa"]
    g = am.groupby("g").size(); pos = am[am.G > 0].groupby("g").size()
    print("ammesse al mese", int(g.min()), "-", int(g.max()), "mediana", int(g.median()), "| con G>0", int(pos.min()), "-", int(pos.max()), "| mesi sotto 30:", int((g.reindex(U.g.unique()).fillna(0) < 30).sum()))
    print("motivi", S.motivo.value_counts().to_dict())


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
