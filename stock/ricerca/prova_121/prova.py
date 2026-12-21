"""Prova 121: stop per operazione e fondi a leva (SSO, SPXL) sulle strategie lunghe 20, 50, 56, 96, 116, 34 (regole: REGOLE.md con i chiarimenti del 21/12).

Lanciare dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_121.prova
Scrive solo in stock/ricerca/prova_121/ (risultati/, varianti.csv, RISULTATI.md). Nessun dato dal 2 gennaio 2025. Seme 121.
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI, giornalieri_yahoo
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_096 import prova as p96
from stock.ricerca.prova_116 import prova as p116
from stock.ricerca.prova_118 import prova as p118

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
R = QUI.parent
SEME = 121
GIORNI = 252
SC = 0.0002            # scarto per lato (README)
SEC = 20.6e-6          # tassa SEC sulle vendite (la FINRA, circa 0,0002%, si trascura: limite scritto)
N_SPOST, K_MIN, K_MAX = 200, 21, 250
SCALA = "giorni di borsa; stop controllato alla chiusura, uscita all'apertura del giorno dopo; conto su 252 giorni"
BASI = {  # n: (file, colonna, tipo, costo d'ingresso scritto nella serie)
    20: ("prova_020/risultati/serie_nette.csv.gz", "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo", "chiusura", 0.0002),
    50: ("prova_050/risultati/serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori", "chiusura", 0.00015),
    56: ("prova_056/risultati/rendimenti_giornalieri.csv", "4", "chiusura", 0.0001),
    96: ("prova_096/risultati/rendimenti_giornalieri.csv", "V4", "apertura", None),
    116: ("prova_116/risultati/rendimenti_giornalieri.csv", "V5", "apertura", None),
    34: ("prova_034/risultati/serie_nette.csv.gz", "B premio|R=10|positivo|lungo_o_fuori", "chiusura", 0.0001),
}
SHARPE_ELENCO = {20: 0.91, 50: 0.74, 56: 0.74, 96: 0.91, 116: 0.79, 34: 1.08}
VARIANTI = {
    "V1": ("spy", "fisso", 0.03), "V2": ("spy", "fisso", 0.05), "V3": ("spy", "mobile", 0.05), "V4": ("spy", "mobile", 0.08),
    "V5": ("SSO", None, None), "V6": ("SPXL", None, None), "V7": ("SSO", "mobile", 0.10), "V8": ("SPXL", "mobile", 0.15),
}
DESCR = {"V1": "stop fisso -3% SPY", "V2": "stop fisso -5% SPY", "V3": "stop mobile -5% SPY", "V4": "stop mobile -8% SPY",
         "V5": "SSO senza stop", "V6": "SPXL senza stop", "V7": "SSO stop mobile -10%", "V8": "SPXL stop mobile -15%"}


# ------------------------------------------------------------------------------------------------ dati
class Inst:
    """Prezzi aggiustati di uno strumento allineati all'indice di una base: C chiusura, Cp chiusura del giorno prima, O apertura."""
    def __init__(self, C, O, idx):
        cal = C.index
        self.C = C.reindex(idx).to_numpy(float)
        self.Cp = C.shift(1).reindex(idx).to_numpy(float)
        self.O = O.reindex(idx).to_numpy(float)
        self.mancanti = int(np.isnan(self.C).sum() + np.isnan(self.Cp).sum() + np.isnan(self.O).sum())
        self.r = np.nan_to_num(self.C / self.Cp - 1)


def prezzi():
    y = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))
    Cy, Oy = y["Adj Close"].astype(float), (y["Open"] * y["Adj Close"] / y["Close"]).astype(float)
    a = p116.carica_spy()
    Ca, Oa = a["Close"].astype(float), a["Open"].astype(float)
    f = giornalieri_yahoo(["SSO", "SPXL"])
    F = {k: (d["AdjClose"].reindex(y.index).astype(float), d["AdjOpen"].reindex(y.index).astype(float)) for k, d in f.items()}
    return {"Y": (Cy, Oy), "A": (Ca, Oa), **F}


def carica_base(n, P):
    f, col, tipo, K = BASI[n]
    d = pd.read_csv(R / f, index_col=0, parse_dates=True)[col]
    s = vault.taglia(d).dropna(); s = s[s.index >= "2016-01-01"]
    idx = s.index
    if n == 96:
        q = vault.taglia(pd.read_csv(R / "prova_096/risultati/posizioni.csv", index_col=0, parse_dates=True))["V4_SPY"].reindex(idx).fillna(0.0).to_numpy(float)
    elif n == 116:
        q = vault.taglia(pd.read_csv(R / "prova_116/risultati/posizioni.csv", index_col=0, parse_dates=True))["V5_quota"].reindex(idx).fillna(0.0).to_numpy(float)
    else:
        nz = (s != 0).to_numpy(); entrata = nz & (np.abs(s.to_numpy() + K) < 1e-8)
        q = (nz & ~entrata).astype(float)
    c = contanti_giornalieri(idx).to_numpy(float)
    prezzo_spy = "A" if n in (20, 116) else "Y"
    return {"n": n, "tipo": tipo, "idx": idx, "q": q, "saved": s.to_numpy(float), "c": c, "spy": Inst(*P[prezzo_spy], idx),
            "SSO": Inst(*P["SSO"], idx), "SPXL": Inst(*P["SPXL"], idx), "yahoo": Inst(*P["Y"], idx)}


def operazioni(q):
    """(a, b): primo e ultimo giorno con quota > 0, gruppi consecutivi."""
    h = np.r_[False, q > 0, False]
    d = np.diff(h.astype(int))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


# ------------------------------------------------------------------------------------------------ conti
def x_chiusura(q, I, c, sc=SC, sec=SEC):
    """Base rifatta, tenuta da chiusura a chiusura: entra alla chiusura del giorno prima del primo giorno dentro, esce alla chiusura dell'ultimo."""
    x = c.copy()
    for a, b in operazioni(q):
        x[a:b + 1] = I.r[a:b + 1]
        if a > 0:
            x[a - 1] = c[a - 1] - sc
        x[b] -= sc + sec
    return x


def x_apertura(pos, I, c, sc=SC, sec=SEC):
    """Come serie_conto della prova 96: notte con la posizione vecchia, giorno con la nuova, contanti sulla parte non investita."""
    pv = np.r_[0.0, pos[:-1]]
    rn, ri = np.nan_to_num(I.O / I.Cp - 1), np.nan_to_num(I.C / I.O - 1)
    return pv * rn + pos * ri + (1 - (pv + pos) / 2) * c - np.abs(pos - pv) * sc - np.clip(pv - pos, 0, None) * sec


def x_base(B, I, q=None):
    q = B["q"] if q is None else q
    if B["n"] == 116:
        return x_116(B, I, q if I is B["spy"] else np.minimum(q, 1.0))
    return x_chiusura(q, I, B["c"]) if B["tipo"] == "chiusura" else x_apertura(np.minimum(q, 1.0), I, B["c"])


def x_116(B, I, w):
    rn = np.nan_to_num(I.O / I.Cp - 1); rn[0] = 0.0
    ri = np.nan_to_num(I.C / I.O - 1)
    return p116.simula(w, rn, ri, B["c"])["x"]


def x_salvata_121(B):
    """Base salvata, con i contanti nei giorni fermi (la base 121). Nelle 96 e 116 i contanti sono già dentro."""
    s = B["saved"].copy()
    if B["tipo"] == "chiusura":
        s = np.where(B["q"] > 0, s, s + B["c"])
    return s


def applica_stop(B, x0, I, regola, par):
    """Stop controllato alla chiusura; uscita all'apertura dopo; contanti fino alla fine dell'operazione originale. x0 = conto senza stop."""
    x = x0.copy(); c = B["c"]; q = B["q"]; n = len(x)
    aperto = B["tipo"] == "apertura"
    st = {"operazioni": 0, "stop": 0, "stesso_giorno": 0, "dopo": [], "per_anno": {}}
    for a, b in operazioni(q):
        st["operazioni"] += 1
        pe = I.O[a] if aperto else (I.C[a - 1] if a > 0 else I.Cp[0])
        cl = I.C[a:b + 1]
        if regola == "fisso":
            trig = cl / pe - 1 <= -par
        else:
            m = np.maximum.accumulate(np.r_[pe, cl])[1:]
            trig = cl / m - 1 <= -par
        t = np.flatnonzero(trig)
        if len(t) == 0 or t[0] + a >= b:
            continue
        d = a + t[0]
        st["stop"] += 1; st["stesso_giorno"] += int(d == a)
        st["per_anno"][B["idx"][d].year] = st["per_anno"].get(B["idx"][d].year, 0) + 1
        notte = I.O[d + 1] / I.C[d] - 1
        x[d + 1] = np.nan_to_num(q[d] * notte) + 0.5 * c[d + 1] - q[d] * (SC + SEC)
        fine = b + 1 if aperto else b
        x[d + 2:fine + 1] = c[d + 2:fine + 1]
        fin = I.O[b + 1] if aperto and b + 1 < n else I.C[b]
        st["dopo"].append(float(fin / I.C[d] - 1))
    return x, st


def variante(B, v, q=None, base_rifatta=False):
    """Conto giornaliero di una variante. V1-V4: serie salvata (o rifatta se base_rifatta) con lo stop sullo SPY; V5-V8: fondo."""
    strum, regola, par = VARIANTI[v]
    q = B["q"] if q is None else q
    if strum == "spy":
        I = B["spy"]
        x0 = x_base(B, I, q) if base_rifatta else x_salvata_121(B)
        return applica_stop(B, x0, I, regola, par)
    I = B[strum]
    x0 = x_base(B, I, q)
    if regola is None:
        return x0, {"operazioni": len(operazioni(q)), "stop": 0, "stesso_giorno": 0, "dopo": [], "per_anno": {}}
    return applica_stop(B, x0, I, regola, par)


def leva2(B):
    """Base a leva 2 di margine (contabilità della 118, prova_119/REGOLE.md): contanti una volta sola, prestito 6,75%, limite Alpaca 2 sulla lorda."""
    x = x_salvata_121(B); q = B["q"]; c = B["c"]; idx = B["idx"]
    cassa = np.where(q > 0, 0.0, c) if B["tipo"] == "chiusura" else c * np.clip(1 - q, 0, None)
    inside = np.clip(q - 1, 0, None) * p118.PRESTITO_116 if B["n"] == 116 else np.zeros(len(x))
    lorda = np.where(q > 0, q, 1.0)
    L = np.minimum(2.0, 2.0 / lorda); taglio = int((2.0 / lorda < 2.0 - 1e-12).sum())
    gc = np.r_[1, np.diff(idx.values).astype("timedelta64[D]").astype(int)].astype(float)
    out = np.array([p118.rendimento(L[t], L[t - 1] if t else L[t], x[t], cassa[t], q[t], inside[t], gc[t]) for t in range(len(x))])
    return out, taglio


# ------------------------------------------------------------------------------------------------ misure
def misure(x, spy, c):
    x = np.asarray(x, float); xs = pd.Series(x, index=spy.index)
    m = E.misure(xs); e = E.esame(xs, spy, contanti=pd.Series(c, index=spy.index))
    eq = np.cumprod(1 + x)
    return {"giorni": len(x), "annuo": m["annuo_composto"], "discesa": m["discesa_max"], "sharpe": e["misure"]["sharpe"],
            "t": e["in_vigore"]["t_robusto"], "anni_neg": e["esame"]["anni_non_positivi"], "annuo_oltre": e["misure"]["annuo_composto"],
            "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "passa": e["esame"]["passa_esame_e_confronto"], "motivi": e["esame"]["motivi"],
            "min_giorno": float(x.min()), "max_giorno": float(x.max()), "conto_min": float(eq.min()), "nan": int(np.isnan(x).sum())}


def misura_spy(spy):
    m = E.misure(spy)
    return {"annuo": m["annuo_composto"], "discesa": m["discesa_max"]}


def breve(x):
    eq = np.cumprod(1 + x)
    return float(eq[-1] ** (GIORNI / len(x)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def commit():
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (REGOLE 8afa370; codice non committato)"


COL = ["ora_utc", "prova", "base", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni", "stop",
       "annuo_conto", "discesa", "annuo_spy", "discesa_spy", "sharpe_oltre_contanti", "t_robusto", "anni_non_positivi", "prob_batte_spy", "criterio_proprietario", "esame", "esito", "note"]


def registra(r):
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COL)
        if nuovo:
            w.writeheader()
        w.writerow({k: r.get(k, "") for k in COL})


# ------------------------------------------------------------------------------------------------ controllo con le date spostate
def controllo_spostate(B, comb, rng_k):
    """Per ogni spostamento: (annuo, discesa) della base rifatta e di ogni variante rifatta, tutte sullo stesso q spostato."""
    out = {v: [] for v in ["base"] + comb}
    for k in rng_k:
        q = np.roll(B["q"], int(k))
        out["base"].append(breve(x_base(B, B["spy"], q)))
        for v in comb:
            if B["n"] == 116 and VARIANTI[v][1] is not None:
                continue
            x, _ = variante(B, v, q=q, base_rifatta=True) if VARIANTI[v][0] == "spy" else variante(B, v, q=q)
            out[v].append(breve(x))
    return {k: np.array(v) for k, v in out.items()}


def principale(registrare=True):
    RIS.mkdir(exist_ok=True)
    cm = commit(); ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    P = prezzi()
    righe, serie, note, quad, controlli = [], {}, [], {}, {}
    rng = np.random.default_rng(SEME)
    ks = rng.integers(K_MIN, K_MAX + 1, size=N_SPOST)          # un solo elenco di spostamenti, usato per ogni base (un massimo per estrazione)
    comb_tutte = []
    estr = {}
    for n in BASI:
        B = carica_base(n, P); idx = B["idx"]
        spy = pd.Series(B["yahoo"].r, index=idx)
        ms = misura_spy(spy)
        # quadratura: serie salvata con i giorni fermi a zero (letta come la 119) contro l'elenco
        e0 = E.esame(pd.Series(B["saved"], index=idx), spy, contanti=pd.Series(B["c"], index=idx))
        quad[n] = {"sharpe_salvata": e0["misure"]["sharpe"], "elenco": SHARPE_ELENCO[n], "scarto": e0["misure"]["sharpe"] - SHARPE_ELENCO[n]}
        xb = x_salvata_121(B)
        rifatta = x_base(B, B["spy"])
        quad[n].update({"scarto_rifatta_annuo": breve(rifatta)[0] - breve(xb)[0], "max_giorno_rifatta": float(np.abs(rifatta - xb).max()),
                        "mancanti_SSO": B["SSO"].mancanti, "mancanti_SPXL": B["SPXL"].mancanti, "giorni": len(idx), "operazioni": len(operazioni(B["q"]))})
        elenco = [("base121", xb, {"operazioni": len(operazioni(B["q"])), "stop": 0, "stesso_giorno": 0, "dopo": [], "per_anno": {}}, "base con i contanti nei giorni fermi")]
        for v in VARIANTI:
            if n == 116 and VARIANTI[v][1] is not None:
                continue
            x, st = variante(B, v)
            elenco.append((v, x, st, DESCR[v]))
        x2, tagli = leva2(B)
        elenco.append(("leva2", x2, {"operazioni": len(operazioni(B["q"])), "stop": 0, "stesso_giorno": 0, "dopo": [], "per_anno": {}}, f"base a leva 2 di margine (giorni tagliati da Alpaca {tagli})"))
        for fondo in ("SSO", "SPXL"):
            elenco.append((f"{fondo}_tenuto", np.nan_to_num(B[fondo].r), {"operazioni": 0, "stop": 0, "stesso_giorno": 0, "dopo": [], "per_anno": {}}, f"{fondo} tenuto, senza costi"))
        elenco.append(("SPY_tenuto", spy.to_numpy(float), {"operazioni": 0, "stop": 0, "stesso_giorno": 0, "dopo": [], "per_anno": {}}, "SPY tenuto"))
        for v, x, st, d in elenco:
            m = misure(x, spy, B["c"])
            crit = bool(m["annuo"] > ms["annuo"] and m["annuo"] > 0.144 and m["discesa"] >= ms["discesa"] and m["discesa"] >= -0.34)
            serie[f"{n}_{v}"] = pd.Series(x, index=idx)
            r = {"base": n, "variante": v, "descr": d, **m, "annuo_spy": ms["annuo"], "discesa_spy": ms["discesa"], "criterio": crit,
                 "n_op": st["operazioni"], "n_stop": st["stop"], "stop_stesso_giorno": st["stesso_giorno"],
                 "quota_fermate": st["stop"] / st["operazioni"] if st["operazioni"] else 0.0,
                 "guadagno_dopo_stop": float(np.mean(st["dopo"])) if st["dopo"] else float("nan"), "stop_per_anno": json.dumps(st["per_anno"], sort_keys=True)}
            righe.append(r)
            if registrare:
                par = {"base": n, "variante": v, "regola": VARIANTI.get(v)}
                registra({"ora_utc": ora(), "prova": 121, "base": n, "variante": v, "parametri": json.dumps(par, default=str),
                          "impronta_parametri": hashlib.sha1(json.dumps(par, default=str, sort_keys=True).encode()).hexdigest()[:10],
                          "scala_di_tempo": SCALA, "commit": cm, "seme": SEME, "giorni": m["giorni"], "operazioni": st["operazioni"], "stop": st["stop"],
                          "annuo_conto": round(m["annuo"], 5), "discesa": round(m["discesa"], 5), "annuo_spy": round(ms["annuo"], 5), "discesa_spy": round(ms["discesa"], 5),
                          "sharpe_oltre_contanti": round(m["sharpe"], 3), "t_robusto": round(m["t"], 2), "anni_non_positivi": ",".join(map(str, m["anni_neg"])),
                          "prob_batte_spy": round(m["p_spy"], 3), "criterio_proprietario": crit, "esame": m["passa"], "esito": "ok", "note": d})
        # controllo con le date spostate (solo le 8 varianti: 116 solo V5 e V6)
        comb = [v for v in VARIANTI if not (n == 116 and VARIANTI[v][1] is not None)]
        estr[n] = (controllo_spostate(B, comb, ks), comb, ms, spy, B)
    # ------- controllo: differenza variante - base, vera contro spostata
    ris_c = []; nulli = {}
    for n, (S, comb, ms, spy, B) in estr.items():
        vere = {r["variante"]: r for r in righe if r["base"] == n}
        # base rifatta vera
        b_ann, b_dd = breve(x_base(B, B["spy"]))
        for v in comb:
            if VARIANTI[v][0] == "spy":
                xv, _ = variante(B, v, base_rifatta=True)
            else:
                xv, _ = variante(B, v)
            va, vd = breve(xv)
            da = S[v][:, 0] - S["base"][:, 0]; dd = S[v][:, 1] - S["base"][:, 1]
            p95a, p95d = float(np.percentile(da, 95)), float(np.percentile(dd, 95))
            ris_c.append({"base": n, "variante": v, "diff_annuo_vera": va - b_ann, "p95_diff_annuo_spostate": p95a, "oltre_p95_annuo": bool(va - b_ann > p95a),
                          "diff_discesa_vera": vd - b_dd, "p95_diff_discesa_spostate": p95d, "oltre_p95_discesa": bool(vd - b_dd > p95d)})
            ann_s, dd_s = S[v][:, 0], S[v][:, 1]
            sc = np.where(dd_s >= max(ms["discesa"], -0.34), ann_s - ms["annuo"], -np.inf)
            nulli.setdefault(n, {})[v] = sc
    pd.DataFrame(ris_c).to_csv(RIS / "controllo_date_spostate.csv", index=False)
    tutti = np.vstack([s for d in nulli.values() for s in d.values()])
    massimo_nullo = tutti.max(axis=0)
    cand = [r for r in righe if r["criterio"] and r["variante"] in VARIANTI]
    M1, M2 = sum(1 for r in righe if r["variante"] in VARIANTI), sum(1 for r in righe if r["variante"] in VARIANTI) + 330
    for r in righe:
        if r["variante"] in VARIANTI:
            r["sidak_M42"] = r["p_spy"] ** M1; r["sidak_M372"] = r["p_spy"] ** M2
            sc = r["annuo"] - r["annuo_spy"]
            r["prob_massimo_nullo"] = float(1 - (massimo_nullo >= sc).mean()) if r["criterio"] else float("nan")
    pd.DataFrame(righe).to_csv(RIS / "riepilogo.csv", index=False)
    pd.DataFrame(serie).to_csv(RIS / "serie_giornaliere.csv.gz", index_label="Date")
    json.dump({"quadratura": quad, "M": [M1, M2], "massimo_nullo_mediana": float(np.median(massimo_nullo[np.isfinite(massimo_nullo)])) if np.isfinite(massimo_nullo).any() else None,
               "estrazioni_senza_candidata_nulla": int((~np.isfinite(massimo_nullo)).sum())}, open(RIS / "controlli.json", "w"), indent=1, default=str)
    return righe, ris_c, quad, massimo_nullo


if __name__ == "__main__":
    righe, ris_c, quad, mn = principale(registrare="--prova" not in sys.argv)
    print("righe", len(righe), "controlli", len(ris_c))
    for n, q in quad.items():
        print(n, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in q.items() if k in ("scarto", "scarto_rifatta_annuo", "max_giorno_rifatta", "operazioni", "mancanti_SSO", "mancanti_SPXL")})
