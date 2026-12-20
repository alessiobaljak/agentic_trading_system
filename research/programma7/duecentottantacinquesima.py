"""Prova 285 (DUECENTOTTANTACINQUESIMA.md + verifica_duecentottantacinquesima.md, regole 652e46b): F5 con la tendenza (F5T = T1_s della 278) sulle monete
101-150 (A), 101-200 (B) e 1-150 (C), con il tetto del 30% per moneta e lo stop orario.
Il motore si importa dalla 257, dalla 275, dalla 278 e dalla 282 (non si toccano): qui si cambia solo l'universo (terza.pannello_settimane con da e a).
Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024 (ultimo giorno 20086). Il periodo chiuso non si apre.
Uso:  python3 -m research.programma7.duecentottantacinquesima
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
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.programma7.duecentocinquantasettesima import MM, commit, conv, metriche
from research.programma7.duecentosettantacinquesima import pesi_sm

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantacinquesima"
ID = "duecentottantacinquesima"
SEME = 0
SCALA = "settimanale con candele a 1 ora, stop orario, tetto 30% per moneta"
ULTIMO_GIORNO = 20086
TETTO = 0.30
LOGF = None


def log(*a):
    r = " ".join(str(x) for x in a)
    if LOGF:
        with open(LOGF, "a") as f:
            f.write(r + "\n")


def sh52(x):
    x = np.asarray(x, float)
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0


def dd_sett(x):
    e = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((e / np.maximum.accumulate(e) - 1).min())


def comp(x):
    return float(np.prod(1 + np.asarray(x, float)) - 1)


def per_anno_sett(x, lun):
    anni = pd.to_datetime(np.asarray(lun) * 86400, unit="s").year.to_numpy()
    return {int(a): float(np.prod(1 + np.asarray(x)[anni == a]) - 1) for a in sorted(set(anni))}


def data_di(g):
    return (dt.date(1970, 1, 1) + dt.timedelta(days=int(g))).isoformat()


def main() -> int:
    global LOGF
    from research.programma6 import asticella as ast, ottava as ot, seconda as sc, sesta as se, terza as te
    from research.programma6 import ventiquattresima as vq
    from research.programma7.duecentocinquesima import quota
    from research.programma7.duecentoventiquattresima import riferimento_g1
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    LOGF = RIS / "log.txt"
    t0 = time.time()
    cm = commit()
    cx = d275.contesto()
    pan, ps0 = cx["pan"], cx["ps"]
    lun = ps0["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    ct = np.where(np.isfinite(sig_s), -S7, np.nan)
    tend = d278.tendenze278(pan, lun)["T1"]
    righe = np.flatnonzero(ps0["lunedi"] >= se.INIZIO)
    assert len(righe) == 208 and len(ps0["lunedi"]) == 260
    giorni_F = (int(ps0["lunedi"][righe[0]]) + np.arange(208 * 7)).astype(np.int64)
    assert giorni_F[0] == se.INIZIO and giorni_F[-1] == ULTIMO_GIORNO
    anno_g = pd.to_datetime(giorni_F * 86400, unit="s").year.to_numpy()
    lun_s = (int(giorni_F[0]) + 7 * np.arange(208)).astype(np.int64)
    anno_s = pd.to_datetime(lun_s * 86400, unit="s").year.to_numpy()
    i22 = int(np.flatnonzero(anno_g == 2022)[0])                     # primo giorno del 2022
    log(f"[pronto] {time.time() - t0:.0f}s")

    from research.programma5.strumenti import motore5 as m5
    costo_stress = np.array([sc.TAKER + 3 * m5.scarto(s) for s in cx["simboli"]])

    UNI = {"P100": (0, 100), "A": (100, 150), "B": (100, 200), "C": (0, 150)}
    pesi, stat_sm, ctxu, cxu = {}, {}, {}, {}
    for u, (da, a) in UNI.items():
        if u == "P100":
            psu = ps0
        else:
            psu = te.pannello_settimane(pan, log=lambda x: None, da=da, a=a, indicatori_si=False)
            assert (psu["lunedi"] == ps0["lunedi"]).all()
        W5u = vq.pesi_banda(ct, psu["U"], sig_s)
        WTu, st = pesi_sm(W5u, sig_s, tend, "s")
        pesi[u] = {"R": W5u, "T": WTu}
        stat_sm[u] = st
        cxu[u] = {**cx, "ps": psu, "ctx5": {**cx["ctx5"], "W5": W5u}}
    assert np.array_equal(pesi["P100"]["R"], cx["W5"])
    log(f"[pesi] {time.time() - t0:.0f}s")

    # ------------------------------------------------ cancello zero: prime 100 senza tetto ridanno la 278
    controlli = {}
    base_R = pd.read_csv(d278.RIS / "base_F5_278.csv.gz")
    base_T = pd.read_csv(d278.RIS / "giorni_F5_T1_s.csv.gz")
    for nome, Wv, rif in (("R", pesi["P100"]["R"], base_R), ("T", pesi["P100"]["T"], base_T)):
        P = d282.periodi(cxu["P100"], Wv)
        s = d282.simula_m(P, "ora")
        cf = rif["capitale_fine_giorno"].to_numpy()
        assert (rif["giorno"].to_numpy() == giorni_F).all()
        dif = float(abs(s["E"][-1] / cf[-1] - 1))
        controlli[f"{nome}_prime100_senza_tetto_contro_278"] = {"finale_mio": float(s["E"][-1]), "finale_278": float(cf[-1]), "differenza_finale": dif,
                                                                  "differenza_massima_giornaliera": float(np.abs(s["E"] / cf - 1).max()), "regge": bool(dif < 1e-3)}
    (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1, default=conv))
    for nome, cc in controlli.items():
        prove.registra(ID, f"controllo_{nome}", {"controllo": nome, "soglia": 0.001}, SCALA, 208, cc, "regge" if cc["regge"] else "NON regge",
                       note="cancello zero, non variante", seme=SEME, commit=cm)
    log("cancello zero", {k: v["differenza_finale"] for k, v in controlli.items()})
    if not all(c["regge"] for c in controlli.values()):
        print("CANCELLO ZERO NON PASSA: mi fermo", {k: v["differenza_finale"] for k, v in controlli.items()})
        return 1

    # ------------------------------------------------ le serie
    # chi: (universo, R|T, costo)
    corse = [("P100", "T", False, "P100_F5T_tetto"), ("A", "R", False, "A_F5"), ("A", "T", False, "A_F5T"), ("B", "R", False, "B_F5"), ("B", "T", False, "B_F5T"),
             ("C", "R", False, "C_F5"), ("C", "T", False, "C_F5T"), ("A", "T", True, "A_F5T_stress"), ("B", "T", True, "B_F5T_stress")]
    ser = {}
    capinfo = {}
    for u, tipo, stress, idn in corse:
        mat = idn.split("_")[0]
        parm = {"universo": u, "rango": UNI[u], "strategia": "F5T_T1_s" if tipo == "T" else "F5_senza_filtro", "tetto": TETTO, "m": MM, "stop": 0.35, "stop_controllo": "orario",
                "scarto": "triplo" if stress else "normale", "periodo": "2021-01-04..2024-12-29", "regola": "terza.pannello_settimane(da, a), pesi_sm s, tetto 30%, periodi 282, simula_m ora"}
        try:
            Wc, cont = d282.tetto(pesi[u][tipo], TETTO)
            assert (np.abs(Wc * MM)).max() <= TETTO + 1e-9
            cx_i = cxu[u]
            if stress:
                cx_i = {**cx_i, "ctx5": {**cx_i["ctx5"], "costo": costo_stress}, "costo": costo_stress}
            P = d282.periodi(cx_i, Wc)
            if stress:
                assert np.allclose(P["costo"], costo_stress)
            s = d282.simula_m(P, "ora")
            mt, rg, wk = metriche(s, giorni_F, None)
            attive = np.flatnonzero((np.abs(Wc[righe]) > 0).any(axis=1))
            k0 = int(attive[0]) if len(attive) else 208
            d0 = 7 * k0 if u in ("A", "B") else 0
            E = s["E"]
            nd_w = len(rg) - d0
            Xh = np.concatenate([[1.0], s["Xh"]])
            Y = Xh[24 * d0:]
            Wr = Wc[righe] * MM
            lun_att = Wr[k0:]
            m22 = anno_g >= 2022
            d22 = max(d0, i22)
            base22 = E[d22 - 1] if d22 > 0 else 1.0
            rg22 = rg[d22:]
            X22 = Xh[24 * d22:]
            lunghi = (lun_att > 0).sum(axis=1)
            corti = (lun_att < 0).sum(axis=1)
            nzabs = np.abs(lun_att[np.abs(lun_att) > 0])
            fin = {
                "universo": u, "tipo": tipo, "stress": stress, "prima_settimana_attiva": data_di(lun_s[k0]) if k0 < 208 else None, "settimane_attive": 208 - k0,
                "finestra_giorni": nd_w, "composto_finestra": float(E[-1] / (E[d0 - 1] if d0 > 0 else 1.0) - 1),
                "composto_2022_2024": float(E[-1] / base22 - 1), "per_anno": mt["per_anno_composto"],
                "sharpe_finestra": float(rg[d0:].mean() / rg[d0:].std(ddof=1) * math.sqrt(365)), "sharpe_2022_2024": float(rg22.mean() / rg22.std(ddof=1) * math.sqrt(365)),
                "discesa_oraria_finestra": float((Y / np.maximum.accumulate(Y) - 1).min()), "discesa_oraria_2022_2024": float((X22 / np.maximum.accumulate(X22) - 1).min()),
                "costo_annuo_punti_finestra": float(s["spese_tot"] / nd_w * 365), "stop": [(e["giorno"], e["ora"]) for e in s["eventi"]], "stop_n": len(s["eventi"]),
                "monete_lunghe_medie": float(lunghi.mean()), "monete_corte_medie": float(corti.mean()), "peso_massimo_lunedi": float(s["peso_lun"].max()),
                "peso_massimo_settimana": float(s["peso_sett"].max()), "peso_massimo_settimana_moneta": s["peso_sett_moneta"][int(np.argmax(s["peso_sett"]))],
                "peso_minimo_moneta_a_1000_usdt": float(nzabs.min() * 1000) if len(nzabs) else None,
                "posizioni_sotto_5_usdt_a_1000": int((nzabs * 1000 < 5).sum()), "posizioni_totali": int(len(nzabs)),
                "monete_distinte_sotto_5_usdt": int(((np.abs(lun_att) * 1000 < 5) & (np.abs(lun_att) > 0)).any(axis=0).sum()),
                "giorni_moneta_riempiti_dal_pannello": int(P["giorni_riempiti_dal_pannello"]),
                "giorni_moneta_totali": int(sum(len(nz) for nz in P["nz"]) * 7),
                "settimane_meno_di_20_monete_ferme_tra_le_attive": int((~(np.abs(lun_att) > 0).any(axis=1)).sum()),
                "settimane_prima_dell_universo_ferme": int(k0),
                "tetto_contanti_medi": [float(cont[righe][k0:, 0].mean()), float(cont[righe][k0:, 1].mean())], "numero_costo_doppio_giorni_fermi": int((rg[d0:] == 0).sum()),
                "giorno_peggiore": float(rg[d0:].min()),
            }
            if tipo == "T":
                st = stat_sm[u]["spento5"][righe][k0:]
                fin["settimane_lato_sotto_5_filtro_spento"] = {"lunghi": int(st[:, 0].sum()), "corti": int(st[:, 1].sum())}
                fin["monete_tolte_medie_per_settimana"] = float(stat_sm[u]["tolte"][righe][k0:].sum(axis=1).mean())
            ser[idn] = {"s": s, "rg": rg, "wk": wk, "W": Wc, "k0": k0, "d0": d0, "m": fin, "mt": mt, "P": None}
            capinfo[idn] = fin["tetto_contanti_medi"]
            nome_file = {"P100_F5T_tetto": "giorni_P100_F5T_tetto", "A_F5": "giorni_A_F5", "A_F5T": "giorni_A_F5T", "B_F5": "giorni_B_F5", "B_F5T": "giorni_B_F5T",
                         "C_F5": "giorni_C_F5", "C_F5T": "giorni_C_F5T", "A_F5T_stress": "giorni_A_F5T_stress", "B_F5T_stress": "giorni_B_F5T_stress"}[idn]
            pd.DataFrame({"giorno": giorni_F, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(RIS / f"{nome_file}.csv.gz", index=False)
            vault.controlla_serie(pd.Series(rg, index=giorni_F), "giorni")
            esito = "calcolata" if (tipo == "T" and not stress and u in ("A", "B", "C")) else ("stress" if stress else "riferimento")
            nota = {"calcolata": "variante; i criteri nel rapporto", "stress": "prova di stress sulle spese, non variante", "riferimento": "riferimento, non variante"}[esito]
            prove.registra(ID, idn, parm, SCALA, len(rg), {k: v for k, v in fin.items()}, esito, note=nota, seme=SEME, commit=cm)
            log(f"[{idn}] {time.time() - t0:.0f}s finale {E[-1]:.3f} stop {len(s['eventi'])} composto finestra {fin['composto_finestra']:+.3f} attive {208 - k0}")
        except Exception as e:  # anche fallita si registra
            prove.registra(ID, idn, parm, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log("ERRORE", idn, repr(e))
            raise

    # ------------------------------------------------ misure di confronto
    def tdiff(d):
        n_eff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        sd = d.std(ddof=1)
        return float(d.mean()), (float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0), float(n_eff)

    def top5_quota(x, y=None):
        w = x["wk"][x["k0"]:] if y is None else x["wk"][x["k0"]:] - y["wk"][x["k0"]:]
        lw = np.log1p(x["wk"][x["k0"]:]) - (np.log1p(y["wk"][x["k0"]:]) if y is not None else 0.0)
        top = np.argsort(w)[-5:]
        tot = lw.sum()
        return {"quota_log_5_migliori": float(lw[top].sum() / tot) if tot != 0 else None, "somma_log": float(tot),
                "settimane_migliori": [(data_di(lun_s[x["k0"]:][k]), float(w[k])) for k in top]}

    # le serie settimanali di riferimento (prime 100)
    wk_T278 = (lambda e: e[7::7] / e[:-7:7] - 1)(np.concatenate([[1.0], base_T["capitale_fine_giorno"].to_numpy()]))
    wk_R278 = (lambda e: e[7::7] / e[:-7:7] - 1)(np.concatenate([[1.0], base_R["capitale_fine_giorno"].to_numpy()]))
    g1f = d257.RIS / "base_G1.csv.gz"
    wk_G1 = None
    if g1f.exists():
        g1 = pd.read_csv(g1f)
        if len(g1) == 1456:
            wk_G1 = (lambda e: e[7::7] / e[:-7:7] - 1)(np.concatenate([[1.0], g1["capitale_fine_giorno"].to_numpy()]))
    wk_P = ser["P100_F5T_tetto"]["wk"]
    pesca = cx["pan"]
    q_btc = quota(pesca, pd.Index(lun_s), False).to_numpy(float)

    nuove, cand = {}, {}
    for x in ("A", "B", "C"):
        v = ser[f"{x}_F5T"]
        k0 = v["k0"] if x in ("A", "B") else 0
        nome = f"F5T_{x}_285"
        nuove[nome] = pd.Series(v["wk"][k0:], index=lun_s[k0:])
        cand[nome] = {**te.numeri_settimana(nuove[nome]), "annuo": float(v["m"]["composto_finestra"]), "per_anno": v["mt"]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    log(f"[esame] {time.time() - t0:.0f}s")

    tab = {}
    for x in ("A", "B", "C"):
        v, r = ser[f"{x}_F5T"], ser[f"{x}_F5"]
        k0 = v["k0"] if x in ("A", "B") else 0
        wv, wr = v["wk"], r["wk"]
        sel = np.arange(208) >= k0
        sel22 = (anno_s >= 2022) & sel
        pa_v, pa_r = v["mt"]["per_anno_composto"], r["mt"]["per_anno_composto"]
        d_all, d22 = tdiff(pd.Series((wv - wr)[sel])), tdiff(pd.Series((wv - wr)[sel22]))
        iv = ex["candidate"][f"F5T_{x}_285"]["in_vigore"]
        riga = {"finestra": f"{data_di(lun_s[k0])}..2024-12-29", "settimane": int(sel.sum()),
                "F5T": {k: v["m"][k] for k in ("composto_finestra", "composto_2022_2024", "sharpe_finestra", "sharpe_2022_2024", "discesa_oraria_finestra", "discesa_oraria_2022_2024",
                                              "costo_annuo_punti_finestra", "stop_n", "monete_lunghe_medie", "monete_corte_medie", "peso_massimo_lunedi", "peso_massimo_settimana",
                                              "peso_massimo_settimana_moneta", "peso_minimo_moneta_a_1000_usdt", "posizioni_sotto_5_usdt_a_1000", "posizioni_totali",
                                              "monete_distinte_sotto_5_usdt", "giorni_moneta_riempiti_dal_pannello", "giorni_moneta_totali", "settimane_lato_sotto_5_filtro_spento",
                                              "settimane_prima_dell_universo_ferme", "settimane_meno_di_20_monete_ferme_tra_le_attive", "monete_tolte_medie_per_settimana",
                                              "tetto_contanti_medi", "stop")} | {"per_anno": pa_v},
                "F5_stesso_universo": {k: r["m"][k] for k in ("composto_finestra", "composto_2022_2024", "sharpe_finestra", "sharpe_2022_2024", "discesa_oraria_finestra",
                                                              "discesa_oraria_2022_2024", "costo_annuo_punti_finestra", "stop_n", "giorni_moneta_riempiti_dal_pannello", "giorni_moneta_totali")} | {"per_anno": pa_r},
                "diff_contro_F5_tutto": {"media": d_all[0], "t_efficaci": d_all[1], "settimane_efficaci": d_all[2]},
                "diff_contro_F5_2022_2024": {"media": d22[0], "t_efficaci": d22[1], "settimane_efficaci": d22[2]},
                "quota_5_migliori_diff_contro_F5": top5_quota({"wk": wv, "k0": k0}, {"wk": wr, "k0": k0}),
                "quota_5_migliori_serie_sola": top5_quota({"wk": wv, "k0": k0}),
                "esame": {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V") if k in iv} | {"esame_intero": iv}}
        anni_c = [2022, 2023, 2024] if x in ("A", "B") else [2021, 2022, 2023, 2024]
        riga["c1_composto_e_2_anni_su_3"] = bool(v["m"]["composto_2022_2024"] > r["m"]["composto_2022_2024"] and sum(pa_v[a] > pa_r[a] for a in (2022, 2023, 2024)) >= 2)
        riga["c2_ogni_anno_positivo"] = bool(all(pa_v[a] > 0 for a in anni_c))
        riga["c3_esame"] = bool(iv["esito"] == "PROMETTENTE")
        if x in ("A", "B"):
            st = ser[f"{x}_F5T_stress"]
            riga["stress"] = {"per_anno": st["mt"]["per_anno_composto"], "composto": st["m"]["composto_finestra"], "sharpe": st["m"]["sharpe_finestra"],
                              "discesa": st["m"]["discesa_oraria_finestra"], "costo_annuo_punti": st["m"]["costo_annuo_punti_finestra"]}
            riga["c4_stress_ogni_anno_positivo"] = bool(all(st["mt"]["per_anno_composto"][a] > 0 for a in anni_c))
        else:
            riga["c4_stress_ogni_anno_positivo"] = None
        qq = riga["quota_5_migliori_diff_contro_F5"]["quota_log_5_migliori"]
        riga["c5_quota_5_settimane_sotto_60"] = bool(qq is not None and qq < 0.60)
        # cancello zero contro F5T prime 100 / F5 / G1: quota in comune sullo stesso lato e correlazioni settimanali
        WTv, WTp = ser[f"{x}_F5T"]["W"][righe], ser["P100_F5T_tetto"]["W"][righe]
        com = []
        for k in range(k0, 208):
            a_, b_ = WTv[k], WTp[k]
            na = int((a_ != 0).sum())
            if na:
                com.append(float(((np.sign(a_) == np.sign(b_)) & (a_ != 0) & (b_ != 0)).sum() / na))
        cor = lambda y: float(np.corrcoef(wv[sel], y[sel])[0, 1])
        riga["cancello_zero"] = {"quota_in_comune_stesso_lato_con_F5T_prime100": float(np.mean(com)) if com else None,
                                 "correlazione_con_F5T_prime100_tetto": cor(wk_P), "correlazione_con_F5T_278_senza_tetto": cor(wk_T278), "correlazione_con_F5_278": cor(wk_R278),
                                 "correlazione_con_G1": cor(wk_G1) if wk_G1 is not None else None}
        if x == "C":
            dP = pd.Series((wv - wk_P)[sel])
            tp = tdiff(dP)
            riga["diff_contro_F5T_prime100_tetto"] = {"media_sett": float(dP.mean()), "t_efficaci": tp[1], "composto_C": comp(wv[sel]), "composto_P100": comp(wk_P[sel]),
                                                      "per_anno_P100": per_anno_sett(wk_P[sel], lun_s[sel])}
            dP2 = pd.Series((wv - wk_T278)[sel])
            riga["diff_contro_F5T_278_senza_tetto"] = {"media_sett": float(dP2.mean()), "t_efficaci": tdiff(dP2)[1], "composto_278": comp(wk_T278[sel])}
        # miscele sulla finestra 2022-2024 (A e B da aprile 2022; C dal 3 gennaio 2022)
        sm = sel22
        rP, rV, qb = wk_P[sm], wv[sm], q_btc[sm]
        lm = lun_s[sm]
        rif_btc = riferimento_g1(pd.Series(rP, index=lm), pd.Series(qb, index=lm)).to_numpy()
        alone = {"sharpe": sh52(rP), "discesa": dd_sett(rP), "per_anno": per_anno_sett(rP, lm), "composto": comp(rP)}
        btc = {"sharpe": sh52(rif_btc), "discesa": dd_sett(rif_btc), "per_anno": per_anno_sett(rif_btc, lm), "composto": comp(rif_btc)}
        mix = {}
        for q in (0.20, 0.30, 0.50):
            r_m = (1 - q) * rP + q * rV
            pa = per_anno_sett(r_m, lm)
            mix[f"{int(q * 100)}"] = {"sharpe": sh52(r_m), "discesa": dd_sett(r_m), "per_anno": pa, "composto": comp(r_m),
                                      "batte_F5T_sharpe_discesa": bool(sh52(r_m) > alone["sharpe"] and dd_sett(r_m) >= alone["discesa"]),
                                      "batte_F5T_btc20_sharpe_discesa": bool(sh52(r_m) > btc["sharpe"] and dd_sett(r_m) >= btc["discesa"]),
                                      "nessun_anno_peggio_di_F5T_sola": bool(all(pa[a] >= alone["per_anno"][a] - 1e-12 for a in pa)),
                                      "nessun_anno_peggio_di_F5T_btc20": bool(all(pa[a] >= btc["per_anno"][a] - 1e-12 for a in pa))}
        riga["miscele_2022_2024"] = {"F5T_prime100_tetto_sola": alone, "F5T_piu_20_bitcoin": btc, "miscela": mix}
        riga["compagna"] = bool(any(m["batte_F5T_sharpe_discesa"] and m["batte_F5T_btc20_sharpe_discesa"] and m["nessun_anno_peggio_di_F5T_sola"] for m in mix.values()))
        riga["a_se"] = bool(riga["c1_composto_e_2_anni_su_3"] and riga["c2_ogni_anno_positivo"] and riga["c3_esame"] and (riga["c4_stress_ogni_anno_positivo"] in (True, None))
                            and riga["c5_quota_5_settimane_sotto_60"])
        tab[x] = riga
        prove.registra(ID, f"esito_{x}", {"universo": x, "nota": "riga di sintesi dei criteri"}, SCALA, int(sel.sum()),
                       {k: z for k, z in riga.items() if k not in ("esame",)} | {"esame_sintesi": {k: riga["esame"].get(k) for k in ("esito", "probabilita", "t", "N")}},
                       "passa come strategia a se" if riga["a_se"] else ("compagna" if riga["compagna"] else "non passa"),
                       note="riga di sintesi dei criteri, non variante", seme=SEME, commit=cm)
    ref = {"P100_F5T_tetto": {k: ser["P100_F5T_tetto"]["m"][k] for k in ("composto_finestra", "composto_2022_2024", "sharpe_2022_2024", "discesa_oraria_2022_2024", "per_anno", "stop_n",
                                                                       "peso_massimo_settimana", "costo_annuo_punti_finestra")},
           "F5T_278_senza_tetto_2022_2024": {"composto": comp(wk_T278[anno_s >= 2022]), "sharpe": sh52(wk_T278[anno_s >= 2022]), "discesa": dd_sett(wk_T278[anno_s >= 2022])},
           "F5_278_senza_tetto_2022_2024": {"composto": comp(wk_R278[anno_s >= 2022]), "sharpe": sh52(wk_R278[anno_s >= 2022]), "discesa": dd_sett(wk_R278[anno_s >= 2022])}}
    (RIS / "tabella.json").write_text(json.dumps({"tabella": tab, "riferimenti": ref, "esame_conto": {k: ex[k] for k in ex if k in ("N", "famiglie")},
                                                  "tetto_contanti_medi": capinfo, "controlli": controlli}, indent=1, default=conv))
    log(f"FINITA {time.time() - t0:.0f}s")
    print(f"FINITA {time.time() - t0:.0f}s; cancello zero ok")
    for x in ("A", "B", "C"):
        t = tab[x]
        f, r = t["F5T"], t["F5_stesso_universo"]
        e = t["esame"]
        print(f"{x} dal {t['finestra'][:10]}: F5T comp {f['composto_finestra']:+.2f} sh {f['sharpe_finestra']:.2f} dd {f['discesa_oraria_finestra']:.2f} anni {[round(v, 2) for v in f['per_anno'].values()]} "
              f"esame {e.get('esito')} p {e.get('probabilita'):.2f} | F5 comp {r['composto_finestra']:+.2f} sh {r['sharpe_finestra']:.2f}")
        print(f"  criteri {int(t['c1_composto_e_2_anni_su_3'])}{int(t['c2_ogni_anno_positivo'])}{int(t['c3_esame'])}{'-' if t['c4_stress_ogni_anno_positivo'] is None else int(t['c4_stress_ogni_anno_positivo'])}"
              f"{int(t['c5_quota_5_settimane_sotto_60'])} a_se {t['a_se']} compagna {t['compagna']} corr F5T100 {t['cancello_zero']['correlazione_con_F5T_prime100_tetto']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
