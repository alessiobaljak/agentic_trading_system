"""Prova 275 (DUECENTOSETTANTACINQUESIMA.md, regole 7a0b59c): la tendenza di ogni moneta per confermare gli acquisti e le vendite di G1.
G1 al 300% (m = 1,5) con lo stop del conto vero, motore orario copiato dalla prova 257 (duecentocinquantasettesima.py, che non si tocca):
si tengono contesto, rapporti_giorno, periodi_G, simula (con regola=None), metriche; si tolgono F5 e le regole di uscita nel main.
Aggiunta al contesto: Ud, sig, idx (servono ai pesi con la tendenza).  Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettantacinquesima
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantacinquesima"
ID = "duecentosettantacinquesima"
SEME = 0
MM = 1.5                                  # 300%
MARGINE = 0.01
SOGLIA_STOP = 0.65
SOGLIE = {"A": 0.05, "B": 0.03, "C": 0.07}
D_MIN, D_SCARTO = 0.03, 0.02
GIORNO_FINE = 20087                       # escluso: si arriva a domenica 29 dicembre 2024 (20086)
lun_ok = lambda x: x + ((-(x + 3)) % 7)   # primo lunedi' >= x, x = giorno dall'epoca


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def contesto():
    from research.programma6 import cinquantaseiesima as cs, esecuzione as es, ottava as ot, seconda as sc, sesta as se, terza as te
    from research.programma6 import ventiquattresima as vq
    from research.programma7 import prima as pr, tredicesima as tre
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    # --- giornaliere (G1, G11)
    giorni = np.arange(se.INIZIO, GIORNO_FINE, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W1 = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    W11 = vq.pesi_banda(np.where(np.isfinite(sig), tre.segnale_fresco(pan, idx, Ud), np.nan), Ud, sig)
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    # --- settimanali (F5), stesse scelte della 174
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig_s), -S7, np.nan), ps["U"], sig_s)
    ctx5 = {"W5": W5, "R": ps["R"], "F": ps["F"], "simboli": simboli, "costo": costo, "lunedi": ps["lunedi"], "ore": ore}
    return {"Ud": Ud, "sig": sig, "idx": idx, "pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "giorni": giorni, "W": {"G1": W1, "G11": W11}, "R": R, "F": F,
            "ctx5": ctx5, "W5": W5}


def rapporti_giorno(W, giorni, R0, ore, simboli):
    """Per ogni giorno (nz, C) con C di forma (24, k): chiusure orarie / apertura dell'ora 0 (come la 158)."""
    nd = len(giorni)
    g0 = int(giorni[0])
    oraidx = np.arange(g0 * 24, (g0 + nd) * 24, dtype=np.int64)
    OHLC = {}
    for j in np.flatnonzero((W != 0).any(axis=0)):
        b = ore(simboli[j])
        OHLC[j] = None if b.empty else b[["open", "close"]].reindex(oraidx).to_numpy(float).reshape(nd, 24, 2)
    G = []
    senza = 0
    tot = 0
    for k in range(nd):
        nz = np.flatnonzero(W[k])
        C = np.ones((24, len(nz)))
        for q, j in enumerate(nz):
            a = OHLC.get(j)
            tot += 1
            o0 = np.nan if a is None else a[k, 0, 0]
            if a is None or not np.isfinite(o0) or not np.isfinite(a[k, :, 1]).any():
                C[23, q] = 1 + R0[k, j]
                senza += 1
                continue
            c = pd.Series(a[k, :, 1]).ffill().fillna(o0).to_numpy()
            C[:, q] = c / o0
        G.append((nz, C))
    return G, {"monete_giorno_senza_candele": senza, "su": tot}


def periodi_G(cx, nome):
    """Il motore orario per G1 o G11: periodo = giorno."""
    from research.programma6 import cinquantaseiesima as cs, terza as te
    W = cx["W"][nome] * MM
    giorni, R, F, simboli, costo, ore = cx["giorni"], cx["R"], cx["F"], cx["simboli"], cx["costo"], cx["ore"]
    d = te.conto(W, R, F, costo)
    spese, n_tot, n_lim, n_senza = cs.spese_a_limite(W, R, giorni, simboli, costo, ore_di=ore)
    G, st = rapporti_giorno(cx["W"][nome], giorni, np.nan_to_num(R), ore, simboli)
    ap = {}

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(W.shape[1]), W[k]])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([giorni[k], giorni[k]]), simboli, costo, ore_di=ore)
            ap[k] = float(s[1])
        return ap[k]

    return {"nome": nome, "H": 24, "n": len(giorni), "day0": giorni.astype(np.int64), "nz": [g[0] for g in G], "C": [g[1] for g in G],
            "w": [W[k, G[k][0]] for k in range(len(giorni))], "sp_n": spese, "lordo": d["lordo"].to_numpy(), "fund": d["funding"].to_numpy(),
            "costo": costo, "apertura": apertura, "stat": st | {"ordini": [n_tot, n_lim, n_senza]}}



def simula(P, regola=None, stop=True, restart="giusto", analisi=False):
    """regola: None, 'A', 'B', 'C', 'D' o 'T' (tetto impossibile, non e' una variante)."""
    H, n, ND = P["H"], P["n"], P["H"] // 24
    day0, costo = P["day0"], P["costo"]
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n * ND)
    Xh = np.zeros(n * H)
    spese_tot = 0.0
    eventi, chiusure, righe_an = [], [], []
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
        start, capS = 0, cap
        Xh[base:base + H] = np.nan
        periodo_chiuso = False
        while start < H:
            Crel = C if start == 0 else C[start:] / C[start - 1]
            V = 1 + (Crel - 1) @ w - spseg
            spese_tot += spseg
            ev = None
            mx = -np.inf
            target = -1
            gg = None
            V0 = 1 - spseg
            for t in range(start, H):
                j = t - start
                hd, dd = t % 24, t // 24
                if hd == 0:
                    mx = -np.inf
                    V0 = (1 - spseg) if t == start else V[j - 1]
                    if regola == "T" or analisi:
                        gg = V[j:j + 24] / V0 - 1
                        if regola == "T":
                            hb = int(np.argmax(gg))
                            target = hb if hb <= 22 else -1
                v = capS * V[j]
                run_max = max(run_max, v)
                Xh[base + t] = v
                if stop and v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                    ev = ("stop", t)
                    break
                if hd <= 22 and regola:
                    g = V[j] / V0 - 1
                    if regola in SOGLIE:
                        if g >= SOGLIE[regola]:
                            ev = ("soglia", t)
                    elif regola == "D":
                        if mx >= D_MIN and g <= mx - D_SCARTO:
                            ev = ("soglia", t)
                        else:
                            mx = max(mx, g)
                    elif regola == "T":
                        if hd == target:
                            ev = ("soglia", t)
                    if ev:
                        break
                if analisi and hd == 23:
                    righe_an.append({"giorno": int(day0[k]) + dd, "capitale_00": float(capS * V0), "massimo_0_23": float(gg.max()),
                                     "massimo_0_22": float(gg[:23].max()), "minimo_0_23": float(gg.min()), "ora_massimo": int(np.argmax(gg)),
                                     "fine_giorno": float(gg[23])})
            # giorni interi prima dell'evento / della fine
            fine_t = (H - 1) if ev is None else ev[1]
            for dday in range(start // 24, fine_t // 24):
                E[k * ND + dday] = capS * (V[24 * dday + 23 - start] - P["fund"][k] * (24 * dday + 24 - start) / H)
            if ev is None:
                if start == 0:
                    r = P["lordo"][k] - spseg - P["fund"][k]
                else:
                    r = (V[-1] - 1) - P["fund"][k] * (H - start) / H
                cap = capS * (1 + r)
                massimo = max(run_max, cap)
                E[k * ND + ND - 1] = cap
                break
            t = ev[1]
            j = t - start
            chius = float((np.abs(w) * Crel[j] * costo[nz]).sum())
            f = P["fund"][k] * (j + 1) / H
            r = (V[j] - 1) - f - chius
            spese_tot += chius
            valore = capS * V[j]
            cap = capS * (1 + r)
            E[k * ND + t // 24:(k + 1) * ND] = cap
            Xh[base + t + 1:base + H] = cap
            if ev[0] == "stop":
                D = int(day0[k]) + t // 24
                if restart == "158":
                    fuori_fino = lun_ok(k + 3)
                else:
                    fuori_fino = int(np.searchsorted(day0, lun_ok(D + 3), side="left"))
                eventi.append({"giorno": int(day0[k]) + t // 24, "ora": t % 24, "valore_conto": float(valore), "riparte_periodo": int(fuori_fino),
                               "conto_dopo": float(cap)})
                periodo_chiuso = True
                break
            chiusure.append({"giorno": int(day0[k]) + t // 24, "ora": t % 24, "guadagno": float(V[j] / ((1 - spseg) if (t // 24) * 24 == start else V[(t // 24) * 24 - 1 - start]) - 1)})
            nuovo = (t // 24 + 1) * 24
            if nuovo < H:
                start, capS, spseg = nuovo, cap, P["apertura"](k)
                continue
            massimo = max(run_max, cap)
            piatto = True
            break
    eq = E
    return {"E": eq, "Xh": np.where(np.isnan(Xh), 0, Xh), "spese_tot": spese_tot, "eventi": eventi, "chiusure": chiusure, "analisi": righe_an,
            "cap": cap}


def metriche(s, giorni_serie, giorni_totali):
    E = s["E"]
    nd = len(E)
    Eall = np.concatenate([[1.0], E])
    rg = E / Eall[:-1] - 1
    anno = pd.to_datetime(giorni_serie * 86400, unit="s").year.to_numpy()
    sd = rg.std(ddof=1)
    sharpe = float(rg.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0
    X = np.concatenate([[1.0], s["Xh"]])
    dd_ora = float((X / np.maximum.accumulate(X) - 1).min())
    dd_g = float((Eall / np.maximum.accumulate(Eall) - 1).min())
    per_anno = {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in sorted(set(anno))}
    wk = Eall[7::7] / Eall[:-7:7] - 1 if nd % 7 == 0 else None
    return {"rendimento_composto": float(E[-1] - 1), "equity_finale": float(E[-1]), "sharpe_365": sharpe, "discesa_con_chiusure_orarie": dd_ora,
            "discesa_fine_giorno": dd_g, "per_anno_composto": per_anno, "giorni": nd, "giorni_fermi": int((rg == 0).sum()),
            "costo_medio_giorno_punti": float(s["spese_tot"] / nd), "costo_annuo_punti": float(s["spese_tot"] / nd * 365),
            "chiusure_soglia": len(s["chiusure"]), "stop_scatti": len(s["eventi"]), "giorno_peggiore": float(rg.min())}, rg, wk




# =====================================================================================================================================
# Parte nuova della prova 275 (le tendenze, i tre modi, i pesi, le misure)
# =====================================================================================================================================
TEND = ("T1", "T2", "T3", "T4")
MODI = ("e", "s", "m")
MIN_LATO = 5
BASE257 = QUI / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz"


def tendenze(pan, idx):
    """Per ogni tendenza una matrice (giorni, monete) di segni: +1 su, -1 giu', 0 = d'accordo con tutto (non calcolabile o segno 0).
    Solo righe del pannello prima del giorno k (C[i-1] e prima)."""
    C = np.asarray(pan["close"], float)
    df = pd.DataFrame(C)
    p1 = C[idx - 1]
    out = {}
    m20 = df.rolling(20, min_periods=20).mean().to_numpy()[idx - 1]       # media(C[i-20..i-1])
    m50 = df.rolling(50, min_periods=50).mean().to_numpy()[idx - 1]
    out["T1"] = p1 - m20
    out["T3"] = p1 - m50
    with np.errstate(divide="ignore", invalid="ignore"):
        c8, c2 = C[idx - 8], C[idx - 2]
        out["T2"] = np.where(c8 > 0, p1 / c8 - 1, np.nan)
        out["T4"] = np.where(c2 > 0, p1 / c2 - 1, np.nan)
    return {k: np.nan_to_num(np.sign(v), nan=0.0).astype(np.int8) for k, v in out.items()}


def pesi_e(ct, U, sig, tend):
    """Come ventiquattresima.pesi_banda, ma nelle entrate si tiene conto della tendenza (tendenza None = G1 puro). Se il lato ha meno di 5
    monete nello stato (con le entrate filtrate), quel giorno le entrate di quel lato non si filtrano. Restituisce (pesi, spento5 per lato)."""
    from research.programma6 import terza as te, ventiquattresima as vq
    Wd, S = ct.shape
    out = np.zeros((Wd, S))
    spento = np.zeros((Wd, 2), dtype=np.int32)       # giorni-lato in cui il filtro avrebbe agito e la regola dei 5 lo ha spento
    lunghi, corti = set(), set()
    for k in range(Wd):
        idx = np.flatnonzero(U[k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < te.MIN_MONETE:
            lunghi, corti = set(), set()
            continue
        pr = pd.Series(ct[k, idx]).rank(pct=True).to_numpy()
        rango = dict(zip(idx.tolist(), pr))
        resta_l = {j for j in lunghi if rango.get(j, 0) >= 1 - vq.RESTA}
        resta_c = {j for j in corti if rango.get(j, 1) <= vq.RESTA}
        ent_l = {j for j, p in rango.items() if p > 1 - vq.ENTRA}
        ent_c = {j for j, p in rango.items() if p <= vq.ENTRA}
        if tend is not None:
            fl = {j for j in ent_l if tend[k, j] >= 0}
            fc = {j for j in ent_c if tend[k, j] <= 0}
            nl, nc = resta_l | fl, resta_c | fc
            if len(nl) < MIN_LATO:
                if fl != ent_l:
                    spento[k, 0] = 1
                nl = resta_l | ent_l
            if len(nc) < MIN_LATO:
                if fc != ent_c:
                    spento[k, 1] = 1
                nc = resta_c | ent_c
            lunghi, corti = nl, nc
        else:
            lunghi, corti = resta_l | ent_l, resta_c | ent_c
        for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
            if lato:
                inv = 1.0 / sig[k, lato]
                out[k, lato] = segno * inv / inv.sum()
    return out, spento


def pesi_sm(W1, sig, tend, modo):
    """Modi s e m: lo stato e' quello di G1 puro (W1); il filtro tocca solo i pesi del giorno."""
    nd = W1.shape[0]
    out = W1.copy()
    stat = {"tolte": np.zeros((nd, 2)), "dimezzate": np.zeros((nd, 2)), "spento5": np.zeros((nd, 2), dtype=np.int32)}
    for lato, (L, contro_se) in enumerate(((W1 > 0, tend < 0), (W1 < 0, tend > 0))):
        contro = L & contro_se
        accordo = L & ~contro_se
        nacc = accordo.sum(axis=1)
        ncontro = contro.sum(axis=1)
        applica = (nacc >= MIN_LATO) & (ncontro > 0)
        stat["spento5"][:, lato] = ((nacc < MIN_LATO) & (ncontro > 0)).astype(np.int32)
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = np.where(L, 1.0 / sig, 0.0)
        f = np.where(accordo, 1.0, 0.0) if modo == "s" else np.where(accordo, 1.0, np.where(contro, 0.5, 0.0))
        num = inv * f
        den = num.sum(axis=1, keepdims=True)
        segno = 1.0 if lato == 0 else -1.0
        with np.errstate(divide="ignore", invalid="ignore"):
            nuovo = segno * num / den
        for k in np.flatnonzero(applica):
            out[k, L[k]] = nuovo[k, L[k]]
        stat["tolte" if modo == "s" else "dimezzate"][:, lato] = np.where(applica, ncontro, 0)
    return out, stat


def conta_tolte(W1, Wv):
    return np.stack([((W1 > 0) & (Wv == 0)).sum(axis=1), ((W1 < 0) & (Wv == 0)).sum(axis=1)], axis=1).astype(float)


def main() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.src import prove, vault
    import datetime as dt
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda x: print(x, flush=True)
    cx = contesto()
    pan, idx, Ud, sig, giorni = cx["pan"], cx["idx"], cx["Ud"], cx["sig"], cx["giorni"]
    nd = len(giorni)
    assert nd == 1456 and giorni[0] == se.INIZIO and giorni[-1] == 20086, (nd, giorni[0], giorni[-1])
    W1 = cx["W"]["G1"]
    ct = np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan)
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    R0 = np.nan_to_num(cx["R"])
    tend = tendenze(pan, idx)
    # controllo della parte nuova: il motore degli stati senza filtro ridà W1 esatto
    We0, _ = pesi_e(ct, Ud, sig, None)
    assert np.array_equal(We0, W1), "pesi_e senza filtro non ridà G1"
    log(f"[pronto] {time.time() - t0:.0f}s")

    # ------------------------------------------------ base senza filtro e controllo contro base_G1 della 257
    Pb = periodi_G(cx, "G1")
    sb = simula(Pb, None, True, "giusto")
    mb, rgb, wkb = metriche(sb, giorni, None)
    rif = pd.read_csv(BASE257)
    assert (rif["giorno"].to_numpy() == giorni).all()
    dif_fin = float(abs(sb["E"][-1] / rif["capitale_fine_giorno"].to_numpy()[-1] - 1))
    dif_max = float(np.abs(sb["E"] / rif["capitale_fine_giorno"].to_numpy() - 1).max())
    stop_miei = sorted(int(e["giorno"]) for e in sb["eventi"])
    stop_rif = sorted(int(g) for g in giorni[rif["rendimento"].to_numpy() == 0][:0])
    controllo = {"finale_mio": float(sb["E"][-1]), "finale_257": float(rif["capitale_fine_giorno"].to_numpy()[-1]), "differenza_finale": dif_fin,
                 "differenza_massima_giornaliera": dif_max, "stop_miei": sb["eventi"], "regge": bool(dif_fin < 1e-3)}
    (RIS / "controlli.json").write_text(json.dumps(controllo, indent=1, default=conv))
    prove.registra(ID, "controllo_base_G1_contro_257", {"controllo": "G1 300% con stop, ripartenza giusta, contro base_G1.csv.gz della 257", "soglia": 0.001},
                   "giornaliera con candele a 1 ora", nd, controllo, "regge" if controllo["regge"] else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo base] finale {sb['E'][-1]:.4f} contro {controllo['finale_257']:.4f}, differenza {dif_fin:.2e} (massima {dif_max:.2e}) stop {[(e['giorno'], e['ora']) for e in sb['eventi']]}")
    if not controllo["regge"]:
        log("CONTROLLO DELLA BASE NON PASSA: mi fermo")
        return 1
    pd.DataFrame({"giorno": giorni, "rendimento": rgb, "capitale_fine_giorno": sb["E"]}).to_csv(RIS / "base_G1_275.csv.gz", index=False)
    prove.registra(ID, "G1_senza_filtro", {"strategia": "G1", "m": MM, "stop": 0.35, "restart": "giusto", "periodo": "2021-01-04..2024-12-29"},
                   "giornaliera con candele a 1 ora", nd, mb, "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)

    # ------------------------------------------------ le 12 varianti: simulazione sull'intero 2021-2024 (corsa continua)
    var = {}
    errori = {}
    for tn in TEND:
        for modo in MODI:
            nome = f"{tn}_{modo}"
            parm = {"tendenza": tn, "modo": modo, "m": MM, "stop": 0.35, "restart": "giusto", "min_lato": MIN_LATO, "periodo": "2021-01-04..2024-12-29"}
            try:
                if modo == "e":
                    Wv, spe = pesi_e(ct, Ud, sig, tend[tn])
                    tol = conta_tolte(W1, Wv)
                    st = {"tolte": tol, "dimezzate": np.zeros((nd, 2)), "spento5": spe}
                else:
                    Wv, st = pesi_sm(W1, sig, tend[tn], modo)
                    if modo == "m":
                        st["tolte"] = conta_tolte(W1, Wv)
                cxv = {**cx, "W": {"X": Wv}}
                s = simula(periodi_G(cxv, "X"), None, True, "giusto")
                mv, rg, wk = metriche(s, giorni, None)
                var[nome] = {"s": s, "m": mv, "rg": rg, "wk": wk, "st": st, "parm": parm, "tn": tn, "modo": modo}
                pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{nome}.csv.gz", index=False)
                vault.controlla_serie(pd.Series(rg, index=giorni), "giorni")
                log(f"[{nome}] {time.time() - t0:.0f}s finale {s['E'][-1]:.3f}")
            except Exception as e:
                errori[nome] = repr(e)
                prove.registra(ID, nome, parm, "giornaliera con candele a 1 ora", 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                log(f"ERRORE {nome}: {e!r}")

    # ------------------------------------------------ la scelta sul 2021 (scritta prima del resto)
    m21 = anno == 2021
    def comp21(rg): return float(np.prod(1 + rg[m21]) - 1)
    def tolte21(st): return float(st["tolte"][m21].sum(axis=1).mean() + 0.5 * st["dimezzate"][m21].sum(axis=1).mean())
    ordine = [f"{t}_{m}" for t in TEND for m in MODI]
    c21 = {n: comp21(v["rg"]) for n, v in var.items()}
    if not c21:
        log("nessuna variante calcolata")
        return 1
    migliore = max(c21.values())
    parita = [n for n in ordine if n in c21 and migliore - c21[n] < 0.001]
    scelta = sorted(parita, key=lambda n: (round(tolte21(var[n]["st"]), 12), ordine.index(n)))[0]
    g1_21 = comp21(rgb)
    sc_txt = {"scelta": scelta, "rendimento_2021": c21[scelta], "G1_2021": g1_21, "in_parita": parita, "rendimenti_2021": c21,
              "monete_tolte_2021_somma_lati": {n: tolte21(var[n]["st"]) for n in var}}
    (RIS / "scelta_2021.json").write_text(json.dumps(sc_txt, indent=1, default=conv))
    log(f"SCELTA SUL 2021: {scelta} (2021 {c21[scelta]:+.3f}; G1 {g1_21:+.3f}; in parita {parita})")

    # ------------------------------------------------ il resto: 2022-2024, esame, tolte, perdite
    i21 = int(np.flatnonzero(m21)[-1])
    m2224 = anno >= 2022
    g0 = int(giorni[0])
    lun_s = (g0 + 7 * np.arange(nd // 7)).astype(np.int64)
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days
    def sh(rg): return float(rg.mean() / rg.std(ddof=1) * math.sqrt(365))
    def anni(E): return {int(a): float(E[anno == a][-1] / (E[anno == a - 1][-1] if a > 2021 else 1.0) - 1) for a in sorted(set(anno))}
    base22 = {"comp": float(sb["E"][-1] / sb["E"][i21] - 1), "sharpe": sh(rgb[m2224]), "perdite": float(rgb[m2224 & (rgb < 0)].sum()),
              "giorni_perdita": int((rgb[m2224] < 0).sum()), "disc": mb["discesa_con_chiusure_orarie"], "per_anno": mb["per_anno_composto"]}
    def tdiff(d):
        n_eff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        sd = d.std(ddof=1)
        return float(d.mean()), (float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0), float(n_eff)
    nuove, tab = {}, []
    for n in ordine:
        if n not in var:
            continue
        v = var[n]
        nuove[f"{n}_275"] = pd.Series(v["wk"], index=lun_s)
        r = v["m"]
        c22 = float(v["s"]["E"][-1] / v["s"]["E"][i21] - 1)
        pa = r["per_anno_composto"]
        pb = base22["per_anno"]
        diff = v["wk"] - wkb
        d_all, d22 = tdiff(diff), tdiff(diff[sett22])
        riga = {"variante": n, "comp_2021_2024": r["rendimento_composto"], "comp_2022_2024": c22, "per_anno": pa, "sharpe_2022_2024": sh(v["rg"][m2224]),
                "sharpe_2021_2024": r["sharpe_365"], "perdite_2022_2024": float(v["rg"][m2224 & (v["rg"] < 0)].sum()),
                "giorni_perdita_2022_2024": int((v["rg"][m2224] < 0).sum()), "discesa_orarie_2021_2024": r["discesa_con_chiusure_orarie"],
                "costo_annuo_punti": r["costo_annuo_punti"], "costo_medio_giorno_punti": r["costo_medio_giorno_punti"], "stop": r["stop_scatti"],
                "tolte_media_comprati": float(v["st"]["tolte"][:, 0].mean()), "tolte_media_venduti": float(v["st"]["tolte"][:, 1].mean()),
                "dimezzate_media_comprati": float(v["st"]["dimezzate"][:, 0].mean()), "dimezzate_media_venduti": float(v["st"]["dimezzate"][:, 1].mean()),
                "giorni_lato_spenti_dai_5_comprati": int(v["st"]["spento5"][:, 0].sum()), "giorni_lato_spenti_dai_5_venduti": int(v["st"]["spento5"][:, 1].sum()),
                "tolte_2021_somma_lati": tolte21(v["st"]), "comp_2021": c21[n],
                "diff_settimane_2021_2024": {"media": d_all[0], "t_efficaci": d_all[1], "settimane_efficaci": d_all[2]},
                "diff_settimane_2022_2024": {"media": d22[0], "t_efficaci": d22[1], "settimane_efficaci": d22[2]}}
        pt = {"p1_comp_e_2_anni_su_3": bool(c22 > base22["comp"] and sum(pa[a] > pb[a] for a in (2022, 2023, 2024)) >= 2),
              "p2_sharpe": bool(riga["sharpe_2022_2024"] >= base22["sharpe"]),
              "p3_perdite": bool(riga["perdite_2022_2024"] > base22["perdite"]),     # somme negative: "piu' piccola" = meno negativa
              "p4_discesa": bool(r["discesa_con_chiusure_orarie"] >= base22["disc"] - 0.03)}
        riga.update(pt)
        tab.append(riga)
    # perdite di G1: quanto pesano le monete contro la tendenza (pesi di G1, solo il prezzo)
    perd_mask = rgb < 0
    contrib = {}
    for tn in TEND:
        t_ = tend[tn]
        for lato, (L, ctr) in enumerate(((W1 > 0, t_ < 0), (W1 < 0, t_ > 0))):
            cl = (W1 * R0 * L).sum(axis=1)
            cc = (W1 * R0 * (L & ctr)).sum(axis=1)
            for nomep, mm in (("2021_2024", np.ones(nd, bool)), ("2022_2024", m2224)):
                mk = perd_mask & mm
                a, b = float(cc[mk].sum()), float(cl[mk].sum())
                contrib[f"{tn}_{'comprati' if lato == 0 else 'venduti'}_{nomep}"] = {"somma_contro": a, "somma_lato": b, "rapporto": a / b if b != 0 else None,
                                                                                      "giorni_perdita": int(mk.sum()), "monete_giorno_contro": int((L & ctr)[mk].sum())}
    # l'esame sulla scelta
    ex = None
    if scelta in var:
        v = var[scelta]
        cand = {f"{scelta}_275": {**te.numeri_settimana(nuove[f"{scelta}_275"]), "annuo": float(v["m"]["rendimento_composto"]), "per_anno": v["m"]["per_anno_composto"]}}
        ex = ast.esame(nuove, cand)
        (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=conv))
        iv = ex["candidate"][f"{scelta}_275"]["in_vigore"]
    for riga in tab:
        if riga["variante"] == scelta:
            riga["p5_esame"] = bool(iv["esito"] == "PROMETTENTE" and all(x > 0 for x in var[scelta]["m"]["per_anno_composto"].values()))
            riga["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V") if k in iv} | {"esame_intero": iv}
            riga["esito"] = "promettente" if all(riga[p] for p in ("p1_comp_e_2_anni_su_3", "p2_sharpe", "p3_perdite", "p4_discesa", "p5_esame")) else "non promettente"
        else:
            riga["esito"] = "non scelta"
    for riga in tab:
        prove.registra(ID, riga["variante"], var[riga["variante"]]["parm"], "giornaliera con candele a 1 ora", nd, {k: x for k, x in riga.items() if k != "variante"},
                       riga["esito"], note="scelta sul 2021" if riga["variante"] == scelta else "", seme=SEME, commit=cm)
    for nome, msg in errori.items():
        tab.append({"variante": nome, "esito": "ERRORE", "errore": msg})
    (RIS / "tabella_varianti.json").write_text(json.dumps({"base": {**base22, "mb": mb}, "tabella": tab, "perdite_G1": contrib, "scelta": sc_txt,
                                                          "esame_conto": {k: ex[k] for k in ex if k in ("N", "famiglie")} if ex else None}, indent=1, default=conv))
    log(f"G1 senza filtro: 2021-24 {mb['rendimento_composto']:+.2f} 2022-24 {base22['comp']:+.2f} sharpe22-24 {base22['sharpe']:.2f} perdite {base22['perdite']:.3f} disc {mb['discesa_con_chiusure_orarie']:.3f}")
    for r in tab:
        if "sharpe_2022_2024" in r:
            log(f"{r['variante']} 22-24 {r['comp_2022_2024']:+.2f} sh {r['sharpe_2022_2024']:.2f} perd {r['perdite_2022_2024']:.2f} disc {r['discesa_orarie_2021_2024']:.3f} "
                f"tolte {r['tolte_media_comprati']:.2f}/{r['tolte_media_venduti']:.2f} 1234 {int(r['p1_comp_e_2_anni_su_3'])}{int(r['p2_sharpe'])}{int(r['p3_perdite'])}{int(r['p4_discesa'])}")
    log(f"FINITA {time.time() - t0:.0f}s  scelta {scelta}: {next((r['esito'] for r in tab if r['variante'] == scelta), None)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
