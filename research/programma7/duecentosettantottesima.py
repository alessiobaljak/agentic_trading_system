"""Prova 278 (DUECENTOSETTANTOTTESIMA.md + verifica_duecentosettantottesima.md, regole 0d005b9): la tendenza di ogni moneta su G11 e su F5.
Il motore orario e le misure si importano dalla 275 (duecentosettantacinquesima.py) e dalla 257 (duecentocinquantasettesima.py), che non si toccano.
Nuovo qui: tendenze con letture negative = NaN (punto 3), contesto di G11 e F5 per il modo «e» (punto 1), filtro su tutte le 260 righe di F5 (punto 2).
Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024.   Uso:  python3 -m research.programma7.duecentosettantottesima
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7.duecentosettantacinquesima import (MM, MIN_LATO, MODI, TEND, commit, conta_tolte, conv, metriche, pesi_e, pesi_sm, periodi_G, simula)

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantottesima"
ID = "duecentosettantottesima"
SEME = 0
BASE257 = QUI / "risultati_duecentocinquantasettesima"
SCALA = {"G11": "giornaliera con candele a 1 ora", "F5": "settimanale con candele a 1 ora"}


def tendenze278(pan, idx):
    """Come la 275 (+1 su, -1 giu', 0 = d'accordo), ma ogni lettura con indice < 0 vale NaN (verifica, punto 3)."""
    C = np.asarray(pan["close"], float)
    df = pd.DataFrame(C)
    m20, m50 = df.rolling(20, min_periods=20).mean().to_numpy(), df.rolling(50, min_periods=50).mean().to_numpy()
    idx = np.asarray(idx)

    def leggi(M, j):
        out = np.full((len(j), M.shape[1]), np.nan)
        ok = j >= 0
        out[ok] = M[j[ok]]
        return out
    p1, c8, c2 = leggi(C, idx - 1), leggi(C, idx - 8), leggi(C, idx - 2)
    out = {"T1": p1 - leggi(m20, idx - 1), "T3": p1 - leggi(m50, idx - 1)}
    with np.errstate(divide="ignore", invalid="ignore"):
        out["T2"] = np.where(c8 > 0, p1 / c8 - 1, np.nan)
        out["T4"] = np.where(c2 > 0, p1 / c2 - 1, np.nan)
    return {k: np.nan_to_num(np.sign(v), nan=0.0).astype(np.int8) for k, v in out.items()}


def main() -> int:
    from research.programma6 import asticella as ast, sesta as se, terza as te
    from research.programma7 import tredicesima as tre
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda x: print(x, flush=True)
    cx = d275.contesto()
    pan, ps = cx["pan"], cx["ps"]
    giorni = cx["giorni"]
    nd = len(giorni)
    assert nd == 1456 and giorni[0] == se.INIZIO and giorni[-1] == 20086
    lun = ps["lunedi"] - pan["t0"]
    from research.programma6 import ottava as ot
    sig_s = ot.sigma_30(pan, lun)
    ct_G11 = np.where(np.isfinite(cx["sig"]), tre.segnale_fresco(pan, cx["idx"], cx["Ud"]), np.nan)
    ct_F5 = np.where(np.isfinite(sig_s), -se.funding_7(pan, lun), np.nan)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    r0 = int(righe[0])
    assert len(righe) == 208 and len(ps["lunedi"]) == 260 and r0 == 52, (len(righe), len(ps["lunedi"]), r0)
    # giorni di F5 (verifica punto 6): 208 x 7 dal primo lunedi'
    g0F = int(ps["lunedi"][r0])
    giorni_F = (g0F + np.arange(208 * 7)).astype(np.int64)
    assert giorni_F[0] == giorni[0] and giorni_F[-1] == 20086
    S = {
        "G11": {"W0": cx["W"]["G11"], "ct": ct_G11, "U": cx["Ud"], "sig": cx["sig"], "idx": cx["idx"], "r0": 0, "giorni": giorni,
                "righe_data": giorni},
        "F5": {"W0": cx["W5"], "ct": ct_F5, "U": ps["U"], "sig": sig_s, "idx": lun, "r0": r0, "giorni": giorni_F, "righe_data": ps["lunedi"][r0:]},
    }
    # ------------------------------------------------ controlli di partenza: pesi_e senza filtro ridà W11 e W5 esatti; tendenze di G11 come la 275
    for st_, X in S.items():
        We0, _ = pesi_e(X["ct"], X["U"], X["sig"], None)
        assert np.array_equal(We0, X["W0"]), f"pesi_e senza filtro non ridà {st_}"
    t275 = d275.tendenze(pan, cx["idx"])
    t278G = tendenze278(pan, cx["idx"])
    assert all(np.array_equal(t275[k], t278G[k]) for k in TEND), "tendenze di G11 diverse dalla 275"
    for st_, X in S.items():
        X["tend"] = t278G if st_ == "G11" else tendenze278(pan, lun)
    log(f"[pronto] {time.time() - t0:.0f}s: pesi_e senza filtro = W11 e W5 esatti")

    def periodi(st_, Wv):
        if st_ == "G11":
            return periodi_G({**cx, "W": {"X": Wv}}, "X")
        return d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": Wv}})

    # ------------------------------------------------ basi e controllo contro la 257
    base = {}
    ctl_f5 = json.load(open(BASE257 / "controlli.json"))["F5_criterio_15"]["stop_174"]
    controlli = {}
    for st_, X in S.items():
        sb = simula(periodi(st_, X["W0"]), None, True, "giusto")
        mb, rgb, wkb = metriche(sb, X["giorni"], None)
        rif = pd.read_csv(BASE257 / f"base_{st_}.csv.gz")
        assert (rif["giorno"].to_numpy() == X["giorni"]).all()
        cf = rif["capitale_fine_giorno"].to_numpy()
        dif_fin = float(abs(sb["E"][-1] / cf[-1] - 1))
        dif_max = float(np.abs(sb["E"] / cf - 1).max())
        stop_miei = sorted((int(e["giorno"]), int(e["ora"])) for e in sb["eventi"])
        fermi_miei = sorted(int(g) for g in X["giorni"][rgb == 0])
        fermi_rif = sorted(int(g) for g in X["giorni"][rif["rendimento"].to_numpy() == 0])
        if st_ == "F5":
            stop_ok = stop_miei == sorted((int(a), int(b)) for a, b in ctl_f5)
        else:
            stop_ok = len(stop_miei) == 1
        ok = bool(dif_fin < 1e-3 and fermi_miei == fermi_rif and stop_ok)
        controlli[st_] = {"finale_mio": float(sb["E"][-1]), "finale_257": float(cf[-1]), "differenza_finale": dif_fin, "differenza_massima_giornaliera": dif_max,
                          "stop_miei": stop_miei, "giorni_fermi_miei": fermi_miei, "giorni_fermi_257": fermi_rif, "stop_attesi": ctl_f5 if st_ == "F5" else "uno solo",
                          "regge": ok}
        prove.registra(ID, f"controllo_base_{st_}_contro_257", {"controllo": f"{st_} 300% con stop, ripartenza giusta, contro base_{st_}.csv.gz della 257", "soglia": 0.001,
                                                                "stop e giorni fermi": "stessi"}, SCALA[st_], len(rgb), controlli[st_], "regge" if ok else "NON regge",
                       note="controllo, non variante", seme=SEME, commit=cm)
        log(f"[controllo {st_}] finale {sb['E'][-1]:.4f} contro {cf[-1]:.4f} diff {dif_fin:.2e} (max {dif_max:.2e}) stop {stop_miei} fermi {fermi_miei[:3]}.. -> {ok}")
        if not ok:
            (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1, default=conv))
            log("CONTROLLO DELLA BASE NON PASSA: mi fermo")
            return 1
        base[st_] = (sb, mb, rgb, wkb)
        pd.DataFrame({"giorno": X["giorni"], "rendimento": rgb, "capitale_fine_giorno": sb["E"]}).to_csv(RIS / f"base_{st_}_278.csv.gz", index=False)
        prove.registra(ID, f"{st_}_senza_filtro", {"strategia": st_, "m": MM, "stop": 0.35, "restart": "giusto", "periodo": "2021-01-04..2024-12-29"}, SCALA[st_],
                       len(rgb), mb, "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)
    (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1, default=conv))

    # ------------------------------------------------ le 24 varianti (registro a ogni variante)
    var, errori = {}, {}
    for st_, X in S.items():
        for tn in TEND:
            for modo in MODI:
                nome = f"{st_}_{tn}_{modo}"
                parm = {"strategia": st_, "tendenza": tn, "modo": modo, "m": MM, "stop": 0.35, "restart": "giusto", "min_lato": MIN_LATO, "periodo": "2021-01-04..2024-12-29"}
                try:
                    if modo == "e":
                        Wv, spe = pesi_e(X["ct"], X["U"], X["sig"], X["tend"][tn])
                        st = {"tolte": conta_tolte(X["W0"], Wv), "dimezzate": np.zeros((len(Wv), 2)), "spento5": spe}
                    else:
                        Wv, st = pesi_sm(X["W0"], X["sig"], X["tend"][tn], modo)
                        if modo == "m":
                            st["tolte"] = conta_tolte(X["W0"], Wv)
                    s = simula(periodi(st_, Wv), None, True, "giusto")
                    mv, rg, wk = metriche(s, X["giorni"], None)
                    var[nome] = {"s": s, "m": mv, "rg": rg, "wk": wk, "st": {k: v[X["r0"]:] for k, v in st.items()}, "parm": parm, "st_": st_, "tn": tn, "modo": modo}
                    pd.DataFrame({"giorno": X["giorni"], "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{st_}_{tn}_{modo}.csv.gz", index=False)
                    vault.controlla_serie(pd.Series(rg, index=X["giorni"]), "giorni")
                    prove.registra(ID, nome, parm, SCALA[st_], len(rg), mv, "calcolata", note="esito dei 5 punti nel rapporto (tabella_varianti.json)", seme=SEME, commit=cm)
                    log(f"[{nome}] {time.time() - t0:.0f}s finale {s['E'][-1]:.3f}")
                except Exception as e:  # anche fallita si registra
                    errori[nome] = repr(e)
                    prove.registra(ID, nome, parm, SCALA[st_], 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                    log(f"ERRORE {nome}: {e!r}")

    # ------------------------------------------------ la scelta sul 2021, una per strategia, scritta prima delle misure 2022-2024
    ordine = [f"{t}_{m}" for t in TEND for m in MODI]
    anno = {st_: pd.to_datetime(X["giorni"] * 86400, unit="s").year.to_numpy() for st_, X in S.items()}
    anno_righe = {st_: pd.to_datetime(np.asarray(X["righe_data"]) * 86400, unit="s").year.to_numpy() for st_, X in S.items()}
    sc_all, scelta = {}, {}
    for st_ in S:
        m21 = anno[st_] == 2021
        mr21 = anno_righe[st_] == 2021
        comp21 = lambda rg: float(np.prod(1 + rg[m21]) - 1)
        tolte21 = lambda st: float(st["tolte"][mr21].sum(axis=1).mean() + 0.5 * st["dimezzate"][mr21].sum(axis=1).mean())
        c21 = {n: comp21(var[f"{st_}_{n}"]["rg"]) for n in ordine if f"{st_}_{n}" in var}
        if not c21:
            log(f"{st_}: nessuna variante calcolata")
            return 1
        mig = max(c21.values())
        parita = [n for n in ordine if n in c21 and mig - c21[n] < 0.001]
        scelta[st_] = sorted(parita, key=lambda n: (round(tolte21(var[f"{st_}_{n}"]["st"]), 12), ordine.index(n)))[0]
        sc_all[st_] = {"scelta": scelta[st_], "rendimento_2021": c21[scelta[st_]], f"{st_}_senza_filtro_2021": comp21(base[st_][2]), "in_parita": parita, "rendimenti_2021": c21,
                       "monete_tolte_2021_somma_lati_per_riga": {n: tolte21(var[f"{st_}_{n}"]["st"]) for n in c21}}
    (RIS / "scelta_2021.json").write_text(json.dumps(sc_all, indent=1, default=conv))
    log("SCELTA SUL 2021: " + "; ".join(f"{k} {v['scelta']} (2021 {v['rendimento_2021']:+.3f}; senza filtro {v[k + '_senza_filtro_2021']:+.3f}; parita {v['in_parita']})" for k, v in sc_all.items()))

    # ------------------------------------------------ le misure 2022-2024, i 5 punti, l'esame
    g0 = int(giorni[0])
    lun_s = (g0 + 7 * np.arange(nd // 7)).astype(np.int64)
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days
    sh = lambda rg: float(rg.mean() / rg.std(ddof=1) * math.sqrt(365))

    def tdiff(d):
        n_eff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        sd = d.std(ddof=1)
        return float(d.mean()), (float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0), float(n_eff)

    nuove, tab, base22 = {}, {}, {}
    for st_ in S:
        sb, mb, rgb, wkb = base[st_]
        an = anno[st_]
        i21 = int(np.flatnonzero(an == 2021)[-1])
        m2224 = an >= 2022
        base22[st_] = {"comp": float(sb["E"][-1] / sb["E"][i21] - 1), "sharpe": sh(rgb[m2224]), "perdite": float(rgb[m2224 & (rgb < 0)].sum()),
                       "giorni_perdita": int((rgb[m2224] < 0).sum()), "disc": mb["discesa_con_chiusure_orarie"], "per_anno": mb["per_anno_composto"], "mb": mb}
        tab[st_] = []
        for n in ordine:
            nome = f"{st_}_{n}"
            if nome not in var:
                continue
            v = var[nome]
            nuove[f"{nome}_278"] = pd.Series(v["wk"], index=lun_s)
            r = v["m"]
            c22 = float(v["s"]["E"][-1] / v["s"]["E"][i21] - 1)
            pa, pb = r["per_anno_composto"], base22[st_]["per_anno"]
            diff = v["wk"] - wkb
            d_all, d22 = tdiff(diff), tdiff(diff[sett22])
            riga = {"variante": nome, "comp_2021_2024": r["rendimento_composto"], "comp_2022_2024": c22, "per_anno": pa, "sharpe_2022_2024": sh(v["rg"][m2224]),
                    "sharpe_2021_2024": r["sharpe_365"], "perdite_2022_2024": float(v["rg"][m2224 & (v["rg"] < 0)].sum()),
                    "giorni_perdita_2022_2024": int((v["rg"][m2224] < 0).sum()), "discesa_orarie_2021_2024": r["discesa_con_chiusure_orarie"],
                    "costo_annuo_punti": r["costo_annuo_punti"], "costo_medio_giorno_punti": r["costo_medio_giorno_punti"], "stop": r["stop_scatti"],
                    "tolte_media_comprati": float(v["st"]["tolte"][:, 0].mean()), "tolte_media_venduti": float(v["st"]["tolte"][:, 1].mean()),
                    "dimezzate_media_comprati": float(v["st"]["dimezzate"][:, 0].mean()), "dimezzate_media_venduti": float(v["st"]["dimezzate"][:, 1].mean()),
                    "lati_spenti_dai_5_comprati": int(v["st"]["spento5"][:, 0].sum()), "lati_spenti_dai_5_venduti": int(v["st"]["spento5"][:, 1].sum()),
                    "comp_2021": sc_all[st_]["rendimenti_2021"][n],
                    "diff_settimane_2021_2024": {"media": d_all[0], "t_efficaci": d_all[1], "settimane_efficaci": d_all[2]},
                    "diff_settimane_2022_2024": {"media": d22[0], "t_efficaci": d22[1], "settimane_efficaci": d22[2]}}
            riga.update({"p1_comp_e_2_anni_su_3": bool(c22 > base22[st_]["comp"] and sum(pa[a] > pb[a] for a in (2022, 2023, 2024)) >= 2),
                         "p2_sharpe": bool(riga["sharpe_2022_2024"] >= base22[st_]["sharpe"]),
                         "p3_perdite": bool(riga["perdite_2022_2024"] > base22[st_]["perdite"]),
                         "p4_discesa": bool(r["discesa_con_chiusure_orarie"] >= base22[st_]["disc"] - 0.03)})
            tab[st_].append(riga)

    # l'esame: una chiamata sola con le 24 serie, le due scelte come candidate (verifica punto 13); accanto quella con le 12 di ogni strategia
    cand = {}
    for st_ in S:
        nome = f"{st_}_{scelta[st_]}"
        if nome in var:
            cand[f"{nome}_278"] = {**te.numeri_settimana(nuove[f"{nome}_278"]), "annuo": float(var[nome]["m"]["rendimento_composto"]), "per_anno": var[nome]["m"]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=conv))
    ex12 = {}
    for st_ in S:
        nome = f"{st_}_{scelta[st_]}_278"
        try:
            n12 = {k: x for k, x in nuove.items() if k.startswith(st_ + "_")}
            ex12[st_] = ast.esame(n12, {nome: cand[nome]})["candidate"][nome]["in_vigore"]
        except Exception as e:  # noqa: BLE001
            ex12[st_] = {"errore": repr(e)}
    (RIS / "esame_con_12_non_ufficiale.json").write_text(json.dumps(ex12, indent=1, default=conv))
    esiti = {}
    for st_ in S:
        nome = f"{st_}_{scelta[st_]}"
        iv = ex["candidate"][f"{nome}_278"]["in_vigore"]
        for riga in tab[st_]:
            if riga["variante"] == nome:
                riga["p5_esame"] = bool(iv["esito"] == "PROMETTENTE" and all(x > 0 for x in var[nome]["m"]["per_anno_composto"].values()))
                riga["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V") if k in iv} | {"esame_intero": iv}
                riga["esame_con_12_non_ufficiale"] = {k: ex12[st_].get(k) for k in ("esito", "probabilita", "t", "N", "V")}
                riga["esito"] = "promettente" if all(riga[p] for p in ("p1_comp_e_2_anni_su_3", "p2_sharpe", "p3_perdite", "p4_discesa", "p5_esame")) else "non promettente"
                esiti[st_] = riga
                prove.registra(ID, f"esito_{st_}", var[nome]["parm"], SCALA[st_], 1456, {k: x for k, x in riga.items() if k != "variante"}, riga["esito"],
                               note="scelta sul 2021; riga di sintesi dei 5 punti, non variante (stessa impronta di " + nome + ")", seme=SEME, commit=cm)
            else:
                riga["esito"] = "non scelta"
    for nome, msg in errori.items():
        tab[nome.split("_")[0]].append({"variante": nome, "esito": "ERRORE", "errore": msg})
    (RIS / "tabella_varianti.json").write_text(json.dumps({"base": base22, "tabella": tab, "scelta": sc_all, "esame_conto": {k: ex[k] for k in ex if k in ("N", "famiglie")}},
                                                          indent=1, default=conv))
    for st_ in S:
        b = base22[st_]
        log(f"{st_} senza filtro: 2021-24 {b['mb']['rendimento_composto']:+.2f} 2022-24 {b['comp']:+.2f} sharpe22-24 {b['sharpe']:.2f} perdite {b['perdite']:.3f} disc {b['disc']:.3f}")
        r = esiti.get(st_)
        if r:
            log(f"  scelta {scelta[st_]}: 22-24 {r['comp_2022_2024']:+.2f} sh {r['sharpe_2022_2024']:.2f} perd {r['perdite_2022_2024']:.3f} disc {r['discesa_orarie_2021_2024']:.3f} "
                f"punti {int(r['p1_comp_e_2_anni_su_3'])}{int(r['p2_sharpe'])}{int(r['p3_perdite'])}{int(r['p4_discesa'])}{int(r['p5_esame'])} -> {r['esito']}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
