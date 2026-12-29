"""Prova 218: scegliere le strategie secondo il clima. Regole: REGOLE.md; letture: AMBIGUITA.md. Prima: controllo.py e clima.py.

    python3 -W ignore -m stock.ricerca.prova_218.prova            # versioni A-D (registrate in varianti.csv), confronti, controlli
    python3 -W ignore -m stock.ricerca.prova_218.prova --prova    # come sopra senza registrare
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
from stock.ricerca.prova_217 import motore as M
from stock.ricerca.prova_218 import clima as K

QUI, RIS = K.QUI, K.RIS
REGISTRO = QUI / "varianti.csv"
SEME, GIRI, SPOSTAMENTO_MINIMO = 218, 100, 26
VERSIONI = {"A": {"frequenza": "W", "con_m": True, "scelta": "tabella"}, "B": {"frequenza": "M", "con_m": True, "scelta": "tabella"},
            "C": {"frequenza": "W", "con_m": False, "scelta": "tabella"}, "D": {"frequenza": "W", "con_m": True, "scelta": "imparata"}}
SCALA = "giorni di borsa di SPY; decisione a fine settimana (B: fine mese) con dati fino a D-1, quote dai rendimenti di D+2; 252 giorni l'anno"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "codice", "seme", "giorni", "dal", "al", "sharpe_oltre_contanti",
           "annuo_composto", "discesa_max", "t_robusto", "prob_battere_spy", "prob_differenza", "anni_in_perdita", "esame_intero", "condizioni_1_2_3a_3b_4", "esito", "note"]


def accese_tabella(p: dict, dec: list, climi, minimo: int = K.STORIA) -> np.ndarray:
    tab = K.tabella(p["nomi"])
    return np.array([K.disponibili(D, p["primo"], minimo) & tab[int(k)] for D, k in zip(dec, climi)])


def accese_imparata(p: dict, dec: list) -> np.ndarray:
    tab = K.tabella(p["nomi"])
    extra = p["R"] - np.where(p["cassa"], p["c"][:, None], 0.0)
    out = []
    for D in dec:
        k = int(p["clima_noto"][D])
        disp = K.disponibili(D, p["primo"])
        stesso = p["clima_giorno"][:D] == k                                  # giorni datati fino a D-1
        on = np.zeros(len(disp), dtype=bool)
        for j in np.flatnonzero(disp):
            m = stesso.copy()
            m[:p["primo"][j]] = False
            on[j] = extra[:D, j][m].mean() > 0 if m.sum() >= K.STORIA_CLIMA else tab[k, j]
        out.append(on)
    return np.array(out)


def climi_di(p: dict, dec: list) -> np.ndarray:
    k = np.array([int(p["clima_noto"][D]) for D in dec])
    if (k < 0).any():
        raise SystemExit("clima mancante a una decisione: mi fermo")
    return k


def esegui(p: dict, dec: list, t0: int, on: np.ndarray, con_m: bool, tetto: float | None = K.TETTO, spesa: float = M.SPESA) -> tuple[dict, list]:
    scelte = [M.decidi(D, p, on[k], con_m, "uguali", tetto) for k, D in enumerate(dec)]
    return M.simula(p, {D + 2: s["q"] for D, s in zip(dec, scelte)}, t0, spesa=spesa), scelte


def parti_uguali(p, dec, t0, con_m, togli=None, minimo: int = K.STORIA):
    on = np.array([K.disponibili(D, p["primo"], minimo) for D in dec])
    if togli is not None:
        on[:, togli] = False
    return esegui(p, dec, t0, on, con_m, tetto=None)


def annuo(x: pd.Series) -> float:
    return float((1 + x).prod() ** (E.GIORNI / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(float))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def tre(x: pd.Series, c: pd.Series) -> dict:
    return {"annuo": annuo(x), "discesa": discesa(x), "sharpe": E.sharpe(x - c)}


def condizioni(x: pd.Series, spy: pd.Series, uguali: pd.Series, c: pd.Series, S: list, Sd: list) -> dict:
    a, s, u = tre(x, c), tre(spy, c), tre(uguali, c)
    ea = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=4)
    ed = E.esame(x - spy, sharpe_versioni=Sd, n_versioni=4)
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
    codice = hashlib.sha1(b"".join((QUI / f).read_bytes() for f in ("clima.py", "controllo.py", "prova.py"))).hexdigest()[:10]
    par = {**VERSIONI[v], "tetto_quota": round(K.TETTO, 4), "leva_decisione": M.LEVA_RIENTRO, "leva_max": M.LEVA_MAX, "spesa": M.SPESA, "debito": M.DEBITO,
           "media": K.MEDIA, "storia": K.STORIA}
    return {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 218, "variante": v, "parametri": json.dumps(par),
            "impronta_parametri": hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10], "scala_di_tempo": SCALA,
            "codice": f"impronta dei file {codice} (commit non letto, per incarico)", "seme": SEME}


def uso(p, dec, t0, sim, scelte, climi, idx, anni) -> tuple[dict, list, list]:
    """Numeri d'uso di una versione: riassunto, righe per clima e strategia, righe per strategia."""
    T = len(p["cal"])
    gov = np.full(T, -1)
    W = np.zeros((T, len(p["nomi"])))
    for D, k, z in zip(dec, climi, scelte):
        gov[D + 2:] = k
        W[D + 2:] = z["w"]
    gov, W = gov[t0:], W[t0:]
    o = np.array([z["on"] for z in scelte])
    ms = np.array([z["m"] for z in scelte if z["w"].sum() > 0])
    ria = {"decisioni": len(dec), "cambi_di_clima_l_anno": float((climi[1:] != climi[:-1]).sum() / anni), "accensioni_e_spegnimenti_l_anno": float((o[1:] != o[:-1]).sum() / anni),
           "decisioni_senza_strategie": int((o.sum(axis=1) == 0).sum()), "capitale_scambiato_l_anno_con_leva": float(sim["scambio"].sum() / anni),
           "spese_punti_l_anno": float(sim["costo"].sum() / anni * 100), "debito_punti_l_anno": float(sim["prestito"].sum() / anni * 100),
           "interessi_punti_l_anno": float(sim["interesse"].sum() / anni * 100), "contanti_medi": float(sim["contanti"].mean()),
           "m_medio": float(ms.mean()), "m_max": float(ms.max()), "m_min": float(ms.min()), "decisioni_tetto_ha_ridotto_m": int(sum(z["m"] < z["m_voluto"] - 1e-9 for z in scelte if z["w"].sum() > 0)),
           "giorni_taglio": int(sim["tagli"]), "leva_max_apertura": float(sim["leva_apertura"].max()), "leva_max_chiusura": float(sim["leva_chiusura"].max()), "conto_a_zero": bool(sim["morto"])}
    per_clima, per_strat = [], []
    for k in range(4):
        m = gov == k
        if not m.any():
            continue
        for j, n in enumerate(p["nomi"]):
            per_clima.append({"clima": K.CORTI_CLIMA[k], "strategia": n, "giorni": int(m.sum()), "quota_media": float(W[m, j].mean()), "fetta_media_con_m": float(sim["fette"][m, j].mean()),
                              "contributo_punti_in_tutto": float(sim["contributi"][m, j].sum() * 100)})
    for j, n in enumerate(p["nomi"]):
        per_strat.append({"strategia": n, "decisioni_disponibile": int(sum(K.disponibili(D, p["primo"])[j] for D in dec)), "decisioni_accesa": int(o[:, j].sum()),
                          "quota_media": float(W[:, j].mean()), "fetta_media_con_m": float(sim["fette"][:, j].mean()), "contributo_punti_l_anno": float(sim["contributi"][:, j].sum() / anni * 100)})
    ria["clima_totali_del_conto"] = {K.CORTI_CLIMA[k]: {"giorni": int((gov == k).sum()), "somma_rendimenti_punti": float(sim["x"].to_numpy()[gov == k].sum() * 100),
                                     "strategie_accese_medie": float(o[climi == k].sum(axis=1).mean()) if (climi == k).any() else None,
                                     "m_medio": float(np.mean([z["m"] for z, c in zip(scelte, climi) if c == k])) if (climi == k).any() else None} for k in range(4)}
    return ria, per_clima, per_strat


def principale(registrare: bool = True) -> dict:
    RIS.mkdir(exist_ok=True)
    p = K.carica()
    DEC = {f: K.decisioni(p, f) for f in ("W", "M")}
    t0 = DEC["M"][0] + 2
    idx = p["cal"][t0:]
    c = pd.Series(p["c"][t0:], index=idx)
    spy = pd.Series(p["spy"][t0:], index=idx)
    anni = len(idx) / E.GIORNI
    sim, scelte, on, climi = {}, {}, {}, {}
    for v, par in VERSIONI.items():
        try:
            dec = DEC[par["frequenza"]]
            climi[v] = climi_di(p, dec)
            on[v] = accese_tabella(p, dec, climi[v]) if par["scelta"] == "tabella" else accese_imparata(p, dec)
            sim[v], scelte[v] = esegui(p, dec, t0, on[v], par["con_m"])
        except Exception:
            if registrare:
                registra({**base_riga(v), "esito": "FALLITA", "note": traceback.format_exc(limit=3).replace("\n", " | ")[:400]})
            raise
    UG = {(f, m): parti_uguali(p, DEC[f], t0, m) for f, m in (("W", True), ("M", True), ("W", False))}
    chiave = {v: (par["frequenza"], par["con_m"]) for v, par in VERSIONI.items()}
    x = {v: s["x"] for v, s in sim.items()}
    S = [E.sharpe(x[v] - c) for v in VERSIONI]
    Sd = [E.sharpe(x[v] - spy) for v in VERSIONI]
    ris = {v: condizioni(x[v], spy, UG[chiave[v]][0]["x"], c, S, Sd) for v in VERSIONI}

    # 5. clima rimescolato (solo A)
    dec = DEC["W"]
    N = len(dec)
    rng = np.random.default_rng(SEME)
    giri = []
    for g in range(GIRI):
        k = int(rng.integers(SPOSTAMENTO_MINIMO, N - SPOSTAMENTO_MINIMO + 1))
        xr = esegui(p, dec, t0, accese_tabella(p, dec, np.roll(climi["A"], k)), True)[0]["x"]
        z = condizioni(xr, spy, UG[("W", True)][0]["x"], c, [E.sharpe(xr - c)] + S[1:], [E.sharpe(xr - spy)] + Sd[1:])
        giri.append({"giro": g, "spostamento_settimane": k, **{n: z[n] for n in ("c1", "c2", "c3a", "c3b", "c4", "p3a", "p3b", "annuo", "discesa", "sharpe")}})
    giri = pd.DataFrame(giri)
    giri.to_csv(RIS / "rimescolate.csv", index=False)
    tutte = int((giri.c1 & giri.c2 & giri.c3a & giri.c3b).sum())
    mesc = {"N_decisioni": N, "giri_con_1_2_3_tutte_vere": tutte, "giri_sharpe_sopra_A": int((giri.sharpe > ris["A"]["sharpe"]).sum()),
            "giri_annuo_sopra_A": int((giri.annuo > ris["A"]["annuo"]).sum()), "sharpe_mediano": float(giri.sharpe.median()), "annuo_mediano": float(giri.annuo.median()),
            "discesa_mediana": float(giri.discesa.median()), **{f"giri_{n}": int(giri[n].sum()) for n in ("c1", "c2", "c3a", "c3b", "c4")}}
    c5 = tutte <= 5

    righe = {**x, "12 parti uguali (settimana, m)": UG[("W", True)][0]["x"], "12 parti uguali (mese, m)": UG[("M", True)][0]["x"],
             "12 parti uguali (settimana, m=1)": UG[("W", False)][0]["x"], "SPY": spy}
    pd.DataFrame(righe).assign(contanti=c).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    pd.DataFrame({k: tre(s, c) for k, s in righe.items()}).T.to_csv(RIS / "tabella.csv")
    per_anno = pd.DataFrame({k: (1 + s).groupby(s.index.year).prod() - 1 for k, s in righe.items()})
    per_anno["contanti"] = (1 + c).groupby(idx.year).prod() - 1
    per_anno.to_csv(RIS / "per_anno.csv")
    pd.DataFrame({k: (s - c).groupby(idx.year).mean() * E.GIORNI for k, s in righe.items()}).to_csv(RIS / "per_anno_oltre_contanti.csv")

    usi, pc, ps = {}, [], []
    insiemi = [(v, DEC[VERSIONI[v]["frequenza"]], sim[v], scelte[v], climi[v]) for v in VERSIONI]
    insiemi += [(f"uguali_{f}_{'m' if m else 'm1'}", DEC[f], UG[(f, m)][0], UG[(f, m)][1], climi_di(p, DEC[f])) for f, m in UG]
    for v, d, s, sc, kl in insiemi:
        usi[v], a, b = uso(p, d, t0, s, sc, kl, idx, anni)
        pc += [{"versione": v, **r} for r in a]
        ps += [{"versione": v, **r} for r in b]
    pd.DataFrame(pc).to_csv(RIS / "per_clima.csv", index=False)
    pd.DataFrame(ps).to_csv(RIS / "per_strategia.csv", index=False)
    pd.DataFrame([{"versione": v, "decisione": str(p["cal"][D].date()), "clima": K.CORTI_CLIMA[climi[v][i]], "m_voluto": z["m_voluto"], "m": z["m"],
                   **{n: z["q"][j] for j, n in enumerate(p["nomi"])}} for v in VERSIONI for i, (D, z) in enumerate(zip(DEC[VERSIONI[v]["frequenza"]], scelte[v]))]
                 ).to_csv(RIS / "decisioni.csv", index=False)

    senza = []
    for j, nome in enumerate(p["nomi"]):
        o = on["A"].copy()
        o[:, j] = False
        xa = esegui(p, dec, t0, o, True)[0]["x"]
        xu = parti_uguali(p, dec, t0, True, togli=j)[0]["x"]
        a, u, s = tre(xa, c), tre(xu, c), tre(spy, c)
        senza.append({"senza": nome, **{f"A_{k}": z for k, z in a.items()}, **{f"uguali_{k}": z for k, z in u.items()},
                      "condizione_1": a["annuo"] > s["annuo"] and a["discesa"] >= s["discesa"],
                      "condizione_2": a["annuo"] > u["annuo"] and a["sharpe"] > u["sharpe"] and a["discesa"] >= u["discesa"]})
    pd.DataFrame(senza).to_csv(RIS / "senza_una.csv", index=False)

    out = {"periodo": [str(idx[0].date()), str(idx[-1].date())], "giorni": len(idx), "prima_decisione": str(p["cal"][DEC["M"][0]].date()),
           "versioni": ris, "sharpe_versioni": S, "sharpe_differenze": Sd, "c5": c5, "rimescolate": mesc, "spy": tre(spy, c),
           "uguali": {f"{f}_{'m' if m else 'm1'}": tre(UG[(f, m)][0]["x"], c) for f, m in UG}, "usi": usi,
           "A_passa": bool(all(ris["A"][k] for k in ("c1", "c2", "c3a", "c3b", "c4")) and c5)}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")

    if registrare:
        for v, r in ris.items():
            cond = ",".join("si" if r[k] else "no" for k in ("c1", "c2", "c3a", "c3b", "c4"))
            tutte14 = all(r[k] for k in ("c1", "c2", "c3a", "c3b", "c4"))
            esito = ("passa la lettura" if out["A_passa"] else "non passa") if v == "A" else ("condizioni 1-4 vere (non puo' sostituire A)" if tutte14 else "non passa le condizioni 1-4")
            registra({**base_riga(v), "giorni": len(idx), "dal": out["periodo"][0], "al": out["periodo"][1], "sharpe_oltre_contanti": round(r["sharpe"], 4),
                      "annuo_composto": round(r["annuo"], 5), "discesa_max": round(r["discesa"], 5), "t_robusto": round(r["t_robusto"], 3),
                      "prob_battere_spy": round(r["p3a"], 4), "prob_differenza": round(r["p3b"], 4), "anni_in_perdita": " ".join(map(str, r["anni_in_perdita"])),
                      "esame_intero": r["esame"], "condizioni_1_2_3a_3b_4": cond, "esito": esito,
                      "note": f"rimescolate con 1-3 vere: {tutte}/100" if v == "A" else "informazione"})
    return out


if __name__ == "__main__":
    o = principale(registrare="--prova" not in sys.argv)
    print("periodo", o["periodo"], "giorni", o["giorni"], "prima decisione", o["prima_decisione"])
    for k, t in [*o["versioni"].items(), *[("ug " + n, v) for n, v in o["uguali"].items()], ("SPY", o["spy"])]:
        extra = f" {''.join('S' if t[n] else 'n' for n in ('c1','c2','c3a','c3b','c4'))} 3a={t['p3a']:.3f} 3b={t['p3b']:.3f} t={t['t_robusto']:.2f} {t['esame']}" if "c1" in t else ""
        print(f"{k:9s} annuo {100 * t['annuo']:6.2f}% disc {100 * t['discesa']:6.1f}% sh {t['sharpe']:.2f}{extra}")
    print("rimescolate", o["rimescolate"], "| c5", o["c5"], "| A passa", o["A_passa"])
