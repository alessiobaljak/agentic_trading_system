"""Prova 275: le tre versioni, le informazioni accanto, l'esame e i 100 giri rimescolati. Scrive varianti.csv (in coda), esito.json, serie.csv.
Uso: python3 -m stock.ricerca.prova_275.prova"""
import csv, hashlib, json, math, time, resource
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_275 import conto as C

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_275")
D, G = C.D, C.G
SEME, GIRI = 275, 100
VERSIONI = ["V1", "V2", "V3"]


def mensili(mk, T, seme_giri=None):
    """Per ogni mese: (ingresso, {nome: (lunghi, corti)}, scarto). Con seme_giri i segnali si scambiano a caso fra le ammesse."""
    rng = np.random.default_rng(seme_giri) if seme_giri is not None else None
    out = []
    for g, x in T.groupby("data"):
        t = mk.cal.get_loc(g) + 1
        scarto = np.full(len(mk.S), C.SCARTO_LARGO)
        scarto[[mk.ix[c] for c in x.col[x.posto <= 100]]] = C.SCARTO_STRETTO
        scarto[-1] = C.SCARTO_STRETTO
        tutte = np.array([mk.ix[c] for c in x.col])
        col = lambda s: np.array([mk.ix[c] for c in x.col.to_numpy()[s]], dtype=int)
        y = x[x.seg.notna()]
        ids = np.array([mk.ix[c] for c in y.col]); n5 = len(y) // 5
        if rng is not None:
            L = np.array([ids[rng.permutation(len(y))[:n5]] for _ in range(GIRI)])
            out.append((t, L, np.empty((GIRI, 1), int), scarto))
            continue
        ord_ = y.sort_values(["seg", "col"], ascending=[False, True])
        alto = np.array([mk.ix[c] for c in ord_.col])
        z = x[x.seg_senza_settore.notna()].sort_values(["seg_senza_settore", "col"], ascending=[False, True])
        ns = np.array([mk.ix[c] for c in z.col])[:len(z) // 5]
        vuoto = np.empty((1, 1), int)
        out.append((t, {"V1": (alto[:n5][None], vuoto), "V2": (alto[:50][None], vuoto), "V3": (alto[:n5][None], alto[-n5:][None]),
                        "senza_settore": (ns[None], vuoto), "paniere": (tutte[None], vuoto)}, scarto))
    return out


def anni_composti(x, c):
    return {int(a): float((1 + s).prod() - (1 + c.reindex(s.index)).prod()) for a, s in x.groupby(x.index.year)}


def discesa(x):
    eq = np.cumprod(1 + x.to_numpy()); return float((eq / np.maximum(np.maximum.accumulate(eq), 1) - 1).min())


def annuo(x):
    return float(np.prod(1 + x.to_numpy()) ** (252 / len(x)) - 1)


def main():
    t0 = time.time()
    T = pd.read_parquet(G / "segnale.parquet")
    mk = C.Mercato(sorted(T.col.unique()))
    M = mensili(mk, T)
    inizio = M[0][0]; idx = mk.cal[inizio:]
    spy = C.spy_confronto(mk, inizio); contanti = contanti_giornalieri(idx)
    assert idx.max() <= pd.Timestamp("2024-12-31") and str(idx[0])[:7] == "2016-02"
    pesi = {"V1": (0, 1, 0), "V2": (0, 1, 0), "V3": (1, .5, .5)}
    prove = [(v, v, pesi[v], {}) for v in VERSIONI] + [("V3_prestito_zero", "V3", pesi["V3"], dict(prestito=0.0)), ("V3_debito_compensato", "V3", pesi["V3"], dict(compensa=True)),
                                                       ("V1_senza_settore", "senza_settore", pesi["V1"], {}), ("paniere_ammesse", "paniere", pesi["V1"], {})]
    serie, stat = {}, {}
    for nome, chiave, w, extra in prove:
        R, st = C.simula(mk, [(t, m[chiave][0], m[chiave][1], s) for t, m, s in M], *w, **extra)
        serie[nome] = pd.Series(R[0], index=idx); stat[nome] = st
    anni = len(idx) / 252
    out = {"giorni": len(idx), "dal": str(idx[0].date()), "al": str(idx[-1].date()), "spy": {"annuo": annuo(spy), "discesa": discesa(spy), "sharpe_oltre": E.sharpe(spy - contanti)}}
    out["versioni"] = {}
    for k, x in serie.items():
        st = stat[k]
        out["versioni"][k] = {"annuo": annuo(x), "discesa": discesa(x), "sharpe_oltre": E.sharpe(x - contanti), "finale_dollari": float(C.CAPITALE * np.prod(1 + x)),
                              "costi_annui": float(st["costi"][0] / anni), "debito_annuo": float(st["debito"][0] / anni), "prestito_annuo": float(st["prestito"][0] / anni),
                              "scambiato_annuo": float(st["scambiato"][0] / anni), "non_aperti": st["non_aperti"], "forzate": st["forzate"], "uscite_a_meta_mese": st["uscite_a_meta_mese"],
                              "per_anno": {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)}, "oltre_interessi_per_anno": anni_composti(x, contanti)}
    out["spy"]["per_anno"] = {int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)}
    # corti di V3
    st = stat["V3"]
    A = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    facile = A.facile_prestito.astype(str).to_dict()
    tutti = [facile.get(c.split("~")[0], "non in elenco") for m in st["corti"] for c in m]
    out["corti_V3"] = {"posti": st["posti_corti"], "non_aperti_per_quote_intere": st["corti_vuoti"], "mesi": len(M), "peso_mancato_medio": float(np.mean(st["peso_mancato"])),
                       "aperti": len(tutti), "segnati_oggi_non_facili": tutti.count("False"), "non_in_elenco_oggi": tutti.count("non in elenco")}
    # esame
    diff = {v: serie[v] - spy for v in VERSIONI}
    oltre = [E.sharpe(serie[v] - contanti) for v in VERSIONI]
    sh_diff = [E.sharpe(diff[v]) for v in VERSIONI]
    out["differenza_sharpe"] = dict(zip(VERSIONI, sh_diff)); out["esame"] = {}
    for v in VERSIONI:
        r = E.esame(serie[v], confronto=spy, contanti=contanti, sharpe_versioni=oltre, n_versioni=3)
        rd = E.esame(diff[v], sharpe_versioni=sh_diff, n_versioni=3)
        g = giudizio(r)
        m = r["misure"]; n_t = min(r["in_vigore"]["giorni_efficaci"], len(idx))
        sh_spy = r["confronto_spy"]["misure"]["sharpe"]
        tagliati = {"giorni": n_t, "t": m["sharpe"] * math.sqrt(n_t / 252), "prob_sconto": r["esame"]["sconto"]["probabilita"],
                    "prob_sharpe_sopra_spy": E.prob_non_fortuna(m["sharpe"], n_t, m["asimmetria"], m["curtosi"], soglia_annua=sh_spy), "prob_differenza_sconto": rd["esame"]["sconto"]["probabilita"]}
        comp = [a for a, z in out["versioni"][v]["oltre_interessi_per_anno"].items() if not z > 0]
        out["esame"][v] = {"giudizio": g, "t": r["in_vigore"]["t_robusto"], "giorni_efficaci": r["in_vigore"]["giorni_efficaci"], "prob_sconto": r["esame"]["sconto"]["probabilita"],
                           "prob_sharpe_sopra_spy": r["confronto_spy"]["probabilita_di_battere_lo_spy"], "prob_differenza_sconto": rd["esame"]["sconto"]["probabilita"],
                           "tagliati": tagliati, "anni_in_perdita_composti": comp}
    # giri rimescolati
    Mr = mensili(mk, T, seme_giri=SEME)
    R, _ = C.simula(mk, Mr, 0, 1, 0)
    S = [pd.Series(R[i], index=idx) for i in range(GIRI)]
    ann = np.array([annuo(x) for x in S]); dd = np.array([discesa(x) for x in S])
    ok = (ann > out["spy"]["annuo"]) & (dd >= out["spy"]["discesa"])
    out["rimescolati"] = {"giri": GIRI, "passano_criterio1": int(ok.sum()), "annuo_mediano": float(np.median(ann)), "annuo_min": float(ann.min()), "annuo_max": float(ann.max()),
                          "annuo_95": float(np.quantile(ann, .95)), "discesa_mediana": float(np.median(dd)), "battono_V1": int((ann >= out["versioni"]["V1"]["annuo"]).sum()),
                          "rendono_piu_dello_spy": int((ann > out["spy"]["annuo"]).sum())}
    e1 = out["esame"]["V1"]; v1 = out["versioni"]["V1"]
    out["lettura_V1"] = {"1_rende_piu_dello_spy_e_discesa_non_peggiore": bool(v1["annuo"] > out["spy"]["annuo"] and v1["discesa"] >= out["spy"]["discesa"]),
                         "2_due_probabilita_almeno_080": bool(min(e1["prob_sharpe_sopra_spy"], e1["prob_differenza_sconto"]) >= .8),
                         "3_rimescolato_al_massimo_5": bool(ok.sum() <= 5), "4_esame_intero": e1["giudizio"]["passa"]}
    out["passa_tutta"] = all(out["lettura_V1"].values())
    (QUI / "esito.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    pd.DataFrame(dict(serie, SPY=spy, contanti=contanti)).rename_axis("data").to_csv(QUI / "serie.csv", float_format="%.8f")
    # registro delle versioni, in sola aggiunta
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    descr = {"V1": "quinto alto, pesi uguali, 100%", "V2": "primi 50, 100%", "V3": "SPY 100% + quinto alto 50% - quinto basso 50%", "V3_prestito_zero": "V3 con prestito zero",
             "V3_debito_compensato": "V3 col debito ridotto dal ricavato dei corti", "V1_senza_settore": "V1 senza le società dello stesso SIC a due cifre", "paniere_ammesse": "tutte le ammesse a pesi uguali"}
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow("ora_utc,prova,variante,parametri,impronta,scala,commit,seme,giorni,annuo,discesa,sharpe_oltre,costi_annui,esito,note".split(","))
        ora = time.strftime("%F %T", time.gmtime())
        imp = lambda s: hashlib.sha1(s.encode()).hexdigest()[:10]
        for k, m in out["versioni"].items():
            w.writerow([ora, 275, k, descr[k], imp(descr[k]), "mese", "non letto", SEME, len(idx), round(m["annuo"], 5), round(m["discesa"], 5), round(m["sharpe_oltre"], 4), round(m["costi_annui"], 5),
                        out["esame"][k]["giudizio"]["scritta"] if k in VERSIONI else "solo informazione", "versione delle regole" if k in VERSIONI else "accanto, fuori dalla scelta"])
        t = f"{GIRI} giri col segnale rimescolato"
        w.writerow([ora, 275, "V1_rimescolata", t, imp(t), "mese", "non letto", SEME, len(idx), round(out["rimescolati"]["annuo_mediano"], 5), round(out["rimescolati"]["discesa_mediana"], 5), "", "",
                    f"passano il criterio 1: {out['rimescolati']['passano_criterio1']}/{GIRI}", "controllo del segnale (annuo e discesa mediani)"])
    print("SPY", round(out["spy"]["annuo"], 4), round(out["spy"]["discesa"], 4), round(out["spy"]["sharpe_oltre"], 3))
    for k, m in out["versioni"].items():
        print(k, round(m["annuo"], 4), round(m["discesa"], 4), round(m["sharpe_oltre"], 3), round(m["finale_dollari"]), "costi", round(m["costi_annui"], 4), "forzate", m["forzate"])
    print(e1["giudizio"]["scritta"], "| t", round(e1["t"], 2), "n", e1["giorni_efficaci"], "p sconto", round(e1["prob_sconto"], 3), "p spy", round(e1["prob_sharpe_sopra_spy"], 3), "p diff", round(e1["prob_differenza_sconto"], 3))
    print("tagliati", {k: round(v, 3) for k, v in e1["tagliati"].items()}, "composti", e1["anni_in_perdita_composti"])
    print("rimescolati", out["rimescolati"]["passano_criterio1"], "mediana", round(out["rimescolati"]["annuo_mediano"], 4), "max", round(out["rimescolati"]["annuo_max"], 4), "battono V1", out["rimescolati"]["battono_V1"])
    print("lettura", out["lettura_V1"], "| sec", round(time.time() - t0), "MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)


if __name__ == "__main__":
    main()
