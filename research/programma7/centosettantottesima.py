"""Prova 178 (CENTOSETTANTOTTESIMA.md, regole 5b3faefc): G1 e F5 con l'esposizione che cambia fra 200%, 300% e 400% (1; 1,5; 2 volte i pesi).
Struttura di novantaseiesima.py (G1, giorni) e centosettantaquattresima.py (F5, settimane): stessi pesi, stesse candele a 1 ora, stesso stop del conto vero;
qui il conto si fa IN AVANTI blocco per blocco (giorno o settimana) con spese a limite e a mercato ricalcolate sulla matrice vera, perche' la regola 2 dipende dal conto.

Uso (dalla radice del repo):  python3 -m research.programma7.centosettantottesima [parita | tutto]
Scrive in research/programma7/risultati_centosettantottesima/ e in research/trials/centosettantottesima.csv.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

import numpy as np
import pandas as pd

getcontext().prec = 60
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centosettantottesima"
RIS_G1_158 = QUI / "risultati_novantaseiesima"
RIS_F5_174 = QUI / "risultati_centosettantaquattresima"
RIS_CF = QUI / "risultati_capitale_finale"
SEME = 178
ID = "centosettantottesima"
MARGINE, MARGINE_ALTO = 0.01, 0.025
SOGLIA_STOP = 0.65
FINESTRA = {"G1": 180, "F5": 26}
MINIMO = {"G1": 90, "F5": 13}
BANDA = 0.05
FRENO_ON, FRENO_OFF = 0.15, 0.10
N_ESAME = 300                       # settimane dell'esame (fino al 4 ottobre 2026 compreso)
lun_ok = lambda x: x + ((-(x + 3)) % 7)


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


# ------------------------------------------------------------------ dati delle due strategie
def prepara(ctx: dict) -> dict:
    """K["G1"] e K["F5"]: pesi, rendimenti, funding, candele a 1 ora e dati per le spese a limite, sulle settimane intere da se.INIZIO in poi."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, ventiquattresima as vq
    from research.programma7 import prima as pr
    from research.programma7 import centosettantaquattresima as f5
    pan, ps, simboli, costo = ctx["pan"], ctx["ps"], ctx["simboli"], ctx["costo"]
    lun_all = ps["lunedi"]
    fine = int(lun_all[-1]) + 7
    ore = ctx["ore"]
    K = {}
    # ---- G1: giornaliera
    giorni = np.arange(se.INIZIO, fine, dtype=np.int64)
    nd = len(giorni)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, lun_all, ps["U"])
    sig = ot.sigma_30(pan, idx)
    S7 = se.funding_7(pan, idx)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), Ud, sig)
    R0 = np.nan_to_num(sc.rendimenti(pan)[idx])
    F = np.nan_to_num(pan["funding"][idx])
    usate = np.flatnonzero((W != 0).any(axis=0))
    g0 = int(giorni[0])
    oraidx = np.arange(g0 * 24, (g0 + nd) * 24, dtype=np.int64)
    OHLC = {}
    for j in usate:
        b = ore(simboli[j])
        OHLC[j] = None if b.empty else b[["open", "high", "low", "close"]].reindex(oraidx).to_numpy(float).reshape(nd, 24, 4)
    G = []
    for k in range(nd):
        nz = np.flatnonzero(W[k])
        C = np.ones((24, len(nz)))
        Lo = np.ones((24, len(nz)))
        Hi = np.ones((24, len(nz)))
        for q, j in enumerate(nz):
            a = OHLC.get(j)
            o0 = np.nan if a is None else a[k, 0, 0]
            if a is None or not np.isfinite(o0) or not np.isfinite(a[k, :, 3]).any():
                C[23, q] = Lo[23, q] = Hi[23, q] = 1 + R0[k, j]
                continue
            c = pd.Series(a[k, :, 3]).ffill().fillna(o0).to_numpy()
            h = np.where(np.isfinite(a[k, :, 1]), a[k, :, 1], c)
            l = np.where(np.isfinite(a[k, :, 2]), a[k, :, 2], c)
            C[:, q], Hi[:, q], Lo[:, q] = c / o0, h / o0, l / o0
        G.append((nz, C, Lo, Hi))
    del OHLC
    K["G1"] = {"nome": "G1", "H": 24, "passo_sett": 7, "W": W, "S7": S7, "R0": R0, "F": F, "G": G, "giorni": giorni, "n": nd,
               "costo": costo, "simboli": simboli, "ripartenza": "indice", "volte_anno": 365}
    # ---- F5: settimanale
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    W5 = ctx["W5"][righe]
    S75 = se.funding_7(pan, lun_all - pan["t0"])[righe]
    G5, _ = f5.rapporti_orari(ctx, righe, lg, anno)
    K["F5"] = {"nome": "F5", "H": 168, "passo_sett": 1, "W": W5, "S7": S75, "R0": np.nan_to_num(ctx["R"][righe]), "F": np.nan_to_num(ctx["F"][righe]),
               "G": G5, "giorni": lg, "n": len(lg), "costo": costo, "simboli": simboli, "ripartenza": "epoca", "volte_anno": 52,
               # le settimane prima del 4 gennaio 2021: nella 174 la serie parte dal mezzo di una serie piu' lunga, quindi la prima settimana paga solo la
               # differenza dal portafoglio (derivato) della settimana prima, non l'apertura intera
               "storia": (ctx["W5"][:righe[0]], np.nan_to_num(ctx["R"][:righe[0]]), np.nan_to_num(ctx["F"][:righe[0]]))}
    # ---- candele per le spese a limite (stessa condizione di cinquantaseiesima.spese_a_limite)
    for K_ in K.values():
        W_ = K_["W"]
        ora = K_["giorni"].astype(np.int64) * 24
        cand = {}
        for j in np.flatnonzero((W_ != 0).any(axis=0)):
            b = ore(simboli[j])
            if b.empty:
                cand[j] = None
                continue
            a = b.reindex(ora)
            c = b.reindex(ora + 1)
            ok = np.isfinite(a.to_numpy(float)).all(axis=1) & np.isfinite(c.to_numpy(float)).all(axis=1)
            cand[j] = (a["open"].to_numpy(float), a["high"].to_numpy(float), a["low"].to_numpy(float), c["open"].to_numpy(float), ok)
        K_["cand"] = cand
        K_["lordo1"] = (W_ * K_["R0"]).sum(axis=1)
        K_["fund1"] = (W_ * K_["F"]).sum(axis=1)
        den = np.abs(W_).sum(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            K_["FA"] = np.where(den > 0, -(W_ * np.nan_to_num(K_["S7"])).sum(axis=1) / den, np.nan)
    return K


# ------------------------------------------------------------------ segnale
def rango(FA: np.ndarray, fin: int, minimo: int) -> np.ndarray:
    """Quota dei valori dei `fin` blocchi precedenti (D escluso) che sono <= FA(D); serve almeno `minimo` valori; altrimenti nan."""
    r = np.full(len(FA), np.nan)
    for k in range(len(FA)):
        if not np.isfinite(FA[k]):
            continue
        v = FA[max(0, k - fin):k]
        v = v[np.isfinite(v)]
        if len(v) >= minimo:
            r[k] = float((v <= FA[k]).mean())
    return r


def banda(r: np.ndarray) -> np.ndarray:
    """m (1; 1,5; 2) con le soglie 1/3 e 2/3 e la banda di 0,05 (regola 1); prima della storia m = 1. Non dipende dal conto."""
    m = np.ones(len(r))
    cur = 1.0
    for k, x in enumerate(r):
        if np.isfinite(x):
            if cur == 1.0:
                cur = 2.0 if x >= 2 / 3 + BANDA else (1.5 if x >= 1 / 3 + BANDA else 1.0)
            elif cur == 1.5:
                cur = 2.0 if x >= 2 / 3 + BANDA else (1.0 if x < 1 / 3 - BANDA else 1.5)
            else:
                cur = 1.0 if x < 1 / 3 - BANDA else (1.5 if x < 2 / 3 - BANDA else 2.0)
        m[k] = cur
    return m


# ------------------------------------------------------------------ il conto in avanti
def spese_riga(K: dict, k: int, x: np.ndarray, deriva: np.ndarray, tipo: str, costo_limite) -> float:
    D = x - deriva
    costo = K["costo"]
    if tipo == "mercato":
        return float((np.abs(D) * costo).sum())
    sp = 0.0
    for j in np.flatnonzero(np.abs(D) > 1e-9):
        dw = float(D[j])
        c = K["cand"].get(j)
        if c is None or not c[4][k]:
            sp += abs(dw) * costo[j]
        else:
            cc, _ = costo_limite(c[0][k], c[1][k], c[2][k], c[3][k], dw > 0, costo[j])
            sp += abs(dw) * cc
    return sp


def deriva_iniziale(K: dict, m: float, tipo: str) -> np.ndarray:
    """Il portafoglio derivato col prezzo alla fine della storia prima dell'inizio (solo F5, come nella 174); G1 parte da zero (apertura intera)."""
    S = K["W"].shape[1]
    if "storia" not in K:
        return np.zeros(S)
    chiave = ("deriva0", tipo, m)
    if chiave in K:
        return K[chiave]
    Wh, R0h, Fh = K["storia"]
    deriva = np.zeros(S)
    for w in range(Wh.shape[0]):
        x = Wh[w] * m
        lordo = float((x * R0h[w]).sum())
        if tipo == "mercato":
            spese = float((np.abs(x - deriva) * K["costo"]).sum())
            netto = lordo - spese - float((x * Fh[w]).sum())
            deriva = x * (1 + R0h[w]) / (1 + netto) if 1 + netto > 0 else np.zeros(S)
        else:
            deriva = x * (1 + R0h[w]) / (1 + lordo) if 1 + lordo > 0 else np.zeros(S)
    K[chiave] = deriva
    return deriva


def simula(K: dict, mband: np.ndarray | None, freno: bool = False, stop: bool = True, tipo: str = "limite", mfisso: float | None = None,
           seq: np.ndarray | None = None, nb: int | None = None, completo: bool = True) -> dict:
    """Conto in avanti, un blocco (giorno per G1, settimana per F5) alla volta. m del blocco: mfisso, oppure seq[k], oppure
    (banda della regola 1, ma 1 se la regola 2 e' accesa)."""
    from research.programma6 import cinquantaseiesima as cs, seconda as sc
    H, W, G, giorni, costo = K["H"], K["W"], K["G"], K["giorni"], K["costo"]
    R0, F = K["R0"], K["F"]
    n = K["n"] if nb is None else nb
    S = W.shape[1]
    cap = massimo = cap_fase = mxc = 1.0
    fuori_fino = -1
    frenato = False
    m0 = mfisso if mfisso is not None else 1.0
    deriva = deriva_iniziale(K, m0, tipo)
    capS, rit, spD, fuD, marr = np.zeros(n + 1), np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    inmercato = np.zeros(n, dtype=bool)
    X = Y = None
    if completo:
        X, Y = np.full((n, H + 1), np.nan), np.full((n, H + 1), np.nan)
    eventi, liq1, liq25, fuori = [], [], [], []
    gar = {"max": 0.0, "esposizione_max": 0.0, "peso_moneta_max": 0.0, "blocchi_peso_moneta_oltre_60": 0, "ore_sopra_100": 0, "prima_sopra_100": None}
    for k in range(n):
        capS[k] = cap
        if k < fuori_fino:
            fuori.append(k)
            if completo:
                X[k, :] = cap
                Y[k, :] = cap
            continue
        if k == fuori_fino:
            cap_fase = massimo = mxc = cap
            deriva = np.zeros(S)
            frenato = False
        mxc = max(mxc, cap)
        dd = 1 - cap / mxc
        if freno:
            if frenato and dd <= FRENO_OFF:
                frenato = False
            elif (not frenato) and dd >= FRENO_ON:
                frenato = True
        if mfisso is not None:
            m = mfisso
        elif seq is not None:
            m = float(seq[k])
        else:
            m = 1.0 if frenato else float(mband[k])
        marr[k] = m
        inmercato[k] = True
        nz, C, Lo, Hi = G[k]
        x = W[k] * m
        w = x[nz]
        sp = spese_riga(K, k, x, deriva, tipo, cs.costo_limite)
        lordo, fund = m * K["lordo1"][k], m * K["fund1"][k]
        Vc = 1 + (C - 1) @ w - sp
        peg = np.where(w > 0, Lo, Hi)
        Vw = 1 + (peg - 1) @ w - sp
        Pw = peg @ np.abs(w)
        l1 = np.flatnonzero(Vw <= MARGINE * Pw)
        l2 = np.flatnonzero(Vw <= MARGINE_ALTO * Pw)
        h_stop, run_max = None, massimo
        if stop:
            for h in range(H):
                v = cap * Vc[h]
                run_max = max(run_max, v)
                if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                    h_stop = h
                    break
        last = H - 1 if h_stop is None else h_stop
        if len(l1) and l1[0] <= last:
            liq1.append((sc.data(int(giorni[k])), int(l1[0]), float(Vw[l1[0]]), float(Pw[l1[0]])))
        if len(l2) and l2[0] <= last:
            liq25.append((sc.data(int(giorni[k])), int(l2[0])))
        if completo:
            X[k, 0], Y[k, 0] = cap, cap
            X[k, 1:last + 2] = cap * Vc[:last + 1]
            Y[k, 1:last + 2] = cap * Vw[:last + 1]
            aw = np.abs(w)
            val = C[:last + 1] * aw
            with np.errstate(divide="ignore", invalid="ignore"):
                g = np.where(Vc[:last + 1] > 0, val.sum(axis=1) / 5 / Vc[:last + 1], np.inf)
                esp = np.where(Vc[:last + 1] > 0, val.sum(axis=1) / Vc[:last + 1], np.inf)
                pm = np.where(Vc[:last + 1, None] > 0, val / Vc[:last + 1, None], np.inf).max(axis=1) if val.shape[1] else np.zeros(last + 1)
            gar["max"] = max(gar["max"], float(g.max()))
            gar["esposizione_max"] = max(gar["esposizione_max"], float(esp.max()))
            gar["peso_moneta_max"] = max(gar["peso_moneta_max"], float(pm.max()))
            gar["blocchi_peso_moneta_oltre_60"] += int((pm > 0.60).any())
            so = np.flatnonzero(g > 1.0)
            gar["ore_sopra_100"] += len(so)
            if len(so) and gar["prima_sopra_100"] is None:
                gar["prima_sopra_100"] = f"{sc.data(int(giorni[k]))} ora {int(so[0])}"
        if h_stop is None:
            r = lordo - sp - fund
            spD[k], fuD[k] = sp, fund
            rit[k] = r
            if tipo == "mercato":
                deriva = x * (1 + R0[k]) / (1 + r) if 1 + r > 0 else np.zeros(S)
            else:
                deriva = x * (1 + R0[k]) / (1 + lordo) if 1 + lordo > 0 else np.zeros(S)
            cap *= 1 + r
            massimo = max(run_max, cap)
        else:
            chius = float((np.abs(w) * C[h_stop] * costo[nz]).sum())
            f = fund * (h_stop + 1) / H
            r = (Vc[h_stop] - 1) - f - chius
            spD[k], fuD[k] = sp + chius, f
            rit[k] = r
            livello = max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase)
            valore_stop = cap * Vc[h_stop]
            cap *= 1 + r
            deriva = np.zeros(S)
            if completo:
                X[k, h_stop + 2:] = cap
                Y[k, h_stop + 2:] = cap
            if K["ripartenza"] == "indice":                 # come nella 158 (e in capitale_finale.py): l'indice del giorno, non la data
                fuori_fino = lun_ok(k + 3)
            else:
                D = int(giorni[k]) + h_stop // 24
                fuori_fino = int(np.searchsorted(giorni, lun_ok(D + 3), side="left"))
            eventi.append({"data": sc.data(int(giorni[k])), "ora": h_stop, "conto_inizio": float(capS[k]), "valore_conto_allo_stop_su_capitale_inizio": float(Vc[h_stop]),
                           "livello": float(livello), "pavimento_superato": bool(valore_stop < SOGLIA_STOP * cap_fase), "conto_dopo": float(cap), "m": m,
                           "riparte": sc.data(int(giorni[fuori_fino])) if fuori_fino < K["n"] else "dopo la fine",
                           "blocchi_fuori": int(min(fuori_fino, n) - k - 1)})
    capS[n] = cap
    return {"capitale": capS, "rit": rit, "spese": spD, "funding": fuD, "m": marr, "inmercato": inmercato, "eventi": eventi, "liq1": liq1, "liq25": liq25,
            "fuori": np.array(fuori, dtype=int), "X": X, "Y": Y, "garanzia": gar}


def _dd(S: np.ndarray) -> float:
    return float((S / np.maximum.accumulate(S) - 1).min())


def settimanale(K: dict, s: dict, nsett: int) -> pd.Series:
    """Serie settimanale (rendimento = capitale al lunedi' dopo / capitale al lunedi' - 1), indice = lunedi' (giorno dall'epoca)."""
    st = K["passo_sett"]
    cp = s["capitale"][: nsett * st + 1: st]
    return pd.Series(cp[1:] / cp[:-1] - 1, index=K["giorni"][0: nsett * st: st])


def metriche(K: dict, s: dict, nsett: int) -> tuple:
    """Misure sulle prime `nsett` settimane (300 = periodo dell'esame, tutte = fino al 29 novembre)."""
    from research.programma6 import seconda as sc, terza as te
    st, H = K["passo_sett"], K["H"]
    nb = nsett * st
    ws = settimanale(K, s, nsett)
    z = te.numeri_settimana(ws)
    z["t"] = z["sharpe"] * math.sqrt(z["settimane"] / 52)
    anni_sett = pd.to_datetime(ws.index.to_numpy() * 86400, unit="s").year.to_numpy()
    per_anno = {int(a): float(np.prod(1 + ws.to_numpy()[anni_sett == a]) - 1) for a in sorted(set(anni_sett))}
    cp = s["capitale"][: nb + 1]
    anni = nsett * 7 / 365.25
    cps = cp[::st]
    X, Y = s["X"][:nb], s["Y"][:nb]
    Xf, Yf = X.ravel(), Y.ravel()
    ev = [e for e in s["eventi"] if sc.giorno(*[int(p) for p in e["data"].split("-")]) < int(K["giorni"][nb - 1]) + 1]
    marr, inm = s["m"][:nb], s["inmercato"][:nb]
    liv = {f"quota_a_{int(100 * 2 * v)}": float((marr[inm] == v).mean()) if inm.any() else 0.0 for v in (1.0, 1.5, 2.0)}
    out = {"blocchi": nb, "rendimento_composto": float(cp[-1] - 1), "annuo_composto": float(cp[-1] ** (1 / anni) - 1), "per_anno_composto": per_anno,
           "settimanale_da_equity": z, "discesa_fine_settimana": _dd(cps),
           "discesa_dentro_chiusure_orarie": _dd(Xf), "discesa_dentro_caso_peggiore": _dd(Yf),
           "settimana_peggiore": float(ws.min()), "settimana_peggiore_data": sc.data(int(ws.index[int(np.argmin(ws.to_numpy()))])),
           "spese_annue_punti": float(s["spese"][:nb].mean() * K["volte_anno"]), "funding_annuo_punti": float(s["funding"][:nb].mean() * K["volte_anno"]),
           "stop_scatti": len(ev), "stop_pavimento_superato": int(sum(e["pavimento_superato"] for e in ev)), "stop_eventi": ev,
           "blocchi_fuori": int((~inm).sum()), "liquidazioni_1pc": len([x for x in s["liq1"] if sc.giorno(*[int(p) for p in x[0].split("-")]) <= int(K["giorni"][nb - 1])]),
           "liquidazioni_2_5pc": len(s["liq25"]), "liquidazioni_1pc_elenco": s["liq1"][:20], "garanzia": s["garanzia"], "equity_finale": float(cp[-1]),
           "livello_medio_esposizione_pc": float(200 * marr[inm].mean()) if inm.any() else 0.0, "blocchi_con_m_diverso_da_1": int(((marr != 1.0) & inm).sum()),
           **liv}
    if K["nome"] == "G1":
        rg = cp[1:] / cp[:-1] - 1
        out["giorno_peggiore"] = float(rg.min())
        out["giorno_peggiore_data"] = sc.data(int(K["giorni"][int(np.argmin(rg))]))
        out["discesa_fine_giorno"] = _dd(cp)
    return out, ws


# ------------------------------------------------------------------ capitale al centesimo
def capitale_euro(sr: pd.Series, cap0: str = "1000") -> Decimal:
    x = Decimal(cap0)
    for r in sr.to_numpy():
        x *= Decimal(1) + Decimal(float(r))
    return x


def euro(x: Decimal) -> str:
    q = x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{q:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ------------------------------------------------------------------ main
def main(modo: str = "tutto") -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma7 import centosettantaquattresima as f5
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda s: print(s, flush=True)
    ctx = f5.contesto()
    K = prepara(ctx)
    log(f"[pronto] {time.time() - t0:.0f}s G1 {K['G1']['n']} giorni, F5 {K['F5']['n']} settimane, fino al {sc.data(int(K['F5']['giorni'][-1]) + 6)}")
    nsett_tot = K["F5"]["n"]
    assert K["G1"]["n"] == 7 * nsett_tot and nsett_tot == 308

    # ---- segnale e banda (non dipendono dal conto)
    sig = {}
    for fam in ("G1", "F5"):
        k_ = K[fam]
        r = rango(k_["FA"], FINESTRA[fam], MINIMO[fam])
        sig[fam] = {"r": r, "mband": banda(r)}
    # ---- serie fisse: 200, 300, 400 (con e senza stop, a limite e a mercato)
    FISSI = {"200": 1.0, "300": 1.5, "400": 2.0}
    ris = {}
    S_ = {}
    for fam in ("G1", "F5"):
        k_ = K[fam]
        for nome, m in FISSI.items():
            for stop in (True, False):
                S_[(fam, nome, stop, "limite")] = simula(k_, None, stop=stop, mfisso=m)
        log(f"[{fam} fissi] {time.time() - t0:.0f}s")

    # ---- parita'
    par = {"commit": cm, "soglia_settimana": 1e-9, "confronti": {}}
    ok_f5 = ok_g1 = True
    for fam, rdir, fn, ext in (("F5", RIS_F5_174, {"200": "settimane_F5", "300": "settimane_A", "400": "settimane_B"}, False),
                               ("G1", RIS_CF, {"200": "settimane_G1_G1_con_stop", "300": "settimane_G1_A_con_stop", "400": "settimane_G1_B_con_stop"}, True)):
        k_ = K[fam]
        for nome in FISSI:
            for stop in (True, False):
                if fam == "F5":
                    f = fn[nome] + ("" if stop else "_senza_stop") + ".csv.gz"
                else:
                    f = (fn[nome] if stop else fn[nome].replace("_con_stop", "_senza_stop")) + ".csv.gz"
                rif = pd.read_csv(rdir / f, index_col=0)["netto"]
                mio = settimanale(k_, S_[(fam, nome, stop, "limite")], nsett_tot)
                c = rif.index.intersection(mio.index)
                dif = (rif.loc[c] - mio.loc[c]).abs()
                par["confronti"][f"{fam}_{nome}_{'con' if stop else 'senza'}_stop"] = {
                    "file": str((rdir / f).relative_to(QUI.parent)), "settimane": int(len(c)), "attese": int(len(rif)), "differenza_massima": float(dif.max()),
                    "oltre_soglia": int((dif > 1e-9).sum()), "prime": [(sc.data(int(i)), float(v)) for i, v in dif[dif > 1e-9].head(3).items()]}
                good = len(c) == len(rif) and dif.max() < 1e-9
                ok_f5 &= good if fam == "F5" else True
                ok_g1 &= good if fam == "G1" else True
    # F5 anche contro le serie con 300 settimane della 174 sono gia' dentro: stesso file; capitale finale al centesimo contro capitale_finale.csv
    cfc = pd.read_csv(RIS_CF / "capitale_finale.csv", dtype=str)
    cent = {}
    for fam, nm in (("G1", {"200": "200%", "300": "300%", "400": "400%"}), ("F5", {"200": "200%", "300": "300%", "400": "400%"})):
        for nome, lab in nm.items():
            for stop in (True, False):
                mio = euro(capitale_euro(settimanale(K[fam], S_[(fam, nome, stop, "limite")], nsett_tot)))
                riga = cfc[(cfc.strategia == fam) & (cfc.esposizione == lab) & (cfc.stop == ("con" if stop else "senza")) & (cfc.capitale_iniziale == "1000")
                           & (cfc.partenza == "4 gennaio 2021")]
                rif = riga["capitale_finale"].iloc[0]
                rifn = euro(Decimal(rif))
                cent[f"{fam}_{lab}_{'con' if stop else 'senza'}_stop"] = {"mio": mio, "capitale_finale_csv": rifn, "uguale": mio == rifn}
    par["capitale_al_centesimo"] = cent
    par["capitale_al_centesimo_tutti_uguali"] = bool(all(v["uguale"] for v in cent.values()))
    par["valido"] = bool(ok_f5 and ok_g1 and par["capitale_al_centesimo_tutti_uguali"])
    par["nota"] = ("G1: riferimento = serie nuova di capitale_finale.py (dopo le correzioni del 27 novembre, decisione 3cb55367); la serie della 158 e' anteriore "
                   "(57-58 settimane diverse dal 27 febbraio 2023, vedi RISULTATI_CAPITALE_FINALE.md). F5: file della 174.")
    (RIS / "parita.json").write_text(json.dumps(par, indent=1, default=conv))
    mx = max(v["differenza_massima"] for v in par["confronti"].values())
    log(f"[parita] valida={par['valido']} differenza massima {mx:.1e} su {len(par['confronti'])} serie; capitale al centesimo tutti uguali: {par['capitale_al_centesimo_tutti_uguali']}")
    for fam in ("G1", "F5"):
        prove.registra(ID, f"parita_{fam}", {"m": "fisso 1, 1,5 e 2, con e senza stop", "controllo": "settimane entro 1e-9 e capitale finale al centesimo"}, "settimanale",
                       nsett_tot, {k: v for k, v in par["confronti"].items() if k.startswith(fam)}, "parita ok" if par["valido"] else "parita NON ok",
                       note="controllo, non variante", seme=SEME, commit=cm)
    if not par["valido"]:
        log("PARITA NON REGGE: mi fermo")
        return 1
    if modo == "parita":
        return 0

    # ---- riferimenti a mercato (descrittivo) e le quattro varianti
    for fam in ("G1", "F5"):
        k_ = K[fam]
        for nome, m in FISSI.items():
            S_[(fam, nome, True, "mercato")] = simula(k_, None, stop=True, tipo="mercato", mfisso=m)
        for v, fr in (("A", False), ("B", True)):
            for stop in (True, False):
                S_[(fam, v, stop, "limite")] = simula(k_, sig[fam]["mband"], freno=fr, stop=stop)
            S_[(fam, v, True, "mercato")] = simula(k_, sig[fam]["mband"], freno=fr, stop=True, tipo="mercato")
        log(f"[{fam} varianti] {time.time() - t0:.0f}s")
    NOMI = ["200", "300", "400", "A", "B"]
    M_ex, M_tot, SER_ex, SER_tot = {}, {}, {}, {}
    for fam in ("G1", "F5"):
        for nome in NOMI:
            s = S_[(fam, nome, True, "limite")]
            M_ex[(fam, nome)], SER_ex[(fam, nome)] = metriche(K[fam], s, N_ESAME)
            M_tot[(fam, nome)], SER_tot[(fam, nome)] = metriche(K[fam], s, nsett_tot)
            for lab, d_ in (("senza_stop", S_[(fam, nome, False, "limite")]), ("a_mercato", S_[(fam, nome, True, "mercato")])):
                mm, _ = metriche(K[fam], d_, N_ESAME)
                M_ex[(fam, nome)][lab] = {k: mm[k] for k in ("rendimento_composto", "annuo_composto", "discesa_fine_settimana", "discesa_dentro_caso_peggiore", "stop_scatti",
                                                            "liquidazioni_1pc", "spese_annue_punti", "per_anno_composto")} | {"sharpe": mm["settimanale_da_equity"]["sharpe"]}
            # capitale al centesimo da 1000 (periodo intero) con e senza stop
            M_tot[(fam, nome)]["capitale_da_1000_con_stop"] = euro(capitale_euro(SER_tot[(fam, nome)]))
            M_tot[(fam, nome)]["capitale_da_1000_senza_stop"] = euro(capitale_euro(settimanale(K[fam], S_[(fam, nome, False, "limite")], nsett_tot)))
            pd.DataFrame({"lunedi": K[fam]["giorni"][::K[fam]["passo_sett"]][:nsett_tot], "netto": SER_tot[(fam, nome)].to_numpy()}).to_csv(
                RIS / f"settimane_{fam}_{nome}.csv.gz", index=False)
            pd.DataFrame({"blocco_giorno": K[fam]["giorni"], "m": S_[(fam, nome, True, 'limite')]["m"], "in_mercato": S_[(fam, nome, True, 'limite')]["inmercato"],
                          "rendimento": S_[(fam, nome, True, 'limite')]["rit"]}).to_csv(RIS / f"blocchi_{fam}_{nome}_con_stop.csv.gz", index=False)
    log(f"[metriche] {time.time() - t0:.0f}s")

    # ---- esame in vigore (4 serie del conto delle prove) + riferimenti in una chiamata a parte
    def mis(fam, nome):
        r = M_ex[(fam, nome)]
        return {**te.numeri_settimana(SER_ex[(fam, nome)]), "annuo": r["annuo_composto"], "per_anno": r["per_anno_composto"]}
    nuove = {f"178 {fam} {v}": SER_ex[(fam, v)] for fam in ("G1", "F5") for v in ("A", "B")}
    ex = ast.esame(nuove, {n: mis(*n.split()[1:]) for n in nuove})
    rif_n = {f"178 {fam} {nm}": SER_ex[(fam, nm)] for fam in ("G1", "F5") for nm in ("200", "300", "400")}
    ex_r = ast.esame(rif_n, {n: mis(*n.split()[1:]) for n in rif_n})
    (RIS / "esame.json").write_text(json.dumps({"quattro_varianti": {k: v for k, v in ex.items() if k != "gruppi"},
                                                "riferimenti_fissi": {k: v for k, v in ex_r.items() if k != "gruppi"}}, indent=1, default=conv))
    log(f"[esame] {time.time() - t0:.0f}s")

    # ---- criteri del proprietario
    crit = {}
    for fam in ("G1", "F5"):
        for v in ("A", "B"):
            for etich, M_ in (("esame_300_settimane", M_ex), ("fino_al_29_novembre", M_tot)):
                a, b2, b3 = M_[(fam, v)], M_[(fam, "200")], M_[(fam, "300")]
                c = {"composto_maggiore_del_200": a["rendimento_composto"] > b2["rendimento_composto"],
                     "annuo_maggiore_del_200": a["annuo_composto"] > b2["annuo_composto"],
                     "stop_non_piu_del_300": a["stop_scatti"] <= b3["stop_scatti"],
                     "nessuna_liquidazione_con_stop": a["liquidazioni_1pc"] == 0,
                     "discesa_fine_settimana_non_peggiore_del_300": a["discesa_fine_settimana"] >= b3["discesa_fine_settimana"] - 1e-12}
                c["numeri"] = {"composto": a["rendimento_composto"], "composto_200": b2["rendimento_composto"], "composto_300": b3["rendimento_composto"],
                               "stop": a["stop_scatti"], "stop_300": b3["stop_scatti"], "stop_200": b2["stop_scatti"], "discesa": a["discesa_fine_settimana"],
                               "discesa_300": b3["discesa_fine_settimana"], "discesa_200": b2["discesa_fine_settimana"]}
                c["criterio_proprietario_ok"] = bool(all(c[k] for k in ("composto_maggiore_del_200", "annuo_maggiore_del_200", "stop_non_piu_del_300",
                                                                        "nessuna_liquidazione_con_stop")))
                c["discesa_verdetto"] = "non peggiore del 300" if c["discesa_fine_settimana_non_peggiore_del_300"] else "peggiore del 300"
                crit[f"{fam}_{v}_{etich}"] = c
    esito = {}
    for fam in ("G1", "F5"):
        for v in ("A", "B"):
            iv = ex["candidate"][f"178 {fam} {v}"]["in_vigore"]
            c = crit[f"{fam}_{v}_esame_300_settimane"]
            sup = iv["esito"] == "PROMETTENTE"
            esito[f"{fam}_{v}"] = ("promettente" if (sup and c["criterio_proprietario_ok"]) else
                                   ("esame superato ma non migliora la leva fissa" if sup else
                                    ("esame non superato (il criterio del proprietario e' superato)" if c["criterio_proprietario_ok"] else "non promettente")))
    log(f"[criteri] {time.time() - t0:.0f}s")

    # ---- controllo contro il caso: 200 rimescolamenti dei livelli di A (stessi blocchi di durata), esame = 300 settimane
    rimesc = {}
    for fam in ("G1", "F5"):
        k_ = K[fam]
        nb = N_ESAME * k_["passo_sett"]
        mb = sig[fam]["mband"][:nb]
        corse = np.flatnonzero(np.r_[True, mb[1:] != mb[:-1]])
        lunghezze = np.diff(np.r_[corse, nb])
        blocchi = [mb[c:c + l] for c, l in zip(corse, lunghezze)]
        rng = np.random.default_rng(SEME)
        comp, nstop = [], []
        for i in range(200):
            seq = np.concatenate([blocchi[j] for j in rng.permutation(len(blocchi))])
            s = simula(k_, None, stop=True, seq=seq, nb=nb, completo=False)
            comp.append(float(s["capitale"][nb] - 1))
            nstop.append(len(s["eventi"]))
        comp, nstop = np.array(comp), np.array(nstop)
        a = M_ex[(fam, "A")]
        rimesc[fam] = {"blocchi_di_livello": len(blocchi), "composto_A": a["rendimento_composto"], "stop_A": a["stop_scatti"],
                       "composto_casuali_percentili_5_25_50_75_95": [float(np.percentile(comp, p)) for p in (5, 25, 50, 75, 95)],
                       "stop_casuali_medi": float(nstop.mean()), "stop_casuali_min_max": [int(nstop.min()), int(nstop.max())],
                       "quota_casuali_con_composto_sotto_A": float((comp < a["rendimento_composto"]).mean()),
                       "A_sopra_75_percentile": bool(a["rendimento_composto"] > np.percentile(comp, 75)),
                       "quota_casuali_con_stop_non_piu_di_A": float((nstop <= a["stop_scatti"]).mean())}
        log(f"[rimescolamenti {fam}] {time.time() - t0:.0f}s")

    # ---- tabella per terzile di FA (descrittiva): rendimento netto della base a m = 1 senza stop
    terz = {}
    for fam in ("G1", "F5"):
        k_ = K[fam]
        nb = N_ESAME * k_["passo_sett"]
        FA = k_["FA"][:nb]
        base = S_[(fam, "200", False, "limite")]["rit"][:nb]
        okk = np.isfinite(FA)
        q1, q2 = np.percentile(FA[okk], [100 / 3, 200 / 3])
        gr = np.where(~okk, -1, np.where(FA <= q1, 0, np.where(FA <= q2, 1, 2)))
        terz[fam] = {"tagli_FA": [float(q1), float(q2)], "periodi_con_FA": int(okk.sum())}
        for i, nm in enumerate(("basso", "medio", "alto")):
            x = base[gr == i]
            terz[fam][nm] = {"periodi": int(len(x)), "netto_medio": float(x.mean()), "t": float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))),
                             "FA_medio": float(FA[gr == i].mean())}
    # ---- descrittivi
    desc = {"rimescolamenti": rimesc, "terzili_FA": terz}
    finestre = {"febbraio 2021": ("2021-02-01", "2021-02-28"), "gennaio 2024": ("2024-01-01", "2024-01-31"), "agosto 2026": ("2026-08-01", "2026-08-31")}
    for fam in ("G1", "F5"):
        k_ = K[fam]
        dd_ = {}
        gi = k_["giorni"]
        for nome_f, (a_, b_) in finestre.items():
            sel = (gi >= sc.giorno(*[int(p) for p in a_.split("-")])) & (gi <= sc.giorno(*[int(p) for p in b_.split("-")]))
            dd_[nome_f] = {v: (float(200 * S_[(fam, v, True, "limite")]["m"][sel][S_[(fam, v, True, "limite")]["inmercato"][sel]].mean())
                               if S_[(fam, v, True, "limite")]["inmercato"][sel].any() else None) for v in ("A", "B")}
        base = SER_tot[(fam, "200")].to_numpy()
        desc[fam] = {"livello_medio_nei_mesi_dei_grandi_stop_pc": dd_,
                     "correlazione_settimanale_con_200_fisso": {v: float(np.corrcoef(SER_tot[(fam, v)].to_numpy(), base)[0, 1]) for v in ("A", "B", "300", "400")},
                     "blocchi_con_peso_per_moneta_oltre_60pc_a_lunedi": {v: int((np.abs(k_["W"]).max(axis=1) * S_[(fam, v, True, "limite")]["m"] > 0.60 + 1e-9).sum())
                                                                       for v in NOMI},
                     "a_mercato_contro_a_limite_composto_300_settimane": {v: M_ex[(fam, v)]["a_mercato"]["rendimento_composto"] - M_ex[(fam, v)]["rendimento_composto"]
                                                                           for v in NOMI},
                     "dal_primo_blocco_con_r_disponibile_composto": {}}
        k0 = int(np.flatnonzero(np.isfinite(sig[fam]["r"]))[0])
        for v in NOMI:
            cp = S_[(fam, v, True, "limite")]["capitale"]
            nb = N_ESAME * k_["passo_sett"]
            desc[fam]["dal_primo_blocco_con_r_disponibile_composto"][v] = float(cp[nb] / cp[k0] - 1)
        desc[fam]["primo_blocco_con_r"] = {"indice": k0, "data": sc.data(int(k_["giorni"][k0]))}
        desc[fam]["giorni_con_funding_stimato"] = None
    # ---- registro delle varianti
    for fam in ("G1", "F5"):
        for nome in ("200", "300", "400"):
            a = M_ex[(fam, nome)]
            prove.registra(ID, f"{fam}_{nome}_fisso", {"m": FISSI[nome], "esposizione_lorda": 2 * FISSI[nome], "stop": 0.35, "pavimento": 0.65, "spese": "a limite",
                                                       "periodo": "2021-01-04..2026-10-04"}, "giornaliera con candele a 1 ora" if fam == "G1" else "settimanale con candele a 1 ora",
                           K[fam]["n"], {k: a[k] for k in ("rendimento_composto", "annuo_composto", "per_anno_composto", "discesa_fine_settimana", "stop_scatti", "liquidazioni_1pc")},
                           "riferimento", note="riferimento" + (" descrittivo (400%)" if nome == "400" else ", non variante"), seme=SEME, commit=cm)
        for v in ("A", "B"):
            a, e_ = M_ex[(fam, v)], ex["candidate"][f"178 {fam} {v}"]["in_vigore"]
            c = crit[f"{fam}_{v}_esame_300_settimane"]
            prove.registra(ID, f"{fam}_{v}", {"regola_1": "FA rango 180 giorni/26 settimane, terzili con banda 0,05", "regola_2": "freno 15% on / 10% off" if v == "B" else "nessuna",
                                              "m": [1, 1.5, 2], "stop": 0.35, "spese": "a limite", "periodo": "2021-01-04..2026-10-04"},
                           "giornaliera con candele a 1 ora" if fam == "G1" else "settimanale con candele a 1 ora", K[fam]["n"],
                           {**{k: a[k] for k in ("rendimento_composto", "annuo_composto", "per_anno_composto", "discesa_fine_settimana", "stop_scatti", "liquidazioni_1pc",
                                                 "livello_medio_esposizione_pc")}, "t": e_["t"], "probabilita": e_["probabilita"], "esame": e_["esito"],
                            "criterio_proprietario": c["criterio_proprietario_ok"]}, esito[f"{fam}_{v}"], seme=SEME, commit=cm)
    out = {"commit": cm, "periodo_esame": ["2021-01-04", "2026-10-04"], "periodo_tutto": ["2021-01-04", sc.data(int(K["F5"]["giorni"][-1]) + 6)],
           "esito": esito, "criteri": crit, "metriche_300_settimane": {f"{f}_{n}": v for (f, n), v in M_ex.items()},
           "metriche_fino_al_29_novembre": {f"{f}_{n}": v for (f, n), v in M_tot.items()}, "descrittivi": desc}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=conv))
    # ---- PER_IL_PROPRIETARIO.md
    nomi_ = {"200": "200% fisso", "300": "300% fisso", "A": "Cambia col funding (A)", "B": "Cambia col funding e con il freno (B)"}
    L = ["# Prova 178: l'esposizione che cambia fra 200%, 300% e 400%, in parole semplici", "",
         f"Dal 4 gennaio 2021 al 29 novembre 2026 (1.000 USDT di partenza, spese e stop del conto vero compresi). Il conto vero è fermo; è il passato, non una promessa. "
         "L'esame ufficiale usa le prime 300 settimane (fino al 4 ottobre 2026).", ""]
    for fam, tit in (("G1", "G1 (decide ogni giorno)"), ("F5", "F5 (decide ogni settimana)")):
        L += [f"## {tit}", "", "| Variante | Guadagno l'anno | Capitale finale da 1.000 | Discesa più grande | Stop scattati | Tempo a 200% / 300% / 400% |", "|---|---:|---:|---:|---:|---|"]
        for nome in ("200", "300", "A", "B"):
            a = M_tot[(fam, nome)]
            if nome == "200":
                tempo = "100% / 0 / 0"
            elif nome == "300":
                tempo = "0 / 100% / 0"
            else:
                tempo = f"{100 * a['quota_a_200']:.0f}% / {100 * a['quota_a_300']:.0f}% / {100 * a['quota_a_400']:.0f}%"
            L.append(f"| {nomi_[nome]} | {100 * a['annuo_composto']:+.0f}% | {a['capitale_da_1000_con_stop']} | {100 * a['discesa_fine_settimana']:.0f}% | {a['stop_scatti']} | {tempo} |")
        L.append("")
    L += ["## Esito", ""]
    for fam in ("G1", "F5"):
        for v in ("A", "B"):
            iv = ex["candidate"][f"178 {fam} {v}"]["in_vigore"]
            c = crit[f"{fam}_{v}_esame_300_settimane"]
            L.append(f"- {fam} {nomi_[v]}: esame {iv['esito']} (probabilità che non sia fortuna {iv['probabilita']:.2f}, soglia 0,80); rende più del 200% fisso e non più stop "
                     f"del 300% fisso: {'sì' if c['criterio_proprietario_ok'] else 'no'}.")
    L += ["", "Oltre il 200% i limiti del conto vero li cambia solo il proprietario: questa prova non li cambia. Giudizio di credibilità: lo dà il revisore."]
    (RIS / "PER_IL_PROPRIETARIO.md").write_text("\n".join(L) + "\n")
    for fam in ("G1", "F5"):
        for nome in NOMI:
            a = M_tot[(fam, nome)]
            log(f"{fam} {nome:>3} annuo {100 * a['annuo_composto']:+.0f}% cap {a['capitale_da_1000_con_stop']} disc {100 * a['discesa_fine_settimana']:.0f}% stop {a['stop_scatti']} "
                f"liq {a['liquidazioni_1pc']} liv {a['livello_medio_esposizione_pc']:.0f}%")
    for k_, v in esito.items():
        log(f"{k_}: {v}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "tutto"))
