"""Prova 294: universo di fine mese, consiglieri in comune, punteggio e valore di borsa. Nessun rendimento di strategia. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_294.dati  (scrive dati/p294/universo.parquet e conteggi.csv)"""
import glob, json, re, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.serie_complete import barre, attacca_serie
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_283.universo import conti
from stock.ricerca.prova_291.dati import fattori

R = Path("/home/user/agentic_trading_system/stock/ricerca")
D, C = R / "dati", R / "dati/p294"
FINE = pd.Timestamp("2024-12-31")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FONDO = re.compile(r"\b(ETF|ETN|ETFS|FUND|FUNDS|PROSHARES|ISHARES|SPDR|INDEX|INVESCO QQQ|DIREXION|VANECK|WISDOMTREE)\b", re.I)


def calendario():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2016-01-01") & (s.index <= FINE)]


def carica_barre(cal):
    b = barre(["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    b = b[(b.data <= FINE) & (b.dollari > 0) & b.data.isin(cal.index)].copy()
    # scorpori corretti nel verso sbagliato
    E = pd.read_csv(ELENCO, keep_default_na=False)
    base = b.simbolo.str.split("~").str[0]
    n = 0
    for s, g in E[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        m = base == {"UTX": "RTX"}.get(s, s)
        for col in b.col[m & (b.data == g)].unique():
            x = b[b.col == col].set_index("data")[["c_a", "o_a"]]
            cc, oo = x[["c_a"]].rename(columns={"c_a": s}), x[["o_a"]].rename(columns={"o_a": s})
            prima = cc[s][:g - pd.Timedelta(days=1)].dropna()
            if prima.empty:
                continue
            f = oo.at[g, s] / prima.iloc[-1]
            if not f > 0:
                continue
            q = (b.col == col) & (b.data < g)
            b.loc[q, "c_a"] *= f; b.loc[q, "o_a"] *= f; n += 1
    print("giorni con la correzione sbagliata resi neutri:", n)
    return b


def fondo_nomi():
    t = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False)
    return {s for s, n in zip(t.simbolo, t.nome) if FONDO.search(n)}


def settori(ciks):
    """SIC di oggi: dal file unico dei depositi già in casa; i mancanti si chiedono alla SEC, una richiesta ogni 2 secondi."""
    a = pd.read_csv(D / "p184/settori.csv")
    S = {int(c): (None if pd.isna(s) else int(s)) for c, s in zip(a.cik, a.sic)}
    f = C / "settori_aggiunti.json"
    A = json.loads(f.read_text()) if f.exists() else {}
    mancano = sorted(c for c in ciks if c not in S and str(c) not in A)
    print("SIC da chiedere alla SEC:", len(mancano), flush=True)
    for n, c in enumerate(mancano):
        time.sleep(2)
        r = requests.get(f"https://data.sec.gov/submissions/CIK{c:010d}.json", headers=UA, timeout=60)
        if r.status_code == 404:
            A[str(c)] = ""
        else:
            r.raise_for_status(); A[str(c)] = r.json().get("sic") or ""
        if n % 50 == 0 or n == len(mancano) - 1:
            f.write_text(json.dumps(A))
    S.update({int(c): (int(s) if s else None) for c, s in A.items()})
    return S


def numeri():
    a = pd.read_parquet(D / "azioni_frontespizio.parquet")
    a = a[a.depositato.notna() & (a.azioni >= 1e6)].assign(rif=lambda x: pd.to_datetime(x.data), visto=lambda x: x.depositato)[["cik", "rif", "azioni", "visto"]]
    _, v = conti()
    v = v.rename(columns={"value": "azioni", "accettato": "visto"})
    b = v[(v.ordine == 1) & (v.azioni >= 1e6)][["cik", "rif", "azioni", "visto"]]
    w = v[(v.ordine > 1) & (v.azioni >= 1e6)][["cik", "rif", "azioni", "visto"]]
    return [x.sort_values(["visto", "rif"]) for x in (a, b, w)]


def ultimo(t, g):
    x = t[(t.visto < g) & (t.rif >= g - pd.Timedelta(540, "D"))]
    return x.drop_duplicates("cik", keep="last").set_index("cik")


def moduli(tipo):
    return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(C / "moduli" / f"*_{tipo}.parquet")))], ignore_index=True)


def main():
    cal = calendario(); K = cal.index
    b = carica_barre(cal)
    controlla_serie(pd.DatetimeIndex(b.data.unique()))
    b["mese"] = b.data.dt.to_period("M")
    ultimi = pd.Series(K, index=K).groupby(K.to_period("M")).max()
    mesi = [m for m in ultimi.index if m <= pd.Period("2024-11", "M")]
    fondi = fondo_nomi()
    dm = b.groupby(["mese", "col"], as_index=False).agg(dol=("dollari", "sum"), simbolo=("simbolo", "last"))
    fine = b[b.data.isin(set(ultimi))][["mese", "col", "data", "c_r", "c_a"]]
    t = dm.merge(fine, on=["mese", "col"])
    t = t[t.mese.isin(mesi) & (t.c_r >= 5) & ~t.simbolo.str.split("~").str[0].isin(fondi)].reset_index(drop=True)
    t = attacca_serie(t)
    t = t[t.cik.notna()].astype({"cik": "int64"})
    # rendimento del mese t (gennaio 2016: dalla chiusura del 4 gennaio)
    chius = {m: b[b.data == g].set_index("col").c_a for m, g in ultimi.items()}
    chius[pd.Period("2015-12", "M")] = b[b.data == K[0]].set_index("col").c_a
    spy = cal["Adj Close"]
    S = settori(set(t.cik))
    t["sic"] = t.cik.map(S)
    t = t[~t.sic.isin([6221, 6726])]
    t = t.sort_values(["mese", "dol"], ascending=[True, False]).drop_duplicates(["mese", "cik"]).groupby("mese").head(1500).reset_index(drop=True)
    cons, ope = moduli("consiglieri"), moduli("trans")
    fr, ct, wa = numeri()
    fraz = pd.read_csv(D / "p291/frazionamenti.csv", parse_dates=["giorno"], keep_default_na=False)
    per_sim = {s: list(zip(x.giorno, x.fattore)) for s, x in fraz.groupby("simbolo")}
    base = t.col.map(t.drop_duplicates("col").set_index("col").simbolo).str.split("~").str[0]
    interessati = set(t.col[base.isin(per_sim)])
    F = {}
    for col, x in b[b.col.isin(interessati)].groupby("col"):
        s = x.set_index("data")[["c_r", "c_a"]].sort_index()
        F[col] = fattori(per_sim[x.simbolo.iloc[-1].split("~")[0]] if x.simbolo.iloc[-1].split("~")[0] in per_sim else [], s)
    righe, conta = [], []
    for m in mesi:
        g = ultimi[m]; u = t[t.mese == m].copy()
        prec = chius[m - 1]
        rs = float(spy[g] / (spy[ultimi[m - 1]] if m - 1 in ultimi.index else spy.iloc[0]) - 1)
        u["ret"] = u.c_a / u.col.map(prec) - 1
        u["ecc"] = u.ret - rs
        # consiglieri
        d = cons[(cons.data <= g) & (cons.data > g - pd.DateOffset(months=24))][["cik", "persona"]].drop_duplicates()
        nsoc = d.groupby("persona").cik.nunique()
        d = d[~d.persona.isin(nsoc[nsoc > 10].index) & d.cik.isin(u.cik)]
        p = d.merge(d, on="persona", suffixes=("", "_j"))
        p = p[p.cik != p.cik_j]
        sic2 = (u.set_index("cik").sic // 100)
        p["s"], p["s_j"] = p.cik.map(sic2), p.cik_j.map(sic2)
        ecc = u.set_index("cik").ecc
        for nome, q in (("", p[p.s.notna() & p.s_j.notna() & (p.s != p.s_j)]), ("_tutte", p)):
            coppie = q[["cik", "cik_j"]].drop_duplicates()
            gruppo = coppie.assign(e=coppie.cik_j.map(ecc)).groupby("cik").e
            u["score" + nome] = u.cik.map(gruppo.mean()); u["n_coll" + nome] = u.cik.map(coppie.groupby("cik").size()).fillna(0).astype(int)
            if not nome:
                comuni = q[["cik", "persona"]].drop_duplicates()
                o = ope[(ope.data <= g) & (ope.data > g - pd.DateOffset(months=6))]
                x = comuni.merge(o, on=["cik", "persona"])
                u["v3_compra"] = u.cik.isin(x.cik[x.TRANS_CODE == "P"]); u["v3_vende"] = u.cik.isin(x.cik[x.TRANS_CODE == "S"])
                n_coppie = len(coppie) // 2
        # valore di borsa
        a, c1, c2 = ultimo(fr, g), ultimo(ct, g), ultimo(wa, g)
        storia = pd.concat([x[x.visto < g][["cik", "azioni"]] for x in (fr, ct, wa)]).groupby("cik").azioni.median()
        def sano(x):                                           # errori di unità: oltre 100 volte dalla mediana della storia della società
            r = x.azioni / x.index.map(storia)
            return x[(r < 100) & (r > 0.01)]
        n = sano(a); c1s, c2s = sano(c1), sano(c2)
        n = pd.concat([n, c1s[~c1s.index.isin(n.index)]]); n = pd.concat([n, c2s[~c2s.index.isin(n.index)]])
        u["azioni"] = u.cik.map(n.azioni); u["rif"] = u.cik.map(n.rif); u["visto"] = u.cik.map(n.visto)
        med = u.cik.map(c2s.azioni); r = u.azioni / med
        unita = (r > 20) | (r < 0.05)
        u.loc[unita, "azioni"] = med[unita]; u.loc[unita, "visto"] = u.cik.map(c2s.visto)[unita]
        fatt = [float(np.prod([z for gg, z in F.get(c, {}).items() if dt < gg <= g] or [1.0])) for c, dt in zip(u.col, u.visto)]
        u["valore"] = u.c_r * u.azioni * np.array(fatt)
        u["g"] = g
        righe.append(u[["g", "col", "cik", "simbolo", "c_r", "ret", "sic", "valore", "score", "n_coll", "score_tutte", "n_coll_tutte", "v3_compra", "v3_vende"]])
        q = u[u.n_coll > 0]
        conta.append(dict(g=str(g.date()), universo=len(u), collegate=len(q), mediana=float(q.n_coll.median()), coppie=n_coppie, con_punteggio=int(q.score.notna().sum()),
                          collegate_senza_valore=int(q.valore.isna().sum()), unita=int(unita.sum()), senza_sic=int(u.sic.isna().sum()),
                          v3_compra=int(q.v3_compra.sum()), v3_vende=int(q.v3_vende.sum())))
    pd.concat(righe, ignore_index=True).to_parquet(C / "universo.parquet", index=False)
    pd.DataFrame(conta).to_csv(C / "conteggi.csv", index=False)
    x = pd.DataFrame(conta)
    print(x[x.g.str[:7].isin(["2016-01", "2016-12", "2020-06", "2024-11"])].T.to_string(header=False))


if __name__ == "__main__":
    main()
