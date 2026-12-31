"""Prova 281: versioni A, B, C, rimescolato, esame. Uso: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_281.prova [aste]"""
import sys, json, math, datetime, warnings
import numpy as np, pandas as pd
from stock.ricerca.prova_281.conto import *
from stock.ricerca.prova_001.esame import esame, prob_non_fortuna, sharpe, per_anno
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio

QUOTA = {"A": 0.03, "B": 0.015, "C": 0.03}
RIS = QUI / "risultati"


def misura(s):
    eq = np.cumprod(1 + s.to_numpy())
    dd = float((eq / np.maximum(1, np.maximum.accumulate(eq)) - 1).min())
    return dict(totale=float(eq[-1] - 1), annuo=float(eq[-1] ** (252 / len(s)) - 1), discesa=dd, sharpe=sharpe(s))


def ordini(P, S, v):
    return {P["K"].get_loc(g): (sel[v], QUOTA[v]) for g, sel, _ in S}


def main():
    RIS.mkdir(exist_ok=True)
    U, P = carica()
    S = selezioni(U)
    if "aste" in sys.argv:
        scarica_mancanti(P, S); return
    M = aste(P)
    K = P["K"]
    spy = pd.Series(P["spy"][0], index=K).pct_change().iloc[1:]
    X = {v: conto(P, ordini(P, S, v), M, dettaglio=True) for v in "ABC"}
    infos = {"prestito 0": dict(prestito=0.0), "prestito 25%": dict(prestito=0.25), "debito compensato": dict(compensato=True), "0,05% per lato": dict(lato=0.0005)}
    I = {(v, n): conto(P, ordini(P, S, v), M, **kw) for v in "ABC" for n, kw in infos.items()}
    c = contanti_giornalieri(spy.index)
    ser = {v: X[v]["serie"] for v in "ABC"}
    pd.DataFrame({**ser, **{"gamba_" + v: X[v]["gamba"] for v in "ABC"}, "SPY": spy, "contanti": c}).to_csv(RIS / "serie.csv")
    sh = [sharpe(ser[v] - c) for v in "ABC"]
    shd = [sharpe(ser[v] - spy) for v in "ABC"]
    ms = misura(spy)
    E = {}
    for v in "ABC":
        x = ser[v]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            e = esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
            ed = esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        iv = e["in_vigore"]; m = e["misure"]; n = len(x)
        neff = min(iv["giorni_efficaci"], n)
        p1 = e["confronto_spy"]["probabilita_di_battere_lo_spy"]
        p1c = prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"])
        neff_d = min(ed["in_vigore"]["giorni_efficaci"], n)
        composti = [int(a) for a, g in x.groupby(x.index.year) if not np.prod(1 + g) - np.prod(1 + c[g.index]) > 0]
        mv = misura(x)
        E[v] = dict(**mv, batte=bool(mv["totale"] > ms["totale"] and mv["discesa"] >= ms["discesa"]), p_battere=p1, p_battere_giorni_veri=p1c,
                    p_differenza_sconto=ed["esame"]["sconto"]["probabilita"], giorni=n, giorni_efficaci=iv["giorni_efficaci"], giorni_efficaci_diff=ed["in_vigore"]["giorni_efficaci"],
                    t=iv["t_robusto"], t_giorni_veri=m["sharpe"] * math.sqrt(neff / 252), probabilita_sconto=e["esame"]["sconto"]["probabilita"], sharpe_oltre=m["sharpe"],
                    per_anno_oltre=e["per_anno"], anni_in_perdita_composto=composti, giudizio=giudizio(e)["scritta"], conteggi=X[v]["C"], finale=X[v]["finale"],
                    peggior_titolo=X[v]["peggior_titolo"], peggior_giorno=X[v]["peggior_giorno"], peggior_posizione=X[v]["peggior_posizione"])
        X[v]["titoli"].to_csv(RIS / f"titoli_{v}.csv")
        g = X[v]["gamba"]
        pezzi = {}
        for nome, a, b in (("2016-2024", 2016, 2024), ("2016-2020", 2016, 2020), ("2021-2024", 2021, 2024)):
            m_ = (x.index.year >= a) & (x.index.year <= b)
            pezzi[nome] = dict(strategia=misura(x[m_]), spy=misura(spy[m_]), gamba_annuo=float(g[m_].mean() * 252), gamba_sharpe=sharpe(g[m_]))
        E[v]["pezzi"] = pezzi
        E[v]["per_anno_differenza"] = {int(a): float(np.prod(1 + y) - np.prod(1 + spy[y.index])) for a, y in x.groupby(x.index.year)}
    # rimescolato (versione A)
    casi = []
    for g, sel, u in S:
        q = u.set_index("col").quinto.to_dict()
        casi.append((K.get_loc(g), [q[z] for z in sel["A"]], {k: np.array([P["ix"][z] for z in u.col[u.quinto == k]]) for k in range(1, 6)}))
    rng = np.random.default_rng(281); cols = P["cols"]; G = []
    for giro in range(100):
        o = {}
        for i, quinti, per in casi:
            lista = []
            for k in pd.Series(quinti, dtype=int).value_counts().sort_index().items():
                lista += [cols[j] for j in rng.choice(per[k[0]], size=int(k[1]), replace=False)]
            o[i] = (lista, 0.03)
        r = conto(P, o, M)
        mr = misura(r["serie"])
        G.append(dict(giro=giro, **mr, batte=bool(mr["totale"] > ms["totale"] and mr["discesa"] >= ms["discesa"]), gamba=float(r["gamba"].mean() * 252)))
    G = pd.DataFrame(G); G.to_csv(RIS / "rimescolato.csv", index=False)
    rim = dict(passano=int(G.batte.sum()), annuo_mediano=float(G.annuo.median()), annuo_max=float(G.annuo.max()), sotto_A=int((G.totale < E["A"]["totale"]).sum()), gamba_mediana=float(G.gamba.median()))
    inf = {f"{v} {n}": dict(**misura(I[v, n]["serie"]), finale=I[v, n]["finale"]) for v in "ABC" for n in infos}
    json.dump(dict(spy=ms, versioni=E, rimescolato=rim, informazione=inf, serie_corrette=P["tocchi"]), open(RIS / "esame.json", "w"), indent=1, default=float)
    ora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    righe = []
    for v in "ABC":
        e = E[v]
        righe.append(dict(ora=ora, versione=v, tipo="versione", annuo=e["annuo"], totale=e["totale"], discesa=e["discesa"], sharpe=e["sharpe"], giorni=e["giorni"], esito=e["giudizio"]))
    for k, d in inf.items():
        righe.append(dict(ora=ora, versione=k, tipo="solo informazione", annuo=d["annuo"], totale=d["totale"], discesa=d["discesa"], sharpe=d["sharpe"], giorni=len(spy), esito=""))
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)
    print("SPY annuo %.2f%% totale %.0f%% discesa %.1f%% sharpe %.2f" % (100 * ms["annuo"], 100 * ms["totale"], 100 * ms["discesa"], ms["sharpe"]))
    for v in "ABC":
        e = E[v]; z = e["conteggi"]
        print(v, "annuo %.2f%% tot %.0f%% dd %.1f%% sh %.2f" % (100 * e["annuo"], 100 * e["totale"], 100 * e["discesa"], e["sharpe"]), "p %.3f/%.3f(veri %.3f) t %.2f(%.2f) psc %.2f" % (e["p_battere"], e["p_differenza_sconto"], e["p_battere_giorni_veri"], e["t"], e["t_giorni_veri"], e["probabilita_sconto"]))
        print(" ", e["giudizio"], "| composti", e["anni_in_perdita_composto"])
        print(" ", {k: (round(x) if isinstance(x, float) else x) for k, x in z.items() if k not in ("posti", "asta")}, "asta", z["asta"])
    print("rimescolato", {k: round(x, 4) for k, x in rim.items()})
    print("gamba A", {k: (round(100 * p["gamba_annuo"], 2), round(p["gamba_sharpe"], 2)) for k, p in E["A"]["pezzi"].items()})
    print("peggiore A", E["A"]["peggior_titolo"], E["A"]["peggior_giorno"], E["A"]["peggior_posizione"])
    print({k: round(100 * d["annuo"], 2) for k, d in inf.items() if k.startswith("A")}, "corrette", P["tocchi"])


if __name__ == "__main__":
    main()
