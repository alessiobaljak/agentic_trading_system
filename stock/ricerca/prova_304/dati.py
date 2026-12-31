"""Prova 304: universo e segnale di ogni giro, e i prezzi delle aste di quei giorni. Niente dopo il 31/12/2024, nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_304.dati universo | aste"""
import glob
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.rettifiche import ELENCO, correggi
from stock.ricerca.scarica_opzioni import chiedi

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
P = DATI / "p304"
FINE = pd.Timestamp("2024-12-31")
FONDI = re.compile(r"\bETF\b|\bETN\b|ISHARES|SPDR|PROSHARES|DIREXION|POWERSHARES|VANECK|WISDOMTREE|\bFUND\b|INDEX|WARRANT|\bUNITS?\b|PREFERRED|\bRIGHTS?\b|NOTES DUE", re.I)
RICAVI = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]


def calendario():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date").sort_index()
    return s[(s.index >= "2016-01-01") & (s.index <= FINE)]


def giri(K):
    """Il primo giorno di borsa di marzo, giugno, settembre e dicembre, da marzo 2016."""
    s = pd.Series(K, index=K)
    primi = s.groupby([K.year, K.month]).first()
    return [g for g in primi if g.month in (3, 6, 9, 12) and g >= pd.Timestamp("2016-03-01")]


def ricavi_grezzi(cik):
    righe = []
    for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet"))):
        x = pd.read_parquet(f, columns=["cik", "tag", "ddate", "qtrs", "uom", "value", "accettato", "adsh"])
        righe.append(x[x.cik.isin(cik) & x.tag.isin(RICAVI) & (x.uom == "USD") & x.qtrs.isin([1, 2, 3, 4])])
    x = pd.concat(righe, ignore_index=True)
    x["fine"] = pd.to_datetime(x.ddate.astype(str), format="%Y%m%d", errors="coerce")
    return x.dropna(subset=["fine", "accettato"])


def ricavi_a(x, giorno):
    """{cik: ricavi degli ultimi quattro trimestri} noti prima del giorno."""
    x = x[x.accettato < giorno]
    x = x.sort_values(["accettato", "value"])                # per (periodo, durata) vale l'ultimo bilancio; dentro quello, la voce più grande
    x = x.drop_duplicates(["cik", "fine", "qtrs"], keep="last")
    fuori = {}
    for cik, g in x.groupby("cik"):
        anni = g[g.qtrs == 4].sort_values("fine")
        if not len(anni):
            continue
        anno = anni.iloc[-1]
        valore, fine = anno.value, anno.fine
        dopo = g[(g.qtrs < 4) & (g.fine > anno.fine + pd.Timedelta(45, "D"))]
        if len(dopo):
            ultimo = dopo.fine.max()
            k = int(round((ultimo - anno.fine).days / 91.3))
            ora = dopo[(dopo.fine == ultimo) & (dopo.qtrs == k)]
            prima = g[(g.qtrs == k) & ((g.fine - (ultimo - pd.DateOffset(years=1))).abs() <= pd.Timedelta(20, "D"))]
            if len(ora) and len(prima):
                valore, fine = anno.value + ora.value.iloc[-1] - prima.value.iloc[-1], ultimo
        if fine >= giorno - pd.DateOffset(months=18) and valore > 0:
            fuori[cik] = float(valore)
    return fuori


def barre():
    """Barre complete (giorni x serie) con le rettifiche degli scorpori sbagliati."""
    p = pd.read_parquet(DATI / "barre_complete.parquet")
    p = p[p.data <= FINE]
    K = calendario().index
    p = p[p.data.isin(K)]
    nome = p.groupby("col").simbolo.last()
    T = {k: p.pivot(index="data", columns="col", values=k).reindex(K) for k in ("o_a", "c_a", "c_r", "dollari")}
    R = pd.read_csv(ELENCO, keep_default_na=False)
    colonne = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g > FINE or g not in K:
            continue
        for c in nome.index[nome == {"UTX": "RTX"}.get(s, s)]:
            if T["c_r"].at[g, c] > 0:
                colonne.setdefault(s, c)
    cc = pd.DataFrame({s: T["c_a"][c] for s, c in colonne.items()})
    oo = pd.DataFrame({s: T["o_a"][c] for s, c in colonne.items()})
    cc2, _ = correggi(cc, oo)
    for s, c in colonne.items():
        T["c_a"][c] = cc2[s]
    return T, nome


def universo():
    T, nome = barre()
    K = T["c_a"].index
    L = pd.read_parquet(DATI / "legame_serie.parquet")
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = {s for s in nome.unique() if FONDI.search(str(nomi.get(s, "")))}
    sic = pd.concat([pd.read_parquet(f, columns=["cik", "sic"]).drop_duplicates() for f in glob.glob(str(DATI / "conti" / "*.parquet"))])
    cik_fondo = set(sic[sic.sic.astype(str).isin(["6722", "6726", "6221"])].cik)
    leg = pd.read_csv(QUI / "legami.csv", parse_dates=["da", "a", "ultimo"])
    imp = pd.read_parquet(P / "destinatari.parquet")
    from stock.ricerca.prova_304.legame import norma
    imp = imp[imp.nome.notna()].copy()
    mappa = {n: norma(n) for n in imp.nome.unique()}
    imp["destinatario"] = imp.nome.map(mappa)
    imp = imp[imp.destinatario.isin(set(leg.destinatario))]
    imp = imp.groupby(["trimestre", "destinatario"], as_index=False).impegni.sum()
    fine_t = {q: pd.Period(q, "Q").end_time.normalize() for q in imp.trimestre.unique()}
    R = ricavi_grezzi(set(leg.cik))
    righe, riassunto = [], []
    for g in giri(K):
        i = K.get_loc(g)
        prima = slice(max(0, i - 63), i)                                        # fino al giorno prima
        dol = T["dollari"].iloc[prima]
        presenti = (dol.count() >= 20) & (T["c_r"].iloc[i - 1] >= 5)
        u = dol.mean()[presenti].dropna()
        vivi = L[(L.da <= g) & (L.a >= g - pd.Timedelta(10, "D"))].drop_duplicates("col").set_index("col").cik
        u = pd.DataFrame({"dollari": u, "cik": vivi.reindex(u.index)}).dropna()
        u = u[~nome.reindex(u.index).isin(fondo) & ~u.cik.isin(cik_fondo)]
        u = u.sort_values("dollari", ascending=False).drop_duplicates("cik").head(2000)
        usabili = sorted(q for q in fine_t if fine_t[q] + pd.DateOffset(months=6) < g)
        A, B = usabili[-4:], usabili[-8:-4]
        assert len(A) == 4 and len(B) == 4, (g, usabili)
        t = leg[(leg.da <= g) & (leg.a >= g) & leg.cik.isin(set(vivi))].sort_values("ultimo").drop_duplicates("destinatario", keep="last")
        x = imp[imp.trimestre.isin(A + B)].merge(t[["destinatario", "cik"]], on="destinatario")
        x["quale"] = np.where(x.trimestre.isin(A), "A", "B")
        s = x.groupby(["cik", "quale"]).impegni.sum().unstack(fill_value=0.0)
        ric = ricavi_a(R[R.cik.isin(s.index)], g)
        legate = 0
        for col, r in u.iterrows():
            cik = int(r.cik)
            if cik not in s.index:
                continue
            legate += 1
            if cik not in ric:
                continue
            a, b = float(s.at[cik, "A"]) if "A" in s else 0.0, float(s.at[cik, "B"]) if "B" in s else 0.0
            if a >= 0.05 * ric[cik]:
                righe.append((g, col, nome[col], cik, a, b, ric[cik], (a - b) / ric[cik]))
        riassunto.append((g, len(u), legate, sum(1 for z in righe if z[0] == g)))
    U = pd.DataFrame(righe, columns=["g", "col", "simbolo", "cik", "impegni", "impegni_prima", "ricavi", "segnale"])
    U.to_parquet(P / "universo.parquet", index=False)
    Z = pd.DataFrame(riassunto, columns=["giro", "scambiate", "legate", "universo"])
    Z.to_csv(QUI / "universo_per_giro.csv", index=False)
    n = Z.universo
    print("giri", len(Z), "| universo min", n.min(), "mediana", n.median(), "max", n.max(), "| società diverse", U.cik.nunique())


def aste():
    """La chiusura d'asta (grezza) di ogni giro, e del 31/12/2024, per le società dell'universo di quel giro e di quello prima."""
    from stock.ricerca.scarica_aste import scegli
    U = pd.read_parquet(P / "universo.parquet")
    G = giri(calendario().index)
    giorni = G + [FINE]
    righe = []
    for i, g in enumerate(giorni):
        sim = sorted(set(U[U.g.isin(giorni[max(0, i - 1):i + 1])].simbolo))
        for k in range(0, len(sim), 100):
            gruppo, tok = sim[k:k + 100], None
            while True:
                par = dict(symbols=",".join(gruppo), start=str(g.date()), end=str(g.date()) + "T23:59:00Z", limit=10000, feed="sip")
                if tok:
                    par["page_token"] = tok
                time.sleep(4.5)                                                  # meno di 15 richieste al minuto
                j = chiedi("v2/stocks/auctions", par)
                for s, v in (j.get("auctions") or {}).items():
                    for r in v:
                        p = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]
                        righe.append((s, pd.Timestamp(r["d"]), p))
                tok = j.get("next_page_token")
                if not tok:
                    break
    A = pd.DataFrame(righe, columns=["simbolo", "g", "asta"]).dropna().drop_duplicates(["simbolo", "g"])
    A.to_parquet(P / "aste.parquet", index=False)
    print("aste", len(A), "su", len(giorni), "giorni")


if __name__ == "__main__":
    {"universo": universo, "aste": aste}[sys.argv[1]]()
