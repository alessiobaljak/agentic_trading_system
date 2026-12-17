"""Prova 253 (DUECENTOCINQUANTATREESIMA.md, regole 9cf56e9): F5 e G1 con l'esposizione secondo la correlazione media fra le monete.
Moltiplicatore m = 0,5 o 1 (A: freno se rho sopra la mediana; B: freno se sotto). Solo sviluppo (research/VAULT.md): niente dopo il 31 dicembre 2024.
Motori F5 importati dalle prove 174, 186, 187, 237 (non cambiati); G1 giornaliero e stop del conto vero: portati da prima.py e novantaseiesima.py sul pannello di sviluppo.
Uso (dalla radice del repo):  python3 -m research.programma7.duecentocinquantatreesima [cancello|prova]
"""
from __future__ import annotations

import json
import math
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.centottantasettesima import contesto_sviluppo
from research.programma7.centottantatreesima import nw_t
from research.programma7.duecentotrentasettesima import rendimenti_log, anni_di

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquantatreesima"
ID = "duecentocinquantatreesima"
SEME = 253
N_CASO = 100
FIN, MIN_R, MIN_MON, MIN_COP = 30, 25, 20, 25
FIN_M = {"F5": (52, 26), "G1": (365, 180)}        # (finestra della mediana, minimo di valori)
M300 = 1.5
MARGINE, MARGINE_ALTO, SOGLIA_STOP = 0.01, 0.025, 0.65
lun_ok = lambda x: x + ((-(x + 3)) % 7)


# ---------------------------------------------------------------- correlazione media e moltiplicatore
def rho_bar(LR, m, mask):
    """Media delle correlazioni di Pearson fra le coppie, rendimenti dei giorni m-30..m-1; (rho, monete valide, vol media, somma BTC non qui)."""
    if m - FIN < 0:
        return np.nan, 0, np.nan
    X = LR[m - FIN:m][:, mask]
    ok = np.isfinite(X).sum(axis=0) >= MIN_R
    X = X[:, ok]
    n = X.shape[1]
    if n < MIN_MON:
        return np.nan, n, np.nan
    C = pd.DataFrame(X).corr(min_periods=MIN_COP).to_numpy()
    v = C[np.triu_indices(n, 1)]
    v = v[np.isfinite(v)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        vol = float(np.nanmean(np.nanstd(X, axis=0, ddof=1)))
    return (float(v.mean()) if len(v) else np.nan), n, vol


def moltiplicatori(rho, fin, minimo, var):
    m = np.ones(len(rho))
    for i in range(len(rho)):
        if not np.isfinite(rho[i]):
            continue
        prev = rho[max(0, i - fin):i]
        prev = prev[np.isfinite(prev)]
        if len(prev) < minimo:
            continue
        med = float(np.median(prev))
        if (var == "A" and rho[i] > med) or (var == "B" and rho[i] < med):
            m[i] = 0.5
    return m


def stato_rho(strat, pan, righe_idx, masks, giorni_lab):
    """rho, monete valide, volatilita' media, rendimento di BTC dei 30 giorni prima, per ogni riga (lunedi' o giorno)."""
    LR = rendimenti_log(pan)
    ib = list(pan["simboli"]).index("BTCUSDT")
    rho = np.full(len(righe_idx), np.nan); nm = np.zeros(len(righe_idx), int); vol = np.full(len(righe_idx), np.nan); btc = np.full(len(righe_idx), np.nan)
    for i, m in enumerate(righe_idx):
        r, n, v = rho_bar(LR, int(m), masks[i])
        rho[i], nm[i], vol[i] = r, n, v
        if m - FIN >= 0:
            x = LR[m - FIN:m, ib]
            btc[i] = float(np.nansum(x))
    return rho, nm, vol, btc


def esposizione_f6(f5: pd.Series) -> np.ndarray:
    sigma = f5.rolling(13, min_periods=8).std().shift(1) * math.sqrt(52)
    return (0.30 / sigma).clip(upper=2.0).fillna(1.0).to_numpy()


def esposizione_vb(g1_giorni: pd.Series, bersaglio: float) -> np.ndarray:
    vol = g1_giorni.rolling(20, min_periods=20).std(ddof=1).shift(1) * math.sqrt(365)
    m = (bersaglio / vol).round(1).clip(0.3, 1.0)
    return m.fillna(1.0).to_numpy()


# ---------------------------------------------------------------- G1 giornaliero sul pannello di sviluppo
def contesto_g1():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.programma7 import prima as pr
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    ultimo_lun = int(ps["lunedi"][-1])
    giorni = np.arange(se.INIZIO, ultimo_lun + 7, dtype=np.int64)         # fino alla domenica dell'ultima settimana intera (29 dicembre 2024)
    assert giorni[-1] <= vault.GIORNO_FINE
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]
    return {"pan": pan, "ps": ps, "giorni": giorni, "idx": idx, "Ud": Ud, "W": W, "R": R, "F": F, "simboli": simboli, "costo": costo, "ore": ore}


def conta_g1(g, mm):
    from research.programma6 import cinquantaseiesima as cs, terza as te
    Wv = g["W"] * mm[:, None]
    d = te.conto(Wv, g["R"], g["F"], g["costo"])
    sp, n_tot, n_lim, n_senza = cs.spese_a_limite(Wv, g["R"], g["giorni"], g["simboli"], g["costo"], ore_di=g["ore"])
    d["spese"] = sp
    d["netto"] = d["lordo"] - d["spese"] - d["funding"]
    d.attrs["ordini"] = [int(n_tot), int(n_lim), int(n_senza)]
    return d


def settimane_g1(d, giorni):
    from research.programma7 import prima as pr
    s = d["netto"].copy()
    s.index = pr.lunedi_del_giorno(giorni)
    return s.groupby(level=0).sum()


def rapporti_orari_g1(g):
    W, giorni, R0, simboli = g["W"], g["giorni"], np.nan_to_num(g["R"]), g["simboli"]
    nd = len(giorni)
    usate = np.flatnonzero((W != 0).any(axis=0))
    oraidx = np.arange(int(giorni[0]) * 24, (int(giorni[0]) + nd) * 24, dtype=np.int64)
    OHLC = {}
    for j in usate:
        bb = g["ore"](simboli[j])
        OHLC[j] = None if bb.empty else bb[["open", "high", "low", "close"]].reindex(oraidx).to_numpy(float).reshape(nd, 24, 4)
    G = []
    solo = 0
    for k in range(nd):
        nz = np.flatnonzero(W[k])
        C, Lo, Hi = np.ones((24, len(nz))), np.ones((24, len(nz))), np.ones((24, len(nz)))
        for q, j in enumerate(nz):
            a = OHLC.get(j)
            o0 = np.nan if a is None else a[k, 0, 0]
            if a is None or not np.isfinite(o0) or not np.isfinite(a[k, :, 3]).any():
                C[23, q] = Lo[23, q] = Hi[23, q] = 1 + R0[k, j]
                solo += 1
                continue
            c = pd.Series(a[k, :, 3]).ffill().fillna(o0).to_numpy()
            h = np.where(np.isfinite(a[k, :, 1]), a[k, :, 1], c)
            l = np.where(np.isfinite(a[k, :, 2]), a[k, :, 2], c)
            C[:, q], Hi[:, q], Lo[:, q] = c / o0, h / o0, l / o0
        G.append((nz, C, Lo, Hi))
    return G, solo


def simula_g1(g, G, d, mm, m_lev):
    """Conto del conto vero giorno per giorno con stop a -35% dal massimo (come la prova 158), ripartenza il primo lunedi' con data >= giorno stop + 3."""
    from research.programma6 import cinquantaseiesima as cs, seconda as sc
    W, giorni, F, costo, simboli = g["W"], g["giorni"], g["F"], g["costo"], g["simboli"]
    nd = len(giorni)
    lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
    cap = massimo = cap_fase = 1.0
    fuori_fino = -1
    capS, rit = np.zeros(nd + 1), np.zeros(nd)
    stop, liq1, fuori = [], 0, 0
    X = []
    nuova = True
    for k in range(nd):
        capS[k] = cap
        if k < fuori_fino:
            fuori += 1
            X.append(cap)
            continue
        if k == fuori_fino:
            cap_fase = massimo = cap
            nuova = True
        nz, C, Lo, Hi = G[k]
        w = W[k, nz] * m_lev * mm[k]
        if nuova and k > 0 and fuori_fino == k:
            W2 = np.vstack([np.zeros(W.shape[1]), W[k] * m_lev * mm[k]])
            s_, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([giorni[k], giorni[k]]), simboli, costo, ore_di=g["ore"])
            sp = float(s_[1])
        else:
            sp = sp_n[k]
        nuova = False
        Vc = 1 + (C - 1) @ w - sp
        peg = np.where(w > 0, Lo, Hi)
        Vw = 1 + (peg - 1) @ w - sp
        Pw = peg @ np.abs(w)
        l1 = np.flatnonzero(Vw <= MARGINE * Pw)
        h_stop, run_max = None, massimo
        for h in range(24):
            v = cap * Vc[h]
            run_max = max(run_max, v)
            if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                h_stop = h
                break
        last = 23 if h_stop is None else h_stop
        if len(l1) and l1[0] <= last:
            liq1 += 1
        X += [cap] + list(cap * Vc[:last + 1])
        if h_stop is None:
            r = lordo[k] - sp - fund[k]
            rit[k] = r
            cap *= 1 + r
            massimo = max(run_max, cap)
        else:
            chius = float((np.abs(w) * C[h_stop] * costo[nz]).sum())
            f = float(F[k, nz] @ w) * (h_stop + 1) / 24
            r = (Vc[h_stop] - 1) - f - chius
            rit[k] = r
            cap *= 1 + r
            fuori_fino = lun_ok(k + 3)
            stop.append(sc.data(int(giorni[k])))
    capS[nd] = cap
    cp = capS
    rg = cp[1:] / cp[:-1] - 1
    nw = nd // 7
    wk = cp[7::7][:nw] / cp[0:nd:7][:nw] - 1
    ws = pd.Series(wk, index=giorni[0::7][:nw])
    eqg = cp[1:]
    X = np.array(X)
    picco = np.maximum.accumulate(X)
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    return {"rendimento_composto": float(cp[-1] - 1), "discesa_fine_giorno": float((eqg / np.maximum.accumulate(np.concatenate([[1.0], eqg]))[1:] - 1).min()),
            "discesa_dentro_giorno_chiusure": float((X / picco - 1).min()), "stop_scatti": len(stop), "stop_date": stop, "giorni_fuori": int(fuori),
            "liquidazioni_1pc": int(liq1), "per_anno_composto": {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in sorted(set(anno))},
            "giorno_peggiore": float(rg.min()), "rit_giorni": rg}, ws


# ---------------------------------------------------------------- numeri
def sharpe_s(x) -> float:
    from research.programma6 import terza as te
    return float(te.numeri_settimana(pd.Series(np.asarray(x, float)))["sharpe"])


def sharpe_g(x) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(365))


def reg(prove, idv, par, n, mis, esito, note, cm, scala):
    prove.registra(ID, idv, par, scala, n, mis, esito, note=note, seme=SEME, commit=cm)


# ---------------------------------------------------------------- fase 1: dati, rho, m, cancello 0
def fase1(log=print):
    from research.programma6 import sesta as se
    from research.src import vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    warnings.filterwarnings("ignore")
    ctx = contesto_sviluppo()
    pan, ps = ctx["pan"], ctx["ps"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero((lun_all >= se.INIZIO) & (lun_all + 6 <= vault.GIORNO_FINE))
    nrow = int(righe[-1]) + 1
    lun_idx = lun_all - pan["t0"]
    # F5: rho a ogni lunedi' (anche prima del 2021, dove l'universo ha almeno 20 monete)
    rho5, nm5, vol5, btc5 = stato_rho("F5", pan, lun_idx[:nrow], [ps["U"][k].astype(bool) for k in range(nrow)], None)
    # G1
    g = contesto_g1()
    first_day_with_universe = int(lun_all[0])
    giorni_all = np.arange(first_day_with_universe, int(g["giorni"][-1]) + 1, dtype=np.int64)
    from research.programma7 import prima as pr
    Uall = pr.universo_del_giorno(giorni_all, lun_all, ps["U"])
    rho1, nm1, vol1, btc1 = stato_rho("G1", pan, giorni_all - pan["t0"], [Uall[i].astype(bool) for i in range(len(giorni_all))], None)
    log(f"[rho] {time.time() - t0:.0f}s F5 valori {np.isfinite(rho5).sum()}/{nrow}, G1 valori {np.isfinite(rho1).sum()}/{len(giorni_all)}")
    out = {}
    pd.DataFrame({"lunedi": lun_all[:nrow], "rho": rho5, "monete": nm5, "vol": vol5, "btc30": btc5}).to_csv(RIS / "rho_F5.csv", index=False)
    pd.DataFrame({"giorno": giorni_all, "rho": rho1, "monete": nm1, "vol": vol1, "btc30": btc1}).to_csv(RIS / "rho_G1.csv", index=False)
    mm = {}
    for s, rho in (("F5", rho5), ("G1", rho1)):
        for v in ("A", "B"):
            mm[f"{s}_{v}"] = moltiplicatori(rho, FIN_M[s][0], FIN_M[s][1], v)
    pd.DataFrame({"lunedi": lun_all[:nrow]} | {k: v for k, v in mm.items() if k.startswith("F5")}).to_csv(RIS / "m_F5.csv", index=False)
    pd.DataFrame({"giorno": giorni_all} | {k: v for k, v in mm.items() if k.startswith("G1")}).to_csv(RIS / "m_G1.csv", index=False)
    # --- cancello 0 (nessun rendimento delle varianti; F6 e VB servono solo come esposizioni)
    lg = lun_all[righe]
    f5base = b.conta(ctx, 1.0, nrow)["netto"].iloc[righe[0]:nrow]
    f6 = esposizione_f6(b.conta(ctx, 1.0, nrow)["netto"])[righe[0]:nrow]
    rr5 = rho5[righe[0]:nrow]
    gd = conta_g1(g, np.ones(len(g["giorni"])))["netto"]
    vbA, vbB = esposizione_vb(gd, 0.25), esposizione_vb(gd, 0.20)
    off = int(g["giorni"][0] - giorni_all[0])
    rr1 = rho1[off:off + len(g["giorni"])]

    def sp(a, c):
        ok = np.isfinite(a) & np.isfinite(c)
        return float(spearmanr(a[ok], c[ok]).statistic), int(ok.sum())
    canc = {"settimane_F5": len(righe), "giorni_G1": len(g["giorni"])}
    canc["spearman_rho_F6_F5"] = sp(rr5, f6)
    canc["spearman_rho_VB_A_G1"] = sp(rr1, vbA)
    canc["spearman_rho_VB_B_G1"] = sp(rr1, vbB)
    anni5, anni1 = anni_di(lg), pd.to_datetime(g["giorni"] * 86400, unit="s").year.to_numpy()
    for s, mk, an, sl in (("F5", "F5", anni5, slice(righe[0], nrow)), ("G1", "G1", anni1, slice(off, off + len(g["giorni"])))):
        for v in ("A", "B"):
            x = mm[f"{mk}_{v}"][sl]
            cambi = np.abs(np.diff(x)) > 0
            canc[f"{s}_{v}"] = {"quota_m_0,5": float((x == 0.5).mean()), "cambi_di_m_all_anno": float(cambi.sum() / (len(x) / (52 if s == "F5" else 365))),
                                "quota_passi_con_cambio": float(cambi.mean()), "spese_dei_cambi_alte": bool(cambi.mean() > 0.5), "passi_con_m_1": int((x == 1.0).sum())}
    canc["descrittivo"] = {"spearman_rho_vol30_F5": sp(rr5, vol5[righe[0]:nrow]), "spearman_rho_btc30_F5": sp(rr5, btc5[righe[0]:nrow]),
                           "spearman_rho_vol30_G1": sp(rr1, vol1[off:off + len(g["giorni"])]), "spearman_rho_btc30_G1": sp(rr1, btc1[off:off + len(g["giorni"])])}
    ferma = []
    if abs(canc["spearman_rho_F6_F5"][0]) >= 0.70:
        ferma.append("F5: |rho| con F6 >= 0,70")
    if max(abs(canc["spearman_rho_VB_A_G1"][0]), abs(canc["spearman_rho_VB_B_G1"][0])) >= 0.70:
        ferma.append("G1: |rho| con VB >= 0,70 (in almeno una delle due VB)")
    for s in ("F5", "G1"):
        for v in ("A", "B"):
            q = canc[f"{s}_{v}"]["quota_m_0,5"]
            if not 0.35 <= q <= 0.65:
                ferma.append(f"{s}_{v}: quota m=0,5 {q:.3f} fuori 35-65%")
    canc["ferma"] = ferma
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1))
    log(f"[cancello0] {time.time() - t0:.0f}s F6 {canc['spearman_rho_F6_F5'][0]:.2f} VB-A {canc['spearman_rho_VB_A_G1'][0]:.2f} VB-B {canc['spearman_rho_VB_B_G1'][0]:.2f} "
        f"quote m=0,5: " + " ".join(f"{k} {canc[k]['quota_m_0,5']:.2f}" for k in ("F5_A", "F5_B", "G1_A", "G1_B")) + f" ferma: {ferma}")
    return {"ctx": ctx, "g": g, "righe": righe, "nrow": nrow, "mm": mm, "canc": canc, "lun_all": lun_all, "off": off, "giorni_all": giorni_all}


def rr1_full(rho1, off, g):
    return rho1[off:off + len(g["giorni"])]


# ---------------------------------------------------------------- fase 2: la prova
def prova() -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, sesta as se, terza as te
    from research.src import prove, vault
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    P = fase1(log)
    if P["canc"]["ferma"]:
        log("CANCELLO 0 FERMA: " + "; ".join(P["canc"]["ferma"]))
        prove.registra(ID, "cancello0", {"regole": "9cf56e9"}, "settimanale e giornaliera", 0, {"ferma": P["canc"]["ferma"], "cancello0": P["canc"]}, "ferma_cancello0", note="nessun rendimento calcolato", seme=SEME, commit=cm)
        return 2
    ctx, g, righe, nrow, mm, off = P["ctx"], P["g"], P["righe"], P["nrow"], P["mm"], P["off"]
    simboli, costo, W5 = ctx["simboli"], ctx["costo"], ctx["W5"]
    ps = ctx["ps"]
    lg = ps["lunedi"][righe]
    anno = anni_di(lg)
    anni_tot = len(righe) * 7 / 365.25
    ng = len(g["giorni"])
    scalaF, scalaG = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora", "giornaliera, ordini limite con candele a 1 ora"
    par = lambda s, v: {"strategia": s, "variante": v, "finestra_giorni": FIN, "min_rendimenti": MIN_R, "min_monete": MIN_MON, "min_coppie_giorni": MIN_COP, "m": 0.5,
                        "mediana": f"{FIN_M[s][0]} {'settimane' if s == 'F5' else 'giorni'}, minimo {FIN_M[s][1]}", "esposizione": "200% e 300% con stop", "periodo": "2021-01-04..2024 (sviluppo)"}
    prove.registra(ID, "cancello0", {"regole": "9cf56e9"}, "settimanale e giornaliera", len(righe), P["canc"], "cancello0_passato", note="fatto prima di ogni rendimento delle varianti", seme=SEME, commit=cm)
    # ------------ F5 ------------
    ap_cache = {}

    def apertura_di(nome, W5m):
        def f(k):
            if (nome, k) not in ap_cache:
                W2 = np.vstack([np.zeros(W5.shape[1]), W5m[righe[k]]])
                s_, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ctx["ore"])
                ap_cache[(nome, k)] = float(s_[1])
            return ap_cache[(nome, k)]
        return f
    G5 = None
    ser, info, d200, st300, ser300 = {}, {}, {}, {}, {}
    vm = {"F5": {"riferimento": np.ones(nrow), "A": mm["F5_A"][:nrow], "B": mm["F5_B"][:nrow]}}
    for nome, mx in vm["F5"].items():
        tv = time.time()
        key = f"F5_{nome}"
        try:
            Wv = W5 * mx[:, None]
            d = b.conta(dict(ctx, W5=Wv), 1.0, nrow).iloc[righe[0]:nrow].copy()
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{key}_dettaglio.csv.gz")
            x.rename("netto").to_csv(RIS / f"settimane_{key}.csv.gz")
            ser[key], d200[key] = x, d
            m = misure(x, anni_tot)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "volatilita_annua": float(x.std(ddof=1) * math.sqrt(52)), "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum())}
            info[key] = m
            ctx2 = dict(ctx, W5=Wv * M300)
            tr3 = b.conta(ctx2, 1.0, nrow)
            d3 = tr3.iloc[righe[0]:nrow].copy()
            if G5 is None:
                G5, _ = b.rapporti_orari(ctx2, righe, lg, anno)
            s = b.simula(ctx2, righe, lg, G5, d3, 1.0, True, "lunedi", apertura_di(key, Wv * M300))
            m3, ws = b.metriche(s, lg, anno, d3["netto"].to_numpy())
            vault.controlla_serie(ws, "settimane")
            ws.rename("netto").to_csv(RIS / f"settimane_{key}_300_con_stop.csv.gz")
            m3["_rit"] = s["rit"]
            st300[key], ser300[key] = m3, ws
            log(f"[{key}] {time.time() - tv:.0f}s 200%: comp {m['rendimento_composto']:+.3f} disc {m['discesa_max']:.3f} sh {m['sharpe_52']:.2f} | 300% stop {m3['stop_scatti']} comp {m3['rendimento_composto']:+.2f} disc {m3['discesa_fine_settimana']:.3f}")
        except Exception as e:
            prove.registra(ID, key, par("F5", nome), scalaF, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            raise
    # ------------ G1 ------------
    G1h, solo = rapporti_orari_g1(g)
    log(f"[G1 ore] {time.time() - t0:.0f}s coppie solo-giorno {solo}")
    vm["G1"] = {"riferimento": np.ones(ng), "A": mm["G1_A"][off:off + ng], "B": mm["G1_B"][off:off + ng]}
    dg_netto = {}
    lunedi_g = g["giorni"][0::7][:ng // 7]
    for nome, mx in vm["G1"].items():
        tv = time.time()
        key = f"G1_{nome}"
        try:
            d = conta_g1(g, mx)
            dg_netto[key] = d["netto"].to_numpy()
            x = settimane_g1(d, g["giorni"])
            assert len(x) == len(righe) and np.array_equal(x.index.to_numpy(), lg), "settimane G1 diverse da F5"
            vault.controlla_serie(x, "settimane")
            d.assign(giorno=g["giorni"]).to_csv(RIS / f"giorni_{key}.csv.gz", index=False)
            x.rename("netto").to_csv(RIS / f"settimane_{key}.csv.gz")
            ser[key], d200[key] = x, d
            m = misure(x, anni_tot)
            m |= {"spese_annue": float(d["spese"].mean() * 365), "funding_annuo": float(d["funding"].mean() * 365), "giro_medio": float(d["giro"].mean()),
                  "volatilita_annua": float(x.std(ddof=1) * math.sqrt(52)), "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "sharpe_365_giorni": sharpe_g(d["netto"])}
            info[key] = m
            r3, ws = simula_g1(g, G1h, d_300(g, mx), mx, M300)
            vault.controlla_serie(ws, "settimane")
            ws.rename("netto").to_csv(RIS / f"settimane_{key}_300_con_stop.csv.gz")
            r3["_rit"] = ws.to_numpy()
            r3["sharpe_settimanale_da_equity"] = sharpe_s(ws.to_numpy())
            st300[key], ser300[key] = r3, ws
            log(f"[{key}] {time.time() - tv:.0f}s 200%: comp {m['rendimento_composto']:+.3f} disc {m['discesa_max']:.3f} sh {m['sharpe_52']:.2f} | 300% stop {r3['stop_scatti']} comp {r3['rendimento_composto']:+.2f} disc {r3['discesa_fine_giorno']:.3f}")
        except Exception as e:
            prove.registra(ID, key, par("G1", nome), scalaG, ng, {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            raise
    # ------------ parita' ------------
    parita = {}
    f5p = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0).reindex(lg)
    parita["F5_scarto_max_netto_vs_controllo_parita"] = float(np.abs(d200["F5_riferimento"]["netto"].to_numpy() - f5p["netto"].to_numpy()).max())
    gi = pd.read_csv(QUI / "risultati_prima" / "giorni_G1.csv.gz")
    gi = gi[gi["giorno"].isin(g["giorni"])].reset_index(drop=True)
    parita["G1_giorni_confrontati"] = [len(gi), ng]
    d1 = d200["G1_riferimento"]
    if len(gi) == ng and (gi["giorno"].to_numpy() == g["giorni"]).all():
        for c in ("lordo", "funding", "giro", "monete", "spese", "netto"):
            parita[f"G1_scarto_max_{c}"] = float(np.abs(d1[c].to_numpy().astype(float) - gi[c].to_numpy().astype(float)).max())
    log("[parita] " + json.dumps(parita))
    (RIS / "parita.json").write_text(json.dumps(parita, indent=1))
    # ------------ caso ------------
    caso = json.loads((RIS / "controllo_caso.json").read_text()) if (RIS / "controllo_caso.json").exists() else {}      # riprende dopo un'interruzione: stessi semi, stessi numeri
    for strat in ("F5", "G1"):
        for nome in ("A", "B"):
            key = f"{strat}_{nome}"
            if key in caso:
                caso[key]["percentile_della_variante"] = float((np.array(caso[key]["sharpe_caso"]) < info[key]["sharpe_52"]).mean() * 100)
                caso[key]["sharpe_variante"] = info[key]["sharpe_52"]
                continue
            sh = []
            tv = time.time()
            for i in range(1, N_CASO + 1):
                rng = np.random.default_rng(SEME + i)
                if strat == "F5":
                    mx = vm["F5"][nome].copy()
                    mx[righe[0]:nrow] = rng.permutation(mx[righe[0]:nrow])
                    d = b.conta(dict(ctx, W5=W5 * mx[:, None]), 1.0, nrow).iloc[righe[0]:nrow]
                    sh.append(sharpe_s(d["netto"]))
                else:
                    mx = rng.permutation(vm["G1"][nome])
                    sh.append(sharpe_s(settimane_g1(conta_g1(g, mx), g["giorni"])))
                if i % 25 == 0:
                    log(f"[caso {key}] {i}/{N_CASO} {time.time() - tv:.0f}s")
            sh = np.array(sh)
            s = info[key]["sharpe_52"]
            caso[key] = {"media": float(sh.mean()), "p95": float(np.percentile(sh, 95)), "percentile_della_variante": float((sh < s).mean() * 100), "sharpe_variante": s, "sharpe_caso": sh.tolist()}
            (RIS / "controllo_caso.json").write_text(json.dumps(caso, indent=1))
    # ------------ esame ------------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}
    mis_e = lambda k: {**te.numeri_settimana(ser[k]), "annuo": info[k]["annuo_composto"], "per_anno": info[k]["per_anno_composto"]}
    mis_e3 = lambda k: {**te.numeri_settimana(ser300[k]), "annuo": float((1 + (st300[k]["rendimento_composto"])) ** (1 / anni_tot) - 1), "per_anno": st300[k]["per_anno_composto"]}
    keys = list(ser)
    ex = ast.esame({f"253 {k}": ser[k] for k in keys}, {f"253 {k}": mis_e(k) for k in keys}, base=(serie_m, soli))
    ex3 = ast.esame({f"253 {k} 300": ser300[k] for k in keys}, {f"253 {k} 300": mis_e3(k) for k in keys}, base=(serie_m, soli))
    CH = ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")
    ivs = {k: ex["candidate"][f"253 {k}"]["in_vigore"] for k in keys}
    (RIS / "esame.json").write_text(json.dumps({"200": {k: {c: v.get(c) for c in CH} for k, v in ivs.items()},
                                                 "300_con_stop": {k: {c: ex3["candidate"][f"253 {k} 300"]["in_vigore"].get(c) for c in CH} for k in keys}}, indent=1, default=b.conv))
    # ------------ confronto e condizioni ------------
    confr, esiti = {}, {}
    for strat in ("F5", "G1"):
        rk = f"{strat}_riferimento"
        rif = ser[rk]
        for nome in ("A", "B"):
            k = f"{strat}_{nome}"
            v = ser[k]
            diff = (v - rif).to_numpy()
            i_max = int(np.argmax(diff))
            ma = np.ones(len(v), bool); ma[i_max] = False
            cs_, cr_ = float(np.prod(1 + v.to_numpy()[ma]) - 1), float(np.prod(1 + rif.to_numpy()[ma]) - 1)
            an = anni_di(v.index)
            pad = {int(a): float(np.prod(1 + v.to_numpy()[an == a]) - np.prod(1 + rif.to_numpy()[an == a])) for a in np.unique(an)}
            mi, mr = info[k], info[rk]
            s3, r3 = st300[k], st300[rk]
            diff3 = np.asarray(s3["_rit"], float) - np.asarray(r3["_rit"], float)
            iv, ir = ivs[k], ivs[rk]
            if ir["esito"] == "PROMETTENTE":
                c7 = bool(iv["esito"] == "PROMETTENTE")
            else:      # regola delle compagne: non peggiorare la base su nessun criterio dell'esame
                c7 = bool(iv["probabilita"] >= ir["probabilita"] and iv["t"] >= ir["t"] and iv["settimane_efficaci"] >= ir["settimane_efficaci"] - 1e-9
                          and (iv["ogni_anno_positivo"] or not ir["ogni_anno_positivo"]))
            cond = {"1_sharpe_piu_0,10": bool(mi["sharpe_52"] >= mr["sharpe_52"] + 0.10), "2_discesa_non_piu_profonda": bool(mi["discesa_max"] >= mr["discesa_max"] - 1e-12),
                    "3_diff_composto_positivo_3_anni_su_4_e_senza_migliore": bool(float(np.prod(1 + v.to_numpy()) - np.prod(1 + rif.to_numpy())) > 0 and sum(1 for x in pad.values() if x > 0) >= 3 and cs_ > cr_),
                    "4_sopra_p95_caso": bool(caso[k]["sharpe_variante"] > caso[k]["p95"]), "5_cancello0_passato": True,
                    "6_stop_300_non_piu_di_base": bool(s3["stop_scatti"] <= r3["stop_scatti"]), "7_esame_in_vigore_come_la_base": c7}
            confr[k] = {"condizioni": cond, "promettente": all(cond.values()), "t_robusto_differenza": nw_t(diff), "media_diff_settimanale": float(diff.mean()),
                        "composto_senza_max_diff": cs_, "composto_base_senza_max_diff": cr_, "diff_per_anno_composto": pad, "percentile_caso": caso[k]["percentile_della_variante"],
                        "stop_300": {"variante": s3["stop_scatti"], "base": r3["stop_scatti"], "comp_variante": s3["rendimento_composto"], "comp_base": r3["rendimento_composto"],
                                     "t_diff_300": nw_t(diff3), "liq_1pc_variante": s3["liquidazioni_1pc"], "liq_1pc_base": r3["liquidazioni_1pc"]},
                        "esame_in_vigore": {c: iv.get(c) for c in CH}, "esame_base": {c: ir.get(c) for c in CH}}
            esiti[k] = "promettente" if confr[k]["promettente"] else "non promettente"
    for k in keys:
        rr = info[k]
        mreg = {c: rr[c] for c in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio", "composto_senza_settimana_migliore", "costo_medio_per_unita_di_giro")}
        mreg["300_con_stop"] = {c: st300[k][c] for c in ("rendimento_composto", "stop_scatti", "liquidazioni_1pc") if c in st300[k]}
        mreg["esame_in_vigore"] = {c: ivs[k].get(c) for c in ("esito", "probabilita", "t")}
        if not k.endswith("riferimento"):
            mreg |= {"condizioni": confr[k]["condizioni"], "percentile_caso": caso[k]["percentile_della_variante"], "t_differenza": confr[k]["t_robusto_differenza"]}
        strat = k[:2]
        prove.registra(ID, k, par(strat, k.split("_")[1]), scalaF if strat == "F5" else scalaG, len(righe) if strat == "F5" else ng, mreg, esiti.get(k, "riferimento"), note="solo periodo di sviluppo", seme=SEME, commit=cm)
    pul = lambda o: {a: pul(c) for a, c in o.items() if not str(a).startswith("_") and a not in ("sharpe_caso", "rit_giorni", "stop_eventi")} if isinstance(o, dict) else o
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": P["canc"], "parita": parita, "misure": info, "stop_300": pul(st300), "confronto": confr, "esiti": esiti, "caso": pul(caso)}, indent=1, default=b.conv))
    for k in confr:
        c = confr[k]
        log(f"{k}: {esiti[k]} Sh {info[k]['sharpe_52']:.2f} vs {info[k[:2] + '_riferimento']['sharpe_52']:.2f} cond {''.join('1' if x else '0' for x in c['condizioni'].values())} t {c['t_robusto_differenza']:.2f} caso {c['percentile_caso']:.0f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


def d_300(g, mx):
    return conta_g1(g, mx * M300)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "prova"
    if modo == "cancello":
        fase1(lambda s: print(s, flush=True))
    else:
        sys.exit(prova())
