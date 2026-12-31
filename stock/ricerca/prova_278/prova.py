"""Prova 278: versioni, lettura scritta prima, esame intero, scacchi di controllo. Scrive tutto in questa cartella."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import conto as C  # noqa: E402
from stock.ricerca import contanti as K  # noqa: E402
from stock.ricerca.giudizio import giudizio  # noqa: E402
from stock.ricerca.prova_001 import esame as E  # noqa: E402

SEME = 278
NOMI = ("V1", "V2", "V3")


def misure_totali(x):
    """Sui rendimenti totali: composto, discesa massima (con il conto di partenza), per anno."""
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return {"totale": float(eq[-1] - 1), "annuo": float(eq[-1] ** (252 / len(x)) - 1),
            "discesa": float((eq / np.maximum.accumulate(eq) - 1).min())}


def anni_composti(x, c):
    return {int(a): float((1 + s).prod() - (1 + c[s.index]).prod()) for a, s in x.groupby(x.index.year)}


def criterio1(x, spy):
    a, b = misure_totali(x), misure_totali(spy)
    return a["totale"] > b["totale"] and a["discesa"] >= b["discesa"]


def periodo(inizio, fine, seg):
    m = C.Mercato(inizio, fine)
    stati = C.mesi_di_esecuzione(m.giorni[1:], seg)
    prima = bool(seg.loc[seg.index[seg.index.to_period("M") == m.giorni[0].to_period("M") - 1][0], "difesa"])
    spy = pd.Series(m.spy_a[1:] / m.spy_a[:-1] - 1, index=m.giorni[1:])
    return m, stati, prima, spy


def episodi(m, stati, prima, x, spy):
    """Ogni uscita: fine mese del segnale, esecuzione, rientro, rendimento della versione e dello SPY nei giorni fuori."""
    primi = pd.Series(m.giorni[1:], index=m.giorni[1:]).groupby(m.giorni[1:].to_period("M")).first()
    righe, dentro, prec = [], None, prima
    if prima:
        dentro = m.giorni[0]
    for d, s in zip(primi, stati):
        if s and not prec:
            dentro = d
        if prec and not s:
            righe.append((dentro, d))
        prec = s
    if prec:
        righe.append((dentro, None))
    out = []
    for a, b in righe:
        fine = b if b is not None else m.giorni[-1]
        tratto = (x.index >= a) & (x.index <= fine)          # compresi i giorni di uscita e di rientro
        k = m.giorni.get_loc(a)
        out.append({"segnale": str(m.giorni[max(k - 1, 0)].date()), "uscita": str(a.date()), "rientro": str(b.date()) if b is not None else "ancora fuori",
                    "giorni_di_borsa": int(tratto.sum()), "versione": float((1 + x[tratto]).prod() - 1), "spy": float((1 + spy[tratto]).prod() - 1)})
    return out


def main():
    seg = C.segnali()
    seg.to_csv(QUI / "segnali_mensili.csv", index_label="fine_mese")
    vicini = seg[(seg["scarto_lavoro"].abs() < 0.1 - 1e-9) | (seg["scarto_prezzo"].abs() < 0.005)]
    vicini.to_csv(QUI / "vicini_alla_soglia.csv", index_label="fine_mese")

    m, stati, prima, spy = periodo("2015-12-31", "2024-12-31", seg)
    c = K.contanti_giornalieri(m.giorni[1:])
    serie, registri = {}, {}
    for nome, prestito in (("V1", C.PRESTITO), ("V2", C.PRESTITO), ("V3", C.PRESTITO), ("V3_prestito_zero", 0.0)):
        valori, reg = C.simula(m, nome[:2], stati, prima, prestito)
        serie[nome], registri[nome] = C.rendimenti(valori), reg
        reg["valore_finale"] = float(valori.iloc[-1])
    pd.DataFrame({**serie, "SPY": spy, "contanti": c}).to_csv(QUI / "rendimenti_2016_2024.csv", index_label="data")

    sh = [E.sharpe(serie[n] - c) for n in NOMI]
    diff = {n: serie[n] - spy for n in serie}
    sh_diff = [E.sharpe(diff[n]) for n in NOMI]
    sh_spy = E.sharpe(spy - c)
    ris = {}
    for n, x in serie.items():
        e = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        g = giudizio(e)
        iv, mis = e["in_vigore"], e["misure"]
        veri = min(iv["giorni_efficaci"], len(x))
        ed = E.esame(diff[n], sharpe_versioni=sh_diff, n_versioni=3)
        veri_d = min(ed["in_vigore"]["giorni_efficaci"], len(x))
        md = ed["misure"]
        composti = anni_composti(x, c)
        t_cap = mis["sharpe"] * math.sqrt(veri / E.GIORNI)
        r = {**misure_totali(x), "sharpe_oltre_contanti": mis["sharpe"], "volatilita": mis["volatilita"],
             "t_robusto": iv["t_robusto"], "t_robusto_giorni_veri": t_cap, "giorni_efficaci": iv["giorni_efficaci"], "giorni": len(x),
             "p_senza_sconto": iv["probabilita"], "p_con_sconto": e["esame"]["sconto"]["probabilita"],
             "p_senza_sconto_giorni_veri": E.prob_non_fortuna(mis["sharpe"], veri, mis["asimmetria"], mis["curtosi"]),
             "p_sharpe_sopra_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
             "p_sharpe_sopra_spy_giorni_veri": E.prob_non_fortuna(mis["sharpe"], veri, mis["asimmetria"], mis["curtosi"], soglia_annua=sh_spy),
             "sharpe_differenza": md["sharpe"], "p_differenza_con_sconto": ed["esame"]["sconto"]["probabilita"],
             "p_differenza_senza_sconto": ed["in_vigore"]["probabilita"],
             "p_differenza_senza_sconto_giorni_veri": E.prob_non_fortuna(md["sharpe"], veri_d, md["asimmetria"], md["curtosi"]),
             "per_anno_somma_oltre_contanti": e["per_anno"], "per_anno_composto_oltre_contanti": composti,
             "per_anno_totale": {int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)},
             "anni_in_perdita_esame": g["anni_in_perdita"], "anni_in_perdita_composti": [a for a, v in composti.items() if not v > 0],
             "esame_intero": g["scritta"], "criterio_1": criterio1(x, spy), "registro": registri[n],
             "giorni_diversi_dallo_spy": int((diff[n].abs() > 1e-9).sum())}
        ris[n] = r
    ris["SPY"] = {**misure_totali(spy), "sharpe_oltre_contanti": sh_spy, "volatilita": E.misure(spy - c)["volatilita"],
                  "per_anno_totale": {int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)},
                  "per_anno_composto_oltre_contanti": anni_composti(spy, c)}

    # criterio 3: stati fatti scorrere in tondo
    s = np.array(stati)
    rng = np.random.default_rng(SEME)
    passati, totali = 0, []
    for k in rng.integers(1, len(s), size=1000):
        g_ = np.roll(s, int(k))
        x = C.rendimenti(C.simula(m, "V1", list(g_), bool(g_[-1]))[0])
        passati += criterio1(x, spy)
        totali.append(misure_totali(x)["totale"])
    ris["rimescolato"] = {"giri": 1000, "passano_il_criterio_1": int(passati), "mesi": len(s), "mesi_in_difesa": int(s.sum()),
                          "quota_giri_che_rendono_quanto_V1": float(np.mean(np.array(totali) >= ris["V1"]["totale"]))}
    ris["episodi_2016_2024"] = {n: episodi(m, stati, prima, serie[n], spy) for n in NOMI}

    # solo informazione: V1 dal 1994 al 2015
    mi, si, pi, spyi = periodo("1993-12-31", "2015-12-31", seg)
    valori, reg = C.simula(mi, "V1", si, pi)
    x = C.rendimenti(valori)
    ci = C.tasso_giornaliero(mi.giorni[1:])
    ris["informazione_1994_2015"] = {
        "V1": {**misure_totali(x), "sharpe_oltre_contanti": E.sharpe(x - ci), "registro": {**reg, "valore_finale": float(valori.iloc[-1])},
               "per_anno_totale": {int(a): float((1 + z).prod() - 1) for a, z in x.groupby(x.index.year)}},
        "SPY": {**misure_totali(spyi), "sharpe_oltre_contanti": E.sharpe(spyi - ci),
                "per_anno_totale": {int(a): float((1 + z).prod() - 1) for a, z in spyi.groupby(spyi.index.year)}},
        "uscite": episodi(mi, si, pi, x, spyi)}

    (QUI / "risultati.json").write_text(json.dumps(ris, indent=1, default=float))
    for n in ("V1", "V2", "V3", "V3_prestito_zero", "SPY"):
        r = ris[n]
        print(n, "tot %.3f annuo %.4f discesa %.3f sharpe %.3f" % (r["totale"], r["annuo"], r["discesa"], r["sharpe_oltre_contanti"]))
    for n in NOMI:
        r = ris[n]
        print(n, "crit1", r["criterio_1"], "p>SPY %.3f/%.3f diff %.3f(sh %.2f) |" % (r["p_sharpe_sopra_spy"], r["p_sharpe_sopra_spy_giorni_veri"],
              r["p_differenza_con_sconto"], r["sharpe_differenza"]), r["esame_intero"], "| composti", r["anni_in_perdita_composti"],
              "| t %.2f/%.2f eff %d/%d" % (r["t_robusto"], r["t_robusto_giorni_veri"], r["giorni_efficaci"], r["giorni"]))
    print("rimescolato", ris["rimescolato"])


if __name__ == "__main__":
    main()
