"""Prova 232: le tre versioni, la lettura scritta prima, le informazioni accanto. Uso: python3 -m stock.ricerca.prova_232.prova"""
import csv, hashlib, json, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_001.esame import esame, misure, sharpe
from stock.ricerca.prova_232 import conto as K

QUI = Path(__file__).resolve().parent; RIS = QUI / "risultati"
DESCR = {"V1": "media ultime 20 stesso giorno (min 16)", "V2": "media 20 stesso giorno meno altri giorni (min 16 e 64)", "V3": "media ultime 52 stesso giorno (min 42)"}
P = S = None; SEME = 232


def composto(x): return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    e = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())]); return float((e / np.maximum.accumulate(e) - 1).min())


def giro(k):
    q, _ = K.scelte(P, S["V1"], caso=np.random.default_rng([SEME, k])); x = K.simula(P, q).conto
    spy = pd.Series(P["spy"][P["t0"]:], index=x.index)
    return (k, composto(x), discesa(x), bool(composto(x) > composto(spy) and discesa(x) >= discesa(spy)))


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True); warnings.filterwarnings("ignore", message="esame senza")
    P = K.carica(); S = K.segnali(P)
    R, V = {}, {}
    for k in ("V1", "V2", "V3"):
        q, vuote = K.scelte(P, S[k]); R[k] = K.simula(P, q); V[k] = (q, vuote)
        controlla_serie(R[k]); R[k].to_csv(RIS / f"serie_{k}.csv", float_format="%.8f")
    spy = R["V1"].spy; cont = contanti_giornalieri(spy.index)
    sh = [sharpe(R[k].conto - cont) for k in R]; shd = [sharpe(R[k].conto - spy) for k in R]
    out = {"spy": {"annuo_composto": composto(spy), "discesa": discesa(spy), "sharpe_oltre_contanti": sharpe(spy - cont), "per_anno": {int(a): float((1 + x).prod() - 1) for a, x in spy.groupby(spy.index.year)}}}
    for k, d in R.items():
        x = d.conto; e = esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3); diff = esame(x - spy, sharpe_versioni=shd, n_versioni=3); g = giudizio(e)
        anni = x.index.year
        oltre = {int(a): float((1 + x[anni == a]).prod() - (1 + cont[anni == a]).prod()) for a in sorted(set(anni))}
        q, vuote = V[k]; t0 = P["t0"]
        out[k] = {"giorni": len(x), "annuo_composto": composto(x), "discesa": discesa(x), "sharpe_oltre_contanti": e["misure"]["sharpe"], "finale_$": float(10000 * (1 + x).prod()),
                  "per_anno": {int(a): float((1 + x[anni == a]).prod() - 1) for a in sorted(set(anni))},
                  "criterio1": bool(composto(x) > composto(spy) and discesa(x) >= discesa(spy)),
                  "t_robusto": e["in_vigore"]["t_robusto"], "prob_sola": e["in_vigore"]["probabilita"], "prob_scontata": e["esame"]["sconto"]["probabilita"],
                  "sharpe_piu_alto_spy": e["confronto_spy"]["sharpe_piu_alto"], "prob_battere_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                  "diff_annua_somma": diff["misure"]["annuo_somma"], "diff_sharpe": diff["misure"]["sharpe"], "diff_prob_scontata": diff["esame"]["sconto"]["probabilita"], "diff_t": diff["in_vigore"]["t_robusto"],
                  "giudizio": g["scritta"], "anni_perdita_esame": g["anni_in_perdita"], "oltre_contanti_composto_esame": e["per_anno_composto"], "conto_meno_interessi_composti": oltre,
                  "anni_perdita_composti": [a for a, v in oltre.items() if not v > 0],
                  "posizioni_vuote_medie": [float(vuote[t0:, 0].mean()), float(vuote[t0:, 1].mean())], "aperte_medie": [float(d.n_lunghi.mean()), float(d.n_corti.mean())],
                  "lordo_medio": [float(d.lordo_lunghi.mean()), float(d.lordo_corti.mean())], "scambiato_giorno": float(d.scambiato.mean()),
                  "annui_somma": {n: float(d[n].mean() * 252) for n in ("lunghi_corti", "pl_lunghi", "pl_corti", "spese_azioni", "prestito", "debito", "spese_spy")},
                  "margine_massimo": [float(d.margine.max()), float(d.margine_fine.max())], "giorno_peggiore": float(x.min()),
                  "asta_mancante": int(d.asta_mancante.sum()), "barra_mancante": int(d.barra_mancante.sum()), "senza_piu_prezzi": int(d.senza_piu_prezzi.sum()), "posizioni": int((d.n_lunghi + d.n_corti).sum())}
        # informazioni accanto
        a = K.simula(P, V[k][0], scarto_azioni=0.0002).conto
        ls = d.lunghi_corti                                                     # 25+25 senza lo SPY: niente debito, nessun interesse sul contante
        beta = float(np.cov(d.lunghi_corti, spy)[0, 1] / spy.var())
        out[k]["accanto_scarto_2pb"] = {"annuo_composto": composto(a), "discesa": discesa(a), "criterio1": bool(composto(a) > composto(spy) and discesa(a) >= discesa(spy))}
        out[k]["accanto_senza_spy"] = {"annuo_composto": composto(ls), "discesa": discesa(ls), "sharpe": sharpe(ls), "beta": beta,
                                       "per_anno": {int(y): float((1 + ls[anni == y]).prod() - 1) for y in sorted(set(anni))},
                                       "lordo_prima_spese_annuo_somma": float((d.pl_lunghi + d.pl_corti).mean() * 252)}
    with Pool(3) as p: G = p.map(giro, range(100))
    g = pd.DataFrame(G, columns=["giro", "annuo_composto", "discesa", "passa"]); g.to_csv(RIS / "rimescolati.csv", index=False)
    out["rimescolati"] = {"giri": 100, "passano": int(g.passa.sum()), "annuo_mediano": float(g.annuo_composto.median()), "annuo_massimo": float(g.annuo_composto.max()),
                          "quanti_sopra_V1": int((g.annuo_composto >= out["V1"]["annuo_composto"]).sum())}
    a = out["V1"]
    out["lettura"] = {"1_criterio_proprietario": a["criterio1"], "2_due_probabilita": bool(a["sharpe_piu_alto_spy"] and a["prob_battere_spy"] >= .8 and a["diff_prob_scontata"] >= .8),
                      "3_rimescolato": bool(out["rimescolati"]["passano"] <= 5), "4_esame_intero": a["giudizio"] == "esame intero: passa"}
    out["controlli"] = P["info"]
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, default=float))
    with open(QUI / "varianti.csv", "a", newline="") as f:
        w = csv.writer(f)
        if f.tell() == 0: w.writerow("ora_utc,id_prova,variante,parametri,impronta,scala,seme,giorni,annuo_composto,discesa,sharpe_oltre_contanti,t_robusto,prob_scontata,prob_battere_spy,prob_differenza_scontata,esito,note".split(","))
        for k in R:
            o = out[k]; par = DESCR[k]
            w.writerow([time.strftime("%Y-%m-%d %H:%M", time.gmtime()), 232, k, par, hashlib.sha256(par.encode()).hexdigest()[:12], "giorno", SEME if k == "V1" else "", o["giorni"],
                        round(o["annuo_composto"], 5), round(o["discesa"], 4), round(o["sharpe_oltre_contanti"], 3), round(o["t_robusto"], 2), round(o["prob_scontata"], 3), round(o["prob_battere_spy"], 3), round(o["diff_prob_scontata"], 3),
                        o["giudizio"], "fissata" if k == "V1" else ""])
    print(f"SPY {out['spy']['annuo_composto']:.4f} dd {out['spy']['discesa']:.3f} sh {out['spy']['sharpe_oltre_contanti']:.2f}")
    for k in R:
        o = out[k]
        print(k, f"annuo {o['annuo_composto']:.4f} dd {o['discesa']:.3f} sh {o['sharpe_oltre_contanti']:.2f} t {o['t_robusto']:.2f} p {o['prob_scontata']:.3f} pSPY {o['prob_battere_spy']:.3f} pDiff {o['diff_prob_scontata']:.3f} | {o['giudizio']} | composti {o['anni_perdita_composti']}")
    print(out["lettura"], out["rimescolati"])
