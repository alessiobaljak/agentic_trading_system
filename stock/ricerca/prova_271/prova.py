"""Prova 271: le tre versioni, le informazioni accanto, l'esame e i 1.000 giri rimescolati. Scrive varianti.csv, esito.json, serie.csv."""
import csv, json, math, subprocess, time, warnings
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import elenco_titoli
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_271.conto import Mercato, simula, spy_confronto
from stock.ricerca.prova_271.scelta import scelta
from stock.ricerca.prova_271.universo import OUT

QUI = Path(__file__).parent; SEME, GIRI = 271, 1000
# nome, universo, per lato, SPY, lunghi, corti, quinto basso
VERSIONI = {"V1": (500, 20, 1.00, 0.30, 0.30, False), "V2": (500, 20, 0.70, 0.30, 0.0, False), "V3": (200, 10, 1.00, 0.30, 0.30, False)}


def gruppi(M, n_uni, basso, cal):
    U = scelta(M, n_uni, basso); U = U[U.gruppo & (U.m < pd.Period("2024-12", "M"))]
    R = []
    for m, x in U.groupby("m"):
        x = x.sort_values(["ret", "sim"], ascending=[False, True]); t = int(cal.searchsorted((m + 1).to_timestamp()))
        R.append((t, m, list(x.sim)))
    return R


def mesi_di(mk, G, k):
    return [(t, np.array([[mk.ix[s] for s in sims[:k]]]), np.array([[mk.ix[s] for s in sims[-k:]]])) for t, m, sims in G]


def numeri(x, spy):
    m, s = E.misure(x), E.misure(spy)
    return {"annuo": m["annuo_composto"], "discesa": m["discesa_max"], "sharpe": m["sharpe"], "totale": float(np.prod(1 + x) - 1), "spy_annuo": s["annuo_composto"], "spy_discesa": s["discesa_max"], "spy_sharpe": s["sharpe"],
            "criterio1": bool(m["annuo_composto"] > s["annuo_composto"] and abs(m["discesa_max"]) <= abs(s["discesa_max"]))}


def prob_tagliata(x, soglia_annua=0.0):
    m = E.misure(x); n = min(max(3, int(round(len(x) * E.rapporto_robusto(x, E.RITARDI)))), len(x))
    return n, m["sharpe"] * math.sqrt(n / E.GIORNI), E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua)


def main():
    t0 = time.time()
    M = pd.read_parquet(OUT / "mesi.parquet")
    simboli = set((OUT / "servono.txt").read_text().split())
    mk = Mercato(simboli); cal = mk.cal
    G = {500: gruppi(M, 500, False, cal), 200: gruppi(M, 200, False, cal), "basso": gruppi(M, 500, True, cal)}
    manca = {s for g in G.values() for _, _, l in g for s in l} - set(mk.ix)
    if manca: raise SystemExit(f"mancano prezzi per {sorted(manca)[:10]}")
    inizio = G[500][0][0]; idx = cal[inizio:]; spy = spy_confronto(mk, inizio); contanti = contanti_giornalieri(idx)
    serie, stati = {}, {}
    def gira(nome, v, gr, **kw):
        n, k, ws, wl, wc, _ = VERSIONI[v]
        R, st = simula(mk, mesi_di(mk, gr, k), ws, wl, wc, **kw); serie[nome] = pd.Series(R[0], index=idx); stati[nome] = st
    for v, p in VERSIONI.items(): gira(v, v, G[p[0]])
    gira("V1_prestito_zero", "V1", G[500], prestito=0.0); gira("V2_uguale", "V2", G[500])
    gira("V1_debito_compensato", "V1", G[500], compensa=True); gira("V1_ricambio_basso", "V1", G["basso"])
    del serie["V2_uguale"]
    out = {"giorni": len(idx), "dal": str(idx[0])[:10], "al": str(idx[-1])[:10], "versioni": {k: numeri(x, spy) for k, x in serie.items()}}
    out["spy"] = E.misure(spy)
    # esame intero
    oltre = [E.sharpe(serie[v] - contanti) for v in VERSIONI]
    diff = {v: serie[v] - spy for v in VERSIONI}; sh_diff = [E.sharpe(diff[v]) for v in VERSIONI]
    out["sharpe_oltre"] = dict(zip(VERSIONI, oltre)); out["esame"] = {}
    for v in VERSIONI:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = E.esame(serie[v], confronto=spy, contanti=contanti, sharpe_versioni=oltre, n_versioni=3)
            rd = E.esame(diff[v], sharpe_versioni=sh_diff, n_versioni=3)
        x = serie[v] - contanti; cs = spy - contanti
        n, t, p = prob_tagliata(x); msp = E.misure(cs)
        _, _, p_spy = prob_tagliata(x, msp["sharpe"]); nd, _, _ = prob_tagliata(diff[v])
        md = E.misure(diff[v]); dentro = [s for s in oltre if abs(s * math.sqrt(len(x) / E.GIORNI)) <= 3]
        from stock.ricerca.prova_018 import conto as C
        sconto_t = C.sharpe_corretto(E.misure(x)["sharpe"], n, md and E.misure(x)["asimmetria"], E.misure(x)["curtosi"], dentro if len(dentro) >= 2 else oltre, 3)
        dentro_d = [s for s in sh_diff if abs(s * math.sqrt(len(x) / E.GIORNI)) <= 3]
        p_diff_t = C.sharpe_corretto(md["sharpe"], nd, md["asimmetria"], md["curtosi"], dentro_d if len(dentro_d) >= 2 else sh_diff, 3)
        comp = {int(a): float((1 + serie[v][idx.year == a]).prod() - (1 + contanti[idx.year == a]).prod()) for a in sorted(set(idx.year))}
        g = giudizio(r)
        out["esame"][v] = {"giudizio": g, "t": r["in_vigore"]["t_robusto"], "giorni_efficaci": r["in_vigore"]["giorni_efficaci"], "prob_sconto": r["esame"]["sconto"]["probabilita"],
                           "prob_sharpe_sopra_spy": r["confronto_spy"]["probabilita_di_battere_lo_spy"], "prob_differenza_sconto": rd["esame"]["sconto"]["probabilita"],
                           "tagliati": {"giorni": n, "t": t, "prob_sconto": sconto_t, "prob_sharpe_sopra_spy": p_spy, "prob_differenza_sconto": p_diff_t},
                           "per_anno_somma": r["per_anno"], "per_anno_composto_oltre": comp, "anni_perdita_composto": [a for a, z in comp.items() if not z > 0],
                           "per_anno_strategia": {int(a): float((1 + serie[v][idx.year == a]).prod() - 1) for a in sorted(set(idx.year))},
                           "per_anno_spy": {int(a): float((1 + spy[idx.year == a]).prod() - 1) for a in sorted(set(idx.year))}}
    k = idx >= "2019-01-01"; out["V1_2019_2024"] = numeri(serie["V1"][k], spy[k])
    out["differenza_sharpe"] = dict(zip(VERSIONI, sh_diff))
    # conteggi
    e = elenco_titoli().set_index("simbolo")
    for v, p in VERSIONI.items():
        st = stati[v]; anni = len(idx) / 252; nome_c = G[p[0]]
        c = [s for _, _, l in nome_c for s in l[-p[1]:]] if p[4] else []
        out.setdefault("conteggi", {})[v] = {"posti_corti": st["posti_corti"], "corti_vuoti": st["corti_vuoti"], "peso_corto_mancato": float(np.mean(st["peso_mancato"])) if st["peso_mancato"] else 0,
            "non_aperti": st["non_aperti"], "chiusure_forzate": st["forzate"], "uscite_a_meta_mese": st["uscite_a_meta_mese"], "costi_annui": float(st["costi"][0] / anni), "debito_annuo": float(st["debito"][0] / anni),
            "prestito_annuo": float(st["prestito"][0] / anni), "scambiato_annuo": float(st["scambiato"][0] / anni),
            "corti_titoli_mese": len(c), "corti_non_facili_oggi": int(sum(str(e.facile_prestito.get(s.rstrip("~"), "")).lower() != "true" for s in c)),
            "corti_non_in_elenco": int(sum(s.rstrip("~") not in e.index for s in c))}
    usati = sorted({mk.ix[s] for g in G.values() for _, _, l in g for s in l})
    ing = [t for t, _, _ in G[500]]; prese = [(t, mk.ix[s]) for t, _, l in G[500] for s in l[:20] + l[-20:]]
    out["aste_V1"] = {"ingressi": len(prese), "senza_asta": int(sum(mk.senza_asta[t, j] for t, j in prese)), "senza_apertura": int(sum(mk.senza_apertura[t, j] for t, j in prese)),
                      "asta_lontana_5": int(sum(mk.lontane[t, j] for t, j in prese)), "senza_barra_quel_giorno": int(sum(not mk.barra[t, j] for t, j in prese))}
    # giri rimescolati
    rng = np.random.default_rng(SEME); mesi = []
    for t, m, sims in G[500]:
        col = np.array([mk.ix[s] for s in sims])
        sc = np.stack([col[rng.permutation(len(col))[:40]] for _ in range(GIRI)])
        mesi.append((t, sc[:, :20], sc[:, 20:]))
    R = []
    for a in range(0, GIRI, 250):
        r, _ = simula(mk, [(t, l[a:a + 250], c[a:a + 250]) for t, l, c in mesi], 1.00, 0.30, 0.30); R.append(r)
    R = np.vstack(R); eq = np.cumprod(1 + R, axis=1); ann = eq[:, -1] ** (252 / R.shape[1]) - 1; dd = (eq / np.maximum.accumulate(eq, axis=1) - 1).min(1)
    sp = out["versioni"]["V1"]; ok = (ann > sp["spy_annuo"]) & (np.abs(dd) <= abs(sp["spy_discesa"]))
    out["rimescolati"] = {"giri": GIRI, "passano_criterio1": int(ok.sum()), "su_100": float(ok.mean() * 100), "annuo_mediano": float(np.median(ann)), "annuo_95": float(np.quantile(ann, .95)),
                          "discesa_mediana": float(np.median(dd)), "giri_con_annuo_sopra_V1": int((ann >= sp["annuo"]).sum())}
    pd.DataFrame({**serie, "SPY": spy, "contanti": contanti}).to_csv(QUI / "serie.csv", float_format="%.8f")
    (QUI / "esito.json").write_text(json.dumps(out, indent=1, default=float))
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow(["ora_utc", "prova", "variante", "parametri", "commit", "seme", "giorni", "annuo", "discesa", "sharpe", "spy_annuo", "spy_discesa", "esito", "note"])
        for nome, x in serie.items():
            v = out["versioni"][nome]; base = nome.split("_")[0]
            w.writerow([time.strftime("%F %T", time.gmtime()), 271, nome, json.dumps(dict(zip("universo per_lato spy lunghi corti".split(), VERSIONI[base][:5]))), head, SEME, len(x), round(v["annuo"], 5), round(v["discesa"], 5), round(v["sharpe"], 4), round(v["spy_annuo"], 5), round(v["spy_discesa"], 5),
                        out["esame"][nome]["giudizio"]["scritta"] if nome in VERSIONI else "solo informazione", "versione delle regole" if nome in VERSIONI else "accanto, fuori dalla scelta"])
        w.writerow([time.strftime("%F %T", time.gmtime()), 271, "V1_rimescolata", "1000 giri 20+20 a caso fra i 100", head, SEME, len(idx), round(out["rimescolati"]["annuo_mediano"], 5), round(out["rimescolati"]["discesa_mediana"], 5), "", round(sp["spy_annuo"], 5), round(sp["spy_discesa"], 5),
                    f"passano il criterio 1: {out['rimescolati']['passano_criterio1']}/1000", "controllo del segnale"])
    for k, v in out["versioni"].items(): print(f"{k} annuo {v['annuo']:.2%} dd {v['discesa']:.1%} sh {v['sharpe']:.2f} | SPY {v['spy_annuo']:.2%} {v['spy_discesa']:.1%} {v['spy_sharpe']:.2f}")
    e1 = out["esame"]["V1"]
    print(e1["giudizio"]["scritta"], "| p spy", round(e1["prob_sharpe_sopra_spy"], 3), "p diff", round(e1["prob_differenza_sconto"], 3), "p sconto", round(e1["prob_sconto"], 3), "t", round(e1["t"], 2), "giorni", e1["giorni_efficaci"], "/", len(idx))
    print("rimescolati", out["rimescolati"], "| sec", round(time.time() - t0))


if __name__ == "__main__":
    main()
