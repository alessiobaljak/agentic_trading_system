"""Prova 274 (DUECENTOSETTANTAQUATTRESIMA.md, regole 9d99e14 e 95288c1): 57 regole di mezzanotte (19 segnali x 3 azioni) su G1 al 300%
con lo stop del conto vero. Motore orario copiato dalla 257 (duecentocinquantasettesima.py, che non si tocca), senza le regole di uscita.
Solo il periodo di sviluppo (fino al 29 dicembre 2024).

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettantaquattresima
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
RIS = QUI / "risultati_duecentosettantaquattresima"
ID = "duecentosettantaquattresima"
SEME = 274
MM = 1.5                                  # 300%
MARGINE = 0.01
SOGLIA_STOP = 0.65
SOGLIE = {"A": 0.05, "B": 0.03, "C": 0.07}
D_MIN, D_SCARTO = 0.03, 0.02
GIORNO_FINE = 20087                       # escluso: si arriva a domenica 29 dicembre 2024 (20086)
lun_ok = lambda x: x + ((-(x + 3)) % 7)   # primo lunedi' >= x, x = giorno dall'epoca
FORSE_158 = QUI / "risultati_novantaseiesima"
F174 = QUI / "risultati_centosettantaquattresima"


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
    return {"pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "giorni": giorni, "W": {"G1": W1, "G11": W11}, "R": R, "F": F,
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


def periodi_F5(cx):
    from research.programma6 import cinquantaseiesima as cs, sesta as se
    from research.programma7 import centosettantaquattresima as c174
    ctx = cx["ctx5"]
    ps = cx["ps"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    nrow = int(righe[-1]) + 1
    assert len(righe) == 208 and righe[0] + 207 == righe[-1], len(righe)
    tronc = c174.conta(ctx, MM, nrow)
    sen = tronc.iloc[righe[0]:nrow]
    lg = lun_all[righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    G, st = c174.rapporti_orari(ctx, righe, lg, anno)
    ap = {}
    W5, simboli, costo, ore = ctx["W5"], ctx["simboli"], ctx["costo"], ctx["ore"]

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * MM])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ore)
            ap[k] = float(s[1])
        return ap[k]

    return {"nome": "F5", "H": 168, "n": len(righe), "day0": lg.astype(np.int64), "nz": [g[0] for g in G], "C": [g[1] for g in G],
            "w": [W5[righe[k], G[k][0]] * MM for k in range(len(righe))], "sp_n": sen["spese"].to_numpy(), "lordo": sen["lordo"].to_numpy(),
            "fund": sen["funding"].to_numpy(), "costo": costo, "apertura": apertura,
            "stat": {k: v for k, v in st.items() if k != "per_anno"} | {"ordini": sen.attrs.get("ordini", tronc.attrs.get("ordini"))}}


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




# ====================================================================== prova 274
import datetime as _dt

EP = lambda a: (_dt.date.fromisoformat(a) - _dt.date(1970, 1, 1)).days
G_2022 = EP("2022-01-01")                 # primo giorno del 2022-2024
SEGNALI = [("S1", x, f"S1_{int(round(x * 100))}") for x in (0.0, 0.01, 0.02, 0.03)] + \
          [("S2", x, f"S2_{int(round(x * 100))}") for x in (0.0, 0.03, 0.06)] + \
          [("S3", x, f"S3_{int(round(x * 100))}") for x in (0.0, 0.05, 0.10)] + \
          [("S4", n, f"S4_{n}") for n in (20, 50, 100)] + \
          [("S5", x, f"S5_{int(round(x * 100))}") for x in (0.5, 0.6, 0.7)] + \
          [("S6", 0.0, "S6_0"), ("S6", -0.02, "S6_m2"), ("S7", None, "S7")]
AZIONI = ("a", "b", "c")


def segnali_giorno(close, btc, Ud, W1, R, rg, idx):
    """Segnali (True/False) per ogni giorno k con indice di pannello idx[k]; usano solo righe < i (S6 e S7: la riga k-1)."""
    nk = len(idx)
    out = {}
    cb = close[:, btc]
    C = lambda off: cb[idx - off]
    with np.errstate(all="ignore"):
        for s, x, nome in SEGNALI:
            if s in ("S1", "S2", "S3"):
                off = {"S1": 2, "S2": 4, "S3": 8}[s]
                v = C(1) / C(off) - 1
                out[nome] = np.isfinite(v) & (v > x)
            elif s == "S4":
                m = np.array([cb[i - x:i].mean() if i - x >= 0 else np.nan for i in idx])      # C[i-n..i-1], n valori
                out[nome] = np.isfinite(m) & np.isfinite(C(1)) & (C(1) > m)
            elif s == "S5":
                a, b = close[idx - 1], close[idx - 2]
                ok = Ud & np.isfinite(a) & np.isfinite(b)
                up = ok & ((a / b - 1) > 0)
                den = ok.sum(axis=1)
                q = up.sum(axis=1) / np.maximum(den, 1)
                out[nome] = (den > 0) & (q > x)
            elif s == "S6":
                Wp, Rp = W1[:-1], R[:-1]
                neg = np.where(Wp < 0, Wp * Rp, 0.0).sum(axis=1)
                ok = np.isfinite(neg) & (Wp != 0).any(axis=1)
                o = np.zeros(nk, bool)
                o[1:] = ok & (neg < x)
                out[nome] = o
            elif s == "S7":
                o = np.zeros(nk, bool)
                o[1:] = np.isfinite(rg[:-1]) & (rg[:-1] < 0)
                out[nome] = o
    return out


def controlla_no_futuro(close, btc, Ud, W1, R, rg, idx, campioni):
    """Righe del pannello da i in poi (e W1, R, rg da k in poi) a NaN: i segnali del giorno k non devono cambiare."""
    pieno = segnali_giorno(close, btc, Ud, W1, R, rg, idx)
    sbagliati = []
    for k in campioni:
        c2 = close.copy()
        c2[idx[k]:] = np.nan
        W2, R2, g2 = W1.copy(), R.copy(), rg.copy()
        W2[k:] = np.nan
        R2[k:] = np.nan
        g2[k:] = np.nan
        tr = segnali_giorno(c2, btc, Ud, W2, R2, g2, idx)
        for nome in pieno:
            if bool(tr[nome][k]) != bool(pieno[nome][k]):
                sbagliati.append((int(k), nome))
    return sbagliati


def pesi_regola(W1, acc, azione):
    """W_r = W1 * MM * f: a = negativi x0,5; b = negativi x0; c = tutto x0,5, solo nei giorni con il segnale acceso."""
    W = W1 * MM
    if azione == "a":
        f = np.where(acc[:, None] & (W1 < 0), 0.5, 1.0)
    elif azione == "b":
        f = np.where(acc[:, None] & (W1 < 0), 0.0, 1.0)
    else:
        f = np.where(acc[:, None], 0.5, 1.0)
    return W * f


def periodi_regola(cx, Wr, G, st):
    """Come `periodi_G` con i pesi della regola Wr; candele orarie e nz (G) calcolati una volta dai pesi senza regola."""
    from research.programma6 import cinquantaseiesima as cs, terza as te
    giorni, R, F, simboli, costo, ore = cx["giorni"], cx["R"], cx["F"], cx["simboli"], cx["costo"], cx["ore"]
    d = te.conto(Wr, R, F, costo)
    spese, n_tot, n_lim, n_senza = cs.spese_a_limite(Wr, R, giorni, simboli, costo, ore_di=ore)
    ap = {}

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(Wr.shape[1]), Wr[k]])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([giorni[k], giorni[k]]), simboli, costo, ore_di=ore)
            ap[k] = float(s[1])
        return ap[k]

    return {"nome": "G1", "H": 24, "n": len(giorni), "day0": giorni.astype(np.int64), "nz": [g[0] for g in G], "C": [g[1] for g in G],
            "w": [Wr[k, G[k][0]] for k in range(len(giorni))], "sp_n": spese, "lordo": d["lordo"].to_numpy(), "fund": d["funding"].to_numpy(),
            "costo": costo, "apertura": apertura, "stat": st}


def cumul(rg):
    return float(np.prod(1 + rg) - 1)


def misure_periodo(rg, giorni, a, b):
    m = (giorni >= a) & (giorni <= b)
    r = rg[m]
    anno = pd.to_datetime(giorni[m] * 86400, unit="s").year.to_numpy()
    sd = r.std(ddof=1)
    neg = r[r < 0]
    return {"giorni": int(m.sum()), "composto": cumul(r), "sharpe_365": float(r.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
            "somma_perdite": float(abs(neg.sum())), "giorni_in_perdita": int(len(neg)),
            "per_anno": {int(a_): cumul(r[anno == a_]) for a_ in sorted(set(anno))}}


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.programma7 import prima as pr
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda x: print(x, flush=True)
    cx = contesto()
    pan = cx["pan"]
    giorni, simboli = cx["giorni"], cx["simboli"]
    nd = len(giorni)
    idx = (giorni - pan["t0"]).astype(int)
    btc = simboli.index("BTCUSDT")
    assert nd == 1456 and giorni[-1] == 20086
    W1, R = cx["W"]["G1"], cx["R"]
    Ud = pr.universo_del_giorno(giorni, cx["ps"]["lunedi"], cx["ps"]["U"])
    close = pan["close"]
    G, st = rapporti_giorno(W1, giorni, np.nan_to_num(R), cx["ore"], simboli)
    log(f"[pronto] {time.time() - t0:.0f}s")
    SC = "giornaliera con candele a 1 ora"
    # ---------------- base senza regola e controllo del motore
    sb = simula(periodi_regola(cx, W1 * MM, G, st), None, True, "giusto")
    mb, rgb, wkb = metriche(sb, giorni, None)
    rif = pd.read_csv(QUI / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz")
    assert (rif["giorno"].to_numpy() == giorni).all()
    cr = rif["capitale_fine_giorno"].to_numpy()
    d_fin = abs(sb["E"][-1] / cr[-1] - 1)
    d_max = float(np.abs(sb["E"] / cr - 1).max())
    fermi_mio = np.flatnonzero(rgb == 0).tolist()
    fermi_rif = np.flatnonzero(rif["rendimento"].to_numpy() == 0).tolist()
    ok_base = bool(d_fin < 1e-3 and d_max < 1e-3 and fermi_mio == fermi_rif)
    ctrl = {"differenza_finale": float(d_fin), "differenza_massima_giorni": d_max, "stop_miei": sb["eventi"], "giorni_fermi_miei": fermi_mio,
            "giorni_fermi_257": fermi_rif, "passa": ok_base}
    prove.registra(ID, "controllo_base_G1", {"controllo": "G1 300% con stop senza regola contro base_G1.csv.gz della 257", "soglia": 0.001},
                   SC, nd, ctrl, "regge" if ok_base else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    prove.registra(ID, "G1_senza_regola", {"strategia": "G1", "m": MM, "stop": 0.35, "periodo": "2021-01-04..2024-12-29"}, SC, nd, mb,
                   "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)
    log(f"[controllo base] finale {sb['E'][-1]:.4f} contro {cr[-1]:.4f}, diff {d_fin:.2e}, max {d_max:.2e}, giorni fermi uguali {fermi_mio == fermi_rif} -> {ok_base}")
    if not ok_base:
        (RIS / "controlli.json").write_text(json.dumps({"base": ctrl}, indent=1, default=conv))
        log("CONTROLLO DEL MOTORE NON PASSA: mi fermo")
        return 1
    # ---------------- segnali e controllo che non vedano il giorno k
    acc = segnali_giorno(close, btc, Ud, W1, R, rgb, idx)
    campioni = sorted(set(list(range(0, nd, 29)) + [0, 1, 2, 3, 7, 8, 99, 100, nd - 1]))
    sbag = controlla_no_futuro(close, btc, Ud, W1, R, rgb, idx, campioni)
    log(f"[segnali] controllo senza futuro su {len(campioni)} giorni: differenze {len(sbag)}")
    ctrl["senza_futuro"] = {"giorni_controllati": len(campioni), "differenze": sbag, "passa": len(sbag) == 0}
    (RIS / "controlli.json").write_text(json.dumps({"base": ctrl}, indent=1, default=conv))
    if sbag:
        log("I SEGNALI VEDONO IL GIORNO k: mi fermo")
        return 1
    # ---------------- le 57 corse
    anno_g = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    in21 = anno_g == 2021
    corse, errori = {}, {}
    ordine = [(nome, a) for _, _, nome in SEGNALI for a in AZIONI]
    assert len(ordine) == 57
    for nome, a in ordine:
        try:
            Wr = pesi_regola(W1, acc[nome], a)
            s = simula(periodi_regola(cx, Wr, G, st), None, True, "giusto")
            m, rg, wk = metriche(s, giorni, None)
            vault.controlla_serie(pd.Series(rg, index=giorni), "giorni")
            pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{nome}_{a}.csv.gz", index=False)
            corse[(nome, a)] = {"m": m, "rg": rg, "wk": wk, "stop": s["eventi"]}
        except Exception as e:     # anche fallita si registra
            errori[f"{nome}_{a}"] = repr(e)
            prove.registra(ID, f"{nome}_{a}", {"segnale": nome, "azione": a, "m": MM, "stop": 0.35, "periodo": "2021-01-04..2024-12-29"}, SC, 0,
                           {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE {nome}_{a}: {e!r}")
        if (len(corse) + len(errori)) % 10 == 0:
            log(f"[corse] {len(corse) + len(errori)}/57 {time.time() - t0:.0f}s")
    # ---------------- la scelta sul 2021, scritta prima delle misure del 2022-2024
    tab21 = []
    for pos, (nome, a) in enumerate(ordine):
        if (nome, a) in corse:
            tab21.append({"pos": pos, "regola": f"{nome}_{a}", "segnale": nome, "azione": a, "composto_2021": cumul(corse[(nome, a)]["rg"][in21]),
                          "giorni_accesi_2021": int(acc[nome][in21].sum())})
    resto, classifica = list(tab21), []
    while resto and len(classifica) < 5:
        mx = max(r["composto_2021"] for r in resto)
        pari = [r for r in resto if r["composto_2021"] >= mx - 0.001]
        sc_ = sorted(pari, key=lambda r: (r["giorni_accesi_2021"], r["pos"]))[0]
        classifica.append(sc_)
        resto.remove(sc_)
    scelta = classifica[0]
    mx0 = max(r["composto_2021"] for r in tab21)
    (RIS / "scelta_2021.json").write_text(json.dumps({
        "regola_scelta": scelta["regola"], "composto_2021_scelta": scelta["composto_2021"],
        "composto_2021_G1_senza_regola": cumul(rgb[in21]), "giorni_2021": int(in21.sum()),
        "pari_entro_0_001": [r["regola"] for r in tab21 if r["composto_2021"] >= mx0 - 0.001],
        "cinque_migliori_2021": classifica, "tabella_2021": tab21, "errori": errori}, indent=1, default=conv))
    prove.registra(ID, "scelta_2021", {"criterio": "composto piu' alto 2021-01-04..2021-12-31, parita' 0,001 -> meno giorni accesi -> ordine tabella"}, SC,
                   int(in21.sum()), {"scelta": scelta, "cinque_migliori": [r["regola"] for r in classifica]}, "scelta scritta prima del 2022-2024",
                   note="riga di scelta, non variante", seme=SEME, commit=cm)
    log(f"[scelta 2021] {scelta['regola']} composto {scelta['composto_2021']:+.3f} (G1 {cumul(rgb[in21]):+.3f}), giorni accesi {scelta['giorni_accesi_2021']}; "
        f"5 migliori {[r['regola'] for r in classifica]}")
    # ---------------- misure 2022-2024 e 2021-2024
    ultimo = int(giorni[-1])
    b2224 = misure_periodo(rgb, giorni, G_2022, ultimo)
    b_all = misure_periodo(rgb, giorni, int(giorni[0]), ultimo)
    sett22 = np.arange(nd // 7) >= 52          # settimane dal 3 gennaio 2022
    righe, nuove = [], {}
    for (nome, a), c in corse.items():
        r2 = misure_periodo(c["rg"], giorni, G_2022, ultimo)
        r_all = misure_periodo(c["rg"], giorni, int(giorni[0]), ultimo)
        diff = pd.Series(c["wk"] - wkb)
        neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
        sdv = diff.std(ddof=1)
        d22 = pd.Series((c["wk"] - wkb)[sett22])
        neff22 = len(d22) * ast.rapporto_robusto(d22.to_numpy(), ast.RITARDI)
        sd22 = d22.std(ddof=1)
        righe.append({"regola": f"{nome}_{a}", "segnale": nome, "azione": a, "composto_2021": cumul(c["rg"][in21]), "composto_2022_2024": r2["composto"],
                      "sharpe_2022_2024": r2["sharpe_365"], "somma_perdite_2022_2024": r2["somma_perdite"], "giorni_perdita_2022_2024": r2["giorni_in_perdita"],
                      "per_anno_2022_2024": r2["per_anno"], "per_anno_2021_2024": r_all["per_anno"], "composto_2021_2024": r_all["composto"],
                      "sharpe_2021_2024": r_all["sharpe_365"], "discesa_oraria_2021_2024": c["m"]["discesa_con_chiusure_orarie"],
                      "giorni_accesi_per_anno": {int(y): int(acc[nome][anno_g == y].sum()) for y in (2021, 2022, 2023, 2024)},
                      "giorni_accesi_totale": int(acc[nome].sum()), "stop": len(c["stop"]), "costo_medio_giorno_punti": c["m"]["costo_medio_giorno_punti"],
                      "diff_sett_media_2021_2024": float(diff.mean()),
                      "diff_sett_t_2021_2024": float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0, "diff_sett_efficaci_2021_2024": float(neff),
                      "diff_sett_media_2022_2024": float(d22.mean()),
                      "diff_sett_t_2022_2024": float(d22.mean() / (sd22 / math.sqrt(neff22))) if sd22 > 0 else 0.0})
        lunedi = (giorni[0] + 7 * np.arange(len(c["wk"]))).astype(np.int64)
        nuove[f"274 {nome} {a}"] = pd.Series(c["wk"], index=lunedi)
    # ---------------- esame in vigore (le 57 nel conto, la scelta come candidata)
    nome_s = f"274 {scelta['segnale']} {scelta['azione']}"
    rs = corse[(scelta["segnale"], scelta["azione"])]
    cand = {nome_s: {**te.numeri_settimana(nuove[nome_s]), "annuo": float(rs["m"]["rendimento_composto"]), "per_anno": rs["m"]["per_anno_composto"]}}
    ex = ast.esame(nuove, cand)
    iv = ex["candidate"][nome_s]["in_vigore"]
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    famiglie = {k: ex[k] for k in ex if k in ("N", "famiglie", "n_famiglie")}
    # ---------------- i 5 punti per la regola scelta
    rr = next(r for r in righe if r["regola"] == scelta["regola"])
    n_meglio = sum(rr["per_anno_2022_2024"][y] > b2224["per_anno"][y] for y in (2022, 2023, 2024))
    dd_g1 = mb["discesa_con_chiusure_orarie"]
    p = {"p1": bool(rr["composto_2022_2024"] > b2224["composto"] and n_meglio >= 2),
         "p2": bool(rr["sharpe_2022_2024"] >= b2224["sharpe_365"]),
         "p3": bool(rr["somma_perdite_2022_2024"] < b2224["somma_perdite"]),
         "p4": bool(rr["discesa_oraria_2021_2024"] >= dd_g1 - 0.03),
         "p5": bool(iv["esito"] == "PROMETTENTE" and all(v >= 0 for v in rr["per_anno_2021_2024"].values()))}
    p["esito"] = "promettente" if all(p[k] for k in ("p1", "p2", "p3", "p4", "p5")) else "non promettente"
    dett = {"regola": scelta["regola"], "punti": p, "n_anni_meglio_di_G1": int(n_meglio), "G1_2022_2024": b2224, "G1_2021_2024": b_all,
            "G1_discesa_oraria": dd_g1, "regola_riga": rr, "esame_in_vigore": iv, "famiglie": famiglie,
            "esame_non_ufficiali": ex["candidate"][nome_s].get("non_ufficiali")}
    (RIS / "punti_regola_scelta.json").write_text(json.dumps(dett, indent=1, default=conv))
    cinque = [next(q for q in righe if q["regola"] == r["regola"]) for r in classifica]
    (RIS / "tabella_57.json").write_text(json.dumps({"righe": righe, "cinque_migliori": cinque, "G1_2022_2024": b2224, "G1_2021_2024": b_all,
                                                     "G1_base": mb, "G1_composto_2021": cumul(rgb[in21]), "errori": errori}, indent=1, default=conv))
    for x in righe:
        prove.registra(ID, x["regola"], {"segnale": x["segnale"], "azione": x["azione"], "m": MM, "stop": 0.35, "periodo": "2021-01-04..2024-12-29",
                                         "ripartenza_stop": "primo lunedi' >= stop + 3 (giorno dall'epoca)"}, SC, nd, x,
                       p["esito"] if x["regola"] == scelta["regola"] else "misurata (non scelta sul 2021)", seme=SEME, commit=cm)
    log(f"[esame] {nome_s}: {iv['esito']} prob {iv.get('probabilita')} t {iv.get('t')}; famiglie {famiglie}")
    log(f"[punti] 1 {p['p1']} 2 {p['p2']} 3 {p['p3']} 4 {p['p4']} 5 {p['p5']} -> {p['esito']}")
    log(f"[2022-24] regola comp {rr['composto_2022_2024']:+.3f} sharpe {rr['sharpe_2022_2024']:.2f} perdite {rr['somma_perdite_2022_2024']:.3f} | "
        f"G1 comp {b2224['composto']:+.3f} sharpe {b2224['sharpe_365']:.2f} perdite {b2224['somma_perdite']:.3f}; discesa {rr['discesa_oraria_2021_2024']:.3f} contro {dd_g1:.3f}")
    log(f"FINITA {time.time() - t0:.0f}s, errori {len(errori)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
