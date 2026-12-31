"""Prova 297: versioni, esame, segnale rimescolato e informazioni. Uso: python3 -m stock.ricerca.prova_297.prova"""
import csv, json, math, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_001 import esame as X
from stock.ricerca.giudizio import giudizio
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_297.casi import Pannello, filtra, calendario
from stock.ricerca.prova_297.conto import simula

warnings.filterwarnings("ignore")
Q = Path(__file__).resolve().parent; D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p297")
REG = Q / "varianti.csv"


def registra(versione, variante, s=None, c=None, nota=""):
    nuovo = not REG.exists()
    with REG.open("a", newline="") as f:
        w = csv.writer(f)
        if nuovo: w.writerow("ora_utc versione variante operazioni annuo discesa sharpe spese finale nota".split())
        if s is None: w.writerow([time.strftime("%FT%TZ", time.gmtime()), versione, variante, "", "", "", "", "", "", nota]); return
        m = X.misure(s); w.writerow([time.strftime("%FT%TZ", time.gmtime()), versione, variante, c["operazioni"], round(m["annuo_composto"], 5), round(m["discesa_max"], 5),
                                     round(m["sharpe"], 3), round(c["spese_scambi"] + c["spese_prestito"] + c["spese_debito"], 2), round(c["finale"], 2), nota])


def crit1(s, spy):
    a, b = (1 + s).prod() - 1, (1 + spy).prod() - 1
    da, db = X.misure(s)["discesa_max"], X.misure(spy)["discesa_max"]
    return {"totale": float(a), "totale_spy": float(b), "discesa": float(da), "discesa_spy": float(db), "passa": bool(a > b and da >= db)}


def esame_intero(serie, v, spy, cont):
    """Tutte le condizioni 1-4 per la versione v; serie = {1,2,3: rendimenti}."""
    sh = [X.sharpe(serie[k] - cont) for k in (1, 2, 3)]; diff = {k: serie[k] - spy for k in (1, 2, 3)}
    e = X.esame(serie[v], confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
    ed = X.esame(diff[v], sharpe_versioni=[X.sharpe(diff[k]) for k in (1, 2, 3)], n_versioni=3)
    g = giudizio(e); n = len(serie[v]); iv = e["in_vigore"]; neff = min(n, iv["giorni_efficaci"]); m = e["misure"]; sspy = e["confronto_spy"]["misure"]["sharpe"]
    anni_c = {int(a): float((1 + x).prod() - (1 + cont[x.index]).prod()) for a, x in serie[v].groupby(serie[v].index.year)}
    return dict(crit1=crit1(serie[v], spy), p_sharpe=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_diff=ed["esame"]["sconto"]["probabilita"],
                p_esame=e["esame"]["sconto"]["probabilita"], t=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=n,
                t_capato=m["sharpe"] * math.sqrt(neff / 252), p_sharpe_capato=X.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=sspy),
                sharpe_oltre=m["sharpe"], sharpe_spy_oltre=sspy, anni=e["per_anno"], anni_composto=anni_c, perdita=g["anni_in_perdita"],
                perdita_composto=[a for a, x in anni_c.items() if not x > 0], passa=g["passa"], scritta=g["scritta"])


def rimescola(P, d, rng, trimestri):
    out = []
    for (cik, q), g in d.groupby(["cik", "trim"], sort=False):
        sed = trimestri[q]
        for _ in range(1000):
            x = np.sort(rng.choice(sed, size=len(g), replace=False))
            if len(x) < 2 or np.diff(x).min() >= 15: break
        out += [(cik, i, gr) for i, gr in zip(x, rng.permutation(g.grandezza.to_numpy()))]
    return pd.DataFrame(out, columns=["cik", "i", "grandezza"])


if __name__ == "__main__":
    registra(0, "avvio", nota="inizio del calcolo")
    try:
        P = Pannello(); d = pd.read_parquet(D / "casi.parquet")
        a = pd.read_parquet(D / "aste.parquet"); aste = {(s, g): v for s, g, v in zip(a.sim, a.g, a.ch)}
        cal = calendario(); spy = cal["Adj Close"].pct_change().reindex(P.K); cont = contanti_giornalieri(P.K)
        VARIANTI = {"criterio": {}, "con scarto": dict(scarto=True), "prestito zero": dict(prestito=0.0), "corti a lotti di 100": dict(lotti=True), "barre senza aste": dict(senza=True)}
        ris, serie, conti = {}, {}, {}
        for nome, kw in VARIANTI.items():
            kw = dict(kw); A = None if kw.pop("senza", False) else aste
            for v in (1, 2, 3):
                s, c = simula(P, d, v, aste=A, **kw); controlla_serie(s, prova=297); serie[nome, v], conti[nome, v] = s, c; registra(v, nome, s, c)
            S = {v: serie[nome, v] for v in (1, 2, 3)}
            for v in (1, 2, 3):
                e = esame_intero(S, v, spy, cont); m = X.misure(S[v]); beta = float(np.cov(S[v], spy)[0, 1] / spy.var())
                ris[f"{nome} V{v}"] = dict(e, misure=m, beta=beta, conti=conti[nome, v], casi_oltre=None)
        pd.DataFrame({f"{n} V{v}": s for (n, v), s in serie.items()}).to_parquet(D / "serie.parquet")
        m = X.misure(spy); ris["SPY"] = dict(misure=m, anni={int(y): float((1 + x).prod() - 1) for y, x in spy.groupby(spy.index.year)}, contanti={int(y): float((1 + x).prod() - 1) for y, x in cont.groupby(cont.index.year)})
        ris["anni_conto"] = {f"V{v}": {int(y): float((1 + x).prod() - 1) for y, x in serie["criterio", v].groupby(P.K.year)} for v in (1, 2, 3)}
        # segnale rimescolato (prezzi delle barre, versione 3)
        d["trim"] = P.K[d.i].to_period("Q"); tri = {q: np.where((P.K.to_period("Q") == q) & (np.arange(len(P.K)) >= 2))[0] for q in d.trim.unique()}
        rng = np.random.default_rng(297); giri = []
        for giro in range(100):
            g = rimescola(P, d, rng, tri); dd = filtra(P, g, None, grandezze=g.grandezza.to_numpy()); s, c = simula(P, dd, 3)
            k = crit1(s, spy); giri.append(dict(giro=giro, casi=len(dd), totale=k["totale"], discesa=k["discesa"], passa=k["passa"], sharpe=X.sharpe(s - cont)))
        gi = pd.DataFrame(giri); gi.to_csv(Q / "rimescolato.csv", index=False)
        registra(3, "segnale rimescolato, 100 giri", nota=f"criterio 1 passa {int(gi.passa.sum())} volte su 100; seme 297")
        ris["rimescolato"] = dict(passa=int(gi.passa.sum()), totale_mediano=float(gi.totale.median()), totale_max=float(gi.totale.max()), totale_min=float(gi.totale.min()),
                                  sharpe_mediano=float(gi.sharpe.median()), casi_medi=float(gi.casi.mean()), sopra_il_vero=int((gi.totale >= ris["barre senza aste V3"]["crit1"]["totale"]).sum()))
        # informazioni: resa lorda per caso (titolo meno SPY)
        sp = P.spy_a; M = P.segno; T = len(P.K)
        info = []
        for x in d.itertuples():
            out = {"anno": P.K[x.i].year, "g": x.visto.day}
            for nome, a_, b_ in (("pressione", -1, 3), ("rientro", 3, 13)):
                i0, i1 = min(x.i + a_, T - 1), min(x.i + b_, T - 1)
                out[nome] = M[i1, x.k] / M[i0, x.k] - 1 - (sp[i1] / sp[i0] - 1)
            info.append(out)
        I = pd.DataFrame(info); I["giorno"] = np.where(I.g == 1, "1", np.where(I.g == 15, "15", "altri"))
        I.to_csv(Q / "resa_per_caso.csv", index=False)
        ris["per_giorno"] = I.groupby("giorno")[["pressione", "rientro"]].mean().to_dict("index")
        ris["per_giorno_n"] = I.giorno.value_counts().to_dict()
        ris["per_anno_casi"] = {int(y): dict(casi=int(len(x)), pressione=float(x.pressione.mean()), rientro=float(x.rientro.mean())) for y, x in I.groupby("anno")}
        ris["tutti"] = dict(pressione=float(I.pressione.mean()), rientro=float(I.rientro.mean()))
        ris["estremi"] = dict(pressione_oltre_50=int((I.pressione.abs() > .5).sum()), rientro_oltre_50=int((I.rientro.abs() > .5).sum()))
        (Q / "risultati.json").write_text(json.dumps(ris, indent=1, default=float))
    except Exception as ex:
        registra(0, "errore", nota=repr(ex)[:200]); raise
    for v in (1, 2, 3):
        r = ris[f"criterio V{v}"]; m, c = r["misure"], r["conti"]
        print(f"V{v} op {c['operazioni']} annuo {m['annuo_composto']:.4f} dd {m['discesa_max']:.3f} sh {m['sharpe']:.2f} finale {c['finale']:.0f} | {r['scritta'][:90]}")
    m = ris["SPY"]["misure"]; print("SPY", round(m["annuo_composto"], 4), round(m["discesa_max"], 3), round(m["sharpe"], 2)); print("rimescolato", ris["rimescolato"])
