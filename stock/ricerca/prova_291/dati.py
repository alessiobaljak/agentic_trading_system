"""Prova 291: universo, misura e scelte a ogni formazione (ultima seduta di aprile 2016-2024). Niente dopo il 31/12/2024, nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_291.dati frazionamenti | universo"""
import glob, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.serie_complete import barre, attacca_serie

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p291"
FINE = pd.Timestamp("2024-12-31")
K10 = ["10-K", "10-K/A", "10-KT", "10-KT/A"]
BIL = K10 + ["10-Q", "10-Q/A", "10-QT", "10-QT/A"]
RS = ["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"]
WA = "WeightedAverageNumberOfSharesOutstandingBasic"
MESI15 = pd.DateOffset(months=15)


def calendario():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2016-01-01") & (s.index <= FINE)]


def formazioni(K):
    return [K[(K.year == a) & (K.month == 4)][-1] for a in range(2016, 2025)]


def frazionamenti():
    """Frazionamenti, raggruppamenti e dividendi in azioni 2015-2024 (Alpaca): una richiesta ogni 4 secondi."""
    R, tok = [], None
    while True:
        p = dict(types="forward_split,reverse_split,stock_dividend", start="2015-01-01", end="2024-12-31", limit=1000)
        if tok:
            p["page_token"] = tok
        r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=p, timeout=90)
        if r.status_code == 429:
            time.sleep(20); continue
        r.raise_for_status(); j = r.json()
        for tipo, L in (j.get("corporate_actions") or {}).items():
            for x in L:
                fatt = 1 + float(x["rate"]) if tipo == "stock_dividends" else float(x["new_rate"]) / float(x["old_rate"])
                R.append((x.get("symbol"), x["ex_date"], fatt, tipo))
        tok = j.get("next_page_token")
        time.sleep(4)
        if not tok:
            break
    d = pd.DataFrame(R, columns=["simbolo", "giorno", "fattore", "tipo"]); d["giorno"] = pd.to_datetime(d.giorno)
    d = d[d.giorno <= FINE].drop_duplicates(["simbolo", "giorno"]); d.to_csv(C / "frazionamenti.csv", index=False)
    print("eventi", len(d), d.tipo.value_counts().to_dict(), "dal", d.giorno.min().date())


def conti(cartella, voci):
    col = ["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "name", "sic", "form", "period", "accettato"]
    P = []
    for f in sorted(glob.glob(str(D / cartella / "*.parquet"))):
        x = pd.read_parquet(f, columns=col)
        x = x[x.form.isin(BIL)]
        P.append(x if voci is None else x[x.tag.isin(voci)])
    return pd.concat(P, ignore_index=True)


def documenti():
    """Un rigo per deposito: da conti e conti_voci."""
    col = ["adsh", "cik", "name", "sic", "form", "period", "accettato"]
    P = []
    for cart in ("conti", "conti_voci"):
        for f in sorted(glob.glob(str(D / cart / "*.parquet"))):
            x = pd.read_parquet(f, columns=col)
            P.append(x[x.form.isin(BIL)].drop_duplicates("adsh"))
    return pd.concat(P, ignore_index=True).drop_duplicates("adsh").sort_values("accettato")


def ricerca():
    """Per ogni 10-K: ricerca dell'anno, anche quella dell'anno prima e le voci di controllo."""
    voci = RS + ["ResearchAndDevelopmentInProcess", "ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost"]
    P, A = [], []
    for f in sorted(glob.glob(str(D / "conti_voci" / "*.parquet"))):
        x = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "form", "period"])
        x = x[x.form.isin(K10)]
        A.append(x[(x.qtrs == 4)].adsh.drop_duplicates())
        P.append(x[x.tag.isin(voci) & (x.qtrs == 4) & (x.uom == "USD")])
    v = pd.concat(P).drop_duplicates(["adsh", "tag", "ddate"])
    prec = v.period.str[:4].astype(int) - 1
    ora = v[v.ddate == v.period].pivot(index="adsh", columns="tag", values="value")
    prima = v[v.tag.isin(RS) & (v.ddate.str[:4].astype(int) == prec) & (v.ddate.str[4:6] == v.period.str[4:6])]
    prima = prima.sort_values("tag").drop_duplicates("adsh").set_index("adsh").value.rename("rs_prima")
    return ora.join(prima, how="left"), set(pd.concat(A))


def numeri_azioni():
    a = pd.read_parquet(D / "azioni_frontespizio.parquet")
    a["data"] = pd.to_datetime(a.data)
    a["visto"] = pd.to_datetime(a.depositato).fillna(a.data + pd.Timedelta(75, "D"))
    a = a[(a.azioni > 0) & (a.visto <= FINE)].assign(fonte="frontespizio")[["cik", "data", "azioni", "visto", "fonte"]]
    x = conti("conti", ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", WA])
    x = x[x.uom == "shares"]
    x["data"] = pd.to_datetime(x.ddate, format="%Y%m%d", errors="coerce")
    b = x[(x.tag != WA) & (x.value > 0)].assign(fonte="conti", ordine=lambda y: (y.tag != "EntityCommonStockSharesOutstanding").astype(int))
    b = b.rename(columns={"value": "azioni", "accettato": "visto"})[["cik", "data", "azioni", "visto", "fonte", "ordine"]]
    w = x[(x.tag == WA) & (x.ddate == x.period)].sort_values(["adsh", "qtrs"]).drop_duplicates("adsh")
    w = w[["cik", "adsh", "accettato", "value", "period"]].rename(columns={"value": "media"})
    return a, b, w


def fattori(fraz, serie):
    """serie: barre di un titolo (indice data, c_r, c_a). Rende {giorno: fattore} dei frazionamenti confermati dal salto."""
    k = serie.c_a / serie.c_r
    salto = k / k.shift(1); grezzo = serie.c_r / serie.c_r.shift(1)
    out = {}
    for g, f in fraz:
        i = serie.index.searchsorted(g)
        for j in (i, i + 1, i - 1):
            if 0 < j < len(serie) and abs(f - 1) > 1e-9:
                if abs(np.log(salto.iat[j] / f)) < 0.05 or (abs(np.log(f)) > 0.18 and abs(np.log(grezzo.iat[j] * f)) < 0.2):
                    out[serie.index[j]] = f
                    break
    return out


def universo():
    cal = calendario(); K = cal.index
    b = barre(["col", "simbolo", "data", "c_r", "c_a", "dollari"])
    b = b[b.data <= FINE]
    nome = b.groupby("col").simbolo.first()
    doc = documenti()
    rs, con_dati = ricerca()
    fr, ct, wa = numeri_azioni()
    fraz = pd.read_csv(C / "frazionamenti.csv", parse_dates=["giorno"], keep_default_na=False)
    per_sim = {s: list(zip(x.giorno, x.fattore)) for s, x in fraz.groupby("simbolo")}
    righe, conteggi = [], []
    for g in formazioni(K):
        i = K.get_loc(g); v = K[i - 1]; finestra = K[i - 63:i]
        w = b[b.data.isin(finestra)]
        dol = w.groupby("col").dollari.sum()
        u = b[b.data == v][["col", "data", "c_r", "c_a", "dollari"]].assign(dol=lambda x: x.col.map(dol))
        u = u[u.c_r > 0].sort_values("dol", ascending=False).drop_duplicates(["c_r", "dollari"])
        u = attacca_serie(u)
        senza_societa = int(u.head(1500).cik.isna().sum())
        u = u[u.cik.notna()].copy(); u["cik"] = u.cik.astype("int64")
        d = doc[(doc.accettato < g) & (doc.accettato >= g - MESI15)]
        ult = d.drop_duplicates("cik", keep="last").set_index("cik")
        u = u[u.cik.isin(ult.index)].drop_duplicates("cik").head(1500)
        u["sic"] = pd.to_numeric(u.cik.map(ult.sic), errors="coerce"); u["nome"] = u.cik.map(ult["name"])
        n_top = len(u)
        u = u[~u.sic.between(6000, 6999)]; n_nf = len(u)
        u = u[u.c_r >= 5]; n_px = len(u)
        # ricerca: esercizio più recente, ultima versione che ha la voce
        k = d[d.form.isin(K10) & d.adsh.isin(con_dati)]
        recente = k.groupby("cik").period.max()
        k = k[k.period == k.cik.map(recente)].join(rs, on="adsh")
        k["rs"] = k[RS[0]].where(k[RS[0]].notna(), k.get(RS[1]))
        k = k[k.rs > 0].drop_duplicates("cik", keep="last").set_index("cik")
        u = u[u.cik.isin(k.index)].copy()
        for c_, da in (("rs", "rs"), ("adsh", "adsh"), ("form", "form"), ("period", "period"), ("accettato", "accettato"), ("rs_tot", RS[0]), ("rs_escl", RS[1]),
                       ("rs_prima", "rs_prima"), ("in_corso", "ResearchAndDevelopmentInProcess")):
            u[c_] = u.cik.map(k[da]) if da in k.columns else np.nan
        n_rs = len(u)
        # numero di azioni
        a = fr[(fr.visto < g) & (fr.data >= g - MESI15)].sort_values(["data", "visto"]).drop_duplicates("cik", keep="last").set_index("cik")
        c2 = ct[(ct.visto < g) & (ct.data >= g - MESI15) & (ct.data <= v)].sort_values(["data", "ordine", "visto"], ascending=[True, False, True]).drop_duplicates("cik", keep="last").set_index("cik")
        a = pd.concat([a, c2[~c2.index.isin(a.index)][["data", "azioni", "visto", "fonte"]]])
        u = u[u.cik.isin(a.index)].copy(); n_az = len(u)
        u["azioni"] = u.cik.map(a.azioni); u["data_azioni"] = u.cik.map(a.data); u["fonte"] = u.cik.map(a.fonte)
        m = wa[(wa.accettato < g) & (wa.accettato >= g - MESI15)].sort_values(["period", "accettato"]).drop_duplicates("cik", keep="last").set_index("cik")
        u["media"] = u.cik.map(m.media)
        r = u.azioni / u.media
        u["fuori_nota"] = (u.azioni < 1e6) | (u.media < 1e6) | (r > 2) | (r < 0.5)
        # frazionamenti fra la data del numero e il giorno del prezzo
        interessati = {c: per_sim[nome[c].split("~")[0]] for c in u.col if nome[c].split("~")[0] in per_sim}
        serie = {c: x.set_index("data")[["c_r", "c_a"]].sort_index() for c, x in b[b.col.isin(interessati)].groupby("col")}
        fatt = []
        for c, dt in zip(u.col, u.data_azioni):
            f = 1.0
            if c in serie:
                for gg, z in fattori(interessati[c], serie[c]).items():
                    if dt < gg <= v:
                        f *= z
            fatt.append(f)
        u["fraz"] = fatt
        u["valore"] = u.c_r * u.azioni * u.fraz
        u["misura"] = u.rs / u.valore
        u["simbolo"] = u.col.map(nome)
        u["senza_media"] = u.media.isna()
        conteggi.append(dict(anno=g.year, g=str(g.date()), senza_societa_fra_le_prime=senza_societa, prime=n_top, non_fin=n_nf, prezzo5=n_px, con_ricerca=n_rs,
                             con_azioni=n_az, fuori_nota=int(u.fuori_nota.sum()), senza_media=int(u.senza_media.sum()), con_misura=int((~u.fuori_nota).sum()),
                             conti=int((u.fonte == "conti").sum()), frazionati=int((u.fraz != 1).sum())))
        righe.append(u.drop(columns=["data", "dollari"]).assign(g=g, v=v))
    U = pd.concat(righe, ignore_index=True)
    U.to_parquet(C / "universo.parquet", index=False)
    pd.DataFrame(conteggi).to_csv(C / "conteggi.csv", index=False)
    print(pd.DataFrame(conteggi).drop(columns="g").T.to_string(header=False))


if __name__ == "__main__":
    {"frazionamenti": frazionamenti, "universo": universo}[sys.argv[1]]()
