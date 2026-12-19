"""Prova 279 (DUECENTOSETTANTANOVESIMA.md + verifica_duecentosettantanovesima.md, commit 2202032): G11 e F5 decisi a un'altra ora.
G11: H0 ... H23, T3, T6 (ogni giorno, periodo di 24 ore dall'ora h). F5: H0 ... H23 (il lunedi', periodo di 168 ore dall'ora h).
50 varianti. 300% (m = 1,5), stop del conto vero, periodo di sviluppo fino al 29 dicembre 2024 (domenica).

Importa dal motore della 276 (duecentosettantaseiesima.py, che non si tocca): contesto, simula (giornaliera), valori_00, metriche, tdiff.
Copia da li' solo la costruzione dei periodi, con il segnale di G11 e il periodo di F5. Niente viene scritto nelle cartelle della 276.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettantanovesima [--solo-controllo] [--solo-chiusura]
"""
from __future__ import annotations

import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentosettantaseiesima as d276

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantanovesima"
REF = QUI / "risultati_duecentocinquantasettesima"
ID = "duecentosettantanovesima"
SEME = 279
MM, SOGLIA_STOP, lun_ok = d276.MM, d276.SOGLIA_STOP, d276.lun_ok
SCALA = "giornaliera (G11) e settimanale (F5) con candele a 1 ora, decisione all'ora h"
NOTE = "300%, stop del conto vero, periodo di sviluppo fino al 29 dic 2024"
log = d276.log
conv = d276.conv
commit = d276.commit
STOP_G11 = 19734          # giorno dello stop di G11 della 257 (giorni fermi 19735-19736)
STOP_F5 = [(18671, 3), (19734, 14)]


# --------------------------------------------------------------------------------------------- contesto
def estendi(cx):
    """Aggiunge al contesto della 276 le somme cumulate dei regolamenti e i dati settimanali di F5."""
    from research.programma6 import ottava as ot, sesta as se
    pan, ps = cx["pan"], cx["ps"]
    cx["Fc"] = np.vstack([np.zeros((1, cx["S"])), np.cumsum(cx["FH"], axis=0)])
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    assert len(righe) == 208 and righe[0] + 207 == righe[-1], len(righe)
    cx["righe"] = righe
    cx["lg"] = lun_all[righe].astype(np.int64)
    assert int(cx["lg"][0]) == int(cx["giorni"][0]) and int(cx["lg"][-1]) + 6 == int(cx["giorni"][-1])
    cx["U5"] = ps["U"][righe]
    cx["R5"] = np.nan_to_num(ps["R"][righe])
    cx["sig5_pan"] = ot.sigma_30(pan, cx["lg"] - cx["t0"])
    # memoria iniziale delle bande: F5 della 257 (h=0, pannello, tutte le settimane) nella settimana prima del 4 gennaio 2021
    from research.programma6 import ventiquattresima as vq
    lun = lun_all - cx["t0"]
    sg_all = ot.sigma_30(pan, lun)
    Wall = vq.pesi_banda(np.where(np.isfinite(sg_all), -se.funding_7(pan, lun), np.nan), ps["U"], sg_all)
    prec = Wall[righe[0] - 1]
    cx["mem_lunghi"] = set(np.flatnonzero(prec > 0).tolist())
    cx["mem_corti"] = set(np.flatnonzero(prec < 0).tolist())
    return cx


# --------------------------------------------------------------------------------------------- volatilita' dalle chiusure orarie
def sigma_ore(cx, rows):
    """Volatilita' dei 30 giorni: 30 rendimenti a passi di 24 ore dalle chiusure alle ore rows-1-24k (almeno 20 validi, sd > 0)."""
    pos, CLs, S, nr = cx["pos"], cx["CLs"], cx["S"], len(rows)
    k31 = rows[:, None] - 1 - 24 * np.arange(31)[None, :]
    Cg = CLs[k31]
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = Cg[:, :-1] / Cg[:, 1:] - 1
        n = np.isfinite(r).sum(axis=1)
        sd = np.nanstd(r, axis=1, ddof=1)
    del Cg, r
    sig = np.full((nr, S), np.nan)
    ok = (n >= 20) & (sd > 0)
    for j, i in pos.items():
        sig[:, j] = np.where(ok[:, i], sd[:, i], np.nan)
    return sig


def segnale_g11(cx, s_abs, Ud):
    """Media dei ranghi di -F7 (168 ore prima) e -F1 (24 ore prima) sull'universo del giorno, come tredicesima.segnale_fresco."""
    from research.programma6 import terza as te
    Fc, base_f = cx["Fc"], cx["t0"] * 24
    F7 = np.round(Fc[s_abs - base_f] - Fc[s_abs - 168 - base_f], 12)
    F1 = np.round(Fc[s_abs - base_f] - Fc[s_abs - 24 - base_f], 12)
    Z = np.stack([-F7, -F1], axis=2)
    ok = np.isfinite(Z)
    Rk = te.ranghi(np.where(ok, Z, np.nan), Ud)
    n = ok.sum(axis=2)
    with np.errstate(all="ignore"):
        s = np.where(ok, Rk, 0.0).sum(axis=2) / n
    return np.where(ok.all(axis=2), s, np.nan)


def pesi_G11(cx, h, ripiego):
    from research.programma6 import ventiquattresima as vq
    giorni, S = cx["giorni"], cx["S"]
    s_abs = giorni * 24 + h
    rows = s_abs - cx["hb2"]
    sig = sigma_ore(cx, rows)
    Ud = cx["Ud"].copy()
    if ripiego:
        assert h == 0
        for j in cx["senza_ore"]:
            sig[:, j] = cx["sig_g"][:, j]
    else:
        Ud[:, cx["senza_ore"]] = False
    sg = segnale_g11(cx, s_abs, Ud)
    W0 = vq.pesi_banda(np.where(np.isfinite(sig), sg, np.nan), Ud, sig)
    return W0, sg, sig, Ud, s_abs, rows


def pesi_banda_mem(ct, U, sig, lunghi0, corti0):
    """Copia di ventiquattresima.pesi_banda con la memoria iniziale (lunghi e corti) data (correzione del 19 dicembre 2026 della 279)."""
    from research.programma6 import terza as te, ventiquattresima as vq
    W, S = ct.shape
    out = np.zeros((W, S))
    lunghi, corti = set(lunghi0), set(corti0)
    for k in range(W):
        idx = np.flatnonzero(U[k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < te.MIN_MONETE:
            lunghi, corti = set(), set()
            continue
        pr = pd.Series(ct[k, idx]).rank(pct=True).to_numpy()
        rango = dict(zip(idx.tolist(), pr))
        lunghi = {j for j in lunghi if rango.get(j, 0) >= 1 - vq.RESTA} | {j for j, p in rango.items() if p > 1 - vq.ENTRA}
        corti = {j for j in corti if rango.get(j, 1) <= vq.RESTA} | {j for j, p in rango.items() if p <= vq.ENTRA}
        for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
            if lato:
                inv = 1.0 / sig[k, lato]
                out[k, lato] = segno * inv / inv.sum()
    return out


def pesi_F5(cx, h, ripiego):
    from research.programma6 import ventiquattresima as vq
    lg, S = cx["lg"], cx["S"]
    s_abs = lg * 24 + h
    rows = s_abs - cx["hb2"]
    sig = sigma_ore(cx, rows)
    U = cx["U5"].copy()
    if ripiego:
        assert h == 0
        for j in cx["senza_ore"]:
            sig[:, j] = cx["sig5_pan"][:, j]
    else:
        U[:, cx["senza_ore"]] = False
    Fc, base_f = cx["Fc"], cx["t0"] * 24
    F7 = np.round(Fc[s_abs - base_f] - Fc[s_abs - 168 - base_f], 12)
    W0 = pesi_banda_mem(np.where(np.isfinite(sig), -F7, np.nan), U, sig, cx["mem_lunghi"], cx["mem_corti"])
    return W0, sig, U, s_abs, rows


# --------------------------------------------------------------------------------------------- periodi
def costruisci(cx, W0, s_abs, rows, H, Rfall, ripiego, h, giorni_spese):
    """Prezzi, funding e spese di ogni periodo di H ore dall'ora s. Il rendimento del periodo e' l'apertura dell'ora s+H sull'apertura
    dell'ora s (correzione della 276, anche per F5); dentro, le chiusure orarie, con l'ultima ora (C[H-1]) all'apertura dell'ora s+H."""
    from research.programma6 import cinquantaseiesima as cs
    S, simboli, costo = cx["S"], cx["simboli"], cx["costo"]
    pos, OP, CL, FH, t0 = cx["pos"], cx["OP"], cx["CL"], cx["FH"], cx["t0"]
    W = W0 * MM
    n = len(s_abs)
    nz_l, C_l, w_l, fc_l = [], [], [], []
    Rk = np.zeros((n, S))
    senza_cand = 0
    tot = 0
    base_f = t0 * 24
    oraH = np.arange(H)
    for k in range(n):
        nz = np.flatnonzero(W0[k])
        C = np.ones((H, len(nz)))
        rr = rows[k] + oraH
        for q, j in enumerate(nz):
            tot += 1
            i = pos.get(int(j))
            if i is None:
                if ripiego:
                    C[H - 1, q] = 1 + Rfall[k, j]
                senza_cand += 1
                continue
            o0 = OP[rows[k], i]
            cc = CL[rr, i]
            if not np.isfinite(o0) or not np.isfinite(cc).any():
                if ripiego:
                    C[H - 1, q] = 1 + Rfall[k, j]
                senza_cand += 1
                continue
            c = pd.Series(cc).ffill().fillna(o0).to_numpy()
            C[:, q] = c / o0
            o_next = OP[rows[k] + H, i]
            if np.isfinite(o_next):
                C[H - 1, q] = o_next / o0
        Rk[k, nz] = C[H - 1] - 1
        w = W[k, nz]
        fh = FH[s_abs[k] - base_f + oraH][:, nz] @ w
        nz_l.append(nz)
        C_l.append(C)
        w_l.append(w)
        fc_l.append(np.cumsum(fh))
    lordo = np.array([(C_l[k][H - 1] - 1) @ w_l[k] for k in range(n)])
    fund = np.array([fc_l[k][-1] for k in range(n)])
    cache_h = {}

    def ore_h(s):
        if s not in cache_h:
            b = cx["ore"](s)
            if len(b):
                b = b.copy()
                b.index = b.index - h
            cache_h[s] = b
        return cache_h[s]

    spese, n_tot, n_lim, n_senza = cs.spese_a_limite(W, Rk, giorni_spese, simboli, costo, ore_di=ore_h)
    ap = {}

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(S), W[k]])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([giorni_spese[k], giorni_spese[k]]), simboli, costo, ore_di=ore_h)
            ap[k] = float(s[1])
        return ap[k]

    return {"h": h, "n": n, "H": H, "day0": giorni_spese, "nz": nz_l, "C": C_l, "w": w_l, "fcum": fc_l, "sp_n": spese, "lordo": lordo, "fund": fund,
            "costo": costo, "apertura": apertura, "W": W0,
            "stat": {"monete_periodo_senza_candele": senza_cand, "su": tot, "ordini": [n_tot, n_lim, n_senza]}}


def periodi_G11(cx, h, ripiego=False):
    W0, sg, sig, Ud, s_abs, rows = pesi_G11(cx, h, ripiego)
    return costruisci(cx, W0, s_abs, rows, 24, cx["R0"], ripiego, h, cx["giorni"])


def periodi_F5(cx, h, ripiego=False):
    W0, sig, U, s_abs, rows = pesi_F5(cx, h, ripiego)
    return costruisci(cx, W0, s_abs, rows, 168, cx["R5"], ripiego, h, cx["lg"])


def simula_F5(P):
    """Come simula della 276 con periodi di 168 ore: serie per blocco di 24 ore dall'ora s; a uno stop si paga il funding vero fino a quell'ora;
    il giorno dello stop D = day0 + t // 24 e' relativo al periodo (come la 257) e la ripartenza e' il primo periodo con lunedi' >= lun_ok(D + 3)."""
    H, n, ND = 168, P["n"], 7
    day0, costo = P["day0"], P["costo"]
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n * ND)
    Xh = np.zeros(n * H)
    spese_tot = fund_tot = 0.0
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
        spseg = P["apertura"](k) if (piatto and k > 0) else P["sp_n"][k]
        piatto = False
        run_max = massimo
        capS = cap
        V = 1 + (C - 1) @ w - spseg
        spese_tot += spseg
        ev = None
        for t in range(H):
            v = capS * V[t]
            run_max = max(run_max, v)
            Xh[base + t] = v
            if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                ev = t
                break
        fine_t = (H - 1) if ev is None else ev
        for dd in range(fine_t // 24):
            E[k * ND + dd] = capS * (V[24 * dd + 23] - P["fcum"][k][24 * dd + 23])
        if ev is None:
            r = P["lordo"][k] - spseg - P["fund"][k]
            fund_tot += P["fund"][k]
            cap = capS * (1 + r)
            massimo = max(run_max, cap)
            E[k * ND + ND - 1] = cap
            continue
        chius = float((np.abs(w) * C[ev] * costo[nz]).sum())
        f = float(P["fcum"][k][ev])
        r = (V[ev] - 1) - f - chius
        spese_tot += chius
        fund_tot += f
        valore = capS * V[ev]
        cap = capS * (1 + r)
        E[k * ND + ev // 24:(k + 1) * ND] = cap
        Xh[base + ev + 1:base + H] = cap
        D = int(day0[k]) + ev // 24
        fuori_fino = int(np.searchsorted(day0, lun_ok(D + 3), side="left"))
        eventi.append({"giorno": D, "ora": int(ev % 24), "ora_nel_periodo": int(ev), "valore_conto": float(valore), "riparte_periodo": int(fuori_fino),
                       "conto_dopo": float(cap)})
    return {"E": E, "Xh": Xh, "spese_tot": spese_tot, "fund_tot": fund_tot, "eventi": eventi, "cap": cap}


# --------------------------------------------------------------------------------------------- salvataggi
def salva_serie(nome, giorni_serie, rg, E):
    from research.src import vault
    ds = pd.Series(rg, index=giorni_serie)
    vault.controlla_serie(ds, "giorni")
    pd.DataFrame({"giorno": giorni_serie, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(RIS / f"giorni_{nome}.csv.gz", index=False)


def salva_var(strat, nome, giorni_serie, m, rg, E, prove, cm, parametri, nd):
    salva_serie(f"{strat}_{nome}", giorni_serie, rg, E)
    (RIS / f"metriche_{strat}_{nome}.json").write_text(json.dumps(m, indent=1, default=conv))
    prove.registra(ID, f"{strat}_{nome}", parametri, SCALA, nd, m, "calcolata (criteri nella riga di chiusura)", note=f"{NOTE}; riga scritta subito dopo il calcolo",
                   seme=SEME, commit=cm)


# --------------------------------------------------------------------------------------------- controlli
def controlli(cx, prove, cm):
    """Parita' del segnale di G11 a h=0, e il controllo del motore (H0 con il ripiego) per G11 e F5. Restituisce True se tutto passa."""
    from research.programma6 import ventiquattresima as vq
    from research.programma7 import tredicesima as tre
    pan, giorni, nd = cx["pan"], cx["giorni"], cx["nd"]
    idx = cx["idx"]
    ok_tutto = True
    # ---- parita' del segnale di G11 a h=0 (monete senza candele dentro, sigma dal pannello per quelle)
    W0, sg, sig, Ud, s_abs, rows = pesi_G11(cx, 0, True)
    ref = tre.segnale_fresco(pan, idx, Ud)
    stim = pan["funding_stimato"].astype(bool)
    cs_ = np.vstack([np.zeros((1, stim.shape[1])), np.cumsum(stim.astype(np.int64), axis=0)])
    stim8 = (cs_[idx] - cs_[idx - 7]) > 0                       # giorno stimato nei 7 giorni prima
    stim8 |= stim[idx - 1]
    cel = Ud & np.isfinite(ref) & np.isfinite(sg) & ~stim8
    dseg = np.abs(sg - ref)
    mass = float(np.nanmax(np.where(cel, dseg, 0.0)))
    n_diverse = int(((dseg > 1e-12) & cel).sum())
    # la differenza su celle dove uno dei due e' NaN e l'altro no
    nan_div = int(((np.isfinite(ref) != np.isfinite(sg)) & Ud).sum())
    W11 = vq.pesi_banda(np.where(np.isfinite(cx["sig_g"]), ref, np.nan), Ud, cx["sig_g"])
    dw = np.abs(W0 - W11 * 1.0)
    cw = Ud
    n_w_div = int(((dw > 1e-9) & cw).sum())
    n_w = int(cw.sum())
    quota_w = 1 - n_w_div / max(1, n_w)
    par = {"segnale_G11_h0_differenza_massima_su_celle_senza_giorni_stimati": mass, "celle_segnale_diverse_oltre_1e-12": n_diverse, "celle_valutate": int(cel.sum()),
           "celle_con_NaN_diverso": nan_div, "pesi_G11_celle_diverse_oltre_1e-9": n_w_div, "pesi_G11_celle_universo": n_w, "pesi_G11_quota_uguali": quota_w}
    par["passa"] = bool(mass <= 1e-12 and quota_w >= 0.999)
    prove.registra(ID, "controllo_parita_segnale_G11_h0", {"controllo": "segnale di G11 a h=0 (monete senza candele dentro) contro tredicesima.segnale_fresco, 1e-12; pesi contro W11 della 257, 1e-9 sul 99,9% delle celle"},
                   SCALA, nd, par, "regge" if par["passa"] else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[parita' segnale G11 h=0] {par}")
    (RIS / "controllo_parita_segnale_G11.json").write_text(json.dumps(par, indent=1, default=conv))
    if not par["passa"]:
        log("PARITA' DEL SEGNALE DI G11 NON PASSA: mi fermo")
        return False
    # ---- controllo del motore: G11
    P = periodi_G11(cx, 0, ripiego=True)
    s = d276.simula(P)
    m, rg, wk = d276.metriche(s["E"], s["Xh"], s["spese_tot"], s["fund_tot"], giorni, len(s["eventi"]))
    base = pd.read_csv(REF / "base_G11.csv.gz")
    fin = float(base["capitale_fine_giorno"].iloc[-1])
    dif = abs(s["E"][-1] / fin - 1)
    fermi = [int(g) for g in giorni[rg == 0]]
    fermi_ref = [int(g) for g in base["giorno"].to_numpy()[base["rendimento"].to_numpy() == 0]]
    stop_g = [e["giorno"] for e in s["eventi"]]
    c11 = {"finale_mio": float(s["E"][-1]), "finale_base_G11": fin, "differenza_relativa": float(dif), "soglia": 0.02, "stop_miei": s["eventi"],
           "stop_giorno_atteso": STOP_G11, "giorni_fermi_miei": fermi, "giorni_fermi_base": fermi_ref, "stat": P["stat"], "metriche": m,
           "nota_ora_stop": "l'ora dello stop della 257 non e' salvata nei file: non si confronta"}
    c11["passa"] = bool(dif < 0.02 and stop_g == [STOP_G11] and fermi == fermi_ref)
    (RIS / "controllo_H0_ripiego_G11.json").write_text(json.dumps(c11, indent=1, default=conv))
    salva_serie("controllo_G11_H0_ripiego", giorni, rg, s["E"])
    prove.registra(ID, "controllo_H0_ripiego_G11", {"controllo": "G11 H0 con le monete senza candele a 1 ora (ripiego), contro base_G11 della 257: entro 2%, stop 19734, giorni fermi 19735-19736"},
                   SCALA, nd, c11, "passa" if c11["passa"] else "NON passa", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo G11 H0 ripiego] finale {s['E'][-1]:.4f} contro {fin:.4f} (diff {100 * dif:.2f}%), stop {stop_g}, fermi {fermi} -> {c11['passa']}")
    # ---- controllo del motore: F5
    P5 = periodi_F5(cx, 0, ripiego=True)
    s5 = simula_F5(P5)
    m5, rg5, wk5 = d276.metriche(s5["E"], s5["Xh"], s5["spese_tot"], s5["fund_tot"], cx["lg"][0] + np.arange(1456), len(s5["eventi"]))
    base5 = pd.read_csv(REF / "base_F5.csv.gz")
    fin5 = float(base5["capitale_fine_giorno"].iloc[-1])
    dif5 = abs(s5["E"][-1] / fin5 - 1)
    mio = [(e["giorno"], e["ora"]) for e in s5["eventi"]]
    c5 = {"finale_mio": float(s5["E"][-1]), "finale_base_F5": fin5, "differenza_relativa": float(dif5), "soglia": 0.02, "entro_0_5_per_cento": bool(dif5 < 0.005),
          "stop_miei": s5["eventi"], "stop_base_F5": STOP_F5, "stessi_giorni": [a[0] for a in mio] == [a[0] for a in STOP_F5], "stesse_ore": mio == STOP_F5,
          "stat": P5["stat"], "metriche": m5, "nota": "giorno dello stop relativo al periodo (day0 + t // 24), come la 257"}
    c5["passa"] = bool(dif5 < 0.02 and c5["stessi_giorni"] and c5["stesse_ore"])
    (RIS / "controllo_H0_ripiego_F5.json").write_text(json.dumps(c5, indent=1, default=conv))
    salva_serie("controllo_F5_H0_ripiego", cx["lg"][0] + np.arange(1456), rg5, s5["E"])
    prove.registra(ID, "controllo_H0_ripiego_F5", {"controllo": "F5 H0 con le monete senza candele a 1 ora (ripiego), contro base_F5 della 257: entro 2% (e 0,5% scritto accanto), stop negli stessi giorni e ore"},
                   SCALA, 1456, c5, "passa" if c5["passa"] else "NON passa", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo F5 H0 ripiego] finale {s5['E'][-1]:.4f} contro {fin5:.4f} (diff {100 * dif5:.2f}%, entro 0,5%: {dif5 < 0.005}), stop {mio} contro {STOP_F5} -> {c5['passa']}")
    return bool(c11["passa"] and c5["passa"])


# --------------------------------------------------------------------------------------------- calcolo delle 50 varianti
def calcola(cx, prove, cm, t_ini):
    giorni, nd = cx["giorni"], cx["nd"]
    errori = {}
    parts = {}
    for h in range(24):
        nome = f"H{h}"
        try:
            P = periodi_G11(cx, h)
            s = d276.simula(P)
            m, rg, w_ = d276.metriche(s["E"], s["Xh"], s["spese_tot"], s["fund_tot"], giorni, len(s["eventi"]))
            m["stat"], m["eventi_stop"] = P["stat"], s["eventi"]
            B, A = d276.valori_00(P, s, h)
            parts[h] = {"B": B, "A": A, "spese": s["spese_tot"], "fund": s["fund_tot"], "stop": len(s["eventi"])}
            salva_var("G11", nome, giorni, m, rg, s["E"], prove, cm, {"strategia": "G11", "ora_utc": h, "m": MM}, nd)
            log(f"[G11 {nome}] {time.time() - t_ini:.0f}s comp {m['rendimento_composto']:+.2f} sharpe {m['sharpe_365']:.2f} disc {m['discesa_con_chiusure_orarie']:.3f} stop {m['stop_scatti']}")
            del P, s
        except Exception as e:
            errori[f"G11_{nome}"] = repr(e)
            prove.registra(ID, f"G11_{nome}", {"strategia": "G11", "ora_utc": h}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE G11 {nome}: {e!r}")
    for nome, ore_p in (("T3", (0, 8, 16)), ("T6", (0, 4, 8, 12, 16, 20))):
        try:
            if any(h not in parts for h in ore_p):
                raise RuntimeError(f"parti mancanti: {[h for h in ore_p if h not in parts]}")
            Vm = np.mean([parts[h]["B"] for h in ore_p], axis=0)
            Xh = np.mean([parts[h]["A"] for h in ore_p], axis=0)
            sp = float(np.mean([parts[h]["spese"] for h in ore_p]))
            fu = float(np.mean([parts[h]["fund"] for h in ore_p]))
            stp = int(sum(parts[h]["stop"] for h in ore_p))
            m, rg, w_ = d276.metriche(Vm, Xh, sp, fu, giorni, stp)
            m["parti"] = list(ore_p)
            m["nota"] = "spese e funding = media delle parti; stop = somma degli scatti delle parti; valore alle 00:00"
            salva_var("G11", nome, giorni, m, rg, Vm, prove, cm, {"strategia": "G11", "parti_ore_utc": list(ore_p), "m": MM}, nd)
            log(f"[G11 {nome}] comp {m['rendimento_composto']:+.2f} sharpe {m['sharpe_365']:.2f} disc {m['discesa_con_chiusure_orarie']:.3f}")
        except Exception as e:
            errori[f"G11_{nome}"] = repr(e)
            prove.registra(ID, f"G11_{nome}", {"strategia": "G11", "parti_ore_utc": list(ore_p)}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE G11 {nome}: {e!r}")
    gs5 = cx["lg"][0] + np.arange(1456)
    for h in range(24):
        nome = f"H{h}"
        try:
            P = periodi_F5(cx, h)
            s = simula_F5(P)
            m, rg, w_ = d276.metriche(s["E"], s["Xh"], s["spese_tot"], s["fund_tot"], gs5, len(s["eventi"]))
            m["stat"], m["eventi_stop"] = P["stat"], s["eventi"]
            m["nota"] = "il giorno dello stop e' relativo al periodo (lunedi' + t // 24)"
            salva_var("F5", nome, gs5, m, rg, s["E"], prove, cm, {"strategia": "F5", "ora_utc": h, "m": MM, "periodo_ore": 168}, 1456)
            log(f"[F5 {nome}] {time.time() - t_ini:.0f}s comp {m['rendimento_composto']:+.2f} sharpe {m['sharpe_365']:.2f} disc {m['discesa_con_chiusure_orarie']:.3f} stop {m['stop_scatti']}")
            del P, s
        except Exception as e:
            errori[f"F5_{nome}"] = repr(e)
            prove.registra(ID, f"F5_{nome}", {"strategia": "F5", "ora_utc": h}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE F5 {nome}: {e!r}")
    (RIS / "errori.json").write_text(json.dumps(errori, indent=1))
    return errori


# --------------------------------------------------------------------------------------------- chiusura: esame, criteri, rapporto
def chiusura(prove, cm):
    from research.programma6 import asticella as ast, terza as te
    nomi = {"G11": [f"H{h}" for h in range(24)] + ["T3", "T6"], "F5": [f"H{h}" for h in range(24)]}
    ris, wk, rgs = {}, {}, {}
    for strat, lst in nomi.items():
        for nome in lst:
            f = RIS / f"metriche_{strat}_{nome}.json"
            if not f.exists():
                continue
            m = json.loads(f.read_text())
            m["per_anno_composto"] = {int(a): v for a, v in m["per_anno_composto"].items()}
            g = pd.read_csv(RIS / f"giorni_{strat}_{nome}.csv.gz")
            E = g["capitale_fine_giorno"].to_numpy()
            Eall = np.concatenate([[1.0], E])
            w = Eall[7::7] / Eall[:-7:7] - 1
            ris[(strat, nome)], wk[(strat, nome)] = m, w
    nuove, cand = {}, {}
    gio0 = int(pd.read_csv(RIS / "giorni_G11_H0.csv.gz")["giorno"].iloc[0])
    for (strat, nome), w in wk.items():
        n_ = f"279 {strat} {nome}"
        lun = (gio0 + 7 * np.arange(len(w))).astype(np.int64)
        nuove[n_] = pd.Series(w, index=lun)
        cand[n_] = {**te.numeri_settimana(nuove[n_]), "annuo": ris[(strat, nome)]["rendimento_composto"], "per_anno": ris[(strat, nome)]["per_anno_composto"]}
    try:
        ex = ast.esame(nuove, cand)
        (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
        conto_f = {k: ex[k] for k in ex if k in ("N", "famiglie")}
        log(f"[esame] conto {str(conto_f)[:200]}")
    except Exception as e:
        ex, conto_f = None, {"errore": repr(e)}
        log(f"ERRORE esame: {e!r}")
    tab = {}
    for strat in nomi:
        h0 = ris.get((strat, "H0"))
        for nome in nomi[strat]:
            if (strat, nome) not in ris:
                continue
            r = ris[(strat, nome)]
            riga = {"strategia": strat, "variante": nome, "composto": r["rendimento_composto"], "sharpe": r["sharpe_365"], "discesa_orarie": r["discesa_con_chiusure_orarie"],
                    "per_anno": r["per_anno_composto"], "spese_annue_punti": r["spese_annue_punti"], "funding_incassato_annuo_punti": r["funding_incassato_annuo_punti"],
                    "stop": r["stop_scatti"]}
            if h0 is not None and nome != "H0":
                diff = wk[(strat, nome)] - wk[(strat, "H0")]
                t_, ne = d276.tdiff(diff, ast)
                riga |= {"diff_media_settimana": float(diff.mean()), "diff_t": t_, "settimane_efficaci": ne}
            if ex is not None:
                iv = ex["candidate"][f"279 {strat} {nome}"]["in_vigore"]
                riga |= {"esame_esito": iv["esito"], "esame_t": iv["t"], "esame_probabilita": iv["probabilita"]}
            tab[(strat, nome)] = riga
        if h0 is None:
            continue
        for h in range(1, 24):
            nome = f"H{h}"
            if (strat, nome) not in tab:
                continue
            r = tab[(strat, nome)]
            anni_meglio = sum(r["per_anno"][a] > h0["per_anno_composto"][a] for a in h0["per_anno_composto"])
            p1 = bool(r["composto"] > h0["rendimento_composto"] and anni_meglio >= 3)
            p2 = bool(r["diff_media_settimana"] > 0 and r["diff_t"] >= 3)
            vic = [x for x in (h - 1, h + 1) if 1 <= x <= 23]
            p3 = bool(any((strat, f"H{x}") in tab and tab[(strat, f"H{x}")]["diff_media_settimana"] > 0 and tab[(strat, f"H{x}")]["diff_t"] >= 2 for x in vic))
            p4 = bool(ex is not None and r.get("esame_esito") == "PROMETTENTE" and all(v > 0 for v in r["per_anno"].values()))
            r |= {"p1_rendimento_e_anni": p1, "anni_meglio_di_H0": int(anni_meglio), "p2_t_almeno_3": p2, "p3_vicina_con_t_2": p3, "p4_esame_e_anni": p4,
                  "esito": "passa" if (p1 and p2 and p3 and p4) else "non passa"}
        if strat == "G11":
            for nome in ("T3", "T6"):
                if (strat, nome) not in tab:
                    continue
                r = tab[(strat, nome)]
                c1 = bool(r["sharpe"] > h0["sharpe_365"])
                c2 = bool(r["discesa_orarie"] >= h0["discesa_con_chiusure_orarie"] - 1e-12)
                c3 = bool(r["composto"] >= 0.95 * h0["rendimento_composto"])
                c4 = bool(ex is not None and r.get("esame_esito") == "PROMETTENTE" and all(v > 0 for v in r["per_anno"].values()))
                r |= {"c1_sharpe_piu_alto": c1, "c2_discesa_non_piu_profonda": c2, "c3_composto_95": c3, "c4_esame_e_anni": c4,
                      "esito": "passa" if (c1 and c2 and c3 and c4) else "non passa"}
    for (strat, nome), r in tab.items():
        prove.registra(ID, f"{strat}_{nome}", {"strategia": strat, "variante": nome, "riga": "chiusura con criteri ed esame"}, SCALA, 1456 if strat == "F5" else 1456,
                       r, r.get("esito", "base di confronto"), note=f"{NOTE}; riga di chiusura con criteri ed esame ({len(nuove)} serie nel conto)", seme=SEME, commit=cm)
    (RIS / "tabella_varianti.json").write_text(json.dumps({"tabella": {f"{a}_{b}": v for (a, b), v in tab.items()}, "conto_famiglie": conto_f}, indent=1, default=conv))
    scrivi_rapporto(tab, conto_f)
    return tab, conto_f


def scrivi_rapporto(tab, conto_f):
    """Le tabelle del rapporto (curve delle 24 ore, T3 e T6, per anno) in `risultati_duecentosettantanovesima/tabelle.md`; la sessione le copia nel rapporto."""
    righe = []
    for strat in ("G11", "F5"):
        righe += [f"### {strat}: la curva delle 24 ore", "", "| Ora | Composto | Sharpe | Discesa | 2021 | 2022 | 2023 | 2024 | Spese/anno | Funding/anno | Stop | Diff sett. | t | Punti 1-4 | Esito |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for nome in [f"H{h}" for h in range(24)] + (["T3", "T6"] if strat == "G11" else []):
            r = tab.get((strat, nome))
            if r is None:
                righe.append(f"| {nome} | ERRORE |")
                continue
            pa = r["per_anno"]
            pt = "".join("S" if r.get(k) else "n" for k in ("p1_rendimento_e_anni", "p2_t_almeno_3", "p3_vicina_con_t_2", "p4_esame_e_anni")) if "p1_rendimento_e_anni" in r else (
                " ".join(f"{k[:2]}={'S' if r[k] else 'n'}" for k in ("c1_sharpe_piu_alto", "c2_discesa_non_piu_profonda", "c3_composto_95", "c4_esame_e_anni")) if "c1_sharpe_piu_alto" in r else "-")
            righe.append(f"| {nome} | {r['composto']:+.2f} | {r['sharpe']:.2f} | {100 * r['discesa_orarie']:.1f}% | " + " | ".join(f"{100 * pa.get(a, float('nan')):+.0f}%" for a in (2021, 2022, 2023, 2024)) +
                         f" | {r['spese_annue_punti']:.3f} | {r['funding_incassato_annuo_punti']:.3f} | {r['stop']} | " +
                         (f"{r['diff_media_settimana']:+.5f} | {r['diff_t']:+.2f}" if "diff_t" in r else "- | -") + f" | {pt} | {r.get('esito', 'base')} |")
        righe.append("")
    righe.append(f"Conto delle famiglie dell'esame: {conto_f}")
    (RIS / "tabelle.md").write_text("\n".join(righe) + "\n")


# --------------------------------------------------------------------------------------------- principale
def main() -> int:
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    t_ini = time.time()
    cm = commit()
    if "--solo-chiusura" in sys.argv:
        chiusura(prove, cm)
        return 0
    try:
        cx = estendi(d276.contesto())
    except Exception as e:
        prove.registra(ID, "controllo_dati", {"controllo": "regolamenti ora per ora, parita' col pannello"}, SCALA, 0, {"errore": repr(e)}, "NON regge",
                       note="controllo, non variante", seme=SEME, commit=cm)
        log(f"CONTROLLO DEI DATI NON PASSA: {e!r}")
        return 1
    log(f"[pronto] {time.time() - t_ini:.0f}s parita' regolamenti {cx['info_f']}")
    prove.registra(ID, "controllo_parita_regolamenti", {"controllo": "somma delle 24 ore del giorno = funding del pannello sui giorni non stimati, entro 1e-12"},
                   SCALA, cx["T"], cx["info_f"], "regge", note=f"controllo, non variante; {len(cx['senza_ore'])} colonne senza candele a 1 ora", seme=SEME, commit=cm)
    if not controlli(cx, prove, cm):
        log("CONTROLLO DEL MOTORE (O PARITA') NON PASSA: mi fermo")
        return 1
    if "--solo-controllo" in sys.argv:
        return 0
    errori = calcola(cx, prove, cm, t_ini)
    chiusura(prove, cm)
    log(f"FINITA {time.time() - t_ini:.0f}s; errori {list(errori)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
