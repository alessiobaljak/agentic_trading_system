"""Prova 217: il regista delle 12 strategie del paper. Regole: REGOLE.md; letture: AMBIGUITA.md; dati: dati.py (prima: controllo.py).

    python3 -W ignore -m stock.ricerca.prova_217.prova            # versioni A-D (registrate in varianti.csv), confronti, controlli
    python3 -W ignore -m stock.ricerca.prova_217.prova --prova    # come sopra senza registrare
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import traceback
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from stock.ricerca import giudizio as G
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_217 import dati
from stock.ricerca.prova_217 import motore as M

QUI = dati.QUI
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
SEME, GIRI = 217, 100
VERSIONI = {"A": {"N": 252, "rischio_spy": True, "pesi": "uguali"}, "B": {"N": 252, "rischio_spy": False, "pesi": "uguali"},
            "C": {"N": 63, "rischio_spy": True, "pesi": "uguali"}, "D": {"N": 252, "rischio_spy": True, "pesi": "inverso_vol"}}
SCALA = "giorni di borsa di SPY; decisione a fine mese con dati fino a D-1, quote dai rendimenti di D+2; 252 giorni l'anno"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "codice", "seme", "giorni", "dal", "al", "sharpe_oltre_contanti",
           "annuo_composto", "discesa_max", "t_robusto", "prob_battere_spy", "prob_differenza", "anni_in_perdita", "esame_intero", "condizioni_1_2_3a_3b_4", "esito", "note"]


def calendario_decisioni(p: dict) -> tuple[list, int]:
    """Decisioni usate (dalla prima con almeno 8 disponibili) e primo giorno giudicato (D+2 della prima)."""
    dec = M.decisioni(p["cal"])
    usate = [D for D in dec if M.disponibili(D, p["primo"]).sum() >= M.MINIMO_DISPONIBILI]
    return usate, usate[0] + 2


def righe_accese(p: dict, usate: list, N: int) -> np.ndarray:
    return np.array([M.accese(D, N, p["R"], p["c"], p["cassa"], p["primo"]) for D in usate])


def esegui(p: dict, usate: list, t0: int, on: np.ndarray, rischio_spy: bool, pesi: str = "uguali", tetto=M.TETTO_QUOTA) -> tuple[dict, list]:
    scelte = [M.decidi(D, p, on[k], rischio_spy, pesi, tetto) for k, D in enumerate(usate)]
    return M.simula(p, {D + 2: s["q"] for D, s in zip(usate, scelte)}, t0), scelte


def parti_uguali(p, usate, t0, rischio_spy, togli=None):
    on = np.array([M.disponibili(D, p["primo"]) for D in usate])
    if togli is not None:
        on[:, togli] = False
    return esegui(p, usate, t0, on, rischio_spy, tetto=None)


def annuo(x: pd.Series) -> float:
    return float((1 + x).prod() ** (E.GIORNI / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def tre(x: pd.Series, c: pd.Series) -> dict:
    return {"annuo": annuo(x), "discesa": discesa(x), "sharpe": E.sharpe(x - c)}


def condizioni(x: pd.Series, spy: pd.Series, uguali: pd.Series, c: pd.Series, S: list, Sd: list) -> dict:
    """Le condizioni 1, 2, 3a, 3b, 4 della sezione 6 per una serie."""
    a, s, u = tre(x, c), tre(spy, c), tre(uguali, c)
    ea = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=4)
    d = x - spy
    ed = E.esame(d, sharpe_versioni=Sd, n_versioni=4)
    gi = G.giudizio(ea)
    pa = ea["confronto_spy"]["probabilita_di_battere_lo_spy"]
    pb = ed["esame"]["sconto"]["probabilita"]
    return {"c1": bool(a["annuo"] > s["annuo"] and a["discesa"] >= s["discesa"]),
            "c2": bool(a["annuo"] > u["annuo"] and a["sharpe"] > u["sharpe"] and a["discesa"] >= u["discesa"]),
            "c3a": bool(pa >= 0.80), "c3b": bool(pb >= 0.80), "c4": bool(gi["passa"]),
            "p3a": pa, "p3b": pb, "esame": gi["scritta"], "anni_in_perdita": gi["anni_in_perdita"], "t_robusto": ea["in_vigore"]["t_robusto"],
            "prob_sconto_esame": ea["esame"]["sconto"]["probabilita"], "per_anno_oltre": ea["per_anno_composto"], **a}


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def base_riga(v: str) -> dict:
    codice = hashlib.sha1(b"".join((QUI / f).read_bytes() for f in ("dati.py", "commissione.py", "motore.py", "prova.py"))).hexdigest()[:10]
    par = {**VERSIONI[v], "tetto_quota": M.TETTO_QUOTA, "leva": M.LEVA_MAX, "spesa": M.SPESA, "debito": M.DEBITO}
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 217, "variante": v, "parametri": json.dumps(par),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
            "codice": f"impronta dei file {codice} (commit non letto, per incarico)", "seme": SEME}


def principale(registrare: bool = True) -> dict:
    RIS.mkdir(exist_ok=True)
    p = dati.carica()
    usate, t0 = calendario_decisioni(p)
    idx = p["cal"][t0:]
    c = pd.Series(p["c"][t0:], index=idx)
    spy = pd.Series(p["spy"][t0:], index=idx)
    sim, scelte, on = {}, {}, {}
    for v, par in VERSIONI.items():
        try:
            on[v] = righe_accese(p, usate, par["N"])
            sim[v], scelte[v] = esegui(p, usate, t0, on[v], par["rischio_spy"], par["pesi"])
        except Exception:
            if registrare:
                registra({**base_riga(v), "esito": "FALLITA", "note": traceback.format_exc(limit=3).replace("\n", " | ")[:400]})
            raise
    ug = {True: parti_uguali(p, usate, t0, True), False: parti_uguali(p, usate, t0, False)}
    x = {v: s["x"] for v, s in sim.items()}
    S = [E.sharpe(x[v] - c) for v in VERSIONI]
    Sd = [E.sharpe(x[v] - spy) for v in VERSIONI]
    ris = {v: condizioni(x[v], spy, ug[VERSIONI[v]["rischio_spy"]][0]["x"], c, S, Sd) for v in VERSIONI}

    # 5. decisioni rimescolate (solo A)
    rng = np.random.default_rng(SEME)
    disp = np.array([M.disponibili(D, p["primo"]) for D in usate])
    giri = []
    for g in range(GIRI):
        o = on["A"][rng.permutation(len(usate))] & disp
        xr = esegui(p, usate, t0, o, True)[0]["x"]
        k = condizioni(xr, spy, ug[True][0]["x"], c, [E.sharpe(xr - c)] + S[1:], [E.sharpe(xr - spy)] + Sd[1:])
        giri.append({"giro": g, "c1": k["c1"], "c2": k["c2"], "c3a": k["c3a"], "c3b": k["c3b"], "c4": k["c4"], "annuo": k["annuo"], "discesa": k["discesa"], "sharpe": k["sharpe"]})
    giri = pd.DataFrame(giri)
    giri.to_csv(RIS / "rimescolate.csv", index=False)
    tutte = int((giri.c1 & giri.c2 & giri.c3a & giri.c3b).sum())
    mescolate = {"giri_con_1_2_3_tutte_vere": tutte, "giri_con_1_2_3_4_tutte_vere": int((giri.c1 & giri.c2 & giri.c3a & giri.c3b & giri.c4).sum()),
                 "giri_sharpe_sopra_A": int((giri.sharpe > ris["A"]["sharpe"]).sum()), "giri_annuo_sopra_A": int((giri.annuo > ris["A"]["annuo"]).sum()),
                 "sharpe_mediano": float(giri.sharpe.median()), "annuo_mediano": float(giri.annuo.median()),
                 "giri_c1": int(giri.c1.sum()), "giri_c2": int(giri.c2.sum()), "giri_c3a": int(giri.c3a.sum()), "giri_c3b": int(giri.c3b.sum())}
    c5 = tutte <= 5

    # tabelle
    righe = {**{v: x[v] for v in VERSIONI}, "12 sempre accese (rischio SPY)": ug[True][0]["x"], "12 sempre accese (m=1)": ug[False][0]["x"], "SPY": spy}
    pd.DataFrame(righe).assign(contanti=c).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    tab = pd.DataFrame({k: tre(s, c) for k, s in righe.items()}).T
    tab.to_csv(RIS / "tabella.csv")
    per_anno = pd.DataFrame({k: (1 + s).groupby(s.index.year).prod() - 1 for k, s in righe.items()})
    per_anno["contanti"] = (1 + c).groupby(idx.year).prod() - 1
    per_anno.to_csv(RIS / "per_anno.csv")

    anni = len(idx) / E.GIORNI
    usi, strat = {}, []
    dec_date = [str(p["cal"][D].date()) for D in usate]
    for v, s in list(sim.items()) + [("uguali_rischio_spy", ug[True][0]), ("uguali_m1", ug[False][0])]:
        sc = scelte.get(v) or (ug[True][1] if v == "uguali_rischio_spy" else ug[False][1])
        attivo = [z for z in sc if z["w"].sum() > 0]
        o = np.array([z["on"] for z in sc])
        ms = np.array([z["m"] for z in attivo])
        usi[v] = {"cambi_l_anno": float((o[1:] != o[:-1]).sum() / anni), "capitale_scambiato_l_anno_con_leva": float(s["scambio"].sum() / anni),
                  "spese_punti_l_anno": float(s["costo"].sum() / anni * 100), "prestito_punti_l_anno": float(s["prestito"].sum() / anni * 100),
                  "interessi_punti_l_anno": float(s["interesse"].sum() / anni * 100), "contanti_medi": float(s["contanti"].mean()),
                  "m_medio": float(ms.mean()), "m_max": float(ms.max()), "m_min": float(ms.min()),
                  "mesi_tetto_ha_ridotto_m": int(sum(z["m"] < z["m_voluto"] - 1e-9 for z in attivo)), "mesi_con_accese": len(attivo), "mesi": len(sc),
                  "giorni_taglio_giornaliero": int(s["tagli"]), "leva_max_apertura": float(s["leva_apertura"].max()), "leva_max_chiusura": float(s["leva_chiusura"].max()),
                  "conto_a_zero": bool(s["morto"])}
        for j, nome in enumerate(p["nomi"]):
            if v in VERSIONI:
                eff = np.zeros(len(idx))
                per_giorno = dict(zip([D + 2 for D in usate], [z["w"][j] for z in sc]))
                attuale = 0.0
                for t in range(t0, len(p["cal"])):
                    attuale = per_giorno.get(t, attuale)
                    eff[t - t0] = attuale
                strat.append({"versione": v, "strategia": nome, "mesi_disponibile": int(disp[:, j].sum()), "mesi_accesa": int(o[:, j].sum()),
                              "quota_media": float(eff.mean()), "fetta_media_con_m": float(s["fette"][:, j].mean()),
                              "contributo_punti_l_anno": float(s["contributi"][:, j].sum() / anni * 100)})
    pd.DataFrame(strat).to_csv(RIS / "per_strategia.csv", index=False)
    pd.DataFrame([{"versione": v, "decisione": d, "m_voluto": z["m_voluto"], "m": z["m"], **{n: z["q"][j] for j, n in enumerate(p["nomi"])}}
                  for v in VERSIONI for d, z in zip(dec_date, scelte[v])]).to_csv(RIS / "decisioni.csv", index=False)

    # A e C senza ciascuna delle 12
    senza = {}
    for v in ("A", "C"):
        righe_s = []
        for j, nome in enumerate(p["nomi"]):
            o = on[v].copy()
            o[:, j] = False
            xa = esegui(p, usate, t0, o, True)[0]["x"]
            xu = parti_uguali(p, usate, t0, True, togli=j)[0]["x"]
            a, u, s = tre(xa, c), tre(xu, c), tre(spy, c)
            righe_s.append({"senza": nome, **{f"{v}_{k}": z for k, z in a.items()}, **{f"uguali_{k}": z for k, z in u.items()},
                            f"{v}_batte_spy_annuo": a["annuo"] > s["annuo"], f"{v}_condizione_1": a["annuo"] > s["annuo"] and a["discesa"] >= s["discesa"]})
        senza[v] = pd.DataFrame(righe_s)
        senza[v].to_csv(RIS / ("senza_una.csv" if v == "A" else "senza_una_C.csv"), index=False)

    # accanto (informazione): la 13 e la 176 da sole, prima e dopo la commissione per azione
    sole = []
    for k, (f, col) in (("13", dati.SERIE_ORIGINE_13), ("176", dati.SERIE_ORIGINE_176)):
        for quando, serie in (("prima", dati.leggi(dati.RIC / f, col)), ("dopo", dati.leggi(dati.USCITA / f"serie_{k}.csv", col))):
            y = serie[serie.index >= idx[0]]
            y = y.reindex(idx[idx >= y.index[0]]).fillna(0.0)
            sole.append({"strategia": k, "commissione": quando, "dal": str(y.index[0].date()), "annuo": annuo(y), "discesa": discesa(y)})
    pd.DataFrame(sole).to_csv(RIS / "sole_13_176.csv", index=False)

    corr = pd.DataFrame({n: pd.Series(p["R"][t0:, j], index=idx).where(np.arange(t0, len(p["cal"])) >= p["primo"][j]) for j, n in enumerate(p["nomi"])}).corr()
    corr.to_csv(RIS / "correlazione.csv")

    out = {"periodo": [str(idx[0].date()), str(idx[-1].date())], "giorni": len(idx), "prima_decisione": dec_date[0], "ultima_decisione": dec_date[-1],
           "disponibili_alla_prima": int(disp[0].sum()), "versioni": ris, "sharpe_versioni": S, "sharpe_differenze": Sd, "c5": c5, "rimescolate": mescolate,
           "spy": tre(spy, c), "uguali_rischio_spy": tre(ug[True][0]["x"], c), "uguali_m1": tre(ug[False][0]["x"], c), "usi": usi,
           "A_passa": bool(all(ris["A"][k] for k in ("c1", "c2", "c3a", "c3b", "c4")) and c5)}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")

    if registrare:
        for v in VERSIONI:
            registra({**base_riga(v), "esito": "senza la commissione per azione: superate",
                      "note": "annota la riga precedente di questa versione (rimasta intatta): mancava 0,0043 $ per azione per lato su 13 e 176"})
        for v, r in ris.items():
            cond = ",".join("si" if r[k] else "no" for k in ("c1", "c2", "c3a", "c3b", "c4"))
            passa = out["A_passa"] if v == "A" else all(r[k] for k in ("c1", "c2", "c3a", "c3b", "c4"))
            esito = ("passa la lettura" if passa else "non passa") if v == "A" else ("condizioni 1-4 vere (non puo' sostituire A)" if passa else "non passa le condizioni 1-4")
            registra({**base_riga(v), "giorni": len(idx), "dal": out["periodo"][0], "al": out["periodo"][1], "sharpe_oltre_contanti": round(r["sharpe"], 4),
                      "annuo_composto": round(r["annuo"], 5), "discesa_max": round(r["discesa"], 5), "t_robusto": round(r["t_robusto"], 3),
                      "prob_battere_spy": round(r["p3a"], 4), "prob_differenza": round(r["p3b"], 4), "anni_in_perdita": " ".join(map(str, r["anni_in_perdita"])),
                      "esame_intero": r["esame"], "condizioni_1_2_3a_3b_4": cond, "esito": esito,
                      "note": "con 0,0043 $ per azione per lato su 13 e 176" + (f"; rimescolate con 1-3 vere: {tutte}/100" if v == "A" else "")})
    return out


if __name__ == "__main__":
    o = principale(registrare="--prova" not in sys.argv)
    print("periodo", o["periodo"], "giorni", o["giorni"], "prima decisione", o["prima_decisione"], "disponibili", o["disponibili_alla_prima"])
    for k, t in [*o["versioni"].items(), ("uguali SPY", o["uguali_rischio_spy"]), ("uguali m=1", o["uguali_m1"]), ("SPY", o["spy"])]:
        extra = f" 1={t['c1']} 2={t['c2']} 3a={t['p3a']:.3f} 3b={t['p3b']:.3f} {t['esame']}" if "c1" in t else ""
        print(f"{k:11s} annuo {100 * t['annuo']:6.2f}% disc {100 * t['discesa']:6.1f}% sh {t['sharpe']:.2f}{extra}")
    print("rimescolate", o["rimescolate"]["giri_con_1_2_3_tutte_vere"], "/100 | sharpe sopra A", o["rimescolate"]["giri_sharpe_sopra_A"], "| c5", o["c5"], "| A passa", o["A_passa"])
