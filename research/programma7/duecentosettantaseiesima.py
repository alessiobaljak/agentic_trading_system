"""Prova 276 (DUECENTOSETTANTASEIESIMA.md, regole 9d99e14 + 4d421ea con verifica_duecentosettantaseiesima.md): G1 deciso a un'altra ora
del giorno. 24 ore (H0 ... H23) piu' T3 e T6. G1 al 300% (m = 1,5), stop del conto vero, periodo di sviluppo fino al 29 dicembre 2024.

Copia ridotta del motore orario della 257 (duecentocinquantasettesima.py, che non si tocca): periodo = 24 ore dall'ora `h` del giorno `d`.
Funding vero ora per ora dai regolamenti (stessa regola di parita' del pannello), prezzi dalle candele a 1 ora, spese a limite sull'ora h.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettantaseiesima [--solo-controllo]
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantaseiesima"
ID = "duecentosettantaseiesima"
SEME = 276
MM = 1.5
SOGLIA_STOP = 0.65
GIORNO_FINE = 20087                       # escluso: si arriva a domenica 29 dicembre 2024 (20086)
lun_ok = lambda x: x + ((-(x + 3)) % 7)
BASE_G1 = QUI / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz"
STOP_BASE = 19738
SCALA = "giornaliera con candele a 1 ora, decisione all'ora h"
log = lambda x: print(x, flush=True)


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


# --------------------------------------------------------------------------------------------- dati
def contesto():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te
    from research.programma7 import prima as pr
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    simboli = pan["simboli"]
    S = len(simboli)
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    assert t0 + T - 1 == vault.GIORNO_FINE, (t0, T)
    giorni = np.arange(se.INIZIO, GIORNO_FINE, dtype=np.int64)
    nd = len(giorni)
    idx = giorni - t0
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    prezzi = np.flatnonzero(np.isfinite(pan["close"]).any(axis=0))
    # --- candele a 1 ora (solo ore_sviluppo)
    cache = {}
    t = time.time()
    for j in prezzi:
        cache[simboli[j]] = vault.ore_sviluppo(simboli[j])
    ore = lambda s: cache[s] if s in cache else vault.ore_sviluppo(s)
    con_ore = [int(j) for j in prezzi if len(cache[simboli[j]])]
    senza_ore = [int(j) for j in prezzi if not len(cache[simboli[j]])]
    log(f"[ore] {len(con_ore)} colonne con candele a 1 ora, {len(senza_ore)} senza ({time.time() - t:.0f}s)")
    g0 = int(giorni[0])
    hb2 = (g0 - 40) * 24
    he = (g0 + nd + 1) * 24
    pos = {j: i for i, j in enumerate(con_ore)}
    OP = np.full((he - hb2, len(con_ore)), np.nan)
    CL = np.full((he - hb2, len(con_ore)), np.nan)
    for j, i in pos.items():
        b = cache[simboli[j]]
        ii = b.index.to_numpy(np.int64) - hb2
        m = (ii >= 0) & (ii < he - hb2)
        OP[ii[m], i] = b["open"].to_numpy(float)[m]
        CL[ii[m], i] = b["close"].to_numpy(float)[m]
    # chiusure per la volatilita': un'ora vale solo se il giorno del pannello di quella colonna ha la chiusura finita
    CLs = CL.copy()
    gi = (hb2 + np.arange(he - hb2)) // 24 - t0
    okg = np.zeros((he - hb2, len(con_ore)), bool)
    inr = (gi >= 0) & (gi < T)
    for j, i in pos.items():
        okg[inr, i] = np.isfinite(pan["close"][gi[inr], j])
    CLs[~okg] = np.nan
    del okg
    # --- funding vero ora per ora
    FH, info_f = matrice_regolamenti(pan, prezzi)
    costo = sc.costi_moneta(simboli)
    R0 = np.nan_to_num(sc.rendimenti(pan)[idx])
    sig_g = ot.sigma_30(pan, idx)
    return {"pan": pan, "ps": ps, "simboli": simboli, "S": S, "t0": t0, "T": T, "giorni": giorni, "nd": nd, "idx": idx, "Ud": Ud, "ore": ore,
            "con_ore": con_ore, "senza_ore": senza_ore, "pos": pos, "OP": OP, "CL": CL, "CLs": CLs, "hb2": hb2, "FH": FH, "info_f": info_f,
            "costo": costo, "R0": R0, "sig_g": sig_g}


def matrice_regolamenti(pan, prezzi):
    """Matrice ore × colonne dei regolamenti veri (ora di tenuta = (ts_minuti - 1) // 60), con le regole della parita' col pannello:
    intervallo [dal, al) di `simbolo_base(s, pan['rilanci'])`, taglio all'onboardDate delle non_monete, giorni a volume zero a 0,
    giorni stimati dal pannello = valore del pannello / 24 su ogni ora. Solo i giorni del pannello di sviluppo (fino al 31 dic 2024)."""
    from research.programma6 import seconda as sc
    from research.src import vault
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    simboli = pan["simboli"]
    S = len(simboli)
    FH = np.zeros((T * 24, S))
    ultima = -1
    for j in prezzi:
        s = simboli[j]
        base, dal, al = sc.simbolo_base(s, pan["rilanci"])
        arch, nuovi, _, _ = sc._regolamenti(base)
        df = pd.concat([arch, nuovi[["ts", "tasso"]]], ignore_index=True) if len(nuovi) else arch
        if not len(df):
            continue
        ts = df["ts"].to_numpy(np.int64) // 60_000
        ora = (ts - 1) // 60
        gg = ora // 24
        m = (gg >= t0) & (gg < t0 + T)
        if dal is not None:
            m &= gg >= dal
        if al is not None:
            m &= gg < al
        if s in pan["non_monete"]:
            y, mo, d = map(int, pan["non_monete"][s].split("-"))
            m &= gg < sc.giorno(y, mo, d)
        if m.any():
            ultima = max(ultima, int(ora[m].max()))
            np.add.at(FH[:, j], ora[m] - t0 * 24, df["tasso"].to_numpy(float)[m])
    assert ultima < vault.ORA_FINE, (ultima, vault.ORA_FINE)
    # giorni a volume zero: funding zero
    zero = np.isfinite(pan["close"]) & (np.nan_to_num(pan["quote_volume"]) == 0)
    FH3 = FH.reshape(T, 24, S)
    FH3 *= (~zero)[:, None, :]
    # parita' sui giorni non stimati
    stim = pan["funding_stimato"].astype(bool)
    somma = FH3.sum(axis=1)
    dif = np.abs(somma - pan["funding"])
    dif[stim] = 0.0
    dif[:, [j for j in range(S) if j not in set(map(int, prezzi))]] = 0.0
    mass = float(dif.max())
    if mass > 1e-12:
        jj = np.unravel_index(dif.argmax(), dif.shape)
        raise RuntimeError(f"parita' dei regolamenti NON regge: differenza massima {mass:.3e} in {simboli[jj[1]]} giorno {t0 + jj[0]}")
    # giorni stimati: pannello / 24 su ogni ora
    ti, sj = np.nonzero(stim)
    FH3[ti, :, sj] = (pan["funding"][ti, sj] / 24.0)[:, None]
    info = {"parita_massima": mass, "giorni_moneta_stimati": int(stim.sum()), "ultima_ora_usata_nei_regolamenti": ultima,
            "colonne_a_4_ore": None}
    return FH, info


# --------------------------------------------------------------------------------------------- una ora
def periodi_ora(cx, h, ripiego=False):
    """Il motore di G1 deciso all'ora h. ripiego=True: H0 con le monete senza candele a 1 ora dentro (controllo del motore)."""
    from research.programma6 import cinquantaseiesima as cs, ventiquattresima as vq
    giorni, nd, S, simboli, costo = cx["giorni"], cx["nd"], cx["S"], cx["simboli"], cx["costo"]
    pos, OP, CL, CLs, hb2, FH, t0 = cx["pos"], cx["OP"], cx["CL"], cx["CLs"], cx["hb2"], cx["FH"], cx["t0"]
    g0 = int(giorni[0])
    s_abs = giorni * 24 + h                                    # ora d'inizio di ogni periodo
    rows = s_abs - hb2
    # --- volatilita' dei 30 giorni dalle chiusure orarie a passi di 24 ore
    k31 = rows[:, None] - 1 - 24 * np.arange(31)[None, :]
    Cg = CLs[k31]                                              # (nd, 31, colonne con ore)
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = Cg[:, :-1] / Cg[:, 1:] - 1
        n = np.isfinite(r).sum(axis=1)
        sd = np.nanstd(r, axis=1, ddof=1)
    del Cg, r
    sig = np.full((nd, S), np.nan)
    ok = (n >= 20) & (sd > 0)
    for j, i in pos.items():
        sig[:, j] = np.where(ok[:, i], sd[:, i], np.nan)
    escluse = list(cx["senza_ore"])
    Ud = cx["Ud"].copy()
    if ripiego:
        assert h == 0
        for j in escluse:
            sig[:, j] = cx["sig_g"][:, j]
    else:
        Ud[:, escluse] = False
    # --- funding dei 7 giorni (regolamenti veri con ora di tenuta nelle 168 ore prima dell'inizio)
    Fc = np.vstack([np.zeros((1, S)), np.cumsum(FH, axis=0)])
    base_f = t0 * 24
    F7 = np.round(Fc[s_abs - base_f] - Fc[s_abs - 168 - base_f], 12)
    del Fc
    W0 = vq.pesi_banda(np.where(np.isfinite(sig), -F7, np.nan), Ud, sig)
    W = W0 * MM
    # --- prezzi, funding e rendimenti dentro il periodo
    R0 = cx["R0"]
    nz_l, C_l, w_l, fc_l = [], [], [], []
    Rk = np.zeros((nd, S))
    senza_cand = 0
    tot = 0
    oraH = np.arange(24)
    for k in range(nd):
        nz = np.flatnonzero(W0[k])
        C = np.ones((24, len(nz)))
        rr = rows[k] + oraH
        for q, j in enumerate(nz):
            tot += 1
            i = pos.get(int(j))
            if i is None:
                if ripiego:
                    C[23, q] = 1 + R0[k, j]
                senza_cand += 1
                continue
            o0 = OP[rows[k], i]
            cc = CL[rr, i]
            if not np.isfinite(o0) or not np.isfinite(cc).any():
                if ripiego:
                    C[23, q] = 1 + R0[k, j]
                senza_cand += 1
                continue
            c = pd.Series(cc).ffill().fillna(o0).to_numpy()
            C[:, q] = c / o0
            o_next = OP[rows[k] + 24, i]                      # correzione 47ad736: uscita all'apertura dell'ora s+24
            if np.isfinite(o_next):
                C[23, q] = o_next / o0
        Rk[k, nz] = C[23] - 1
        w = W[k, nz]
        fh = FH[s_abs[k] - base_f + oraH][:, nz] @ w
        nz_l.append(nz)
        C_l.append(C)
        w_l.append(w)
        fc_l.append(np.cumsum(fh))
    lordo = np.array([(C_l[k][23] - 1) @ w_l[k] for k in range(nd)])
    fund = np.array([fc_l[k][-1] for k in range(nd)])
    # --- spese a limite sull'ora d'inizio
    cache_h = {}

    def ore_h(s):
        if s not in cache_h:
            b = cx["ore"](s)
            if len(b):
                b = b.copy()
                b.index = b.index - h
            cache_h[s] = b
        return cache_h[s]

    spese, n_tot, n_lim, n_senza = cs.spese_a_limite(W, Rk, giorni, simboli, costo, ore_di=ore_h)
    ap = {}

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(S), W[k]])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([giorni[k], giorni[k]]), simboli, costo, ore_di=ore_h)
            ap[k] = float(s[1])
        return ap[k]

    return {"h": h, "n": nd, "day0": giorni, "nz": nz_l, "C": C_l, "w": w_l, "fcum": fc_l, "sp_n": spese, "lordo": lordo, "fund": fund,
            "costo": costo, "apertura": apertura, "W": W0,
            "stat": {"monete_periodo_senza_candele": senza_cand, "su": tot, "ordini": [n_tot, n_lim, n_senza]}}


def simula(P):
    """Come `simula` della 257 senza regole di uscita; a uno stop si paga il funding vero fino a quell'ora."""
    H, n = 24, P["n"]
    day0, costo = P["day0"], P["costo"]
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n)
    Xh = np.zeros(n * H)
    spese_tot = fund_tot = 0.0
    eventi = []
    capS_k = np.full(n, np.nan)
    spseg_k = np.zeros(n)
    stop_t = np.full(n, -1)
    attivo = np.zeros(n, bool)
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k] = cap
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
        attivo[k], capS_k[k], spseg_k[k] = True, capS, spseg
        ev = None
        for t in range(H):
            v = capS * V[t]
            run_max = max(run_max, v)
            Xh[base + t] = v
            if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                ev = t
                break
        if ev is None:
            r = P["lordo"][k] - spseg - P["fund"][k]
            fund_tot += P["fund"][k]
            cap = capS * (1 + r)
            massimo = max(run_max, cap)
            E[k] = cap
            continue
        chius = float((np.abs(w) * C[ev] * costo[nz]).sum())
        f = float(P["fcum"][k][ev])
        r = (V[ev] - 1) - f - chius
        spese_tot += chius
        fund_tot += f
        valore = capS * V[ev]
        cap = capS * (1 + r)
        E[k] = cap
        Xh[base + ev + 1:base + H] = cap
        stop_t[k] = ev
        fuori_fino = int(np.searchsorted(day0, lun_ok(int(day0[k]) + 3), side="left"))
        eventi.append({"giorno": int(day0[k]), "ora": int(ev), "valore_conto": float(valore), "riparte_periodo": int(fuori_fino), "conto_dopo": float(cap)})
    return {"E": E, "Xh": Xh, "spese_tot": spese_tot, "fund_tot": fund_tot, "eventi": eventi, "cap": cap,
            "capS": capS_k, "spseg": spseg_k, "stop_t": stop_t, "attivo": attivo}


def valori_00(P, s, h):
    """Valore del conto di una parte alle 00:00 UTC di d+1 (m = 1..n), capitale 1, e la sequenza oraria sulla griglia assoluta."""
    n = P["n"]
    B = np.zeros(n)
    for k in range(n):
        if (not s["attivo"][k]) or h == 0:
            B[k] = s["E"][k]
            continue
        i = 24 - h - 1
        if 0 <= s["stop_t"][k] <= i:
            B[k] = s["E"][k]
        else:
            B[k] = s["capS"][k] * (1 + (P["C"][k][i] - 1) @ P["w"][k] - s["spseg"][k] - P["fcum"][k][i])
    A = np.ones(n * 24 + 24)
    A[h:h + n * 24] = s["Xh"]
    A[h + n * 24:] = s["E"][-1]
    return B, A


def metriche(E, Xh, spese_tot, fund_tot, giorni_serie, stop_scatti, ncon=1):
    nd = len(E)
    Eall = np.concatenate([[1.0], E])
    rg = E / Eall[:-1] - 1
    anno = pd.to_datetime(giorni_serie * 86400, unit="s").year.to_numpy()
    sd = rg.std(ddof=1)
    sharpe = float(rg.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0
    X = np.concatenate([[1.0], Xh])
    dd_ora = float((X / np.maximum.accumulate(X) - 1).min())
    dd_g = float((Eall / np.maximum.accumulate(Eall) - 1).min())
    per_anno = {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in sorted(set(anno))}
    wk = Eall[7::7] / Eall[:-7:7] - 1
    return {"rendimento_composto": float(E[-1] - 1), "equity_finale": float(E[-1]), "sharpe_365": sharpe, "discesa_con_chiusure_orarie": dd_ora,
            "discesa_fine_giorno": dd_g, "per_anno_composto": per_anno, "giorni": nd, "giorni_fermi": int((rg == 0).sum()),
            "spese_annue_punti": float(spese_tot / nd * 365), "funding_incassato_annuo_punti": float(-fund_tot / nd * 365),
            "stop_scatti": stop_scatti, "giorno_peggiore": float(rg.min())}, rg, wk


def salva_serie(nome, giorni_serie, rg, E):
    from research.src import vault
    ds = pd.Series(rg, index=giorni_serie)
    vault.controlla_serie(ds, "giorni")
    pd.DataFrame({"giorno": giorni_serie, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(RIS / f"giorni_{nome}.csv.gz", index=False)


def tdiff(diff, ast):
    d = np.asarray(diff, float)
    neff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
    sdv = d.std(ddof=1)
    return (float(d.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0), float(neff)


# --------------------------------------------------------------------------------------------- principale
def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    solo = "--solo-controllo" in sys.argv
    t_ini = time.time()
    cm = commit()
    try:
        cx = contesto()
    except Exception as e:
        prove.registra(ID, "controllo_dati", {"controllo": "regolamenti ora per ora, parita' col pannello"}, SCALA, 0, {"errore": repr(e)}, "NON regge",
                       note="controllo, non variante", seme=SEME, commit=cm)
        log(f"CONTROLLO DEI DATI NON PASSA: {e!r}")
        return 1
    log(f"[pronto] {time.time() - t_ini:.0f}s parita' regolamenti {cx['info_f']}")
    prove.registra(ID, "controllo_parita_regolamenti", {"controllo": "somma delle 24 ore del giorno = funding del pannello sui giorni non stimati, entro 1e-12"},
                   SCALA, cx["T"], cx["info_f"], "regge", note=f"controllo, non variante; {len(cx['senza_ore'])} colonne senza candele a 1 ora", seme=SEME, commit=cm)
    giorni = cx["giorni"]
    nd = cx["nd"]
    # ------------------------------------------------ controllo del motore: H0 con il ripiego
    base_ref = pd.read_csv(BASE_G1)
    fin_ref = float(base_ref["capitale_fine_giorno"].iloc[-1])
    Pc = periodi_ora(cx, 0, ripiego=True)
    sc_ = simula(Pc)
    mc, rgc, wkc = metriche(sc_["E"], sc_["Xh"], sc_["spese_tot"], sc_["fund_tot"], giorni, len(sc_["eventi"]))
    dif = abs(sc_["E"][-1] / fin_ref - 1)
    stop_c = [e["giorno"] for e in sc_["eventi"]]
    ctrl = {"finale_mio": float(sc_["E"][-1]), "finale_base_G1": fin_ref, "differenza_relativa": float(dif), "soglia": 0.02, "stop_miei": sc_["eventi"],
            "stop_base_G1": [STOP_BASE], "stessi_giorni": stop_c == [STOP_BASE], "passa": bool(dif < 0.02 and stop_c == [STOP_BASE]),
            "stat": Pc["stat"], "metriche": mc}
    (RIS / "controllo_H0_ripiego.json").write_text(json.dumps(ctrl, indent=1, default=conv))
    salva_serie("H0_ripiego_controllo", giorni, rgc, sc_["E"])
    prove.registra(ID, "controllo_H0_ripiego", {"controllo": "H0 con le monete senza candele a 1 ora e il ripiego della 257, contro base_G1 (entro 2%, stop 19738)"},
                   SCALA, nd, ctrl, "passa" if ctrl["passa"] else "NON passa", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo H0 con il ripiego] finale {sc_['E'][-1]:.4f} contro {fin_ref:.4f} (diff {100 * dif:.2f}%), stop {stop_c} -> {ctrl['passa']}")
    if not ctrl["passa"]:
        log("CONTROLLO DEL MOTORE NON PASSA: mi fermo")
        return 1
    if solo:
        return 0

    # ------------------------------------------------ le 24 ore
    ris, serie_rg, serie_E, wk, parts, errori = {}, {}, {}, {}, {}, {}
    for h in range(24):
        nome = f"H{h}"
        try:
            P = periodi_ora(cx, h)
            s = simula(P)
            m, rg, w_ = metriche(s["E"], s["Xh"], s["spese_tot"], s["fund_tot"], giorni, len(s["eventi"]))
            m["stat"] = P["stat"]
            m["eventi_stop"] = s["eventi"]
            B, A = valori_00(P, s, h)
            parts[h] = {"B": B, "A": A, "spese": s["spese_tot"], "fund": s["fund_tot"], "stop": len(s["eventi"])}
            salva_serie(nome, giorni, rg, s["E"])
            ris[nome], serie_rg[nome], serie_E[nome], wk[nome] = m, rg, s["E"], w_
            log(f"[{nome}] {time.time() - t_ini:.0f}s comp {m['rendimento_composto']:+.2f} sharpe {m['sharpe_365']:.2f} disc {m['discesa_con_chiusure_orarie']:.3f} stop {m['stop_scatti']}")
            del P, s
        except Exception as e:
            errori[nome] = repr(e)
            prove.registra(ID, nome, {"ora_utc": h}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE {nome}: {e!r}")
    # ------------------------------------------------ T3 e T6
    for nome, ore_p in (("T3", (0, 8, 16)), ("T6", (0, 4, 8, 12, 16, 20))):
        try:
            if any(h not in parts for h in ore_p):
                raise RuntimeError(f"parti mancanti: {[h for h in ore_p if h not in parts]}")
            nn = len(ore_p)
            Vm = np.mean([parts[h]["B"] for h in ore_p], axis=0)
            Xh = np.mean([parts[h]["A"] for h in ore_p], axis=0)
            sp = float(np.mean([parts[h]["spese"] for h in ore_p]))
            fu = float(np.mean([parts[h]["fund"] for h in ore_p]))
            stp = int(sum(parts[h]["stop"] for h in ore_p))
            m, rg, w_ = metriche(Vm, Xh[:-0 or None], sp, fu, giorni, stp)
            m["parti"] = list(ore_p)
            m["nota"] = "spese e funding = media delle parti; stop = somma degli scatti delle parti"
            salva_serie(nome, giorni, rg, Vm)
            ris[nome], serie_rg[nome], serie_E[nome], wk[nome] = m, rg, Vm, w_
            log(f"[{nome}] comp {m['rendimento_composto']:+.2f} sharpe {m['sharpe_365']:.2f} disc {m['discesa_con_chiusure_orarie']:.3f}")
        except Exception as e:
            errori[nome] = repr(e)
            prove.registra(ID, nome, {"ore_utc": list(ore_p)}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE {nome}: {e!r}")

    # ------------------------------------------------ esame, differenze, criteri
    tab = {}
    try:
        nuove, cand = {}, {}
        for nome, w_ in wk.items():
            lun = (giorni[0] + 7 * np.arange(len(w_))).astype(np.int64)
            nuove[f"276 {nome}"] = pd.Series(w_, index=lun)
            cand[f"276 {nome}"] = {**te.numeri_settimana(nuove[f"276 {nome}"]), "annuo": ris[nome]["rendimento_composto"], "per_anno": ris[nome]["per_anno_composto"]}
        ex = ast.esame(nuove, cand)
        (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
        conto_f = {k: ex[k] for k in ex if k in ("N", "famiglie")}
        log(f"[esame] {time.time() - t_ini:.0f}s conto famiglie {str(conto_f)[:150]}")
    except Exception as e:
        ex, conto_f = None, {"errore": repr(e)}
        log(f"ERRORE esame: {e!r}")
    h0 = ris.get("H0")
    for nome in ris:
        r = ris[nome]
        riga = {"variante": nome, "composto": r["rendimento_composto"], "sharpe": r["sharpe_365"], "discesa_orarie": r["discesa_con_chiusure_orarie"],
                "per_anno": r["per_anno_composto"], "spese_annue_punti": r["spese_annue_punti"], "funding_incassato_annuo_punti": r["funding_incassato_annuo_punti"],
                "stop": r["stop_scatti"]}
        if h0 is not None and nome != "H0":
            diff = wk[nome] - wk["H0"]
            t_, ne = tdiff(diff, ast)
            riga |= {"diff_media_settimana": float(diff.mean()), "diff_t": t_, "settimane_efficaci": ne}
        if ex is not None:
            iv = ex["candidate"][f"276 {nome}"]["in_vigore"]
            riga |= {"esame_esito": iv["esito"], "esame_t": iv["t"], "esame_probabilita": iv["probabilita"]}
        tab[nome] = riga
    # criteri
    if h0 is not None:
        for h in range(1, 24):
            nome = f"H{h}"
            if nome not in tab:
                continue
            r = tab[nome]
            anni_meglio = sum(r["per_anno"][a] > h0["per_anno_composto"][a] for a in h0["per_anno_composto"])
            p1 = bool(r["composto"] > h0["rendimento_composto"] and anni_meglio >= 3)
            p2 = bool(r["diff_media_settimana"] > 0 and r["diff_t"] >= 3)
            vic = [x for x in (h - 1, h + 1) if 1 <= x <= 23]
            p3 = bool(any(f"H{x}" in tab and tab[f"H{x}"]["diff_media_settimana"] > 0 and tab[f"H{x}"]["diff_t"] >= 2 for x in vic))
            p4 = bool(ex is not None and r.get("esame_esito") == "PROMETTENTE" and all(v > 0 for v in r["per_anno"].values()))
            r |= {"p1_rendimento_e_anni": p1, "anni_meglio_di_H0": int(anni_meglio), "p2_t_almeno_3": p2, "p3_vicina_con_t_2": p3, "p4_esame_e_anni": p4,
                  "esito": "passa" if (p1 and p2 and p3 and p4) else "non passa"}
        for nome in ("T3", "T6"):
            if nome not in tab:
                continue
            r = tab[nome]
            c1 = bool(r["sharpe"] > h0["sharpe_365"])
            c2 = bool(r["discesa_orarie"] >= h0["discesa_con_chiusure_orarie"] - 1e-12)
            c3 = bool(r["composto"] >= 0.95 * h0["rendimento_composto"])
            c4 = bool(ex is not None and r.get("esame_esito") == "PROMETTENTE" and all(v > 0 for v in r["per_anno"].values()))
            r |= {"c1_sharpe_piu_alto": c1, "c2_discesa_non_piu_profonda": c2, "c3_composto_95": c3, "c4_esame_e_anni": c4,
                  "esito": "passa" if (c1 and c2 and c3 and c4) else "non passa"}
    # registro (una riga per variante)
    for nome in [f"H{h}" for h in range(24)] + ["T3", "T6"]:
        if nome in tab:
            prove.registra(ID, nome, {"ora_utc": int(nome[1:])} if nome[0] == "H" else {"parti_ore_utc": ris[nome]["parti"]}, SCALA, nd,
                           {**tab[nome], "stat": ris[nome].get("stat"), "eventi_stop": ris[nome].get("eventi_stop")}, tab[nome].get("esito", "base di confronto"),
                           note="G1 300%, stop del conto vero, periodo di sviluppo fino al 29 dic 2024", seme=SEME, commit=cm)
    for nome, msg in errori.items():
        tab[nome] = {"variante": nome, "esito": "ERRORE", "errore": msg}
    (RIS / "tabella_varianti.json").write_text(json.dumps({"tabella": tab, "conto_famiglie": conto_f, "controllo_H0_ripiego": ctrl, "controllo_dati": cx["info_f"]},
                                                          indent=1, default=conv))
    log(f"FINITA {time.time() - t_ini:.0f}s; famiglie {str(conto_f)[:100]}; errori {list(errori)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
