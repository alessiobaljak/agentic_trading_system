"""Prova 281 (DUECENTOTTANTUNESIMA.md + verifica_duecentottantunesima.md, regole addada2): F5 con il filtro di tendenza T1_s riguardato ogni giorno.
Il motore orario e le misure si importano dalla 257, dalla 275 e dalla 278 (non si toccano). Nuovo qui: `simula_mf` (uscite e rientri a meta' settimana),
la costruzione delle maschere, il cancello 0 e l'esame. Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024. Mai il periodo chiuso.
Uso:  python3 -m research.programma7.duecentottantunesima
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
from research.programma7.duecentosettantacinquesima import MM, commit, conv, metriche, pesi_sm, simula

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantunesima"
ID = "duecentottantunesima"
SEME = 0
SCALA = "settimanale con candele a 1 ora, controllo ogni giorno alle 00:00 UTC"
BASE257 = QUI / "risultati_duecentocinquantasettesima"
RIS278 = QUI / "risultati_duecentosettantottesima"
SOGLIA_CANCELLO = 0.08            # 8 punti percentuali del capitale l'anno


def spesa_giro(dw_full, giorno, simboli, costo, ore):
    """Come cinquantaseiesima.spese_a_limite per una riga: variazioni (in unita' di capitale) con l'ordine limite sulla candela dell'ora 0 del giorno."""
    from research.programma6 import cinquantaseiesima as cs
    tot = 0.0
    ora = int(giorno) * 24
    for j in np.flatnonzero(np.abs(dw_full) > 1e-9):
        dw = float(dw_full[j])
        b = ore(simboli[j])
        if b.empty or ora not in b.index or ora + 1 not in b.index or not np.isfinite(b.loc[[ora, ora + 1]].to_numpy()).all():
            tot += abs(dw) * costo[j]
            continue
        c, _ = cs.costo_limite(b.loc[ora, "open"], b.loc[ora, "high"], b.loc[ora, "low"], b.loc[ora + 1, "open"], dw > 0, costo[j])
        tot += abs(dw) * c
    return tot


def maschere(P, tend_day, modo):
    """A[k] di forma (7, n monete): 1 = in posizione. modo 'u' (solo uscita), 'r' (uscita e rientro), None (nessun controllo)."""
    out = []
    for k in range(P["n"]):
        nz, w = P["nz"][k], P["w"][k]
        a = np.ones((7, len(nz)), dtype=bool)
        fuori = np.zeros(len(nz), dtype=bool)
        if modo is not None:
            for d in range(1, 7):
                t = tend_day[k * 7 + d][nz]
                contro = ((w > 0) & (t < 0)) | ((w < 0) & (t > 0))
                fuori = (fuori | contro) if modo == "u" else contro
                a[d] = ~fuori
        out.append(a)
    return out


def prepara(P, A, cx, righe, fday, R0w):
    """Per ogni settimana: Cm (tratti in contanti = 0), costi a meta' settimana, lordo e funding corretti, funding orario, spese del lunedi' e giri.
    Le spese del lunedi' tengono conto delle monete tenute alla fine della settimana prima (nessuna uscita = come la 278)."""
    simboli, costo, ore = cx["simboli"], cx["costo"], cx["ore"]
    ps = cx["ps"]
    lun = ps["lunedi"]
    W5full = P["_Wfull"]                       # (260, monete) pesi gia' per MM
    S = W5full.shape[1]
    n = P["n"]
    r0 = int(righe[0])
    # deriva fino a r0 (nessuna uscita prima del 2021, come il motore)
    deriva = np.zeros(S)
    for row in range(r0):
        x = W5full[row]
        lordo = float((x * R0w[row]).sum())
        deriva = x * (1 + R0w[row]) / (1 + lordo) if 1 + lordo > 0 else np.zeros(S)
    sp_n = np.zeros(n)
    Cm, cum, fundh, lordo_mf, fund_mf, aday = [], [], [], np.zeros(n), np.zeros(n), A
    st = {"uscite": 0, "rientri": 0, "peso_scambiato": 0.0, "spese_meta": np.zeros(n), "settimane_con_uscite": 0, "peso_tenuto": 0.0}
    for k in range(n):
        row = int(righe[k])
        x = W5full[row]
        nz, C, w, a = P["nz"][k], P["C"][k], P["w"][k], A[k]
        sp_n[k] = spesa_giro(x - deriva, lun[row], simboli, costo, ore)
        ah = np.repeat(a, 24, axis=0)
        dC = np.diff(C, axis=0, prepend=1.0)
        Z = np.cumsum(dC * ah, axis=0)
        Cm.append(1.0 + Z)
        cc = np.zeros(168)
        for d in range(1, 7):
            delta = a[d].astype(int) - a[d - 1].astype(int)
            if not delta.any():
                continue
            dwf = np.zeros(S)
            dwf[nz] = delta * w * C[24 * d - 1]
            c = spesa_giro(dwf, lun[row] + d, simboli, costo, ore)
            cc[24 * d:] += c
            st["spese_meta"][k] += c
            st["uscite"] += int((delta < 0).sum())
            st["rientri"] += int((delta > 0).sum())
            st["peso_scambiato"] += float(np.abs(dwf).sum())
        cum.append(cc)
        st["peso_tenuto"] += float(np.abs(w).sum())
        lordo_mf[k] = P["lordo"][k] - float((w * ((C[167] - 1.0) - Z[167])).sum())
        Fd = fday[k * 7:(k + 1) * 7][:, nz]                   # (7, n)
        if a.all():
            fund_mf[k] = P["fund"][k]
            fundh.append(P["fund"][k] * (np.arange(168) + 1) / 168.0)
        else:
            fd_day = (Fd * (w * a)).sum(axis=1)               # funding di ogni giorno con le sole monete in posizione
            fund_mf[k] = float(fd_day.sum())
            cumg = np.concatenate([[0.0], np.cumsum(fd_day)])
            h = np.arange(168)
            fundh.append(cumg[h // 24] + fd_day[h // 24] * ((h % 24) + 1) / 24.0)
            st["settimane_con_uscite"] += 1
        # deriva per il lunedi' dopo (solo monete tenute alla fine; denominatore 1 + lordo come cinquantesimaprima.variazioni)
        end = np.zeros(S)
        end[nz] = w * a[6] * (1 + R0w[row][nz])
        deriva = end / (1 + lordo_mf[k]) if 1 + lordo_mf[k] > 0 else np.zeros(S)
    return {"Cm": Cm, "cum": cum, "fundh": fundh, "lordo": lordo_mf, "fund": fund_mf, "sp_n": sp_n, "st": st}


def simula_mf(P, X, stop=True, restart="giusto"):
    """Come duecentocinquantasettesima.simula (regola None) con tratti in contanti: V = 1 + (Cm-1)@w - spese del lunedi' - spese a meta' settimana;
    il funding e' quello delle monete in posizione (addebitato in E come la 257, fuori dallo stop)."""
    H, n, ND = 168, P["n"], 7
    day0, costo = P["day0"], P["costo"]
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n * ND)
    Xh = np.zeros(n * H)
    spese_tot = 0.0
    eventi = []
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k * ND:(k + 1) * ND] = cap
            continue
        if k == fuori_fino:
            cap_fase, massimo, piatto = cap, cap, True
        nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
        a = X["A"][k]
        spseg = P["apertura"](k) if (piatto and k > 0) else X["sp_n"][k]
        piatto = False
        run_max = massimo
        capS = cap
        Xh[base:base + H] = np.nan
        V = 1 + (X["Cm"][k] - 1) @ w - spseg - X["cum"][k]
        spese_tot += spseg
        ev = None
        for t in range(H):
            v = capS * V[t]
            run_max = max(run_max, v)
            Xh[base + t] = v
            if stop and v <= max(d257.SOGLIA_STOP * run_max, d257.SOGLIA_STOP * cap_fase):
                ev = t
                break
        fine_t = (H - 1) if ev is None else ev
        for dday in range(0, fine_t // 24):
            E[k * ND + dday] = capS * (V[24 * dday + 23] - X["fundh"][k][24 * dday + 23])
        if ev is None:
            r = X["lordo"][k] - spseg - X["cum"][k][-1] - X["fund"][k]
            cap = capS * (1 + r)
            massimo = max(run_max, cap)
            E[k * ND + ND - 1] = cap
            spese_tot += X["cum"][k][-1]
            continue
        t = ev
        chius = float((np.abs(w) * C[t] * a[t // 24] * costo[nz]).sum())
        f = X["fundh"][k][t]
        r = (V[t] - 1) - f - chius
        spese_tot += chius + X["cum"][k][t]
        valore = capS * V[t]
        cap = capS * (1 + r)
        E[k * ND + t // 24:(k + 1) * ND] = cap
        Xh[base + t + 1:base + H] = cap
        D = int(day0[k]) + t // 24
        if restart == "158":
            fuori_fino = d257.lun_ok(k + 3)
        else:
            fuori_fino = int(np.searchsorted(day0, d257.lun_ok(D + 3), side="left"))
        eventi.append({"giorno": D, "ora": t % 24, "valore_conto": float(valore), "riparte_periodo": int(fuori_fino), "conto_dopo": float(cap)})
    return {"E": E, "Xh": np.where(np.isnan(Xh), 0, Xh), "spese_tot": spese_tot, "eventi": eventi, "chiusure": [], "analisi": [], "cap": cap}


def dd_anni(s, anno_giorni):
    """Discesa massima oraria dentro ogni anno solare (picco dentro l'anno)."""
    Xh = np.asarray(s["Xh"])
    ah = np.repeat(anno_giorni, 24)
    out = {}
    for a in sorted(set(anno_giorni.tolist())):
        x = np.concatenate([[1.0], Xh[ah == a]]) if a == anno_giorni[0] else Xh[ah == a]
        out[int(a)] = float((x / np.maximum.accumulate(x) - 1).min())
    return out


def main() -> int:
    from research.programma6 import asticella as ast, ottava as ot, sesta as se, terza as te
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
    sig_s = ot.sigma_30(pan, lun)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    r0 = int(righe[0])
    assert len(righe) == 208 and len(ps["lunedi"]) == 260 and r0 == 52
    g0F = int(ps["lunedi"][r0])
    giorni_F = (g0F + np.arange(208 * 7)).astype(np.int64)
    assert giorni_F[0] == giorni[0] and giorni_F[-1] == 20086
    W0 = cx["W5"]
    tend_l = d278.tendenze278(pan, lun)
    tend_giorno = d278.tendenze278(pan, giorni_F - pan["t0"])["T1"]          # lettura con le sole righe prima del giorno
    fday = np.nan_to_num(np.asarray(pan["funding"], float)[giorni_F - pan["t0"]])
    R0w = np.nan_to_num(np.asarray(ps["R"], float))

    def periodi(Wv):
        return d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": Wv}})

    def con_W(P, Wv):
        P = dict(P)
        P["_Wfull"] = Wv * MM
        return P

    Wt1s, _ = pesi_sm(W0, sig_s, tend_l["T1"], "s")
    Pb, Pt = con_W(periodi(W0), W0), con_W(periodi(Wt1s), Wt1s)
    log(f"[pronto] {time.time() - t0:.0f}s")

    # ---------------------------------------------------------------- controlli di partenza (10a: motore senza uscite contro la 257 e la 278)
    ctl = {}
    ctl_f5 = json.load(open(BASE257 / "controlli.json"))["F5_criterio_15"]["stop_174"]
    sb = simula(Pb, None, True, "giusto")
    mb, rgb, wkb = metriche(sb, giorni_F, None)
    rif = pd.read_csv(BASE257 / "base_F5.csv.gz")
    cf = rif["capitale_fine_giorno"].to_numpy()
    stop_b = sorted((int(e["giorno"]), int(e["ora"])) for e in sb["eventi"])
    ctl["F5_base_257"] = {"finale_mio": float(sb["E"][-1]), "finale_257": float(cf[-1]), "differenza_finale": float(abs(sb["E"][-1] / cf[-1] - 1)),
                          "stop_uguali": stop_b == sorted((int(a), int(b)) for a, b in ctl_f5)}
    st1 = simula(Pt, None, True, "giusto")
    m1, rg1, wk1 = metriche(st1, giorni_F, None)
    r278 = pd.read_csv(RIS278 / "giorni_F5_T1_s.csv.gz")
    c278 = r278["capitale_fine_giorno"].to_numpy()
    ctl["F5_T1_s_278"] = {"finale_mio": float(st1["E"][-1]), "finale_278": float(c278[-1]), "differenza_finale": float(abs(st1["E"][-1] / c278[-1] - 1)),
                          "differenza_massima_giornaliera": float(np.abs(st1["E"] / c278 - 1).max())}
    # la funzione nuova senza uscite
    for nome, P_, rifE, rifstop in (("MF_senza_uscite_filtro_spento_contro_257", Pb, cf, stop_b), ("MF_senza_uscite_contro_278_T1_s", Pt, c278, None)):
        A_ = maschere(P_, tend_giorno, None)
        X_ = prepara(P_, A_, cx, righe, fday, R0w)
        X_["A"] = A_
        dsp = float(np.abs(X_["sp_n"] - P_["sp_n"]).max())
        s_ = simula_mf(P_, X_)
        ctl[nome] = {"finale_mio": float(s_["E"][-1]), "finale_rif": float(rifE[-1]), "differenza_finale": float(abs(s_["E"][-1] / rifE[-1] - 1)),
                     "differenza_massima_giornaliera": float(np.abs(s_["E"] / rifE - 1).max()), "differenza_massima_spese_lunedi": dsp,
                     "stop_mio": sorted((int(e["giorno"]), int(e["ora"])) for e in s_["eventi"]),
                     "stop_motore": sorted((int(e["giorno"]), int(e["ora"])) for e in (sb if rifstop is not None else st1)["eventi"])}
    # funding del pannello: somma dei sette giorni = funding settimanale del motore
    fdiff = max(abs(float((fday[k * 7:(k + 1) * 7][:, Pt["nz"][k]] * Pt["w"][k]).sum()) - Pt["fund"][k]) for k in range(208))
    ctl["funding_giorni_contro_settimana_max"] = fdiff
    # caso (c): tutte le monete fuori dal giorno 1: contributo dopo il giorno 0 nullo, funding solo del giorno 0
    A_c = [np.vstack([np.ones((1, len(Pt["nz"][k],)), bool), np.zeros((6, len(Pt["nz"][k])), bool)]) for k in range(208)]
    X_c = prepara(Pt, A_c, cx, righe, fday, R0w)
    kk = 5
    Zf = (Pt["C"][kk][23] - 1.0) @ Pt["w"][kk]
    ctl["caso_c_tutte_fuori"] = {"Cm_167_uguale_Cm_23": bool(np.allclose(X_c["Cm"][kk][167], X_c["Cm"][kk][23])), "lordo_mf_contro_somma_giorno0": float(abs(X_c["lordo"][kk] - Zf)),
                                 "funding_solo_giorno0": float(abs(X_c["fund"][kk] - (fday[kk * 7][Pt["nz"][kk]] * Pt["w"][kk]).sum()))}
    # caso (b) a mano: una moneta fuori il solo giorno 3, rientra il giorno 4: due giri, tratto del giorno 3 escluso
    A_b = [np.ones((7, len(Pt["nz"][k])), bool) for k in range(208)]
    A_b[kk][3, 0] = False
    X_b = prepara(Pt, A_b, cx, righe, fday, R0w)
    esc = float(Pt["w"][kk][0] * (Pt["C"][kk][95, 0] - Pt["C"][kk][71, 0]))
    ctl["caso_b_un_giorno_fuori"] = {"giri_registrati": [X_b["st"]["uscite"], X_b["st"]["rientri"]], "spese_meta_positive": bool(X_b["st"]["spese_meta"][kk] > 0),
                                     "tratto_escluso_ok": bool(abs((X_b["Cm"][kk][167, 0] - 1) - ((Pt["C"][kk][167, 0] - 1) - (Pt["C"][kk][95, 0] - Pt["C"][kk][71, 0]))) < 1e-12), "tratto_escluso": esc}
    ok = bool(ctl["F5_base_257"]["differenza_finale"] < 1e-3 and ctl["F5_base_257"]["stop_uguali"] and ctl["F5_T1_s_278"]["differenza_finale"] < 1e-3
              and ctl["MF_senza_uscite_filtro_spento_contro_257"]["differenza_finale"] < 1e-3 and ctl["MF_senza_uscite_contro_278_T1_s"]["differenza_finale"] < 1e-3
              and fdiff < 1e-9 and ctl["caso_b_un_giorno_fuori"]["giri_registrati"] == [1, 1] and ctl["caso_b_un_giorno_fuori"]["tratto_escluso_ok"]
              and ctl["caso_c_tutte_fuori"]["Cm_167_uguale_Cm_23"])
    ctl["regge"] = ok
    (RIS / "controlli.json").write_text(json.dumps(ctl, indent=1, default=conv))
    prove.registra(ID, "controllo_F5_base_contro_257", {"controllo": "F5 300% con stop contro base_F5.csv.gz della 257", "soglia": 0.001}, SCALA, 1456, ctl["F5_base_257"],
                   "regge" if ctl["F5_base_257"]["differenza_finale"] < 1e-3 else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    prove.registra(ID, "controllo_F5_T1_s_contro_278", {"controllo": "simula_mf senza uscite contro giorni_F5_T1_s.csv.gz della 278", "soglia": 0.001}, SCALA, 1456,
                   {k: ctl[k] for k in ("F5_T1_s_278", "MF_senza_uscite_contro_278_T1_s", "MF_senza_uscite_filtro_spento_contro_257", "caso_b_un_giorno_fuori", "caso_c_tutte_fuori",
                                        "funding_giorni_contro_settimana_max")}, "regge" if ok else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controlli] base257 {ctl['F5_base_257']['differenza_finale']:.1e} T1s278 {ctl['F5_T1_s_278']['differenza_finale']:.1e} MF0/257 "
        f"{ctl['MF_senza_uscite_filtro_spento_contro_257']['differenza_finale']:.1e} MF0/278 {ctl['MF_senza_uscite_contro_278_T1_s']['differenza_finale']:.1e} "
        f"spese lunedi {ctl['MF_senza_uscite_contro_278_T1_s']['differenza_massima_spese_lunedi']:.1e} fund {fdiff:.1e} -> {ok}")
    if not ok:
        log("CONTROLLO NON PASSA: mi fermo")
        print(json.dumps(ctl, default=conv)[:1500])
        return 1
    prove.registra(ID, "F5_T1_s_riferimento", {"strategia": "F5", "tendenza": "T1", "modo": "s", "m": MM, "stop": 0.35, "restart": "giusto"}, SCALA, 1456, m1, "riferimento",
                   note="riferimento, non variante (la 278 sul 2021-2024)", seme=SEME, commit=cm)

    # ---------------------------------------------------------------- cancello 0 (prima dei rendimenti)
    VAR = {"F5_MF-u": "u", "F5_MF-r": "r"}
    mat, canc = {}, {}
    sp_rif = float(Pt["sp_n"].sum())
    for nome, modo in VAR.items():
        A_ = maschere(Pt, tend_giorno, modo)
        X_ = prepara(Pt, A_, cx, righe, fday, R0w)
        X_["A"] = A_
        mat[nome] = X_
        extra = float(X_["sp_n"].sum() + X_["st"]["spese_meta"].sum() - sp_rif)
        extra_anno = extra / nd * 365
        n_giri = X_["st"]["uscite"] + X_["st"]["rientri"]
        canc[nome] = {"giri_in_piu": int(n_giri), "uscite": X_["st"]["uscite"], "rientri": X_["st"]["rientri"], "giri_a_settimana": n_giri / 208,
                      "settimane_con_uscite": X_["st"]["settimane_con_uscite"], "peso_scambiato_a_meta_settimana": X_["st"]["peso_scambiato"],
                      "peso_scambiato_per_anno": X_["st"]["peso_scambiato"] / nd * 365, "peso_tenuto_settimane_totale": X_["st"]["peso_tenuto"],
                      "spese_meta_settimana_punti_anno": float(X_["st"]["spese_meta"].sum() / nd * 365), "spese_lunedi_in_piu_punti_anno": float((X_["sp_n"].sum() - sp_rif) / nd * 365),
                      "spese_in_piu_punti_anno": extra_anno, "soglia": SOGLIA_CANCELLO, "supera": bool(extra_anno > SOGLIA_CANCELLO),
                      "spese_T1_s_punti_anno_senza_stop": float(sp_rif / nd * 365)}
        prove.registra(ID, f"cancello0_{nome}", {"variante": nome, "soglia_punti_anno": SOGLIA_CANCELLO, "senza stop, capitale 1": True}, SCALA, 208, canc[nome],
                       "fermata al cancello 0" if canc[nome]["supera"] else "passa", note="controllo, non variante", seme=SEME, commit=cm)
        log(f"[cancello 0 {nome}] giri {n_giri} ({n_giri / 208:.1f} a settimana), spese in piu {100 * extra_anno:.2f} punti l'anno (soglia 8) -> {'FERMATA' if canc[nome]['supera'] else 'passa'}")
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=conv))

    # ---------------------------------------------------------------- rendimenti (solo per chi passa il cancello)
    anno = pd.to_datetime(giorni_F * 86400, unit="s").year.to_numpy()
    i21 = int(np.flatnonzero(anno == 2021)[-1])
    m2224 = anno >= 2022
    sh = lambda rg: float(rg.mean() / rg.std(ddof=1) * math.sqrt(365))
    lun_s = (int(giorni[0]) + 7 * np.arange(nd // 7)).astype(np.int64)
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days

    def tdiff(d):
        n_eff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        sd = d.std(ddof=1)
        return float(d.mean()), (float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0), float(n_eff)

    def riassunto(s, m, rg, wk):
        mig5 = np.sort(wk)[:-5]
        return {"comp_2021_2024": m["rendimento_composto"], "comp_2022_2024": float(s["E"][-1] / s["E"][i21] - 1), "per_anno": m["per_anno_composto"],
                "sharpe_2022_2024": sh(rg[m2224]), "sharpe_2021_2024": m["sharpe_365"], "perdite_2022_2024": float(rg[m2224 & (rg < 0)].sum()),
                "disc_oraria_2021_2024": m["discesa_con_chiusure_orarie"], "disc_per_anno": dd_anni(s, anno), "costo_annuo_punti": m["costo_annuo_punti"],
                "stop": m["stop_scatti"], "senza_5_settimane_migliori_comp": float(np.prod(1 + mig5) - 1)}

    rb, rt = riassunto(sb, mb, rgb, wkb), riassunto(st1, m1, rg1, wk1)
    var, errori = {}, {}
    for nome, modo in VAR.items():
        parm = {"strategia": "F5", "filtro": "T1_s lunedi'", "controllo_giornaliero": modo, "m": MM, "stop": 0.35, "restart": "giusto", "periodo": "2021-01-04..2024-12-29"}
        if canc[nome]["supera"]:
            prove.registra(ID, nome, parm, SCALA, 0, {"cancello0": canc[nome]}, "fermata al cancello 0", note="rendimenti non calcolati, la variante conta nel conto (2)", seme=SEME,
                           commit=cm)
            continue
        try:
            s = simula_mf(Pt, mat[nome])
            mv, rg, wk = metriche(s, giorni_F, None)
            pd.DataFrame({"giorno": giorni_F, "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_F5_{nome.split('_')[1]}.csv.gz", index=False)
            vault.controlla_serie(pd.Series(rg, index=giorni_F), "giorni")
            var[nome] = {"s": s, "m": mv, "rg": rg, "wk": wk, "parm": parm}
            prove.registra(ID, nome, parm, SCALA, len(rg), mv, "calcolata", note="esito dei 5 punti e della condizione contro T1_s nel rapporto (tabella.json)", seme=SEME, commit=cm)
            log(f"[{nome}] {time.time() - t0:.0f}s finale {s['E'][-1]:.3f}")
        except Exception as e:  # noqa: BLE001
            errori[nome] = repr(e)
            prove.registra(ID, nome, parm, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE {nome}: {e!r}")

    # ---------------------------------------------------------------- esame
    nuove = {f"{n}_281": pd.Series(v["wk"], index=lun_s) for n, v in var.items()}
    cand = {f"{n}_281": {**te.numeri_settimana(nuove[f"{n}_281"]), "annuo": float(v["m"]["rendimento_composto"]), "per_anno": v["m"]["per_anno_composto"]} for n, v in var.items()}
    ex = ast.esame(nuove, cand) if nuove else {"candidate": {}}
    if nuove:
        (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=conv))
    tab = {"F5_base": rb, "F5_T1_s": rt, "controlli_regge": ok, "cancello0": canc, "varianti": {}}
    for nome, v in var.items():
        r = riassunto(v["s"], v["m"], v["rg"], v["wk"])
        pa, pb, pt = r["per_anno"], rb["per_anno"], rt["per_anno"]
        diff_b, diff_t = v["wk"] - wkb, v["wk"] - wk1
        db, dtt = tdiff(diff_b[sett22]), tdiff(diff_t[sett22])
        iv = ex["candidate"][f"{nome}_281"]["in_vigore"]
        r["p1_comp_e_2_anni_su_3"] = bool(r["comp_2022_2024"] > rb["comp_2022_2024"] and sum(pa[a] > pb[a] for a in (2022, 2023, 2024)) >= 2)
        r["p2_sharpe"] = bool(r["sharpe_2022_2024"] >= rb["sharpe_2022_2024"])
        r["p3_perdite"] = bool(r["perdite_2022_2024"] > rb["perdite_2022_2024"])
        r["p4_discesa"] = bool(r["disc_oraria_2021_2024"] >= rb["disc_oraria_2021_2024"] - 0.03)
        r["p5_esame"] = bool(iv["esito"] == "PROMETTENTE" and all(x > 0 for x in pa.values()))
        r["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V") if k in iv}
        r["esame_intero"] = iv
        r["diff_contro_base_2022_2024"] = {"media": db[0], "t_efficaci": db[1], "settimane_efficaci": db[2]}
        r["diff_contro_T1_s_2022_2024"] = {"media": dtt[0], "t_efficaci": dtt[1], "settimane_efficaci": dtt[2]}
        anni_ok = {a: bool(pa[a] > pt[a] and r["disc_per_anno"][a] > rt["disc_per_anno"][a]) for a in (2022, 2023, 2024)}
        r["contro_T1_s"] = {"comp_2022_2024_piu_alto": bool(r["comp_2022_2024"] > rt["comp_2022_2024"]), "discesa_piu_bassa": bool(r["disc_oraria_2021_2024"] > rt["disc_oraria_2021_2024"]),
                            "anni_con_rendimento_e_discesa_migliori": anni_ok, "almeno_2_anni_su_3": bool(sum(anni_ok.values()) >= 2)}
        r["batte_T1_s"] = bool(r["contro_T1_s"]["comp_2022_2024_piu_alto"] and r["contro_T1_s"]["discesa_piu_bassa"] and r["contro_T1_s"]["almeno_2_anni_su_3"])
        r["cinque_punti"] = all(r[p] for p in ("p1_comp_e_2_anni_su_3", "p2_sharpe", "p3_perdite", "p4_discesa", "p5_esame"))
        r["esito"] = "promettente" if (r["cinque_punti"] and r["batte_T1_s"]) else "non promettente"
        tab["varianti"][nome] = r
        prove.registra(ID, f"esito_{nome}", var[nome]["parm"], SCALA, 1456, {k: x for k, x in r.items() if k != "esame_intero"}, r["esito"],
                       note="riga di sintesi dei 5 punti e della condizione contro T1_s, non variante (stessa impronta di " + nome + ")", seme=SEME, commit=cm)
    for nome, msg in errori.items():
        tab["varianti"][nome] = {"esito": "ERRORE", "errore": msg}
    for nome in canc:
        if canc[nome]["supera"]:
            tab["varianti"][nome] = {"esito": "fermata al cancello 0", "cancello0": canc[nome]}
    tab["esame_conto"] = {k: ex[k] for k in ex if k in ("N", "famiglie")}
    (RIS / "tabella.json").write_text(json.dumps(tab, indent=1, default=conv))
    log(f"F5 senza filtro 22-24 {rb['comp_2022_2024']:+.2f} sh {rb['sharpe_2022_2024']:.2f} disc {rb['disc_oraria_2021_2024']:.3f} | T1_s {rt['comp_2022_2024']:+.2f} sh {rt['sharpe_2022_2024']:.2f} disc {rt['disc_oraria_2021_2024']:.3f}")
    for nome, r in tab["varianti"].items():
        if "comp_2022_2024" in r:
            log(f"{nome}: 22-24 {r['comp_2022_2024']:+.2f} sh {r['sharpe_2022_2024']:.2f} disc {r['disc_oraria_2021_2024']:.3f} punti "
                f"{int(r['p1_comp_e_2_anni_su_3'])}{int(r['p2_sharpe'])}{int(r['p3_perdite'])}{int(r['p4_discesa'])}{int(r['p5_esame'])} batte T1_s {int(r['batte_T1_s'])} -> {r['esito']}")
        else:
            log(f"{nome}: {r['esito']}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
