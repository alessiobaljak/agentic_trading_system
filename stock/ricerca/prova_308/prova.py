"""Prova 308: le tre versioni, la lettura scritta prima, l'esame e il segnale rimescolato.
Uso: python3 -m stock.ricerca.prova_308.prova            (versioni ed esame)
     python3 -m stock.ricerca.prova_308.prova rimescolato"""
import csv, json, math, sys, time, warnings
from multiprocessing import Pool
import numpy as np, pandas as pd
from stock.ricerca.prova_001.esame import esame, misure, sharpe, prob_non_fortuna
from stock.ricerca.giudizio import giudizio
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_308.comune import QUI, D
from stock.ricerca.prova_308.dati import Mercato, RITARDO
from stock.ricerca.prova_308.conto import conto

warnings.filterwarnings("ignore", category=DeprecationWarning)
VERSIONI = {"V1": 126, "V2": 63, "V3": 252}
CONTI = {"criterio": {}, "senza_lotti": dict(lotti="nessuno"), "lotti_su_tutti": dict(lotti="tutti"), "prestito_0": dict(prestito=0.0),
         "prestito_15": dict(prestito=0.15), "debito_compensato": dict(compensato=True), "senza_non_facili": {}}
M = None
EXTRA = {}          # solo informazione: con «senza_lotti» il rimescolato gira senza lotti


def registra(versione, variante, stato, numeri=""):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "versione", "tenuta", "conto", "esito", "numeri"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), versione, VERSIONI.get(versione, ""), variante, stato, numeri])


def confronto(r, spy):
    m, s = misure(r), misure(spy)
    return dict(annuo=m["annuo_composto"], annuo_spy=s["annuo_composto"], discesa=m["discesa_max"], discesa_spy=s["discesa_max"], sharpe252=m["sharpe"],
                sharpe_spy=s["sharpe"], passa=bool(m["annuo_composto"] > s["annuo_composto"] and m["discesa_max"] >= s["discesa_max"]))


def versioni(M):
    spy, cash = M.spy, contanti_giornalieri(M.spy.index)
    serie, out = {}, {"versioni": {}, "esami": {}}
    for c, kw in CONTI.items():
        ev = M.eventi[~M.difficile[M.eventi.j]].reset_index(drop=True) if c == "senza_non_facili" else M.eventi
        for v, T in VERSIONI.items():
            try:
                r, st, ops = conto(M, ev, T, **kw)
                controlla_serie(r)
            except Exception as err:
                registra(v, c, "errore", repr(err)[:200]); raise
            x = confronto(r, spy)
            o = pd.DataFrame(ops, columns=["id", "x", "pnl", "nozionale", "j", "sparita"])
            o["cik"], o["entrata"], o["uscita"] = ev.cik.to_numpy()[o.id], M.K[ev.e.to_numpy()[o.id]], M.K[o.x]
            o["simbolo"], o["difficile"] = [M.simbolo[j] for j in o.j], M.difficile[o.j]
            o["motivo"] = [M.motivo(int(a), int(M.ultima[j])) if s else "" for a, j, s in zip(o.cik, o.j, o.sparita)]
            x.update(st, operazioni=len(o), non_facili=int(o.difficile.sum()), in_utile=float((o.pnl > 0).mean()), guadagno_corti_con_dividendi=float(o.pnl.sum()),
                     uscite_per=o.motivo[o.motivo != ""].value_counts().to_dict(),
                     anni={int(a): dict(conto=float((1 + g).prod() - 1), spy=float((1 + spy[g.index]).prod() - 1), interessi=float((1 + cash[g.index]).prod() - 1),
                                        oltre_composto=float((1 + g).prod() - (1 + cash[g.index]).prod()), oltre_somma=float((g - cash[g.index]).mean() * 252))
                           for a, g in r.groupby(r.index.year)})
            serie[f"{v}_{c}"] = r; out["versioni"][f"{v}_{c}"] = x
            if c == "criterio":
                o.drop(columns=["id", "j", "x"]).to_csv(QUI / f"operazioni_{v}.csv", index=False)
            registra(v, c, "calcolata", f"annuo {x['annuo']:.4f} discesa {x['discesa']:.4f} sharpe {x['sharpe252']:.2f}")
    pd.DataFrame(serie).assign(SPY=spy, contanti=cash).to_csv(QUI / "giorni.csv")
    for c in CONTI:
        sh = [sharpe(serie[f"{v}_{c}"] - cash) for v in VERSIONI]
        shd = [sharpe(serie[f"{v}_{c}"] - spy) for v in VERSIONI]
        for v in VERSIONI:
            r = serie[f"{v}_{c}"]
            e = esame(r, spy, contanti=cash, sharpe_versioni=sh, n_versioni=3)
            dd = esame(r - spy + cash, contanti=cash, sharpe_versioni=shd, n_versioni=3)
            g = giudizio(e)
            m = misure(r - cash)
            n = len(r)
            neff = min(e["in_vigore"]["giorni_efficaci"], n)
            out["esami"][f"{v}_{c}"] = dict(
                scritta=g["scritta"], anni_in_perdita=g["anni_in_perdita"], per_anno_oltre_interessi=e["per_anno"],
                t=e["in_vigore"]["t_robusto"], giorni_efficaci=e["in_vigore"]["giorni_efficaci"], giorni=n, prob=e["in_vigore"]["probabilita"],
                prob_sconto=e["esame"]["sconto"]["probabilita"], p_sharpe_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                p_differenza_scontata=dd["esame"]["sconto"]["probabilita"], sharpe_oltre_interessi=m["sharpe"],
                t_giorni_veri=m["sharpe"] * math.sqrt(neff / 252),
                p_sharpe_sopra_spy_giorni_veri=prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=sharpe(spy - cash)))
    json.dump(out, open(QUI / "risultati.json", "w"), indent=1, default=float)
    for k in [f"{v}_criterio" for v in VERSIONI]:
        a, b = out["versioni"][k], out["esami"][k]
        print(k, f"annuo {a['annuo']*100:.2f} spy {a['annuo_spy']*100:.2f} dd {a['discesa']*100:.1f}/{a['discesa_spy']*100:.1f} sh {a['sharpe252']:.2f} op {a['operazioni']} care {a['care']} t {b['t']:.2f} p {b['p_sharpe_sopra_spy']:.3f}/{b['p_differenza_scontata']:.3f}")
        print("  ", b["scritta"])


def _giro(k):
    rng = np.random.default_rng([308, k])
    ev = M.eventi.copy()
    s = ev.s.to_numpy(); e = ev.e.to_numpy(); j = ev.j.to_numpy().copy()
    q = M.quinto
    for n in range(len(ev)):
        chiave = (s[n], q[s[n], j[n]])
        L = POZZO[chiave]
        L = L[L != j[n]]
        if len(L):
            for _ in range(20):
                c = L[rng.integers(len(L))]
                if M.barra[e[n], c]:
                    break
            j[n] = c
    ev["j"] = j
    ev["cik"] = j                      # per i titoli a caso la «stessa società» è la stessa serie
    r, st, _ = conto(M, ev, 126, **EXTRA)
    x = confronto(r, M.spy)
    return dict(giro=k, annuo=x["annuo"], discesa=x["discesa"], passa=x["passa"], aperte=st["aperte"])


def rimescolato(giri=1000):
    global POZZO
    POZZO = {}
    for s, q in {(s, M.quinto[s, j]) for s, j in zip(M.eventi.s, M.eventi.j)}:
        POZZO[(s, q)] = np.flatnonzero(M.quinto[s] == q)
    with Pool(3) as p:
        t = pd.DataFrame(p.map(_giro, range(giri), chunksize=10))
    nome = "_senza_lotti" if EXTRA else ""
    t.to_csv(QUI / f"rimescolato{nome}.csv", index=False)
    vera = json.load(open(QUI / "risultati.json"))["versioni"]["V1_senza_lotti" if EXTRA else "V1_criterio"]
    out = dict(giri=len(t), passa=int(t.passa.sum()), rende_quanto_la_vera=int((t.annuo >= vera["annuo"]).sum()), annuo_mediano=float(t.annuo.median()),
               annuo_5=float(t.annuo.quantile(.05)), annuo_95=float(t.annuo.quantile(.95)), discesa_mediana=float(t.discesa.median()),
               pozzo_minimo=int(min(map(len, POZZO.values()))))
    json.dump(out, open(QUI / f"rimescolato{nome}.json", "w"))
    registra("V1", "rimescolato_1000" + nome, "calcolata", json.dumps(out))
    print(out)


if __name__ == "__main__":
    M = Mercato()
    if "senza_lotti" in sys.argv:
        EXTRA["lotti"] = "nessuno"
    if "rimescolato" in sys.argv:
        rimescolato()
    else:
        print("eventi", len(M.eventi), "società", M.eventi.cik.nunique(), "serie nell'universo", len(M.cols), M.scarti, "correzioni", len(M.correzioni))
        versioni(M)
