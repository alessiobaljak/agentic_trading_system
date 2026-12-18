"""Prova 257 (DUECENTOCINQUANTASETTESIMA.md, regole 23bd3df, ambiguita' chiuse in f90cc84 e 6e5a51f): chiudere tutto quando il guadagno del
giorno arriva a una soglia. G1, G11 e F5 al 300% (m = 1,5), stop del conto vero, periodo di sviluppo fino al 29 dicembre 2024 (domenica).

Un solo motore orario per le tre strategie: «periodo» = il giorno (G1, G11: 24 ore) o la settimana (F5: 168 ore). Dentro il periodo il conto si
segue ora per ora; la regola chiude a mercato alla chiusura dell'ora e il conto riapre alle 00:00 del giorno dopo con le spese di apertura.
Copiato dai motori delle prove 158 (novantaseiesima.py) e 174 (centosettantaquattresima.py), che non si toccano.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentocinquantasettesima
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
RIS = QUI / "risultati_duecentocinquantasettesima"
ID = "duecentocinquantasettesima"
SEME = 257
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


def main() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda x: print(x, flush=True)
    cx = contesto()
    log(f"[pronto] {time.time() - t0:.0f}s")
    P = {"G1": periodi_G(cx, "G1"), "G11": periodi_G(cx, "G11"), "F5": periodi_F5(cx)}
    log(f"[periodi] {time.time() - t0:.0f}s")
    giorni_g = cx["giorni"]
    giorni_serie = {"G1": giorni_g, "G11": giorni_g, "F5": (P["F5"]["day0"][0] + np.arange(208 * 7)).astype(np.int64)}
    assert giorni_serie["G1"][-1] == 20086 and giorni_serie["F5"][-1] == 20086, (giorni_serie["G1"][-1], giorni_serie["F5"][-1])
    # ------------------------------------------------ controlli del motore
    par = {"commit": cm, "periodo": "2021-01-04..2024-12-29", "giorni": len(giorni_g)}
    # G1, ripartenza della 158
    s158 = simula(P["G1"], None, True, "158")
    rif = pd.read_csv(FORSE_158 / "giorni_A_con_stop.csv.gz")
    nd = len(giorni_g)
    assert (rif["giorno"].to_numpy()[:nd] == giorni_g).all()
    cap_rif = np.concatenate([rif["capitale_inizio_giorno"].to_numpy()[1:nd], [rif["capitale_inizio_giorno"].to_numpy()[nd - 1] * (1 + rif["rendimento"].to_numpy()[nd - 1])]])
    dif = np.abs(s158["E"] / cap_rif - 1)
    par["G1_ripartenza_158"] = {"equity_finale_mio": float(s158["E"][-1]), "equity_finale_158_tagliato": float(cap_rif[-1]),
                                "differenza_relativa_massima": float(dif.max()), "stop_miei": s158["eventi"],
                                "equity_158_fino_31_dic_2024": float(np.prod(1 + rif["rendimento"].to_numpy()[rif["giorno"].to_numpy() <= 20088]))}
    par["G1_ripartenza_158"]["regge"] = bool(dif.max() < 1e-9)
    prove.registra(ID, "controllo_G1_ripartenza158", {"controllo": "G1 300% con stop, ripartenza della 158, contro giorni_A_con_stop tagliato al 29 dic 2024"},
                   "giornaliera con candele a 1 ora", nd, par["G1_ripartenza_158"], "regge" if par["G1_ripartenza_158"]["regge"] else "NON regge",
                   note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo G1 158] finale {s158['E'][-1]:.4f} contro {cap_rif[-1]:.4f}, differenza massima {dif.max():.2e}")
    # F5, 174 variante A tagliata
    sF = simula(P["F5"], None, True)
    r174 = pd.read_csv(F174 / "ore_A_con_stop.csv.gz")
    cap174 = r174["capitale_inizio_settimana"].to_numpy()[:208]
    mio = np.concatenate([[1.0], sF["E"][6::7]])[:208]
    d5 = np.abs(mio / cap174 - 1)
    fin174 = float(cap174[-1] * (1 + r174["rendimento"].to_numpy()[207]))
    par["F5_174_A"] = {"equity_finale_mio": float(sF["E"][-1]), "equity_finale_174_tagliato": fin174,
                       "differenza_relativa_massima_inizio_settimane": float(d5.max()), "differenza_finale": float(abs(sF["E"][-1] / fin174 - 1)),
                       "stop_miei": sF["eventi"]}
    par["F5_174_A"]["regge"] = bool(d5.max() < 1e-9 and par["F5_174_A"]["differenza_finale"] < 1e-9)
    prove.registra(ID, "controllo_F5_174A", {"controllo": "F5 300% con stop contro ore_A_con_stop della 174 tagliato alle prime 208 settimane"},
                   "settimanale con candele a 1 ora", 208, par["F5_174_A"], "regge" if par["F5_174_A"]["regge"] else "NON regge",
                   note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo F5 174A] finale {sF['E'][-1]:.4f} contro {fin174:.4f}, differenza massima {d5.max():.2e}")
    # esito con il criterio del punto 15 (ba43fbd): finale entro 2% (G1, G11) o 0,5% (F5) e gli stop negli stessi giorni
    import datetime as _dt
    g_ep = lambda a: (_dt.date.fromisoformat(a) - _dt.date(1970, 1, 1)).days
    st158 = json.load(open(FORSE_158 / "esame.json"))["risultati"]["A"]["stop_eventi"]
    stop158 = sorted((g_ep(e["giorno"]), int(e["ora"])) for e in st158 if g_ep(e["giorno"]) < GIORNO_FINE)
    mio158 = sorted((e["giorno"], e["ora"]) for e in s158["eventi"])
    d_g1 = abs(s158["E"][-1] / cap_rif[-1] - 1)
    par["G1_criterio_15"] = {"differenza_finale": float(d_g1), "soglia": 0.02, "stop_158": stop158, "stop_miei": mio158,
                             "stessi_giorni": [a[0] for a in stop158] == [a[0] for a in mio158],
                             "stessa_ora": stop158 == mio158}
    par["G1_criterio_15"]["passa"] = bool(d_g1 < 0.02 and par["G1_criterio_15"]["stessi_giorni"])
    r174j = json.load(open(F174 / "risultati.json"))["risultati"]["A"]["stop_eventi"]
    stop174 = sorted((g_ep(e["data"]) + int(e["ora"]) // 24, int(e["ora"]) % 24) for e in r174j if g_ep(e["data"]) + 7 <= GIORNO_FINE)
    mio174 = sorted((e["giorno"], e["ora"]) for e in sF["eventi"])
    par["F5_criterio_15"] = {"differenza_finale": par["F5_174_A"]["differenza_finale"], "soglia": 0.005, "stop_174": stop174, "stop_miei": mio174,
                             "stessi_giorni": [a[0] for a in stop174] == [a[0] for a in mio174], "stessa_ora": stop174 == mio174}
    par["F5_criterio_15"]["passa"] = bool(par["F5_174_A"]["differenza_finale"] < 0.005 and par["F5_criterio_15"]["stessi_giorni"])
    (RIS / "controlli.json").write_text(json.dumps(par, indent=1, default=conv))
    for k_, nm in (("G1_criterio_15", "G1_ripartenza158"), ("F5_criterio_15", "F5_174A")):
        prove.registra(ID, f"controllo_{nm}_criterio15",
                       {"controllo": "esito con il criterio del punto 15 (ba43fbd)", "soglia_finale": par[k_]["soglia"], "differenza_nota": "P45 backlog, 27 febbraio 2023"},
                       "giornaliera/settimanale con candele a 1 ora", nd, par[k_], "passa" if par[k_]["passa"] else "NON passa",
                       note="controllo, non variante; aggiunge una riga, non sostituisce le precedenti", seme=SEME, commit=cm)
    log(f"[criterio 15] G1 {d_g1:.4f} stop {mio158} contro {stop158} -> {par['G1_criterio_15']['passa']}; F5 {par['F5_174_A']['differenza_finale']:.4f} stop {mio174} contro {stop174} -> {par['F5_criterio_15']['passa']}")
    if not (par["G1_criterio_15"]["passa"] and par["F5_criterio_15"]["passa"]):
        log("CONTROLLO DEL MOTORE NON PASSA: mi fermo")
        return 1

    # ------------------------------------------------ riferimenti senza la regola (ripartenza giusta) e varianti
    sec = {}
    risultati, giorni_out, sett_out = {}, {}, {}
    base = {}
    for strat in ("G1", "G11", "F5"):
        sb = simula(P[strat], None, True, "giusto", analisi=True)
        base[strat] = sb
        mb, rgb, wkb = metriche(sb, giorni_serie[strat], None)
        risultati[(strat, "base")] = mb
        sett_out[(strat, "base")] = wkb
        ds = pd.Series(rgb, index=giorni_serie[strat])
        vault.controlla_serie(ds, "giorni")
        pd.DataFrame({"giorno": giorni_serie[strat], "rendimento": rgb, "capitale_fine_giorno": sb["E"]}).to_csv(RIS / f"base_{strat}.csv.gz", index=False)
        prove.registra(ID, f"{strat}_senza_regola", {"strategia": strat, "m": MM, "stop": 0.35, "restart": "primo lunedi' >= stop + 3 (giorno dall'epoca)",
                                                     "periodo": "2021-01-04..2024-12-29"}, "giornaliera con candele a 1 ora", len(rgb),
                       mb, "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)
    # G1 con ripartenza 158 accanto
    m158, _, _ = metriche(s158, giorni_serie["G1"], None)
    risultati[("G1", "base_ripartenza_158")] = m158
    log(f"[riferimenti] {time.time() - t0:.0f}s G1 {risultati[('G1', 'base')]['equity_finale']:.3f} (158: {m158['equity_finale']:.3f}) "
        f"G11 {risultati[('G11', 'base')]['equity_finale']:.3f} F5 {risultati[('F5', 'base')]['equity_finale']:.3f}")

    errori = {}
    for strat in ("G1", "G11", "F5"):
        for v in ("A", "B", "C", "D"):
            nome = f"{strat}_{v}"
            parm = {"strategia": strat, "regola": v, "soglia": SOGLIE.get(v), "d_min": D_MIN if v == "D" else None, "d_scarto": D_SCARTO if v == "D" else None,
                    "m": MM, "stop": 0.35, "periodo": "2021-01-04..2024-12-29"}
            try:
                s = simula(P[strat], v, True, "giusto")
                mv, rg, wk = metriche(s, giorni_serie[strat], None)
                risultati[(strat, v)] = mv
                sett_out[(strat, v)] = wk
                ds = pd.Series(rg, index=giorni_serie[strat])
                vault.controlla_serie(ds, "giorni")
                pd.DataFrame({"giorno": giorni_serie[strat], "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{strat}_{v}.csv.gz", index=False)
                giorni_out[(strat, v)] = s
            except Exception as e:     # anche fallita si registra
                errori[nome] = repr(e)
                prove.registra(ID, nome, parm, "giornaliera con candele a 1 ora", 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                log(f"ERRORE {nome}: {e!r}")
    log(f"[varianti] {time.time() - t0:.0f}s")

    # ------------------------------------------------ analisi giorno per giorno e tetto impossibile
    anal = {}
    for strat in ("G1", "G11", "F5"):
        df = pd.DataFrame(base[strat]["analisi"])
        df.to_csv(RIS / f"analisi_giorno_per_giorno_{strat}.csv.gz", index=False)
        riass = {"giorni_attivi_con_24_ore": int(len(df))}
        for thr in (0.03, 0.05, 0.07):
            t_ = df[df["massimo_0_22"] >= thr]
            riass[f"+{int(thr * 100)}%"] = {"giorni": int(len(t_)), "guadagno_medio_fine_giorno": float(t_["fine_giorno"].mean()) if len(t_) else None,
                                            "finiscono_sotto_la_soglia": int((t_["fine_giorno"] < thr).sum()),
                                            "finiscono_sopra_o_uguale": int((t_["fine_giorno"] >= thr).sum()),
                                            "quota_sotto": float((t_["fine_giorno"] < thr).mean()) if len(t_) else None}
        sT = simula(P[strat], "T", True, "giusto")
        mT, _, _ = metriche(sT, giorni_serie[strat], None)
        riass["tetto_impossibile"] = {"rendimento_composto": mT["rendimento_composto"], "sharpe_365": mT["sharpe_365"], "costo_annuo_punti": mT["costo_annuo_punti"],
                                      "discesa_con_chiusure_orarie": mT["discesa_con_chiusure_orarie"], "per_anno_composto": mT["per_anno_composto"],
                                      "chiusure": mT["chiusure_soglia"], "stop_scatti": mT["stop_scatti"]}
        anal[strat] = riass
        prove.registra(ID, f"{strat}_tetto_impossibile", {"strategia": strat, "regola": "chiusura alla chiusura oraria piu' alta di ogni giorno (ore 0-22)"},
                       "giornaliera con candele a 1 ora", mT["giorni"], mT, "non e' una variante, non si giudica", note="si sa solo dopo", seme=SEME, commit=cm)

    # ------------------------------------------------ esame
    nuove, cand = {}, {}
    for (strat, v), wk in sett_out.items():
        if v == "base":
            continue
        n_ = f"257 {strat} {v}"
        lunedi = (giorni_serie[strat][0] + 7 * np.arange(len(wk))).astype(np.int64)
        nuove[n_] = pd.Series(wk, index=lunedi)
        cand[n_] = {**te.numeri_settimana(nuove[n_]), "annuo": float(risultati[(strat, v)]["rendimento_composto"]),
                    "per_anno": risultati[(strat, v)]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    log(f"[esame] {time.time() - t0:.0f}s")
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))

    # ------------------------------------------------ i 4 punti e la differenza settimana per settimana
    tabella = []
    for strat in ("G1", "G11", "F5"):
        b = risultati[(strat, "base")]
        for v in ("A", "B", "C", "D"):
            nome = f"{strat}_{v}"
            if (strat, v) not in risultati:
                continue
            r = risultati[(strat, v)]
            diff = pd.Series(sett_out[(strat, v)] - sett_out[(strat, "base")])
            neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
            sdv = diff.std(ddof=1)
            tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
            iv = ex["candidate"][f"257 {strat} {v}"]["in_vigore"]
            p1 = bool(r["sharpe_365"] >= b["sharpe_365"] + 0.10 and r["rendimento_composto"] > b["rendimento_composto"])
            p2 = bool(r["discesa_con_chiusure_orarie"] >= b["discesa_con_chiusure_orarie"] - 1e-12)
            p3 = bool(all(x > 0 for x in r["per_anno_composto"].values()))
            p4 = bool(iv["esito"] == "PROMETTENTE")
            esito = "promettente" if (p1 and p2 and p3 and p4) else "non promettente"
            riga = {"variante": nome, "p1_sharpe_e_guadagno": p1, "p2_discesa": p2, "p3_anni": p3, "p4_esame": p4, "esito": esito,
                    "sharpe": r["sharpe_365"], "sharpe_senza_regola": b["sharpe_365"], "composto": r["rendimento_composto"],
                    "composto_senza_regola": b["rendimento_composto"], "discesa_orarie": r["discesa_con_chiusure_orarie"],
                    "discesa_senza_regola": b["discesa_con_chiusure_orarie"], "per_anno": r["per_anno_composto"],
                    "costo_annuo_punti": r["costo_annuo_punti"], "costo_annuo_senza_regola": b["costo_annuo_punti"], "chiusure": r["chiusure_soglia"],
                    "stop": r["stop_scatti"], "esame_probabilita": iv["probabilita"], "esame_t": iv["t"], "esame_esito": iv["esito"],
                    "diff_settimane_media": float(diff.mean()), "diff_settimane_t_efficaci": tt, "diff_settimane_efficaci": float(neff)}
            tabella.append(riga)
            prove.registra(ID, nome, {"strategia": strat, "regola": v, "soglia": SOGLIE.get(v), "m": MM, "stop": 0.35, "periodo": "2021-01-04..2024-12-29",
                                      "ripartenza_stop": "primo lunedi' >= stop + 3 (giorno dall'epoca)", "costi": "chiusura a mercato, riapertura a limite"},
                           "giornaliera con candele a 1 ora", r["giorni"], riga, esito, seme=SEME, commit=cm)
    for nome, msg in errori.items():
        tabella.append({"variante": nome, "esito": "ERRORE", "errore": msg})
    (RIS / "tabella_varianti.json").write_text(json.dumps({"tabella": tabella, "analisi": anal, "riferimenti": {f"{a}_{b}": v for (a, b), v in risultati.items()},
                                                          "controlli": par, "conto_famiglie": {k: ex[k] for k in ex if k in ("N", "famiglie")}},
                                                         indent=1, default=conv))
    for strat in ("G1", "G11", "F5"):
        b = risultati[(strat, "base")]
        log(f"{strat} senza regola: comp {b['rendimento_composto']:+.2f} sharpe {b['sharpe_365']:.2f} disc {b['discesa_con_chiusure_orarie']:.3f} stop {b['stop_scatti']}")
    for r in tabella:
        if "sharpe" in r:
            log(f"{r['variante']:7s} {r['esito']:16s} sharpe {r['sharpe']:.2f}/{r['sharpe_senza_regola']:.2f} comp {r['composto']:+.2f}/{r['composto_senza_regola']:+.2f} "
                f"disc {r['discesa_orarie']:.3f}/{r['discesa_senza_regola']:.3f} punti {int(r['p1_sharpe_e_guadagno'])}{int(r['p2_discesa'])}{int(r['p3_anni'])}{int(r['p4_esame'])}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
