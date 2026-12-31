"""Prova 285: le tre versioni, la lettura scritta prima e i controlli accanto. Uso: python3 -m stock.ricerca.prova_285.prova
Scrive in stock/ricerca/dati/p285/risultati/."""
import json, math, sys, warnings
import numpy as np, pandas as pd
from stock.ricerca.prova_001.esame import esame, misure, sharpe, prob_non_fortuna
from stock.ricerca.giudizio import giudizio
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_285 import conto as C

warnings.filterwarnings("ignore", category=DeprecationWarning)
R = C.D / "risultati"
R.mkdir(exist_ok=True)
VERSIONI = {"V1": dict(), "V2": dict(tenuta=126), "V3": dict(peso=0.02, tetto=0.20)}
PRESTITI = (0.03, 0.20, 0.0, 0.50)


def confronto(r):
    m, s = misure(r), misure(C.SPY_R)
    return dict(annuo=m["annuo_composto"], annuo_spy=s["annuo_composto"], discesa=m["discesa_max"], discesa_spy=s["discesa_max"], sharpe=m["sharpe"],
                sharpe_spy=s["sharpe"], passa=bool(m["annuo_composto"] > s["annuo_composto"] and m["discesa_max"] >= s["discesa_max"]))


def anni(r):
    c = C.CONTANTI
    return {int(a): dict(strategia=float((1 + g).prod() - 1), spy=float((1 + C.SPY_R[g.index]).prod() - 1), interessi=float((1 + c[g.index]).prod() - 1))
            for a, g in r.groupby(r.index.year)}


def main():
    ordini, fix = C.carica()
    serie, stati, ops = {}, {}, {}
    for v, kw in VERSIONI.items():
        for p in PRESTITI:
            r, st, o = C.conto(ordini, prestito=p, **kw)
            controlla_serie(r)
            serie[(v, p)], stati[(v, p)], ops[(v, p)] = r, st, o
    pd.DataFrame({f"{v}_{int(p*100)}": r for (v, p), r in serie.items()}).assign(SPY=C.SPY_R, contanti=C.CONTANTI).to_csv(R / "serie.csv")
    pd.DataFrame(ops[("V1", 0.03)]).assign(entrata=lambda t: C.K[t.i], uscita=lambda t: C.K[t.x]).to_csv(R / "operazioni_V1.csv", index=False)
    out = dict(correzioni_prezzi=fix, versioni={}, esami={})
    for (v, p), r in serie.items():
        o = pd.DataFrame(ops[(v, p)])
        out["versioni"][f"{v}_{int(p*100)}"] = dict(**confronto(r), **stati[(v, p)], chiuse=len(o), guadagno_corti=float(o.pnl.sum()),
                                                  in_utile=float((o.pnl > 0).mean()), anni=anni(r))
    for p in (0.03, 0.20):
        sh = [sharpe(serie[(v, p)] - C.CONTANTI) for v in VERSIONI]
        shd = [sharpe(serie[(v, p)] - C.SPY_R) for v in VERSIONI]
        for v in VERSIONI:
            r = serie[(v, p)]
            e = esame(r, C.SPY_R, contanti=C.CONTANTI, sharpe_versioni=sh, n_versioni=3)
            d = esame(r - C.SPY_R + C.CONTANTI, contanti=C.CONTANTI, sharpe_versioni=shd, n_versioni=3)
            g = giudizio(e)
            x = r - C.CONTANTI
            m = misure(x)
            n = len(x)
            neff = min(e["in_vigore"]["giorni_efficaci"], n)
            cap = dict(t=m["sharpe"] * math.sqrt(neff / 252), giorni_efficaci=neff,
                       prob_spy=prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=sharpe(C.SPY_R - C.CONTANTI)))
            comp = {int(a): float((1 + r[g2.index]).prod() - (1 + C.CONTANTI[g2.index]).prod()) for a, g2 in x.groupby(x.index.year)}
            xd = r - C.SPY_R
            md = misure(xd)
            out["esami"][f"{v}_{int(p*100)}"] = dict(
                scritta=g["scritta"], anni_in_perdita=g["anni_in_perdita"], anni_in_perdita_composti=[a for a, z in comp.items() if not z > 0],
                per_anno_oltre_interessi=e["per_anno"], per_anno_composto=comp,
                t=e["in_vigore"]["t_robusto"], giorni_efficaci=e["in_vigore"]["giorni_efficaci"], giorni=n, rapporto=e["in_vigore"]["rapporto"],
                prob=e["in_vigore"]["probabilita"], prob_sconto=e["esame"]["sconto"]["probabilita"],
                p1_batte_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p2_differenza_scontata=d["esame"]["sconto"]["probabilita"],
                differenza_t=d["in_vigore"]["t_robusto"], differenza_giorni_efficaci=d["in_vigore"]["giorni_efficaci"], differenza_sharpe=md["sharpe"],
                p2_tetto_giorni=None, tetto=cap)
            # la probabilità della differenza con i giorni efficaci mai sopra i veri è già quella dello sconto (esame usa il minimo)
    (R / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    for k, a in out["versioni"].items():
        print(f"{k:6s} annuo {a['annuo']*100:6.2f} spy {a['annuo_spy']*100:6.2f} dd {a['discesa']*100:6.1f} spy {a['discesa_spy']*100:6.1f} sh {a['sharpe']:.2f} aperte {a['aperte']} c1 {a['passa']}")
    a = out["esami"]["V1_3"]
    print(a["scritta"], "| t", round(a["t"], 2), "p1", round(a["p1_batte_spy"], 3), "p2", round(a["p2_differenza_scontata"], 3), "composti", a["anni_in_perdita_composti"])


def rimescolato(giri=100):
    ordini, _ = C.carica()
    _, _, ops = C.conto(ordini)
    veri = [dict(i=o["i"], x=(C.N + 10 if o.get("aperta") else o["x"]), dollari=o["dollari"]) for o in ops]
    cas = C.Casuali(veri)
    print("titoli fra cui pescare per giorno: minimo", min(map(len, cas.pool.values())), "mediano", int(np.median(list(map(len, cas.pool.values())))), flush=True)
    rng = np.random.default_rng(285)
    righe = []
    for k in range(giri):
        o = cas.ordini(veri, rng)
        riga = dict(giro=k)
        for p in (0.03, 0.20):
            r, st, _ = C.conto(o, prestito=p, forzati=True)
            c = confronto(r)
            riga.update({f"passa{int(p*100)}": c["passa"], f"annuo{int(p*100)}": c["annuo"], f"discesa{int(p*100)}": c["discesa"], f"aperte{int(p*100)}": st["aperte"]})
        righe.append(riga)
        if k % 10 == 0:
            print("giro", k, flush=True)
    t = pd.DataFrame(righe)
    t.to_csv(R / "rimescolato.csv", index=False)
    print("giri", len(t), "passa 3%", int(t.passa3.sum()), "passa 20%", int(t.passa20.sum()), "passa entrambi", int((t.passa3 & t.passa20).sum()))
    print("annuo 3% mediano", round(t.annuo3.median() * 100, 2), "90esimo", round(t.annuo3.quantile(.9) * 100, 2), "| correzioni prezzi nei titoli a caso", len(cas.conta))


if __name__ == "__main__":
    rimescolato() if len(sys.argv) > 1 else main()
