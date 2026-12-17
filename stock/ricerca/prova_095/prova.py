"""Prova 95: parità di rischio fra classi (SPY, titoli di Stato, oro, materie prime). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_095.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_095.prova --prova    # come sopra senza registrare
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "a2892de"  # HEAD al momento della verifica (le regole sono nel repository)
GIORNI = 252
FIN_VOL, FIN_COV = 63, 252
L_MIN, L_MAX = 0.5, 3.0
SPREAD_LEVA = 0.005          # 0,5% l'anno
COMM = 0.0005                # 0,05% a mercato
SCARTO = {"SPY": 0.0001}     # 0,01% su SPY, 0,02% sulle altre
SCARTO_ALTRE = 0.0002
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 9, {"N=6": 6, "N=92": 92}
ASSET = ["SPY", "TLT", "GLD", "DBC", "IEF", "TIP"]
CLASSI = {"V1": ["SPY", "TLT", "GLD", "DBC"], "V2": ["SPY", "TLT", "GLD", "DBC"], "V3": ["SPY", "IEF", "GLD", "DBC"],
          "V4": ["SPY", "IEF", "TIP", "GLD", "DBC"], "V5": ["SPY", "TLT", "GLD", "DBC"], "V6": ["SPY", "TLT", "GLD", "DBC"]}
VARIANTI = {"V1": "SPY TLT GLD DBC, pesi 1/vol63, leva alla vol dello SPY", "V2": "come V1 con parita' di rischio vera (covarianza 252)",
            "V3": "come V1 con IEF al posto di TLT", "V4": "come V1 con IEF e TIP al posto di TLT (5 classi)",
            "V5": "come V1 senza leva", "V6": "controllo a caso: pesi della V1 permutati ogni mese, 1000 estrazioni, seme 7"}
SCALA = "mese: segnale all'ultima chiusura del mese, ordini all'apertura del giorno dopo; rendimenti giornalieri AdjClose; conto su 252 giorni"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto9", "prob_N6", "prob_N92",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def _alpaca(s):
    d = pd.read_csv(DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_all.csv.gz", index_col=0)
    d.index = pd.to_datetime(d.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    return d["Close"], d["Open"]


def _yahoo(f, adj="AdjClose"):
    d = pd.read_csv(DATI / f, index_col=0, parse_dates=True)
    return d[adj], d["Open"] * d[adj] / d["Close"]


def carica():
    """Ritorna calendario, chiusure e aperture rettificate (6 classi), tutto fino al 31/12/2024 e dal 4/1/2016."""
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    fonti = {"SPY": (spy["Adj Close"], spy["Open"] * spy["Adj Close"] / spy["Close"]), "TLT": _yahoo("p61_yahoo_TLT.csv"),
             "DBC": _yahoo("p61_yahoo_DBC.csv"), "IEF": _yahoo("p28_yahoo_IEF.csv"), "GLD": _alpaca("GLD"), "TIP": _alpaca("TIP")}
    for s, (cl, op) in fonti.items():
        vault.controlla_serie(cl, prova=95)
    cal = vault.taglia(fonti["GLD"][0]).index
    cal = cal[cal >= "2016-01-04"]
    ch = pd.DataFrame({s: vault.taglia(fonti[s][0]).reindex(cal) for s in ASSET})
    ap = pd.DataFrame({s: vault.taglia(fonti[s][1]).reindex(cal) for s in ASSET})
    assert not ch.isna().any().any() and not ap.isna().any().any(), "giorni mancanti: " + str(ch.isna().sum().to_dict())
    assert cal.max() <= vault.FINE_SVILUPPO
    return cal, ch, ap


def segnali(cal) -> list:
    """Indici (righe) dell'ultimo giorno di borsa di ogni mese con 252 rendimenti alle spalle e un giorno dopo nel calendario."""
    per = cal.to_period("M")
    out = []
    for m in pd.unique(per):
        s = int(np.flatnonzero(per == m)[-1])
        if s >= FIN_COV and s + 1 < len(cal):
            out.append(s)
    return out


# ------------------------------------------------------------------ pesi e leva (solo dati fino alla riga s)
def vol(r: np.ndarray) -> np.ndarray:
    return r.std(axis=0, ddof=1)


def pesi_inversi(R, s, idx):
    v = vol(R[s - FIN_VOL + 1:s + 1][:, idx])
    w = 1.0 / v
    return w / w.sum()


def pesi_parita(R, s, idx):
    X = R[s - FIN_COV + 1:s + 1][:, idx]
    S = np.cov(X.T, ddof=1)
    n = len(idx)
    f = lambda y: 0.5 * np.exp(y) @ S @ np.exp(y) - np.log(np.exp(y)).sum() / n
    g = lambda y: np.exp(y) * (S @ np.exp(y)) - 1.0 / n
    y0 = np.log(1.0 / np.sqrt(np.diag(S))); y0 -= np.log(np.exp(y0).sum())
    res = minimize(f, y0, jac=g, method="BFGS", options={"gtol": 1e-12, "maxiter": 500})
    w = np.exp(res.x)
    return w / w.sum()


def leva(R, s, idx, w, senza_leva=False):
    if senza_leva:
        return 1.0
    p = R[s - FIN_VOL + 1:s + 1][:, idx] @ w
    return float(np.clip(R[s - FIN_VOL + 1:s + 1, 0].std(ddof=1) / p.std(ddof=1), L_MIN, L_MAX))


def piano(R, sig, nome):
    """Pesi (M,6) e leve (M,) di una variante (V1-V5)."""
    W = np.zeros((len(sig), len(ASSET))); L = np.zeros(len(sig))
    for m, s in enumerate(sig):
        idx = [ASSET.index(a) for a in CLASSI[nome]]
        w = pesi_parita(R, s, idx) if nome == "V2" else pesi_inversi(R, s, idx)
        W[m, idx] = w
        L[m] = leva(R, s, idx, w, senza_leva=(nome == "V5"))
    return W, L


# ------------------------------------------------------------------ simulazione (vettorizzata sulle estrazioni)
def simula(W, L, sig, ch, ap, c):
    """W (D,M,6) pesi, L (D,M) leve. Ritorna rendimenti giornalieri sul conto (D,T), costi, giorno di partenza, ordini.
    Ogni giorno: il vecchio resta chiusura-chiusura; nei giorni di ordine la parte cambiata guadagna apertura-chiusura."""
    n = len(ch); A = len(ASSET)
    C_ = ch.to_numpy(float); O_ = ap.to_numpy(float)
    r = np.vstack([np.full(A, np.nan), C_[1:] / C_[:-1] - 1])
    gap = np.vstack([np.full(A, np.nan), O_[1:] / C_[:-1] - 1])
    ro = C_ / O_ - 1
    k = np.array([COMM + (SCARTO["SPY"] if a == "SPY" else SCARTO_ALTRE) for a in ASSET])
    D = W.shape[0]
    eseg = {s + 1: m for m, s in enumerate(sig)}
    t0 = sig[0] + 1
    a = np.zeros((D, A)); cv = c.to_numpy(float)
    x = np.zeros((D, n - t0)); costi = np.zeros((D, n - t0)); ordini = np.zeros((D, n - t0), dtype=bool)
    fin_tot = np.zeros((D, n - t0))
    for t in range(t0, n):
        if t in eseg:
            m = eseg[t]
            pre = a * (1 + gap[t])
            Eo = 1 + (a * gap[t]).sum(axis=1)
            T = Eo[:, None] * (L[:, m][:, None] * W[:, m, :])
            costo = (np.abs(T - pre) * k).sum(axis=1)
            lev = T.sum(axis=1) / Eo
            fin = (lev - 1) * cv[t] + np.maximum(lev - 1, 0) * SPREAD_LEVA / GIORNI
            Ec = Eo + (T * ro[t]).sum(axis=1) - costo - fin
            a = T * (1 + ro[t]) / Ec[:, None]
            costi[:, t - t0] = costo; ordini[:, t - t0] = True
        else:
            lev = a.sum(axis=1)
            fin = (lev - 1) * cv[t] + np.maximum(lev - 1, 0) * SPREAD_LEVA / GIORNI
            Ec = 1 + (a * r[t]).sum(axis=1) - fin
            a = a * (1 + r[t]) / Ec[:, None]
        x[:, t - t0] = Ec - 1
        fin_tot[:, t - t0] = fin
    return x, costi, t0, ordini, fin_tot


# ------------------------------------------------------------------ esame
def composto(x):
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def valuta(nome, x, c, spy_r, tutti, caso_p95) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p9 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    soglia = C.soglia_sharpe(sr_prove, N_SCONTO)
    p_spy_sc = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"] + soglia)
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p9 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=9 {p9:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1" and not m["sharpe"] > caso_p95:
        motivi.append(f"Sharpe sotto il 95 percentile del controllo ({m['sharpe']:.2f} contro {caso_p95:.2f})")
    conto = (1 + x).prod() ** (GIORNI / len(x)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(conto), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto9": p9, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_sc, "soglia_sconto_N9": soglia, "sharpe_spy": msp["sharpe"],
            "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"], "per_anno_somma": ex["per_anno"],
            "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "motivi": motivi, "passa": not motivi}


# ------------------------------------------------------------------ registro
def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    try:
        c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        c = "?"
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    for f in (REGISTRO, RIS / "varianti.csv"):
        nuovo = not f.exists()
        with f.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLONNE)
            if nuovo:
                w.writeheader()
            w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome, par, r, ops, seme="nessuno", errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 95, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto9": _f(r["prob_sconto9"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N92": _f(r["prob_altri_N"]["N=92"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_spy_con_sconto": _f(r["prob_battere_spy_con_sconto"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, ch, ap = carica()
    n = len(cal)
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    R = np.vstack([np.full(len(ASSET), np.nan), ch.to_numpy(float)[1:] / ch.to_numpy(float)[:-1] - 1])
    sig = segnali(cal)
    piani = {v: piano(R, sig, v) for v in ("V1", "V2", "V3", "V4", "V5")}
    sims, errori = {}, {}
    for v, (W, L) in piani.items():
        try:
            sims[v] = simula(W[None], L[None], sig, ch, ap, c)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # controllo a caso (seme 7): pesi della V1 permutati ogni mese, stessa leva
    rng = np.random.default_rng(SEME)
    W1, L1 = piani["V1"]
    idx1 = [ASSET.index(a) for a in CLASSI["V1"]]
    W6 = np.zeros((N_CASO, len(sig), len(ASSET)))
    for q in range(N_CASO):
        for m in range(len(sig)):
            W6[q, m, idx1] = rng.permutation(W1[m, idx1])
    x6, _, t0, _, _ = simula(W6, np.tile(L1, (N_CASO, 1)), sig, ch, ap, c)
    giorni = cal[t0:]
    cT = c.iloc[t0:].to_numpy(float)
    ex6 = x6 - cT
    sh6 = ex6.mean(axis=1) / ex6.std(axis=1, ddof=1) * np.sqrt(GIORNI)
    spy_r = pd.Series(R[t0:, 0], index=giorni)
    c_s = c.iloc[t0:]
    xs = {v: pd.Series(s[0][0], index=giorni) for v, s in sims.items()}
    sh_v1 = E.sharpe(xs["V1"] - c_s)
    caso = {"mediana": float(np.median(sh6)), "p5": float(np.percentile(sh6, 5)), "p95": float(np.percentile(sh6, 95)), "min": float(sh6.min()), "max": float(sh6.max()),
            "rango_v1": float((sh6 < sh_v1).mean()), "v1": sh_v1}
    pd.DataFrame({"sharpe_oltre_contanti": sh6}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    tutti = [{"sharpe": E.sharpe(xs[v] - c_s), "giorni": len(c_s)} for v in xs]
    ris = {}
    for v in xs:
        try:
            ris[v] = valuta(v, xs[v], c_s, spy_r, tutti, caso["p95"])
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # ------------------------------------------------ accanto, senza giudicare
    spy_ex = E.misure(spy_r - c_s)
    r_ief = pd.Series(R[t0:, ASSET.index("IEF")], index=giorni)
    s6040 = 0.6 * spy_r + 0.4 * r_ief
    spy_vol = (xs["V1"].std() / spy_r.std())
    lev_spy = (spy_vol - 1) * c_s + max(spy_vol - 1, 0) * SPREAD_LEVA / GIORNI
    spy_stessa_vol = spy_vol * spy_r - lev_spy
    accanto = {}
    for nome, z in (("60_40", s6040), ("SPY_stessa_volatilita", spy_stessa_vol), ("SPY", spy_r)):
        mm = E.misure(z - c_s)
        accanto[nome] = {"sharpe_oltre": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"], "discesa": E.misure(z)["discesa_max"],
                         "per_anno_composto_oltre": {int(a): composto(s) for a, s in (z - c_s).groupby(giorni.year)}}
    accanto["SPY_stessa_volatilita"]["fattore"] = float(spy_vol)
    tlt_spy = {}
    cal_all = pd.DataFrame({"SPY": R[:, 0], "TLT": R[:, 1]}, index=cal).iloc[1:]
    for a, s in cal_all.groupby(cal_all.index.year):
        tlt_spy[int(a)] = float(s["SPY"].corr(s["TLT"]))
    anni3 = {v: {y: composto((xs[v] - c_s)[giorni.year == y]) for y in (2018, 2020, 2022)} for v in xs}
    anni3["SPY"] = {y: composto((spy_r - c_s)[giorni.year == y]) for y in (2018, 2020, 2022)}
    extra = {}
    for v in xs:
        _, costi, _, ordini, fin_t = sims[v]
        extra[v] = {"ordini_mesi": int(ordini[0].sum()), "costo_ordini_annuo": float(costi[0].sum() / len(giorni) * GIORNI), "costo_leva_annuo": float(fin_t[0].sum() / len(giorni) * GIORNI),
                    "leva_media": float(piani[v][1].mean()), "leva_min": float(piani[v][1].min()), "leva_max": float(piani[v][1].max()),
                    "mesi_leva_al_tetto": int((piani[v][1] >= L_MAX - 1e-9).sum()), "mesi_leva_al_minimo": int((piani[v][1] <= L_MIN + 1e-9).sum()),
                    "pesi_medi": {a: float(piani[v][0][:, i].mean()) for i, a in enumerate(ASSET)}}
    ctrl = ["# Controllo dei dati e del calendario (prova 95)", "",
            f"* calendario: {len(cal)} righe, {cal[0].date()} - {cal[-1].date()}; ultimo giorno <= 31/12/2024: {bool(cal[-1] <= vault.FINE_SVILUPPO)}; nessuna classe con giorni mancanti",
            f"* segnali: {len(sig)}, primo {cal[sig[0]].date()} (ordini {cal[sig[0] + 1].date()}), ultimo {cal[sig[-1]].date()}; il dicembre 2024 non genera ordini",
            f"* giorni di serie: {len(giorni)} ({giorni[0].date()} - {giorni[-1].date()})",
            f"* controllo a caso: seme {SEME}, {N_CASO} estrazioni, permutazioni dei pesi della V1"]
    (RIS / "controllo_dati.md").write_text("\n".join(ctrl) + "\n", encoding="utf-8")
    out = pd.DataFrame({f"{v}_sul_conto": xs[v] for v in xs}); out["SPY"] = spy_r; out["contanti"] = c_s
    out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "accanto": accanto, "corr_spy_tlt_per_anno": tlt_spy, "anni_2018_2020_2022": anni3,
                                                    "costi_e_leve": extra, "errori": errori}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "classi": CLASSI[v], "commissione": COMM, "scarto_spy": SCARTO["SPY"], "scarto_altre": SCARTO_ALTRE, "spread_leva": SPREAD_LEVA,
               "L_min": L_MIN, "L_max": L_MAX, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            rg = {"giorni": len(giorni), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto9": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=92": float("nan")}, "prob_battere_spy": float("nan"),
                  "prob_battere_spy_con_sconto": float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = f"Sharpe mediano; p95 {caso['p95']:.3f}; V1 {caso['v1']:.3f} rango {caso['rango_v1']:.3f}; min {caso['min']:.2f} max {caso['max']:.2f}"
            if registrare:
                registra(riga_da(v, par, rg, len(sig), seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                registra(riga_da(v, par, ris[v], int(sims[v][3][0].sum())))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p9 {rs['prob_sconto9']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    print(f"SPY: sharpe {spy_ex['sharpe']:.2f} annuo oltre {spy_ex['annuo_composto']*100:.1f}% dd {spy_ex['discesa_max']*100:.0f}%")
    print(f"caso: mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} V1 {caso['v1']:.2f} rango {caso['rango_v1']:.2f}")
    print("errori", errori)


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
