"""Prova 296: il conto, le tre versioni, l'esame e il segnale rimescolato. Uso: python3 -m stock.ricerca.prova_296.conto"""
import json, warnings
import numpy as np, pandas as pd

from stock.ricerca.serie_complete import barre
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, misure, sharpe, prob_non_fortuna, per_anno
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_296.casi import calendario
from stock.ricerca.prova_296.aste_mancanti import aste
from stock.ricerca.prova_296.dati import D, QUI, R

SEC, FINRA, FINRA_MAX, CAT, COMM = 20.6e-6, 0.000166, 8.30, 0.000003, 0.0043
NOMI = ["V1", "V2", "V3"]


def mercato():
    K = calendario()
    y = pd.read_csv(R / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
    _, a = aste(); a = a.reindex(K)
    ap = a.ap.astype(float).where(a.ap > 0, y.Open); ch = a.ch.astype(float).where(a.ch > 0, y.Close)
    tot = y["Adj Close"].pct_change(); div = tot - y.Close.pct_change(); div = div.where(div > 0.001, 0.0)
    giorno = ch / ap - 1; notte = (1 + tot) / (1 + giorno) - 1
    return pd.DataFrame(dict(notte=notte, giorno=giorno, div=div, ap=ap, ch=ch, chp=ch.shift(1))).iloc[1:]


def tabella():
    K = calendario(); prec = pd.Series(K[:-1], index=K[1:])
    u = pd.read_parquet(D / "universo_corretto.parquet"); u["ieri"] = u.data.map(prec); u = u[u.ieri.notna()]
    a, _ = aste(); b = barre(["col", "data", "c_r"]); b = b[b.col.isin(set(u.col))]
    u = u.merge(a[["col", "g", "ch"]].rename(columns={"g": "ieri"}), on=["col", "ieri"], how="left")
    u = u.merge(a[["col", "g", "ap"]].rename(columns={"g": "data"}), on=["col", "data"], how="left")
    u = u.merge(b.rename(columns={"data": "ieri", "c_r": "barra"}), on=["col", "ieri"], how="left")
    u["ch"], u["ap"] = u.ch.astype(float).round(4), u.ap.astype(float).round(4)
    u["valida"] = ((u.ch / u.barra - 1).abs() <= 0.10) & (u.ap > 0)
    controlla_serie(pd.DatetimeIndex(u.data), prova=296)
    return u.sort_values(["data", "col"]).reset_index(drop=True)


def scelte(u):
    v1 = u.ordinaria / u.prima >= 0.005
    m = {"V1": v1, "V2": u.ordinaria / u.prima >= 0.01, "V3": v1 | (u.speciale / u.prima >= 0.02)}
    return {k: u[x & ~u.spezzata] for k, x in m.items()}


def notti(x):
    """Per notte: peso di ogni titolo e gli array dei casi con le due aste."""
    out = {}
    for t, g in x.groupby("data", sort=True):
        v = g[g.valida]
        out[t] = (min(0.05, 1.0 / len(g)), v.ch.to_numpy(), v.ap.to_numpy(), v.cassa.to_numpy())
    return out


def conto(N, M, netto=0.85, spy_netto=False, intere=True):
    V = 10000.0; serie = np.empty(len(M)); spese = 0.0; comprati = no = 0; pesi = []
    for i, r in enumerate(M.itertuples()):
        notte = r.notte - (0.15 * r.div if spy_netto else 0.0)
        val = V * (1 + notte)
        if r.Index in N:
            w, ch, ap, cassa = N[r.Index]
            q = w * V / ch
            if intere: q = np.floor(q + 1e-9)
            speso = float((q * ch).sum())
            if speso > 0:
                incasso = float((q * (ap + netto * cassa)).sum())
                s1, s2 = speso / r.chp, incasso / r.ap
                f = float((q * (2 * COMM + 2 * CAT) + SEC * q * ap + np.minimum(FINRA * q, FINRA_MAX)).sum())
                f += s1 * (COMM + CAT) + SEC * speso + min(FINRA * s1, FINRA_MAX) + s2 * (COMM + CAT)
                val = (V - speso) * (1 + notte) + incasso - f; spese += f
            comprati += int((q > 0).sum()); no += int((q <= 0).sum()); pesi.append(speso / V)
        fine = val * (1 + r.giorno)
        serie[i] = fine / V - 1; V = fine
    return pd.Series(serie, index=M.index), dict(operazioni=comprati, non_comprabili=no, spese=spese, finale=V, parte_nei_titoli=float(np.mean(pesi)) if pesi else 0.0)


def riga(x):
    m = misure(x)
    return dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"])


def passa1(x, s):
    a, b = riga(x), riga(s)
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def anni(x):
    return (1 + x).groupby(x.index.year).prod() - 1


def main():
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    M = mercato(); u = tabella(); S = scelte(u)
    spy = (1 + M.notte) * (1 + M.giorno) - 1; spyn = (1 + M.notte - 0.15 * M["div"]) * (1 + M.giorno) - 1
    C = contanti_giornalieri(M.index); zero = C * 0
    N = {k: notti(x) for k, x in S.items()}
    X, I = {}, {}
    for k in NOMI: X[k], I[k] = conto(N[k], M)
    out = {"spy": riga(spy), "spy_netto": riga(spyn), "giorni": len(M), "versioni": {}}
    sh_c = [sharpe(X[k] - C) for k in NOMI]; sh_d = [sharpe(X[k] - spy) for k in NOMI]
    for k in NOMI:
        x = X[k]; casi = S[k]
        z = esame(x, confronto=spy, contanti=zero, sharpe_versioni=[sharpe(X[j]) for j in NOMI], n_versioni=3)
        diff = esame(x - spy, sharpe_versioni=sh_d, n_versioni=3)
        e = esame(x, confronto=spy, contanti=C, sharpe_versioni=sh_c, n_versioni=3); g = giudizio(e)
        n = len(x); xc = x - C
        def tetto(es, serie, soglia):
            m = misure(serie); ne = min(es["in_vigore"]["giorni_efficaci"], n)
            return prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=soglia)
        lordo, _ = conto(N[k], M, netto=1.0); tn, _ = conto(N[k], M, spy_netto=True); fr, _ = conto(N[k], M, intere=False)
        comp1 = anni(x) - anni(C); comp2 = anni(xc)
        out["versioni"][k] = dict(
            **riga(x), **I[k], casi=len(casi), senza_asta=int((~casi.valida).sum()), notti=len(N[k]), lettura1=passa1(x, spy),
            prob_sopra_spy=z["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_sopra_spy_tetto=tetto(z, x, sharpe(spy)),
            prob_differenza=diff["esame"]["sconto"]["probabilita"], sharpe_differenza=sh_d[NOMI.index(k)],
            prob_sopra_spy_con_contanti=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            t=e["in_vigore"]["t_robusto"], t_tetto=sharpe(xc) * np.sqrt(min(e["in_vigore"]["giorni_efficaci"], n) / 252), prob_esame=e["esame"]["sconto"]["probabilita"],
            giorni_efficaci=e["in_vigore"]["giorni_efficaci"], giorni=n, esame=g["scritta"], anni_persi_esame=g["anni_in_perdita"],
            anni_persi_composti_differenza=[int(a) for a, v in comp1.items() if not v > 0], anni_persi_composti_oltre=[int(a) for a, v in comp2.items() if not v > 0],
            per_anno={int(a): round(float(v), 4) for a, v in anni(x).items()}, per_anno_oltre={int(a): round(float(v), 4) for a, v in e["per_anno"].items()},
            lordo=riga(lordo), tutto_netto=riga(tn), frazioni=riga(fr), lettura1_lordo=passa1(lordo, spy), lettura1_tutto_netto=passa1(tn, spyn))
    out["spy_per_anno"] = {int(a): round(float(v), 4) for a, v in anni(spy).items()}
    # segnale rimescolato (V1)
    pag = u[u.cassa > 0][["col", "data"]].rename(columns={"data": "stacco"}).sort_values("stacco")
    liberi = u[(u.cassa == 0) & ~u.spezzata & u.valida][["col", "data", "ch", "ap"]].sort_values("data")
    z = pd.merge_asof(liberi, pag, left_on="data", right_on="stacco", by="col", allow_exact_matches=False)
    primo = set(pag[pag.stacco.dt.year == 2016].col)
    ok = ((z.data - z.stacco).dt.days <= 365) | ((z.data.dt.year == 2016) & z.col.isin(primo))
    pool = {t: (g.ch.to_numpy(), g.ap.to_numpy()) for t, g in z[ok].groupby("data")}
    rng = np.random.default_rng(296); G = []
    scarsi = 0
    for giro in range(100):
        F = {}
        for t, (w, ch, ap, cassa) in N["V1"].items():
            c, a = pool.get(t, (np.empty(0), np.empty(0))); k = min(len(ch), len(c)); scarsi += len(ch) - k
            j = rng.choice(len(c), k, replace=False) if k else np.empty(0, dtype=int)
            F[t] = (w, c[j], a[j], np.zeros(k))
        x, _ = conto(F, M); G.append((riga(x)["annuo"], riga(x)["discesa"], passa1(x, spy)))
    G = np.array(G, dtype=float)
    out["rimescolato"] = dict(passano=int(G[:, 2].sum()), annuo_medio=float(G[:, 0].mean()), annuo_max=float(G[:, 0].max()), discesa_media=float(G[:, 1].mean()), titoli_mancanti_per_giro=scarsi / 100)
    accanto(u, S["V1"], M, out)
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    pd.DataFrame(X).assign(SPY=spy).to_csv(QUI / "serie_giornaliere.csv")
    f = QUI / "varianti.csv"; ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
    with f.open("a") as h:
        for k in NOMI:
            v = out["versioni"][k]
            h.write(f"{ora},{k},eseguita con universo corretto,eseguita,\"annuo {v['annuo']:.4f}; discesa {v['discesa']:.4f}; SPY {out['spy']['annuo']:.4f}; {v['esame']}\"\n")
    stampa(out)


def accanto(u, v1, M, out):
    v = v1[v1.valida].copy()
    v["caduta"] = (v.ch - v.ap) / v.cassa
    v["notte"] = (v.ap + 0.85 * v.cassa) / v.ch - 1; v["sopra"] = v.notte - M.notte.reindex(v.data).to_numpy()
    v["fascia"] = pd.cut(v.med, [0, 2e7, 1e8, np.inf], labels=["5-20 milioni", "20-100 milioni", "oltre 100 milioni"])
    altre = u[(u.cassa == 0) & ~u.spezzata & u.valida]
    altre = altre.assign(notte=altre.ap / altre.ch - 1)
    altre = altre.assign(sopra=altre.notte - M.notte.reindex(altre.data).to_numpy(), anno=altre.data.dt.year)
    a = altre.groupby(["col", "anno"])[["notte", "sopra"]].mean()
    q = a.reindex(pd.MultiIndex.from_arrays([v.col, v.data.dt.year]))
    out["caduta_su_cedola"] = dict(media=float(v.caduta.mean()), mediana=float(v.caduta.median()))
    out["notte_casi"] = dict(media=float(v.notte.mean()), sopra_spy=float(v.sopra.mean()), mediana=float(v.notte.median()))
    out["stessi_titoli_senza_stacco"] = dict(media=float(q.notte.mean()), sopra_spy=float(q.sopra.mean()))
    out["fasce"] = {str(k): dict(casi=len(g), notte=float(g.notte.mean()), sopra_spy=float(g.sopra.mean())) for k, g in v.groupby("fascia", observed=True)}
    out["notte_sopra_spy_per_anno"] = {int(k): round(float(x), 5) for k, x in v.groupby(v.data.dt.year).sopra.mean().items()}
    e = v.reindex(v.notte.abs().sort_values(ascending=False).index).head(8)
    out["estreme"] = [[r.simbolo, str(r.data.date()), round(r.ch, 2), round(r.ap, 2), round(r.cassa, 3), round(r.notte, 3)] for r in e.itertuples()]
    out["notti_oltre_20"] = int((v.notte.abs() > 0.2).sum())
    r = altre[altre.notte.abs() > 0.5]; out["rimescolabili_oltre_50"] = [len(r), [[x.simbolo, str(x.data.date()), round(x.notte, 2)] for x in r.head(8).itertuples()]]


def stampa(o):
    s = o["spy"]; print("SPY", {k: round(v, 4) for k, v in s.items()})
    for k, v in o["versioni"].items():
        print(k, "annuo %.4f discesa %.4f sharpe %.2f op %d nc %d senza asta %d spese %.0f | l1 %s probSPY %.3f/%.3f diff %.3f | t %.2f/%.2f prob %.3f gg %d/%d" % (
            v["annuo"], v["discesa"], v["sharpe"], v["operazioni"], v["non_comprabili"], v["senza_asta"], v["spese"], v["lettura1"], v["prob_sopra_spy"], v["prob_sopra_spy_tetto"], v["prob_differenza"], v["t"], v["t_tetto"], v["prob_esame"], v["giorni_efficaci"], v["giorni"]))
        print("  ", v["esame"], "| composti", v["anni_persi_composti_differenza"], v["anni_persi_composti_oltre"])
    print("rimescolato", o["rimescolato"]); print("caduta", o["caduta_su_cedola"], "notti>20%", o["notti_oltre_20"], "rimesc>50%", o["rimescolabili_oltre_50"][0])


if __name__ == "__main__":
    main()
