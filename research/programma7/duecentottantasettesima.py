"""Prova 287 (DUECENTOTTANTASETTESIMA.md con la sezione «Chiuso prima del calcolo», commit regole 0a4f474; verifica_duecentottantasettesima.md):
F5T (F5 al 300%, filtro T1_s della 278) con il tetto del 30% per moneta (282, C) e il ribilancio dei pesi a meta' settimana (A giovedi', B ogni giorno, C a soglia).
Il motore orario si copia dalla 257 (`simula`) e dalla 282 (`periodi`, `tetto`): qui `simula_r` e' la `simula` della 257 con lo stop orario e con l'evento
«ribilancio» che non chiude la posizione. Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024. Il periodo chiuso non si apre.
Uso:  python3 -m research.programma7.duecentottantasettesima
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
from research.programma7.duecentocinquantasettesima import MM, SOGLIA_STOP, commit, conv, lun_ok, metriche
from research.programma7.duecentosettantacinquesima import pesi_sm

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantasettesima"
ID = "duecentottantasettesima"
SEME = 287
SCALA = "settimanale con candele a 1 ora; ribilancio dei pesi a meta' settimana alla chiusura dell'ora 23"
H, ND = 168, 7
SOGLIA_PESO = 1.5
TETTO = 0.30
ORE_RIB = {"rif": [], "A": [71], "B": [23, 47, 71, 95, 119, 143], "C": [23, 47, 71, 95, 119, 143]}
NOMI = {"rif": "287_rif", "A": "287_A_giovedi", "B": "287_B_ogni_giorno", "C": "287_C_soglia"}
LOGF = None


def log(*a):
    r = " ".join(str(x) for x in a)
    if LOGF:
        with open(LOGF, "a") as f:
            f.write(r + "\n")


# =====================================================================================================================================
# I periodi: copia di d282.periodi con (a) il vettore dei costi passato dal chiamante (scarto triplo) e (b) la maschera delle candele orarie vere
# =====================================================================================================================================
def periodi(cx, Wv, costo=None):
    from research.programma6 import cinquantaseiesima as cs, sesta as se
    from research.programma7 import centosettantaquattresima as c174
    ctx = {**cx["ctx5"], "W5": Wv}
    if costo is not None:
        ctx["costo"] = costo
    pan, ps = cx["pan"], cx["ps"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    nrow = int(righe[-1]) + 1
    assert len(righe) == 208 and righe[0] + 207 == righe[-1]
    tronc = c174.conta(ctx, MM, nrow)
    sen = tronc.iloc[righe[0]:nrow]
    lg = lun_all[righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    G, st = c174.rapporti_orari(ctx, righe, lg, anno)
    t0 = int(pan["t0"])
    Hd, Ld, Od = pan["high"], pan["low"], pan["open"]
    W5, simboli, costo_, ore = ctx["W5"], ctx["simboli"], ctx["costo"], ctx["ore"]
    g0 = int(lg[0])
    oraidx = np.arange(g0 * 24, g0 * 24 + (int(lg[-1]) + 7 - g0) * 24, dtype=np.int64)
    chiusure = {}
    for j in np.flatnonzero((W5[righe] != 0).any(axis=0)):
        b = ore(simboli[j])
        chiusure[j] = None if b.empty else b["close"].reindex(oraidx).to_numpy(float)
    fill = 0
    GG, vere = [], []
    for k, (nz, C, Lo, Hi) in enumerate(G):
        Lo, Hi = Lo.copy(), Hi.copy()
        i = int(lg[k] - t0)
        a0 = (int(lg[k]) - g0) * 24
        vera = np.zeros((H, len(nz)), bool)
        for q, j in enumerate(nz):
            cj = chiusure.get(j)
            if cj is not None:
                vera[:, q] = np.isfinite(cj[a0:a0 + H])
            if np.all(C[:-1, q] == 1.0) and np.all(Lo[:-1, q] == 1.0):
                o0 = Od[i, j]
                if np.isfinite(o0) and o0 > 0:
                    for dd in range(7):
                        lo_, hi_ = Ld[i + dd, j], Hd[i + dd, j]
                        if np.isfinite(lo_) and np.isfinite(hi_):
                            Lo[dd * 24:(dd + 1) * 24, q] = lo_ / o0
                            Hi[dd * 24:(dd + 1) * 24, q] = hi_ / o0
                            fill += 1
        GG.append((nz, C, Lo, Hi))
        vere.append(vera)
    ap = {}

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * MM])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo_, ore_di=ore)
            ap[k] = float(s[1])
        return ap[k]

    return {"nome": "F5", "H": H, "n": len(righe), "day0": lg.astype(np.int64), "nz": [g[0] for g in GG], "C": [g[1] for g in GG], "vera": vere,
            "w": [W5[righe[k], GG[k][0]] * MM for k in range(len(righe))], "sp_n": sen["spese"].to_numpy(),
            "lordo": sen["lordo"].to_numpy(), "fund": sen["funding"].to_numpy(), "costo": costo_, "apertura": apertura, "simboli": simboli,
            "giorni_riempiti_dal_pannello": fill}


# =====================================================================================================================================
# Il motore: la simula della 257 con lo stop orario e il ribilancio a meta' settimana (modo: rif, A, B, C)
# =====================================================================================================================================
def simula_r(P, modo):
    assert modo in ORE_RIB
    rib_ore = set(ORE_RIB[modo])
    n = P["n"]
    day0, costo = P["day0"], P["costo"]
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n * ND)
    Xh = np.zeros(n * H)
    spese_tot = 0.0
    spese_rib = 0.0
    eventi = []
    st = {"ribilanci": 0, "ribilanci_con_monete_saltate": 0, "coppie_moneta_giorno_saltate": 0, "coppie_moneta_giorno_ribilanciate": 0,
          "giorni_con_peso_sopra_1_5": 0, "coppie_sopra_1_5": 0, "giorni_misurati": 0, "peso_massimo_ora23": 0.0, "peso_massimo_dove": None}
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k * ND:(k + 1) * ND] = cap
            continue
        if k == fuori_fino:
            cap_fase, massimo, piatto = cap, cap, True
        nz, C, w, vera = P["nz"][k], P["C"][k], P["w"][k], P["vera"][k]
        fund = P["fund"][k]
        spseg = P["apertura"](k) if (piatto and k > 0) else P["sp_n"][k]
        piatto = False
        run_max = massimo
        start, capS = 0, cap
        wcur = w
        Xh[base:base + H] = np.nan
        spese_tot += spseg
        stop_t = None
        fatto = False
        while True:
            Crel = C if start == 0 else C[start:] / C[start - 1]
            V = 1 + (Crel - 1) @ wcur - (spseg if start == 0 else 0.0)
            rib_t = None
            for t in range(start, H):
                j = t - start
                v = capS * V[j]
                run_max = max(run_max, v)
                Xh[base + t] = v
                if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                    stop_t = t
                    break
                if t % 24 == 23:
                    den = V[j] - fund * (j + 1) / H
                    dw = wcur * Crel[j] / den
                    ad, aw = np.abs(dw), np.abs(w)
                    if len(ad):
                        pm = float(ad.max())
                        if pm > st["peso_massimo_ora23"]:
                            st["peso_massimo_ora23"] = pm
                            st["peso_massimo_dove"] = [P["simboli"][nz[int(ad.argmax())]], int(day0[k]) + t // 24]
                        sopra15 = ad > SOGLIA_PESO * aw
                        st["coppie_sopra_1_5"] += int(sopra15.sum())
                        st["giorni_con_peso_sopra_1_5"] += int(sopra15.any())
                    st["giorni_misurati"] += 1
                    if t in rib_ore:
                        rib_t = t
                        break
            if stop_t is not None:
                t = stop_t
                j = t - start
                for dday in range(start // 24, t // 24):
                    E[k * ND + dday] = capS * (V[24 * dday + 23 - start] - fund * (24 * dday + 24 - start) / H)
                chius = float((np.abs(wcur) * Crel[j] * costo[nz]).sum())
                f = fund * (j + 1) / H
                r = (V[j] - 1) - f - chius
                spese_tot += chius
                valore = capS * V[j]
                cap = capS * (1 + r)
                E[k * ND + t // 24:(k + 1) * ND] = cap
                Xh[base + t + 1:base + H] = cap
                D = int(day0[k]) + t // 24
                fuori_fino = int(np.searchsorted(day0, lun_ok(D + 3), side="left"))
                eventi.append({"giorno": D, "ora": t % 24, "valore_conto": float(valore), "riparte_periodo": int(fuori_fino), "conto_dopo": float(cap)})
                break
            if rib_t is None:
                for dday in range(start // 24, ND - 1):
                    E[k * ND + dday] = capS * (V[24 * dday + 23 - start] - fund * (24 * dday + 24 - start) / H)
                if start == 0:
                    r = P["lordo"][k] - spseg - fund
                else:
                    r = (V[-1] - 1) - fund * (H - start) / H
                cap = capS * (1 + r)
                massimo = max(run_max, cap)
                E[k * ND + ND - 1] = cap
                break
            # ---- ribilancio alla chiusura dell'ora rib_t (prima lo stop: qui non e' scattato)
            t = rib_t
            j = t - start
            for dday in range(start // 24, (t + 1) // 24):
                E[k * ND + dday] = capS * (V[24 * dday + 23 - start] - fund * (24 * dday + 24 - start) / H)
            A_ = capS * (V[j] - fund * (j + 1) / H)
            dw = wcur * Crel[j] / (V[j] - fund * (j + 1) / H)
            ok = vera[t - 23:t + 1].any(axis=0)
            if modo == "C":
                scelta = ok & ((np.abs(dw) > SOGLIA_PESO * np.abs(w)) | (np.abs(dw) > TETTO + 1e-12))
            else:
                scelta = ok
            traded = np.where(scelta, np.abs(w - dw), 0.0)
            cst = float((traded * costo[nz]).sum())
            st["ribilanci"] += 1
            st["coppie_moneta_giorno_saltate"] += int((~ok).sum())
            st["ribilanci_con_monete_saltate"] += int((~ok).any())
            st["coppie_moneta_giorno_ribilanciate"] += int(scelta.sum())
            spese_tot += cst
            spese_rib += cst
            wcur = np.where(scelta, w, dw / (1 - cst))
            capS = A_ * (1 - cst)
            start = t + 1
        if stop_t is None:
            pass
    return {"E": E, "Xh": np.where(np.isnan(Xh), 0, Xh), "spese_tot": spese_tot, "spese_rib": spese_rib, "eventi": eventi, "chiusure": [], "cap": cap, "stat": st}


# =====================================================================================================================================
# Le misure
# =====================================================================================================================================
def misure_periodo(s, rg, giorni_F, anno_g, solo22):
    """Misure su 2021-2024 (solo22 falso) o 2022-2024 (vero). Il massimo della discesa riparte dal 1 gennaio 2022 (come nella 282)."""
    E = s["E"]
    m = anno_g >= 2022 if solo22 else np.ones(len(rg), bool)
    r = rg[m]
    i21 = int(np.flatnonzero(anno_g == 2021)[-1])
    comp = float(E[-1] / E[i21] - 1) if solo22 else float(E[-1] - 1)
    X = np.concatenate([[1.0], s["Xh"]])
    if solo22:
        h22 = int(np.flatnonzero(anno_g == 2022)[0]) * 24
        X = X[1 + h22:]
    dd = float((X / np.maximum.accumulate(X) - 1).min())
    anni = sorted(set(anno_g[m]))
    per_anno = {int(a): float(np.prod(1 + rg[anno_g == a]) - 1) for a in anni}
    sd = float(r.std(ddof=1))
    return {"giorni": int(m.sum()), "composto": comp, "sharpe": float(r.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0, "deviazione_giorno": sd,
            "giorni_sotto_4_5": int((r < -0.045).sum()), "quota_sotto_4_5": float((r < -0.045).mean()), "giorni_sotto_3": int((r < -0.03).sum()),
            "quota_sotto_3": float((r < -0.03).mean()), "peggior_giorno": float(r.min()), "discesa_con_chiusure_orarie": dd, "per_anno": per_anno,
            "anni_tutti_positivi": bool(all(v > 0 for v in per_anno.values()))}


def esegui_serie(P, modo, giorni_F, anno_g):
    s = simula_r(P, modo)
    mt, rg, wk = metriche(s, giorni_F, None)
    return {"s": s, "mt": mt, "rg": rg, "wk": wk, "p21": misure_periodo(s, rg, giorni_F, anno_g, False), "p22": misure_periodo(s, rg, giorni_F, anno_g, True)}


def main() -> int:
    global LOGF
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma6 import ottava as ot
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    LOGF = RIS / "log.txt"
    t0 = time.time()
    cm = commit()
    cx = d275.contesto()
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    assert len(righe) == 208 and len(ps["lunedi"]) == 260
    giorni_F = (int(ps["lunedi"][righe[0]]) + np.arange(208 * 7)).astype(np.int64)
    assert giorni_F[0] == se.INIZIO and giorni_F[-1] == 20086
    anno_g = pd.to_datetime(giorni_F * 86400, unit="s").year.to_numpy()
    lun_s = (int(giorni_F[0]) + 7 * np.arange(208)).astype(np.int64)
    W5 = cx["W5"]
    tend = d278.tendenze278(pan, lun)["T1"]
    WT = pesi_sm(W5, sig_s, tend, "s")[0]
    WC, cont = d282.tetto(WT, TETTO)
    assert np.abs(WC * MM).max() <= TETTO + 1e-9
    costo1 = cx["costo"]
    from research.programma5.strumenti import motore5 as m5
    costo3 = np.array([sc.TAKER + 3 * m5.scarto(s_) for s_ in cx["simboli"]])
    assert np.allclose(costo1, [sc.TAKER + m5.scarto(s_) for s_ in cx["simboli"]])
    log(f"[pronto] {time.time() - t0:.0f}s")
    P_T = periodi(cx, WT)
    P_C = periodi(cx, WC)
    log(f"[periodi] {time.time() - t0:.0f}s")

    # ------------------------------------------------ cancello zero
    cz = {}
    sT = simula_r(P_T, "rif")
    sT257 = d257.simula({**P_T}, None, True, "giusto")
    r278 = pd.read_csv(d278.RIS / "giorni_F5_T1_s.csv.gz")
    assert (r278["giorno"].to_numpy() == giorni_F).all()
    c278 = r278["capitale_fine_giorno"].to_numpy()
    cz["contro_278_F5_T1_s"] = {"finale_mio": float(sT["E"][-1]), "finale_278": float(c278[-1]), "differenza_finale": float(abs(sT["E"][-1] / c278[-1] - 1)),
                                "differenza_massima_giornaliera": float(np.abs(sT["E"] / c278 - 1).max()),
                                "uguale_alla_simula_257": bool(np.allclose(sT257["E"], sT["E"], rtol=1e-12, atol=0)),
                                "stop_miei": [(e["giorno"], e["ora"]) for e in sT["eventi"]]}
    cz["contro_278_F5_T1_s"]["regge"] = bool(cz["contro_278_F5_T1_s"]["differenza_finale"] < 1e-3 and cz["contro_278_F5_T1_s"]["uguale_alla_simula_257"])
    tab282 = json.load(open(d282.RIS / "tabella.json"))
    f282 = 1 + tab282["riferimenti_orario"]["C_ora"]["rendimento_composto"]
    sC = simula_r(P_C, "rif")
    sC257 = d257.simula({**P_C}, None, True, "giusto")
    cz["contro_282_C_ora"] = {"finale_mio": float(sC["E"][-1]), "finale_282": float(f282), "differenza_finale": float(abs(sC["E"][-1] / f282 - 1)),
                              "uguale_alla_simula_257": bool(np.allclose(sC257["E"], sC["E"], rtol=1e-12, atol=0)), "stop_miei": [(e["giorno"], e["ora"]) for e in sC["eventi"]]}
    cz["contro_282_C_ora"]["regge"] = bool(cz["contro_282_C_ora"]["differenza_finale"] < 1e-3 and cz["contro_282_C_ora"]["uguale_alla_simula_257"])
    (RIS / "cancello_zero.json").write_text(json.dumps(cz, indent=1, default=conv))
    for nome, cc in cz.items():
        prove.registra(ID, f"cancello_zero_{nome}", {"controllo": nome, "soglia": 0.001}, SCALA, 208, cc, "regge" if cc["regge"] else "NON regge",
                       note="cancello zero, non variante; ribilancio spento", seme=SEME, commit=cm)
    log("cancello zero", json.dumps({k: (v["regge"], v["differenza_finale"]) for k, v in cz.items()}))
    print("cancello zero: 278 T1_s differenza finale {:.2e} (massima giornaliera {:.2e}); 282 C_ora differenza finale {:.2e}; uguale alla simula 257: {}/{}; {}".format(
        cz["contro_278_F5_T1_s"]["differenza_finale"], cz["contro_278_F5_T1_s"]["differenza_massima_giornaliera"], cz["contro_282_C_ora"]["differenza_finale"],
        cz["contro_278_F5_T1_s"]["uguale_alla_simula_257"], cz["contro_282_C_ora"]["uguale_alla_simula_257"],
        "PASSA" if all(c["regge"] for c in cz.values()) else "NON PASSA"))
    if not all(c["regge"] for c in cz.values()):
        return 1

    # ------------------------------------------------ le serie (costi normali) e scarto triplo
    P_C3 = periodi(cx, WC, costo3)
    log(f"[periodi scarto triplo] {time.time() - t0:.0f}s")
    ser, ser3, errori = {}, {}, {}
    for modo in ("rif", "A", "B", "C"):
        idn = NOMI[modo]
        parm = {"serie": idn, "modo": modo, "tendenza": "T1_s", "tetto": TETTO, "m": MM, "stop": 0.35, "stop_controllo": "ora", "ore_ribilancio": ORE_RIB[modo],
                "soglia_peso": SOGLIA_PESO if modo == "C" else None, "scarto": "normale", "periodo": "2021-01-04..2024-12-29"}
        try:
            ser[modo] = x = esegui_serie(P_C, modo, giorni_F, anno_g)
            pd.DataFrame({"giorno": giorni_F, "rendimento": x["rg"], "capitale_fine_giorno": x["s"]["E"]}).to_csv(RIS / f"giorni_{idn}.csv.gz", index=False)
            vault.controlla_serie(pd.Series(x["rg"], index=giorni_F), "giorni")
            x["spese_rib_annue"] = float(x["s"]["spese_rib"] / 1456 * 365)
            ms = {"p21": x["p21"], "p22": x["p22"], "stop": [(e["giorno"], e["ora"]) for e in x["s"]["eventi"]], "costo_annuo_punti": x["mt"]["costo_annuo_punti"],
                  "spese_ribilancio_annue_punti": x["spese_rib_annue"], "stat": x["s"]["stat"]}
            prove.registra(ID, idn, parm, SCALA, 1456, ms, "riferimento" if modo == "rif" else "calcolata", note="riferimento, non variante" if modo == "rif" else "esito nel rapporto", seme=SEME, commit=cm)
            log(f"[{idn}] {time.time() - t0:.0f}s finale {x['s']['E'][-1]:.3f} stop {len(x['s']['eventi'])} ribilanci {x['s']['stat']['ribilanci']}")
        except Exception as e:
            errori[idn] = repr(e)
            prove.registra(ID, idn, parm, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log("ERRORE", idn, repr(e))
    for modo in ("rif", "A", "B", "C"):
        idn = NOMI[modo] + "_scarto_triplo"
        parm = {"serie": idn, "modo": modo, "tendenza": "T1_s", "tetto": TETTO, "m": MM, "stop": 0.35, "stop_controllo": "ora", "ore_ribilancio": ORE_RIB[modo],
                "soglia_peso": SOGLIA_PESO if modo == "C" else None, "scarto": "triplo", "periodo": "2021-01-04..2024-12-29"}
        try:
            ser3[modo] = x = esegui_serie(P_C3, modo, giorni_F, anno_g)
            ms = {"p21": x["p21"], "p22": x["p22"], "stop": [(e["giorno"], e["ora"]) for e in x["s"]["eventi"]], "costo_annuo_punti": x["mt"]["costo_annuo_punti"],
                  "spese_ribilancio_annue_punti": float(x["s"]["spese_rib"] / 1456 * 365)}
            prove.registra(ID, idn, parm, SCALA, 1456, ms, "stress", note="stress con lo scarto triplo, non variante", seme=SEME, commit=cm)
        except Exception as e:
            errori[idn] = repr(e)
            prove.registra(ID, idn, parm, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log("ERRORE", idn, repr(e))
    if errori or len(ser) < 4 or len(ser3) < 4:
        print("ERRORI:", errori)
        return 1

    # ------------------------------------------------ i cinque punti, il t robusto, l'esame
    def tdiff(d, ritardi):
        n_eff = len(d) * ast.rapporto_robusto(d, ritardi)
        sd = d.std(ddof=1)
        return {"media": float(d.mean()), "t": float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0, "n_efficaci": float(n_eff)}

    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days
    m22 = anno_g >= 2022
    R = ser["rif"]
    tab = {}
    for modo in ("A", "B", "C"):
        v, v3, r3 = ser[modo], ser3[modo], ser3["rif"]
        riga = {"costo_annuo_punti": v["mt"]["costo_annuo_punti"], "spese_ribilancio_annue_punti": v["spese_rib_annue"], "stat": v["s"]["stat"],
                "stop": [(e["giorno"], e["ora"]) for e in v["s"]["eventi"]],
                "correlazione_giornaliera_col_riferimento": float(np.corrcoef(v["rg"], R["rg"])[0, 1])}
        diff_w = v["wk"] - R["wk"]
        diff_g = v["rg"] - R["rg"]
        riga["t_robusto_settimanale_2021_2024"] = tdiff(diff_w, ast.RITARDI)
        riga["t_robusto_settimanale_2022_2024"] = tdiff(diff_w[sett22], ast.RITARDI)
        riga["controllo_t_giornaliero_28_ritardi_2021_2024"] = tdiff(diff_g, 28)
        riga["controllo_t_giornaliero_28_ritardi_2022_2024"] = tdiff(diff_g[m22], 28)
        for per, pk in (("2021_2024", "p21"), ("2022_2024", "p22")):
            a, b = v[pk], R[pk]
            a3, b3 = v3[pk], r3[pk]
            rapp = (1 + a["composto"]) / (1 + b["composto"])
            rapp3 = (1 + a3["composto"]) / (1 + b3["composto"])
            valutabile = b["giorni_sotto_4_5"] >= 4
            c1 = bool(rapp >= 0.95)
            c2a = bool(valutabile and a["giorni_sotto_4_5"] <= 0.75 * b["giorni_sotto_4_5"])
            c2b = bool(a["deviazione_giorno"] <= b["deviazione_giorno"])
            c2c = bool(a["discesa_con_chiusure_orarie"] >= b["discesa_con_chiusure_orarie"])
            c3 = bool(a["anni_tutti_positivi"])
            c4 = bool(rapp3 >= 0.90)
            c5 = bool(a["sharpe"] >= b["sharpe"])
            riga[per] = {"rapporto_composto": rapp, "rapporto_composto_scarto_triplo": rapp3, "rif": b, "var": a, "var_scarto_triplo": {k: a3[k] for k in ("composto", "sharpe", "discesa_con_chiusure_orarie")},
                         "punto1_composto_95": c1, "punto2_giorni_sotto_4_5_un_quarto_in_meno": c2a, "punto2_deviazione_non_peggiore": c2b, "punto2_discesa_non_peggiore": c2c,
                         "punto2_valutabile": bool(valutabile), "punto3_anni_positivi": c3, "punto4_scarto_triplo_90": c4, "punto5_sharpe": c5,
                         "passa": bool(c1 and c2a and c2b and c2c and c3 and c4 and c5)}
        riga["passa_i_cinque_punti"] = bool(riga["2021_2024"]["passa"] and riga["2022_2024"]["passa"])
        riga["esito"] = "promettente" if riga["passa_i_cinque_punti"] else "non promettente"
        tab[modo] = riga
    nuove = {f"F5T_287_{x}": pd.Series(ser[x]["wk"], index=lun_s) for x in ("A", "B", "C")}
    passano = [x for x in ("C", "A", "B") if tab[x]["passa_i_cinque_punti"]]
    cand_nomi = [f"F5T_287_{x}" for x in (passano if passano else ("A", "B", "C"))]
    cand = {nm: {**te.numeri_settimana(nuove[nm]), "annuo": float(ser[nm[-1]]["mt"]["rendimento_composto"]), "per_anno": ser[nm[-1]]["mt"]["per_anno_composto"]} for nm in cand_nomi}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    for x in ("A", "B", "C"):
        nm = f"F5T_287_{x}"
        tab[x]["esame_asticella_in_vigore"] = ({k: ex["candidate"][nm]["in_vigore"].get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V")} if nm in ex["candidate"] else None)
        tab[x]["esame_calcolato_su_candidate"] = cand_nomi
        prove.registra(ID, f"esito_{NOMI[x]}", {"serie": NOMI[x], "nota": "riga di sintesi dei cinque punti"}, SCALA, 1456,
                       {k: tab[x][k] for k in ("passa_i_cinque_punti", "2021_2024", "2022_2024", "t_robusto_settimanale_2021_2024", "t_robusto_settimanale_2022_2024", "esame_asticella_in_vigore")},
                       tab[x]["esito"], note="riga di sintesi, non variante", seme=SEME, commit=cm)
    base = {m: {"p21": ser[m]["p21"], "p22": ser[m]["p22"], "p21_scarto_triplo": ser3[m]["p21"], "p22_scarto_triplo": ser3[m]["p22"], "stop": [(e["giorno"], e["ora"]) for e in ser[m]["s"]["eventi"]],
                "costo_annuo_punti": ser[m]["mt"]["costo_annuo_punti"], "stat": ser[m]["s"]["stat"]} for m in ser}
    (RIS / "tabella.json").write_text(json.dumps({"cancello_zero": cz, "serie": base, "varianti": tab, "esame_conto": {k: ex[k] for k in ex if k in ("N", "famiglie")},
                                                  "giorni_riempiti_dal_pannello": P_C["giorni_riempiti_dal_pannello"]}, indent=1, default=conv))
    log(f"FINITA {time.time() - t0:.0f}s")
    f = lambda p: f"{p['composto']:+.2f}"
    for m in ("rif", "A", "B", "C"):
        b = base[m]
        print(f"{NOMI[m]}: comp 21-24 {f(b['p21'])} 22-24 {f(b['p22'])}; <-4,5% {b['p21']['giorni_sotto_4_5']}/{b['p22']['giorni_sotto_4_5']}; <-3% {b['p21']['giorni_sotto_3']}/{b['p22']['giorni_sotto_3']}; "
              f"sharpe {b['p21']['sharpe']:.2f}/{b['p22']['sharpe']:.2f}; disc {b['p21']['discesa_con_chiusure_orarie']:.3f}/{b['p22']['discesa_con_chiusure_orarie']:.3f}; "
              f"dev {b['p21']['deviazione_giorno']:.4f}; peso max {b['stat']['peso_massimo_ora23']:.2f}")
    for x in ("A", "B", "C"):
        t = tab[x]
        print(f"{NOMI[x]}: {t['esito']}; rapporto {t['2021_2024']['rapporto_composto']:.3f}/{t['2022_2024']['rapporto_composto']:.3f}; triplo {t['2021_2024']['rapporto_composto_scarto_triplo']:.3f}/{t['2022_2024']['rapporto_composto_scarto_triplo']:.3f}; "
              f"t {t['t_robusto_settimanale_2021_2024']['t']:.2f}/{t['t_robusto_settimanale_2022_2024']['t']:.2f}; esame {t['esame_asticella_in_vigore']['esito'] if t['esame_asticella_in_vigore'] else None}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
