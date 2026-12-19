"""Prova 262 (DUECENTOSESSANTADUESIMA.md, regole f16ecbd): G11 e F5 al 300% con la folla dei conti di Bybit (quota di conti in acquisto).
Motori orari della prova 257 (duecentocinquantasettesima.py, importato senza cambiarlo), ripartenza giusta dopo lo stop, giorni fino al 29 dicembre 2024.
Solo i file Bybit degli anni 2020-2024. Uso: python3 -m research.programma7.duecentosessantaduesima [cancello|prova]
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as m257

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosessantaduesima"
BYBIT = QUI.parent.parent / "ops" / "results" / "bybit"
ID = "duecentosessantaduesima"
SEME = 262
ANNI = (2020, 2021, 2022, 2023, 2024)       # solo sviluppo: 2025 e 2026 non si aprono
MIN_COPERTURA = 0.60
SOGLIA_CORR = 0.6
MM = m257.MM


def carica_q(pan) -> np.ndarray:
    """Q[giorno dall'indice del pannello, moneta] = quota_acquisto del giorno (riga con ts = inizio del giorno UTC). Abbinamento per nome esatto."""
    simboli = pan["simboli"]
    col = {s: j for j, s in enumerate(simboli)}
    t0 = int(pan["t0"])
    nd = int(pan["R"].shape[0]) if "R" in pan else len(pan["funding"])
    Q = np.full((len(pan["funding"]), len(simboli)), np.nan)
    for a in ANNI:
        d = pd.read_csv(BYBIT / f"rapporto_{a}.csv.gz")
        d = d[d["simbolo"].isin(col)]
        g = (d["ts"].to_numpy() // 86400000).astype(np.int64) - t0
        j = d["simbolo"].map(col).to_numpy()
        ok = (g >= 0) & (g < Q.shape[0])
        Q[g[ok], j[ok]] = d["quota_acquisto"].to_numpy()[ok]
    return Q


def rango_centrato(x: np.ndarray) -> np.ndarray:
    """Rango medio fra 0 e 1, poi centrato: da -0,5 a +0,5."""
    n = len(x)
    if n < 2:
        return np.zeros(n)
    r = pd.Series(x).rank(method="average").to_numpy()
    return (r - 1) / (n - 1) - 0.5


def q_giorno(Q, idx):
    """Per la decisione del giorno idx (indice del pannello) vale la riga del giorno prima."""
    return Q[idx - 1]


def applica(W, Qd, U, variante):
    """W: pesi (giorni x monete, con segno, a 100% per lato). Qd: q per la decisione di quel giorno. U: universo del giorno.
    A: restano solo corti con q sopra la mediana e lunghi con q sotto la mediana (monete senza dato: restano); poi ogni lato riportato alla somma di prima.
    B: peso x (1 + rango centrato di q) per i corti e x (1 - rango centrato) per i lunghi; poi ogni lato riportato alla somma di prima. Senza dato: fattore 1."""
    out = W.copy()
    stat = {"giorni_lato_vuoto": 0}
    for k in range(W.shape[0]):
        w = W[k]
        if not (w != 0).any():
            continue
        dato = U[k] & np.isfinite(Qd[k])
        qd = np.flatnonzero(dato)
        if len(qd) < 3:
            continue
        mediana = np.median(Qd[k, qd])
        rc = np.zeros(W.shape[1])
        rc[qd] = rango_centrato(Qd[k, qd])
        nuovo = w.copy()
        for segno in (1.0, -1.0):
            lato = np.flatnonzero(w * segno > 0)
            if not len(lato):
                continue
            somma = np.abs(w[lato]).sum()
            if variante == "A":
                esce = dato[lato] & ((Qd[k, lato] >= mediana) if segno > 0 else (Qd[k, lato] <= mediana))
                # lungo tiene q sotto la mediana (esce se q >= mediana); corto tiene q sopra la mediana (esce se q <= mediana)
                tieni = lato[~esce]
                if not len(tieni):
                    stat["giorni_lato_vuoto"] += 1
                    continue                      # lato vuoto: resta com'era (si conta)
                nuovo[lato] = 0.0
                nuovo[tieni] = w[tieni]
            else:
                f = 1.0 + (-segno) * rc[lato]     # corto (-1): 1 + rango; lungo (+1): 1 - rango
                nuovo[lato] = w[lato] * f
                tieni = lato
            s2 = np.abs(nuovo[tieni]).sum()
            nuovo[tieni] *= somma / s2
        out[k] = nuovo
    return out, stat


def segnali_base(cx):
    """Segnale della base per rango (stesso del motore): G11 segnale_fresco, F5 -funding a 7 giorni (sui lunedi')."""
    from research.programma6 import ottava as ot, sesta as se
    from research.programma7 import tredicesima as tre
    pan = cx["pan"]
    giorni = cx["giorni"]
    idx = giorni - pan["t0"]
    from research.programma7 import prima as pr
    Ud = pr.universo_del_giorno(giorni, cx["ps"]["lunedi"], cx["ps"]["U"])
    sig = ot.sigma_30(pan, idx)
    s11 = np.where(np.isfinite(sig), cx_segnale11(pan, idx, Ud), np.nan)
    lun = cx["ps"]["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    s5 = np.where(np.isfinite(sig_s), -se.funding_7(pan, lun), np.nan)
    return Ud, idx, s11, lun, s5


def cx_segnale11(pan, idx, Ud):
    from research.programma7 import tredicesima as tre
    return tre.segnale_fresco(pan, idx, Ud)


def spearman(a, b):
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    if ra.std() == 0 or rb.std() == 0:
        return np.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def cancello(cx, Q):
    """Copertura e cancello 0, prima di ogni rendimento."""
    pan = cx["pan"]
    Ud, idx, s11, lun, s5 = segnali_base(cx)
    giorni = cx["giorni"]
    anno_g = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    out = {"copertura": {}, "cancello0": {}}
    # copertura: quota delle monete dell'universo di G11 del giorno con il dato del giorno prima
    qd = Q[idx - 1]
    for a in sorted(set(anno_g)):
        m = anno_g == a
        quota = np.array([np.isfinite(qd[k][Ud[k]]).mean() if Ud[k].any() else np.nan for k in np.flatnonzero(m)])
        mai = [bool(np.isfinite(Q[:, j]).any()) for j in np.flatnonzero(Ud[m].any(axis=0))]
        out["copertura"][int(a)] = {"giorni": int(m.sum()), "quota_media_monete_con_dato": float(np.nanmean(quota)), "quota_minima": float(np.nanmin(quota)),
                                    "giorni_sotto_60": int((quota < MIN_COPERTURA).sum()), "monete_universo_nell_anno": int(Ud[m].any(axis=0).sum()),
                                    "monete_universo_con_qualche_dato_in_Bybit": int(sum(mai)), "ok": bool(np.nanmean(quota) >= MIN_COPERTURA)}
    # cancello 0: correlazione per rango fra q e il segnale della base fra le monete del giorno; quota sullo stesso lato
    for nome, sig_g, qq, U_, W_, anni_ in (("G11", s11, qd, Ud, cx["W"]["G11"], anno_g), ("G1", None, None, None, None, None)):
        if sig_g is None:
            continue
        per = {}
        for a in sorted(set(anni_)):
            cs_, lato_q = [], []
            for k in np.flatnonzero(anni_ == a):
                i = np.flatnonzero(U_[k] & np.isfinite(qq[k]) & np.isfinite(sig_g[k]))
                if len(i) < 20:
                    continue
                cs_.append(spearman(qq[k, i], sig_g[k, i]))
                w = W_[k]
                tenute = np.flatnonzero((w != 0) & np.isfinite(qq[k]) & U_[k])
                med = np.median(qq[k, i])
                if len(tenute):
                    lato_q.append(float(np.mean(((w[tenute] > 0) & (qq[k, tenute] < med)) | ((w[tenute] < 0) & (qq[k, tenute] > med)))))
            per[int(a)] = {"correlazione_media": float(np.nanmean(cs_)) if cs_ else None, "correlazione_mediana": float(np.nanmedian(cs_)) if cs_ else None,
                           "giorni": len(cs_), "quota_monete_tenute_da_A_fra_quelle_della_base_con_dato": float(np.nanmean(lato_q)) if lato_q else None}
        tutti = []
        for k in range(len(giorni)):
            i = np.flatnonzero(U_[k] & np.isfinite(qq[k]) & np.isfinite(sig_g[k]))
            if len(i) >= 20:
                tutti.append(spearman(qq[k, i], sig_g[k, i]))
        out["cancello0"][nome] = {"per_anno": per, "correlazione_media_tutti_i_giorni": float(np.nanmean(tutti)) if tutti else None, "giorni": len(tutti)}
    # F5: sui lunedi' (decisione del lunedi' = q della domenica)
    lg = cx["ps"]["lunedi"]
    ok = lg >= m257.se.INIZIO if hasattr(m257, "se") else lg >= 18630
    from research.programma6 import sesta as se
    righe = np.flatnonzero((lg >= se.INIZIO) & (lg < m257.GIORNO_FINE))
    anno_l = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    Ul = cx["ps"]["U"]
    ql = Q[lun - 1]
    W5 = cx["W5"]
    per = {}
    for a in sorted(set(anno_l[righe])):
        cs_, lato_q = [], []
        for k in righe[anno_l[righe] == a]:
            i = np.flatnonzero(Ul[k] & np.isfinite(ql[k]) & np.isfinite(s5[k]))
            if len(i) < 20:
                continue
            cs_.append(spearman(ql[k, i], s5[k, i]))
            w = W5[k]
            tenute = np.flatnonzero((w != 0) & np.isfinite(ql[k]) & Ul[k])
            med = np.median(ql[k, i])
            if len(tenute):
                lato_q.append(float(np.mean(((w[tenute] > 0) & (ql[k, tenute] < med)) | ((w[tenute] < 0) & (ql[k, tenute] > med)))))
        per[int(a)] = {"correlazione_media": float(np.nanmean(cs_)) if cs_ else None, "lunedi": len(cs_),
                       "quota_monete_tenute_da_A_fra_quelle_della_base_con_dato": float(np.nanmean(lato_q)) if lato_q else None}
    allc = []
    for k in righe:
        i = np.flatnonzero(Ul[k] & np.isfinite(ql[k]) & np.isfinite(s5[k]))
        if len(i) >= 20:
            allc.append(spearman(ql[k, i], s5[k, i]))
    out["cancello0"]["F5"] = {"per_anno": per, "correlazione_media_tutti_i_lunedi": float(np.nanmean(allc)) if allc else None, "lunedi": len(allc)}
    return out


def main_cancello() -> int:
    t0 = time.time()
    cx = m257.contesto()
    Q = carica_q(cx["pan"])
    c = cancello(cx, Q)
    RIS.mkdir(exist_ok=True)
    (RIS / "cancello0.json").write_text(json.dumps(c, indent=1, default=m257.conv))
    print(f"[cancello] {time.time() - t0:.0f}s")
    for a, v in c["copertura"].items():
        print("copertura", a, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in v.items()})
    for n, v in c["cancello0"].items():
        print("cancello0", n, {a: (round(x["correlazione_media"], 3) if x["correlazione_media"] is not None else None, round(x["quota_monete_tenute_da_A_fra_quelle_della_base_con_dato"], 3) if x["quota_monete_tenute_da_A_fra_quelle_della_base_con_dato"] is not None else None) for a, x in v["per_anno"].items()},
              [x for k, x in v.items() if k.startswith("correlazione_media_tutti")])
    return 0


def finestra_metriche(s, giorni_serie, da_giorno):
    """Misure sulla finestra dal giorno da_giorno (compreso) in poi; la serie intera resta quella del motore."""
    E = s["E"]
    s0 = int(np.searchsorted(giorni_serie, da_giorno))
    Eall = np.concatenate([[1.0], E])
    rg = (E / Eall[:-1] - 1)[s0:]
    gg = giorni_serie[s0:]
    anno = pd.to_datetime(gg * 86400, unit="s").year.to_numpy()
    sd = rg.std(ddof=1)
    X = np.concatenate([[Eall[s0]], s["Xh"][s0 * 24:]])
    arr = Eall[s0:]
    wk = arr[7::7] / arr[:-7:7] - 1
    wk = wk[:len(rg) // 7]
    return {"giorni": int(len(rg)), "rendimento_composto": float(arr[-1] / arr[0] - 1), "sharpe_365": float(rg.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
            "discesa_con_chiusure_orarie": float((X / np.maximum.accumulate(X) - 1).min()),
            "per_anno_composto": {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in sorted(set(anno))},
            "costo_annuo_punti_periodo_intero": float(s["spese_tot"] / len(E) * 365), "stop_scatti": len(s["eventi"]), "giorno_peggiore": float(rg.min())}, wk


def copia_cx(cx, W11=None, W5=None):
    c = dict(cx)
    c["W"] = dict(cx["W"])
    if W11 is not None:
        c["W"]["G11"] = W11
    if W5 is not None:
        c["ctx5"] = dict(cx["ctx5"])
        c["ctx5"]["W5"] = W5
        c["W5"] = W5
    return c


def main_prova() -> int:
    from research.programma6 import asticella as ast, terza as te, sesta as se
    from research.src import prove, vault
    t0 = time.time()
    cm = m257.commit()
    log = lambda x: print(x, flush=True)
    RIS.mkdir(exist_ok=True)
    cx = m257.contesto()
    Q = carica_q(cx["pan"])
    c0 = cancello(cx, Q)
    (RIS / "cancello0.json").write_text(json.dumps(c0, indent=1, default=m257.conv))
    ok_anni = {a for a, v in c0["copertura"].items() if v["ok"]}
    cors = [v[k] for v in c0["cancello0"].values() for k in v if k.startswith("correlazione_media_tutti")]
    prove.registra(ID, "cancello0_e_copertura", {"soglia_copertura": MIN_COPERTURA, "soglia_correlazione": SOGLIA_CORR}, "giornaliera/settimanale", 0, c0,
                   "passa" if (ok_anni and all(abs(x) < SOGLIA_CORR for x in cors)) else "FERMA", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[cancello] anni con copertura >= 60%: {sorted(ok_anni)}; correlazioni medie {[round(x, 3) for x in cors]}")
    if not ok_anni or any(abs(x) >= SOGLIA_CORR for x in cors):
        log("CANCELLO 0 FERMA LA PROVA")
        return 1
    # i pesi cambiano solo nei giorni degli anni con copertura sufficiente (2021 resta come la base)
    giorni, pan, ps = cx["giorni"], cx["pan"], cx["ps"]
    anno_g = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    from research.programma7 import prima as pr
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    idx = giorni - pan["t0"]
    Qd = Q[idx - 1]
    lunr = ps["lunedi"] - pan["t0"]
    Ql = Q[lunr - 1]
    anno_l = pd.to_datetime(ps["lunedi"] * 86400, unit="s").year.to_numpy()
    mg = np.isin(anno_g, list(ok_anni))
    ml = np.isin(anno_l, list(ok_anni))
    mod, stat_pesi = {}, {}
    for v in ("A", "B"):
        W11n, s11 = applica(cx["W"]["G11"], Qd, Ud, v)
        W11n[~mg] = cx["W"]["G11"][~mg]
        W5n, s5 = applica(cx["W5"], Ql, ps["U"], v)
        W5n[~ml] = cx["W5"][~ml]
        mod[("G11", v)] = copia_cx(cx, W11=W11n)
        mod[("F5", v)] = copia_cx(cx, W5=W5n)
        for nm, (a_, b_) in (("G11", (cx["W"]["G11"], W11n)), ("F5", (cx["W5"], W5n))):
            stat_pesi[f"{nm}_{v}"] = {"righe_cambiate": int((a_ != b_).any(axis=1).sum()), "giorni_lato_vuoto": (s11 if nm == "G11" else s5)["giorni_lato_vuoto"]}
    log(f"[pesi] {time.time() - t0:.0f}s {stat_pesi}")
    # ------------------------------------------------ motori: base e controllo
    PB = {"G11": m257.periodi_G(cx, "G11"), "F5": m257.periodi_F5(cx)}
    log(f"[periodi base] {time.time() - t0:.0f}s")
    g0 = int(cx["giorni"][0])
    gs = {"G11": cx["giorni"], "F5": (PB["F5"]["day0"][0] + np.arange(208 * 7)).astype(np.int64)}
    assert gs["G11"][-1] == 20086 and gs["F5"][-1] == 20086
    # controllo del motore: F5 contro la 174 variante A (criterio del punto 15 della 257); G1 non si usa qui, il motore e' lo stesso di G11
    sF = m257.simula(PB["F5"], None, True)
    r174 = pd.read_csv(m257.F174 / "ore_A_con_stop.csv.gz")
    fin174 = float(r174["capitale_inizio_settimana"].to_numpy()[207] * (1 + r174["rendimento"].to_numpy()[207]))
    dfin = float(abs(sF["E"][-1] / fin174 - 1))
    import datetime as _dt
    g_ep = lambda a: (_dt.date.fromisoformat(a) - _dt.date(1970, 1, 1)).days
    r174j = json.load(open(m257.F174 / "risultati.json"))["risultati"]["A"]["stop_eventi"]
    stop174 = sorted((g_ep(e["data"]) + int(e["ora"]) // 24, int(e["ora"]) % 24) for e in r174j if g_ep(e["data"]) + 7 <= m257.GIORNO_FINE)
    mio174 = sorted((e["giorno"], e["ora"]) for e in sF["eventi"])
    ctrl = {"F5_differenza_finale": dfin, "soglia": 0.005, "stop_174": stop174, "stop_miei": mio174, "stessi_giorni": [a[0] for a in stop174] == [a[0] for a in mio174]}
    ctrl["passa"] = bool(dfin < 0.005 and ctrl["stessi_giorni"])
    prove.registra(ID, "controllo_F5_174A_criterio15", {"controllo": "F5 300% con stop, ripartenza giusta, contro la 174 variante A tagliata (punto 15 della 257)"},
                   "settimanale con candele a 1 ora", 208, ctrl, "passa" if ctrl["passa"] else "NON passa", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo F5] differenza {dfin:.4f}, stop stessi giorni {ctrl['stessi_giorni']} -> {ctrl['passa']}")
    if not ctrl["passa"]:
        log("CONTROLLO DEL MOTORE NON PASSA: mi fermo")
        (RIS / "controlli.json").write_text(json.dumps(ctrl, indent=1, default=m257.conv))
        return 1
    # ------------------------------------------------ base e varianti
    da = int(pd.Timestamp(f"{min(ok_anni)}-01-01").timestamp() // 86400)
    da = int(min(gs["F5"][gs["F5"] >= da][::1][gs["F5"][gs["F5"] >= da] % 7 == (se.INIZIO % 7)]))   # primo lunedi' dal 1 gennaio del primo anno buono
    assert (da + 3) % 7 == 0
    risultati, wks, serie, sims = {}, {}, {}, {}
    for strat in ("G11", "F5"):
        sb = sF if strat == "F5" else m257.simula(PB["G11"], None, True)
        sims[(strat, "base")] = sb
        mb, wb = finestra_metriche(sb, gs[strat], da)
        risultati[(strat, "base")], wks[(strat, "base")] = mb, wb
        Eall = np.concatenate([[1.0], sb["E"]])
        rg = sb["E"] / Eall[:-1] - 1
        vault.controlla_serie(pd.Series(rg, index=gs[strat]), "giorni")
        pd.DataFrame({"giorno": gs[strat], "rendimento": rg, "capitale_fine_giorno": sb["E"]}).to_csv(RIS / f"giorni_{strat}_base.csv.gz", index=False)
        prove.registra(ID, f"{strat}_base", {"strategia": strat, "m": MM, "stop": 0.35, "ripartenza": "giusta", "finestra_dal_giorno": da}, "giornaliera con candele a 1 ora",
                       mb["giorni"], mb, "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)
    errori = {}
    for strat in ("G11", "F5"):
        for v in ("A", "B"):
            nome = f"{strat}_{v}"
            parm = {"strategia": strat, "variante": v, "m": MM, "stop": 0.35, "ripartenza": "giusta", "anni_con_dato": sorted(ok_anni), "finestra_dal_giorno": da, "fonte": "Bybit quota_acquisto, giorno prima"}
            try:
                Pv = m257.periodi_G(mod[(strat, v)], "G11") if strat == "G11" else m257.periodi_F5(mod[(strat, v)])
                s = m257.simula(Pv, None, True)
                mv, wv = finestra_metriche(s, gs[strat], da)
                mv["costo_annuo_punti_periodo_intero_base"] = risultati[(strat, "base")]["costo_annuo_punti_periodo_intero"]
                risultati[(strat, v)], wks[(strat, v)] = mv, wv
                sims[(strat, v)] = s
                Eall = np.concatenate([[1.0], s["E"]])
                rg = s["E"] / Eall[:-1] - 1
                vault.controlla_serie(pd.Series(rg, index=gs[strat]), "giorni")
                pd.DataFrame({"giorno": gs[strat], "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{strat}_{v}.csv.gz", index=False)
            except Exception as e:
                errori[nome] = repr(e)
                prove.registra(ID, nome, parm, "giornaliera con candele a 1 ora", 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                log(f"ERRORE {nome}: {e!r}")
    log(f"[varianti] {time.time() - t0:.0f}s")
    # ------------------------------------------------ esame sulle serie settimanali delle 4 varianti (famiglia nuova, 4 serie)
    nuove, cand = {}, {}
    for (strat, v), wk in wks.items():
        if v == "base":
            continue
        n_ = f"262 {strat} {v}"
        lunedi = (da + 7 * np.arange(len(wk))).astype(np.int64)
        nuove[n_] = pd.Series(wk, index=lunedi)
        cand[n_] = {**te.numeri_settimana(nuove[n_]), "annuo": float(risultati[(strat, v)]["rendimento_composto"]), "per_anno": risultati[(strat, v)]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=m257.conv))
    log(f"[esame] {time.time() - t0:.0f}s")
    tabella = []
    for strat in ("G11", "F5"):
        b = risultati[(strat, "base")]
        for v in ("A", "B"):
            nome = f"{strat}_{v}"
            if (strat, v) not in risultati:
                continue
            r = risultati[(strat, v)]
            diff = pd.Series(wks[(strat, v)] - wks[(strat, "base")])
            neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
            sdv = diff.std(ddof=1)
            tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
            tsem = float(diff.mean() / (sdv / math.sqrt(len(diff)))) if sdv > 0 else 0.0
            iv = ex["candidate"][f"262 {strat} {v}"]["in_vigore"]
            sharpe_sopra = bool(r["sharpe_365"] > b["sharpe_365"] and r["rendimento_composto"] > b["rendimento_composto"])
            esito = "promettente" if (iv["esito"] == "PROMETTENTE" and sharpe_sopra and tt >= 3.0) else "non promettente"
            riga = {"variante": nome, "esito": esito, "sharpe": r["sharpe_365"], "sharpe_base": b["sharpe_365"], "composto": r["rendimento_composto"],
                    "composto_base": b["rendimento_composto"], "discesa": r["discesa_con_chiusure_orarie"], "discesa_base": b["discesa_con_chiusure_orarie"],
                    "per_anno": r["per_anno_composto"], "per_anno_base": b["per_anno_composto"], "costo_annuo_punti": r["costo_annuo_punti_periodo_intero"],
                    "costo_annuo_punti_base": b["costo_annuo_punti_periodo_intero"], "stop": r["stop_scatti"], "stop_base": b["stop_scatti"],
                    "diff_settimane_media": float(diff.mean()), "diff_t_efficaci": tt, "diff_t_semplice": tsem, "diff_settimane_efficaci": float(neff),
                    "diff_settimane_positive": float((diff > 0).mean()), "esame_probabilita": iv["probabilita"], "esame_t": iv["t"], "esame_esito": iv["esito"]}
            tabella.append(riga)
            prove.registra(ID, nome, {"strategia": strat, "variante": v, "m": MM, "stop": 0.35, "ripartenza": "giusta", "anni_con_dato": sorted(ok_anni),
                                      "finestra_dal_giorno": da, "fonte": "Bybit quota_acquisto, giorno prima"}, "giornaliera con candele a 1 ora", r["giorni"], riga, esito,
                           seme=SEME, commit=cm)
    for nome, msg in errori.items():
        tabella.append({"variante": nome, "esito": "ERRORE", "errore": msg})
    (RIS / "tabella_varianti.json").write_text(json.dumps({"tabella": tabella, "riferimenti": {f"{a}_{b}": v for (a, b), v in risultati.items()}, "controllo": ctrl,
                                                          "stat_pesi": stat_pesi, "finestra_dal_giorno": da, "anni_con_dato": sorted(ok_anni)}, indent=1, default=m257.conv))
    for strat in ("G11", "F5"):
        b = risultati[(strat, "base")]
        log(f"{strat} base: comp {b['rendimento_composto']:+.2f} sharpe {b['sharpe_365']:.2f} disc {b['discesa_con_chiusure_orarie']:.3f} stop {b['stop_scatti']} anni {b['per_anno_composto']}")
    for r in tabella:
        if "sharpe" in r:
            log(f"{r['variante']:7s} {r['esito']:16s} sharpe {r['sharpe']:.2f}/{r['sharpe_base']:.2f} comp {r['composto']:+.2f}/{r['composto_base']:+.2f} disc {r['discesa']:.3f}/{r['discesa_base']:.3f} "
                f"t_diff {r['diff_t_efficaci']:.2f} (sempl. {r['diff_t_semplice']:.2f}) esame {r['esame_esito']} p {r['esame_probabilita']}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "cancello"
    sys.exit(main_cancello() if modo == "cancello" else main_prova())
