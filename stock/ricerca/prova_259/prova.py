"""Prova 259: le tre versioni, la lettura scritta prima, il rimescolato. Uso: python3 -m stock.ricerca.prova_259.prova"""
import csv, hashlib, json, math, time, warnings

import numpy as np, pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, prob_non_fortuna, sharpe
from stock.ricerca.prova_259.motore import VERSIONI, Mercato, riassunto, simula
from stock.ricerca.prova_259.prepara import D, INIZIO, QUI, carica

SEME, GIRI = 259, 1000


def prepara_mercato():
    s, M = carica()
    cal = s.index
    U = pd.read_parquet(D / "universo.parquet")
    a = pd.read_parquet(D / "aste.parquet")
    col = np.unique(U.j.to_numpy())                              # solo i titoli che sono stati nei 500
    nomi = M["cr"].columns[col]
    ca, cr = M["ca"].to_numpy()[:, col], M["cr"].to_numpy()[:, col]
    asta = a.pivot(index="g", columns="sim", values="ch").reindex(index=cal, columns=nomi).to_numpy("float64")
    pos = {j: k for k, j in enumerate(col)}
    U["k"] = U.j.map(pos)
    G = pd.read_csv(QUI / "gruppi.csv", keep_default_na=False)
    G["k"] = G.j.map(pos)
    m = Mercato(ca, cr, asta, s["Adj Close"].to_numpy(), s["Close"].to_numpy(), cal)
    return s, cal, m, U, G, nomi


def anni_composti(x, c):
    return {int(a): float((1 + x[x.index.year == a]).prod() - (1 + c[x.index.year == a]).prod()) for a in sorted(set(x.index.year))}


def registra(variante, parametri, misure, esito, note):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    par = json.dumps(parametri, sort_keys=True)
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta", "scala", "commit", "seme", "giorni", "misure", "esito", "note"])
        w.writerow([time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), 259, variante, par, hashlib.sha256(par.encode()).hexdigest()[:12],
                    "giornaliera", "non letto", SEME, misure.get("giorni", ""), json.dumps(misure), esito, note])


def main():
    warnings.filterwarnings("ignore", category=FutureWarning)
    s, cal, m, U, G, nomi = prepara_mercato()
    C = pd.read_csv(QUI / "calendario.csv", parse_dates=["entrata", "uscita"])
    i0, iN = cal.get_loc(INIZIO), len(cal) - 1
    date = cal[i0 + 1:]
    gr = {k: x.k.to_numpy() for k, x in G.groupby(["mese", "gruppo"])}
    finestre = [(r.i_entrata, r.i_uscita, gr[(r.mese, "vicini")], gr[(r.mese, "lontani")]) for r in C.itertuples()]
    serie, conti, stati = {}, {}, {}
    casi = [(v, v, {}) for v in VERSIONI] + [(f"{v}_prestito_zero", v, dict(prestito=0.0)) for v in ("V1", "V2")] + [(f"{v}_debito_compensato", v, dict(compensato=True)) for v in ("V1", "V2")]
    for nome, v, kw in casi:
        eq, st = simula(m, finestre, i0, iN, v, **kw)
        serie[nome] = pd.Series(eq[1:] / eq[:-1] - 1, index=date); conti[nome] = eq; stati[nome] = st
    spy = s["Adj Close"].iloc[i0:]
    xs = spy.pct_change().iloc[1:]
    c = contanti_giornalieri(date)
    vault.controlla_serie(xs); vault.controlla_serie(serie["V1"])
    pd.DataFrame(serie).assign(SPY=xs, contanti=c).to_csv(QUI / "serie.csv.gz")
    R = {"SPY": riassunto(spy.to_numpy())}
    for n in serie:
        R[n] = riassunto(conti[n])
    base = ["V1", "V2", "V3"]
    sh = [sharpe(serie[v] - c) for v in base]
    diff = {v: serie[v] - xs for v in base}
    shd = [sharpe(diff[v]) for v in base]
    E = {}
    for v in base:
        r = esame(serie[v], confronto=xs, contanti=c, sharpe_versioni=sh, n_versioni=3)
        d = esame(diff[v], sharpe_versioni=shd, n_versioni=3)
        iv, mi = r["in_vigore"], r["misure"]
        n = min(iv["giorni_efficaci"], mi["giorni"])
        cap = dict(giorni=n, t=mi["sharpe"] * math.sqrt(n / 252), prob=prob_non_fortuna(mi["sharpe"], n, mi["asimmetria"], mi["curtosi"]),
                   batte_spy=prob_non_fortuna(mi["sharpe"], n, mi["asimmetria"], mi["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"]))
        g = giudizio(r)
        E[v] = dict(esame=r, giudizio=g, cappato=cap, differenza_sconto=d["esame"]["sconto"], sharpe_oltre=mi["sharpe"],
                    spy_sharpe_oltre=r["confronto_spy"]["misure"]["sharpe"], prob_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"],
                    anni_composti=anni_composti(serie[v], c), anni_composti_vs_spy={int(a): float((1 + serie[v][date.year == a]).prod() - (1 + xs[date.year == a]).prod()) for a in sorted(set(date.year))})
    anni = {n: {int(a): round(float((1 + x[date.year == a]).prod() - 1), 4) for a in sorted(set(date.year))} for n, x in {**{v: serie[v] for v in base}, "SPY": xs, "contanti": c}.items()}
    # la gamba vicini meno lontani, lorda, dentro e fuori la finestra
    px = m.ca
    ret = np.full(px.shape, np.nan); ret[1:] = np.where(m.presente[1:], px[1:] / px[:-1] - 1, np.nan)
    gamba = pd.Series(np.nan, index=date); dentro = pd.Series(False, index=date)
    for r in C.itertuples():
        sed = np.flatnonzero(cal.to_period("M") == pd.Period(r.mese, "M"))
        v = np.nanmean(ret[np.ix_(sed, gr[(r.mese, "vicini")])], axis=1)
        l = np.nanmean(ret[np.ix_(sed, gr[(r.mese, "lontani")])], axis=1)
        gamba[cal[sed]] = v - l
        dentro[cal[r.i_entrata + 1:r.i_uscita + 1]] = True
    assert gamba.notna().all()
    Ga = {}
    for nome, mask in (("dentro", dentro), ("fuori", ~dentro)):
        x = gamba[mask]
        Ga[nome] = dict(sedute=len(x), media_giorno=float(x.mean()), annuo=float(x.mean() * 252), t=float(x.mean() / x.std() * math.sqrt(len(x))),
                        per_anno={int(a): round(float(y.sum()), 4) for a, y in x.groupby(x.index.year)})
    Ga["spy_medio_giorno"] = dict(dentro=float(xs[dentro].mean()), fuori=float(xs[~dentro].mean()))
    # giorni peggiori
    peg = serie["V1"].nsmallest(10)
    peggiori = [(str(g.date()), round(float(v), 4), round(float(xs[g]), 4), bool(dentro[g])) for g, v in peg.items()]
    mesi = {k: {n: round(float((1 + serie[n][k]).prod() - 1), 4) for n in base} | {"SPY": round(float((1 + xs[k]).prod() - 1), 4)} for k in ("2020-04", "2020-11", "2021-01")}
    # rimescolato
    rng = np.random.default_rng(SEME)
    liscio = Mercato(m.ca0, m.cr0, m.cr0, m.spy_a, m.spy_r, cal)   # asta = chiusura giornaliera, spese d'asta
    per_mese = []
    periodo = cal.to_period("M")
    for r in C.itertuples():
        sed = np.flatnonzero(periodo == pd.Period(r.mese, "M"))
        per_mese.append((sed, U[U.mese == r.mese].k.to_numpy()))
    rs = R["SPY"]
    passa, fin = 0, []
    for giro in range(GIRI):
        F = []
        for sed, pool in per_mese:
            a = int(sed[rng.integers(0, len(sed) - 5)])
            x = rng.choice(pool, 60, replace=False)
            F.append((a - 1, a + 5, x[:30], x[30:]))
        eq, _ = simula(liscio, F, i0, iN, "V1")
        q = riassunto(eq)
        passa += q["annuo"] > rs["annuo"] and q["discesa"] >= rs["discesa"]
        fin.append((q["annuo"], q["discesa"]))
    fin = np.array(fin)
    eq_l, _ = simula(liscio, finestre, i0, iN, "V1")
    Ri = dict(giri=GIRI, passano=int(passa), annuo_mediano=float(np.median(fin[:, 0])), annuo_95=float(np.quantile(fin[:, 0], 0.95)),
              sopra_spy=int((fin[:, 0] > rs["annuo"]).sum()), discesa_mediana=float(np.median(fin[:, 1])), v1_vera_stessi_prezzi=riassunto(eq_l))
    pd.DataFrame(fin, columns=["annuo", "discesa"]).to_csv(QUI / "rimescolato.csv", index=False)
    # conteggi
    K = {n: {k: (v if k not in ("esposizione_corta", "per_titolo") else None) for k, v in st.items()} for n, st in stati.items()}
    for n, st in stati.items():
        K[n]["esposizione_corta"] = float(np.mean(st["esposizione_corta"])) if st["esposizione_corta"] else 0.0
        del K[n]["per_titolo"]
    # quanto pesano le serie con lo scorporo non corretto (IAC 1/7/2020, TNL 1/6/2018, UA 8/4/2016): sola diagnosi
    colpiti = {("IAC", "2020-07-01"), ("TNL", "2018-06-01"), ("UA", "2016-04-08")}
    Di = []
    for r in C.itertuples():
        for sim, giorno in colpiti:
            x = G[(G.mese == r.mese) & (G.sim == sim)]
            if len(x) and cal[r.i_segnale - 251] <= pd.Timestamp(giorno) <= pd.Timestamp(r.segnale):
                k = int(x.k.iloc[0])
                Di.append((r.mese, sim, x.gruppo.iloc[0], round(float(stati["V1"]["per_titolo"].get((r.i_entrata, k), 0.0)), 5)))
    out = dict(riassunti=R, esami=E, anni=anni, gamba=Ga, peggiori=peggiori, mesi=mesi, rimescolato=Ri, conteggi=K, scorpori=Di, sharpe_differenze=shd, sharpe_versioni=sh)
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    # registro delle versioni
    for n in serie:
        v = n.split("_")[0]
        info = n != v
        registra(n, dict(VERSIONI[v], prestito=0.0 if "prestito_zero" in n else 0.03, debito_compensato="compensato" in n),
                 dict(giorni=len(date), **R[n]), "solo informazione" if info else E[v]["giudizio"]["scritta"], "accanto" if info else ("fissata" if v == "V1" else "riportata"))
    registra("V1_rimescolato", dict(giri=GIRI, seme=SEME), dict(giorni=len(date), passano=Ri["passano"]), f"criterio 1 passa in {passa} giri su {GIRI}", "controllo scritto")
    for n, q in R.items():
        print(f"{n:22s} annuo {q['annuo']:+.4f} tot {q['rendimento']:+.3f} discesa {q['discesa']:.3f} sharpe {q['sharpe']:.2f} finale {q['finale']:.0f}")
    for v in base:
        e = E[v]
        print(v, "P(batte SPY)", round(e["prob_spy"], 3), "P diff sconto", round(e["differenza_sconto"]["probabilita"], 3), "|", e["giudizio"]["scritta"])
    print("rimescolato: passano", passa, "su", GIRI)


if __name__ == "__main__":
    main()
