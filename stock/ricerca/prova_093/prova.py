"""Prova 93: arbitraggio statistico sui residui (Avellaneda e Lee). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_093.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_093.prova --prova    # come sopra senza registrare
    python3 -m stock.ricerca.prova_093.prova --poche    # solo per provare: 20 estrazioni del controllo, senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024 (stock/VAULT.md). Seme 7 (controllo a caso).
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

from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = dc.DATI
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
CACHE = Path("/tmp/claude-0/s/783908924507/scratchpad/p93")
COMMIT_REGOLE = "(da REGOLE.md del 17/12/2026)"
INIZIO = "2016-01-04"
LATO, SLIP_T, SLIP_S, SEC = 0.0001, 0.0002, 0.0001, 0.0000206
PREST_T, PREST_S = 0.02, 0.01
GIORNI = 252
N_FATTORI, FIN_CORR, FIN_RES = 15, 252, 60
B_MAX = 0.9672
ENTRA, ESCE_L, ESCE_S = 1.25, -0.50, 0.75
ENTRA_4, ESCE_4 = 2.0, 0.50
PESO, MAX_LATO, COPERTURA_MAX, TENUTA_5 = 0.01, 100, 0.3, 5
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 9, {"N=6": 6, "N=91": 91}
SCALA = "giorni di borsa (righe di SPY.csv); decisione alla chiusura di t, ordini all'apertura di t+1, rendimenti apertura su apertura"
VARIANTI = {"V1": "componenti, soglie articolo 1,25/0,50/0,75", "V2": "ETF di settore (9 SPDR), soglie articolo",
            "V3": "componenti con rendimenti corretti per il volume", "V4": "componenti, entrata |s|>2,0, uscita |s|<0,5",
            "V5": "componenti, tenuta massima 5 giorni", "V6": "controllo a caso: verso sorteggiato, 1000 estrazioni, seme 7"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto9", "prob_N6", "prob_N91",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]
ETF = dc.SETTORI


# ------------------------------------------------------------------ dati
class Mondo:
    def __init__(self):
        spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(spy)
        spy = vault.taglia(spy)
        spy = spy[spy.index >= INIZIO]
        self.cal = spy.index
        n = len(self.cal)
        g = pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", usecols=["simbolo", "ora", "Open", "Close", "Volume"], dtype={"simbolo": str},
                        keep_default_na=False, parse_dates=["ora"])
        g = vault.taglia(g.set_index("ora")).reset_index()
        Cc = g.pivot(index="ora", columns="simbolo", values="Close").reindex(self.cal)
        O = g.pivot(index="ora", columns="simbolo", values="Open").reindex(self.cal, columns=Cc.columns)
        V = g.pivot(index="ora", columns="simbolo", values="Volume").reindex(self.cal, columns=Cc.columns)
        self.simboli = list(Cc.columns) + ["__SPY__"]
        self.spy = len(self.simboli) - 1
        adj = spy["Adj Close"]
        Cc = Cc.copy(); O = O.copy(); V = V.copy()
        Cc["__SPY__"] = adj; O["__SPY__"] = spy["Open"] * adj / spy["Close"]; V["__SPY__"] = np.nan
        vault.controlla_serie(Cc)
        self.O, self.Cn, self.V = O.to_numpy(float), Cc.to_numpy(float), V.to_numpy(float)
        self.OF = pd.DataFrame(self.O).ffill().to_numpy(float)
        prev = np.vstack([np.full((1, self.Cn.shape[1]), np.nan), self.Cn[:-1]])
        with np.errstate(divide="ignore", invalid="ignore"):
            self.RETN = self.Cn / prev - 1.0
        self.RETN[~np.isfinite(self.RETN)] = np.nan
        # fondi settoriali (solo i file già in casa, nessun scaricamento)
        ys = dc.giornalieri_yahoo(ETF)
        Em = pd.concat({s: ys[s]["AdjClose"] for s in ETF}, axis=1).reindex(self.cal)
        vault.controlla_serie(Em)
        self.ETFR = Em.pct_change(fill_method=None).to_numpy(float)
        # universo del mese
        u = dc.universo_mensile(500)
        u = u[u["mese"] <= vault.FINE_SVILUPPO]
        col = {s: j for j, s in enumerate(self.simboli)}
        mese_riga = pd.PeriodIndex(self.cal, freq="M").to_timestamp()
        per_mese = {m: [col[s] for s in gr["simbolo"] if s in col] for m, gr in u.groupby("mese")}
        self.inuniv = np.zeros((n, len(self.simboli)), bool)
        for i, m in enumerate(mese_riga):
            for j in per_mese.get(m, []):
                self.inuniv[i, j] = True
        tit = dc.elenco_titoli().set_index("simbolo")
        self.vendibile = np.array([bool(tit["vendibile_scoperto"].get(s, False)) if s in tit.index else False for s in self.simboli])
        self.n = n


# ------------------------------------------------------------------ punteggi (nessun dato dopo t)
def conta_piene(R: np.ndarray, fin: int) -> np.ndarray:
    """piena[t, j] = vero se i rendimenti delle righe t-fin+1..t sono tutti presenti."""
    nan = np.isnan(R).astype(np.int32)
    cs = np.vstack([np.zeros((1, R.shape[1]), np.int32), np.cumsum(nan, axis=0)])
    n = R.shape[0]
    out = np.zeros(R.shape, bool)
    for t in range(fin - 1, n):
        out[t] = (cs[t + 1] - cs[t + 1 - fin]) == 0
    return out


def ar1_punteggio(X: np.ndarray):
    """X = residui cumulati (60 x m). Ritorna (s, b, valido). Processo che si smorza X(k+1) = a + b X(k) + errore (articolo)."""
    x, y = X[:-1], X[1:]
    xm, ym = x.mean(0), y.mean(0)
    dx = x - xm
    vx = (dx * dx).sum(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        b = (dx * (y - ym)).sum(0) / vx
        a = ym - b * xm
        res = y - a - b * x
        vz = (res * res).sum(0) / (len(x) - 2)
        sig = np.sqrt(vz / (1 - b * b))
        m = a / (1 - b)
        s = (X[-1] - m) / sig
    valido = np.isfinite(s) & (b > -1) & (b < 1) & (sig > 0) & (vx > 0)
    return s, b, valido


def beta_spy(W60: np.ndarray, sp60: np.ndarray) -> np.ndarray:
    d = W60 - W60.mean(0)
    ds = sp60 - sp60.mean()
    with np.errstate(divide="ignore", invalid="ignore"):
        return (d * ds[:, None]).sum(0) / (ds @ ds)


def calcola_punteggi(Rm: np.ndarray, inuniv: np.ndarray, spy_col: int, etf: np.ndarray | None = None, t0: int = FIN_CORR, t1: int | None = None):
    """Rm = rendimenti (righe = giorni, colonne = azioni + SPY; NaN dove manca). etf = rendimenti dei fondi (righe come Rm) oppure None (componenti).
    Ritorna S (punteggio neutro, NaN dove non si calcola), ENT (puo' entrare), B (beta verso SPY a 60 giorni). La riga t usa solo le righe <= t."""
    n, N = Rm.shape
    t1 = n - 2 if t1 is None else t1
    piena252, piena60 = conta_piene(Rm, FIN_CORR), conta_piene(Rm, FIN_RES)
    if etf is not None:
        etf_pieno = conta_piene(etf, FIN_CORR)
    S = np.full((n, N), np.nan); ENT = np.zeros((n, N), bool); B = np.full((n, N), np.nan)
    sp = Rm[:, spy_col]
    for t in range(max(t0, FIN_CORR), t1 + 1):
        ok252 = piena252[t] & inuniv[t]
        ok252[spy_col] = False
        U = np.flatnonzero(ok252)
        if len(U) < N_FATTORI + 5:
            continue
        W = Rm[t - FIN_CORR + 1:t + 1][:, U]
        if etf is None:
            sd = W.std(0, ddof=1)
            buoni = sd > 0
            U, W, sd = U[buoni], W[:, buoni], sd[buoni]
            Z = (W - W.mean(0)) / sd
            Cm = Z.T @ Z / (FIN_CORR - 1)
            _, v = np.linalg.eigh(Cm)
            Q = v[:, -N_FATTORI:] / sd[:, None]
            F = Rm[t - FIN_RES + 1:t + 1][:, U] @ Q
            cand = np.flatnonzero(piena60[t])
            cand = cand[cand != spy_col]
            Y = Rm[t - FIN_RES + 1:t + 1][:, cand]
            coef = np.linalg.lstsq(F, Y, rcond=None)[0]
            eps = Y - F @ coef
        else:
            Em = etf[t - FIN_CORR + 1:t + 1]
            ok_e = etf_pieno[t]
            if not ok_e.any():
                continue
            cand = np.flatnonzero(piena252[t])
            cand = cand[cand != spy_col]
            Wc = Rm[t - FIN_CORR + 1:t + 1][:, cand]
            sdw, sde = Wc.std(0, ddof=1), Em[:, ok_e].std(0, ddof=1)
            Zw = (Wc - Wc.mean(0)) / np.where(sdw > 0, sdw, np.nan)
            Ze = (Em[:, ok_e] - Em[:, ok_e].mean(0)) / sde
            cor = Zw.T @ Ze / (FIN_CORR - 1)
            cor = np.where(np.isfinite(cor), cor, -9)
            best = np.flatnonzero(ok_e)[cor.argmax(1)]
            keep = cor.max(1) > -9
            cand, best = cand[keep], best[keep]
            e60 = etf[t - FIN_RES + 1:t + 1][:, best]
            Y = Rm[t - FIN_RES + 1:t + 1][:, cand]
            beta = (Y * e60).sum(0) / (e60 * e60).sum(0)
            eps = Y - beta * e60
        X = np.cumsum(eps, axis=0)
        s, b, val = ar1_punteggio(X)
        inu = inuniv[t][cand] & val
        if inu.sum() < 20:
            continue
        s = s - s[inu].mean()
        S[t, cand[val]] = s[val]
        ENT[t, cand] = val & inuniv[t][cand] & piena252[t][cand] & (b < B_MAX)
        B[t, cand] = beta_spy(Rm[t - FIN_RES + 1:t + 1][:, cand], sp[t - FIN_RES + 1:t + 1])
    return S, ENT, B


# ------------------------------------------------------------------ posizioni
def posizioni(S, ENT, vend, openpx, entra=ENTRA, esce_l=ESCE_L, esce_s=ESCE_S, tenuta=None, t0=FIN_CORR):
    """P[d, j] = peso (+1%, -1%, 0) tenuto dall'apertura di d all'apertura di d+1. Decisione alla chiusura di t, ordine all'apertura di t+1."""
    n, N = S.shape
    P = np.zeros((n, N))
    pos = np.zeros(N); age = np.zeros(N)
    for t in range(t0, n - 2):
        s = S[t]
        ok = np.isfinite(s)
        age = np.where(pos != 0, age + 1, 0)
        with np.errstate(invalid="ignore"):
            ex = ((pos == 1) & (~ok | (s > esce_l))) | ((pos == -1) & (~ok | (s < esce_s)))
        tempo = (pos != 0) & (age >= tenuta) if tenuta else np.zeros(N, bool)
        nuovo = np.where(ex | tempo, 0.0, pos)
        ordinabile = np.isfinite(openpx[t + 1]) & (openpx[t + 1] > 0)
        with np.errstate(invalid="ignore"):
            cl = ENT[t] & ok & (s < -entra) & (nuovo == 0) & ~tempo & ordinabile
            cs = ENT[t] & ok & (s > entra) & (nuovo == 0) & ~tempo & ordinabile & vend
        nuovo[cl] = 1; nuovo[cs] = -1
        for lato in (1, -1):
            idx = np.flatnonzero(nuovo == lato)
            if len(idx) > MAX_LATO:
                estr = -lato * s[idx]
                estr = np.where(np.isfinite(estr), estr, -np.inf)
                tieni = idx[np.argsort(-estr, kind="stable")[:MAX_LATO]]
                nuovo[idx] = 0
                nuovo[tieni] = lato
        age = np.where((nuovo != 0) & (nuovo == pos), age, 0)
        pos = nuovo
        P[t + 1] = pos * PESO
    return P


def operazioni(P: np.ndarray):
    """Serie di giorni consecutivi con lo stesso segno: (colonna, inizio, fine, segno) e matrice degli id (0 = nessuna)."""
    n, N = P.shape
    ids = np.zeros((n, N), np.int32)
    runs = []
    sg = np.sign(P)
    for j in np.flatnonzero((sg != 0).any(0)):
        d = 0
        while d < n:
            if sg[d, j] != 0:
                a = d
                while d + 1 < n and sg[d + 1, j] == sg[a, j]:
                    d += 1
                runs.append((j, a, d, int(sg[a, j])))
                ids[a:d + 1, j] = len(runs)
            d += 1
    return runs, ids


# ------------------------------------------------------------------ motore
def simula(M: Mondo, P: np.ndarray, B: np.ndarray, c: np.ndarray, prest=(PREST_T, PREST_S), cols=None, costi=True) -> dict:
    """Conto giornaliero. Riga d: tenuto dall'apertura di d all'apertura di d+1. Gamba SPY = -beta del portafoglio (|.|<=0,3)."""
    n = M.n
    if cols is None:
        cols = np.flatnonzero((P != 0).any(0))
    H = P[:, cols].copy()
    Lg = np.where(H > 0, H, 0).sum(1); Sh = np.where(H < 0, -H, 0).sum(1)
    fL = np.minimum(1.0, 1.0 / np.maximum(Lg, 1e-12)); fS = np.minimum(1.0, 1.0 / np.maximum(Sh, 1e-12))
    H = np.where(H > 0, H * fL[:, None], H * fS[:, None])
    Bh = np.vstack([np.zeros((1, len(cols))), B[:-1][:, cols]])           # beta calcolato alla chiusura di d-1, usato dal giorno d
    Bh = np.nan_to_num(Bh)
    hs = np.clip(-(H * Bh).sum(1), -COPERTURA_MAX, COPERTURA_MAX)
    Hm = np.hstack([H, hs[:, None]])
    idx = np.append(cols, M.spy)
    OF = M.OF[:, idx]
    rr = np.zeros((n, len(idx)))
    with np.errstate(divide="ignore", invalid="ignore"):
        rr[:-1] = OF[1:] / OF[:-1] - 1.0
    rr = np.nan_to_num(rr)
    lordo = (Hm * rr).sum(1)
    slip = np.append(np.full(len(cols), SLIP_T), SLIP_S)
    dH = np.diff(np.vstack([np.zeros((1, Hm.shape[1])), Hm]), axis=0)
    costo = ((np.abs(dH) * (LATO + slip)).sum(1) + SEC * np.where(dH < 0, -dH, 0).sum(1)) if costi else np.zeros(n)
    rate = np.append(np.full(len(cols), prest[0]), prest[1]) / GIORNI
    pr = (np.where(Hm < 0, -Hm, 0.0) * rate).sum(1) if costi else np.zeros(n)
    x = c + lordo - costo - pr
    ordini = int((np.abs(dH) > 1e-12).sum())
    return {"x": x, "g": lordo, "costo": costo, "prestito": pr, "ordini": ordini, "H": Hm, "tetto": int(((Lg > 1 + 1e-12) | (Sh > 1 + 1e-12)).sum())}


def sharpe_np(v) -> float:
    v = np.asarray(v, float)
    return float(v.mean() / v.std(ddof=1) * np.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p9 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    sconto = C.soglia_sharpe(sr_prove, N_SCONTO)
    p_spy_s = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"] + sconto)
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
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f}; con sconto {p_spy_s:.2f})")
    xo, so = x - c.reindex(x.index), spy_r - c.reindex(spy_r.index)
    so = so.reindex(xo.index)
    beta = float(np.cov(xo, so)[0, 1] / np.var(so, ddof=1)); corr = float(np.corrcoef(xo, so)[0, 1])
    mix = 0.8 * so + 0.2 * xo
    mm = E.misure(mix)
    n_mix = max(3, int(round(len(mix) * E.rapporto_robusto(mix, E.RITARDI))))
    p_mix = E.prob_non_fortuna(mm["sharpe"], n_mix, mm["asimmetria"], mm["curtosi"], soglia_annua=msp["sharpe"])
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    anni3 = {int(y): {"variante": composto(xo[xo.index.year == y]), "spy": composto(so[so.index.year == y])} for y in (2018, 2020, 2022)}
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto9": p9, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"],
            "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_s, "soglia_sconto_N9": sconto, "sharpe_spy": msp["sharpe"],
            "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "anni_2018_2020_2022": anni3,
            "beta_spy": beta, "corr_spy": corr, "mix_20_80": {"sharpe": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"], "prob_battere_spy": p_mix},
            "motivi": motivi, "passa": not motivi}


def sotto_periodo(x, c, spy_r, ini, fin) -> dict:
    s = lambda z: z[(z.index >= ini) & (z.index <= fin)]
    xs = s(x); a = xs - c.reindex(xs.index)
    ss = s(spy_r); b = ss - c.reindex(ss.index)
    ma, mb = E.misure(a), E.misure(b)
    return {"giorni": len(xs), "sharpe_oltre": ma["sharpe"], "annuo_composto_oltre": ma["annuo_composto"], "discesa": ma["discesa_max"],
            "spy_sharpe_oltre": mb["sharpe"], "spy_annuo_composto_oltre": mb["annuo_composto"]}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 93, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto9": _f(r["prob_sconto9"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N91": _f(r["prob_altri_N"]["N=91"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r.get("prob_battere_spy_con_sconto", float("nan"))),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def punteggi_in_cache(M, nome, Rm, etf=None):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"punteggi_{nome}.npz"
    if f.exists():
        d = np.load(f)
        return d["S"], d["ENT"], d["B"]
    S, ENT, B = calcola_punteggi(Rm, M.inuniv, M.spy, etf)
    np.savez_compressed(f, S=S, ENT=ENT, B=B)
    return S, ENT, B


def principale(registrare: bool = True, n_caso: int = N_CASO):
    RIS.mkdir(exist_ok=True)
    M = Mondo()
    cal, n = M.cal, M.n
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c = c_all.to_numpy(float)
    errori = {}
    # punteggi
    Rv = M.RETN.copy()
    vol = M.V
    with np.errstate(divide="ignore", invalid="ignore"):
        mv = pd.DataFrame(vol).shift(1).rolling(10).mean().to_numpy(float)
        Rv = M.RETN * mv / np.where(vol > 0, vol, np.nan)
    Rv[:, M.spy] = M.RETN[:, M.spy]
    Rv[~np.isfinite(Rv)] = np.nan
    pun = {}
    for nome, Rm, etf in (("comp", M.RETN, None), ("etf", M.RETN, M.ETFR), ("vol", Rv, None)):
        try:
            pun[nome] = punteggi_in_cache(M, nome, Rm, etf)
        except Exception as e:
            errori[nome] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    spec = {"V1": ("comp", {}), "V2": ("etf", {}), "V3": ("vol", {}), "V4": ("comp", {"entra": ENTRA_4, "esce_l": -ESCE_4, "esce_s": ESCE_4}),
            "V5": ("comp", {"tenuta": TENUTA_5})}
    sim, P_v = {}, {}
    ini = int(np.searchsorted(cal.to_numpy("datetime64[D]"), np.datetime64("2017-01-01")))
    for v, (nome, kw) in spec.items():
        try:
            S, ENT, B = pun[nome]
            P = posizioni(S, ENT, M.vendibile, M.O, **kw)
            P_v[v] = (P, B)
            sim[v] = simula(M, P, B, c)
            sim[v + "_p0"] = simula(M, P, B, c, prest=(0.0, 0.0))
            sim[v + "_p3"] = simula(M, P, B, c, prest=(0.03, 0.01))
            sim[v + "_lordo"] = simula(M, P, B, c, costi=False)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in spec if v in sim]
    # indice del giudizio: dal primo giorno di borsa 2017 al penultimo giorno (ultimo ordine all'apertura del 31/12)
    idx_ok = np.arange(max(ini, FIN_CORR + 1), n - 1)
    ix = cal[idx_ok]
    c_s = pd.Series(c[idx_ok], index=ix)
    spy_s = pd.Series(M.RETN[idx_ok, M.spy], index=ix)
    ser = lambda k, campo="x": pd.Series(sim[k][campo][idx_ok], index=ix)
    # controllo a caso (seme 7): verso sorteggiato sulle operazioni della V1
    caso = None
    try:
        P1, B1 = P_v["V1"]
        runs, ids = operazioni(P1)
        cols = np.flatnonzero((P1 != 0).any(0))
        rng = np.random.default_rng(SEME)
        sh_caso = np.empty(n_caso)
        for q in range(n_caso):
            fl = np.concatenate([[1.0], np.where(rng.random(len(runs)) < 0.5, -1.0, 1.0)])
            Pq = P1[:, cols] * fl[ids[:, cols]]
            Pf = np.zeros_like(P1); Pf[:, cols] = Pq
            sq = simula(M, Pf, B1, c, cols=cols)
            sh_caso[q] = E.sharpe(pd.Series(sq["x"][idx_ok] - c[idx_ok]))
        sh1 = {v: E.sharpe(ser(v) - c_s) for v in fin}
        caso = {"mediana": float(np.median(sh_caso)), "p5": float(np.percentile(sh_caso, 5)), "p95": float(np.percentile(sh_caso, 95)), "min": float(sh_caso.min()),
                "max": float(sh_caso.max()), "sharpe": sh1, "rango": {v: float((sh_caso < s).mean()) for v, s in sh1.items()}, "estrazioni": n_caso, "operazioni_V1": len(runs)}
        pd.DataFrame({"sharpe_oltre_contanti": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(ser(v) - c_s), "giorni": len(c_s)} for v in fin]
    ris = {}
    for v in fin:
        try:
            ris[v] = valuta(v, ser(v), c_s, spy_s, tutti)
            ris[v]["controllo_sopra_p95"] = bool(caso and ris[v]["sharpe"] > caso["p95"])
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    if ris:
        mig = max(ris, key=lambda v: ris[v]["sharpe"])
        if not ris[mig]["controllo_sopra_p95"]:
            ris[mig]["motivi"].append(f"la migliore fra 1 e 5 ({mig}) non supera il 95 percentile del controllo ({ris[mig]['sharpe']:.2f} contro {caso['p95'] if caso else float('nan'):.2f})")
            ris[mig]["passa"] = False
    # accanto, senza giudicare
    try:
        vix = pd.read_csv(DATI / "p56_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"]
        vix = vix[vix.index <= vault.FINE_SVILUPPO].reindex(cal).ffill().shift(1)
    except Exception as e:
        vix = None; errori["vix"] = repr(e)
    ev, per = {}, {}
    for v in fin:
        x = ser(v); runs, _ = operazioni(P_v[v][0])
        lord = ser(v, "g"); cst = ser(v, "costo"); pr = ser(v, "prestito")
        lung = np.array([b - a + 1 for _, a, b, _s in runs]) if runs else np.array([0])
        xo = x - c_s
        quota_vix = float(xo[vix.reindex(ix) > 25].sum() / xo.sum()) if vix is not None and xo.sum() != 0 else float("nan")
        ev[v] = {"operazioni": len(runs), "scambi_al_giorno": len(runs) / len(ix), "durata_media_giorni": float(lung.mean()),
                 "lordo_annuo": float(lord.mean() * GIORNI), "costo_annuo": float(cst.mean() * GIORNI), "prestito_annuo": float(pr.mean() * GIORNI),
                 "sharpe_lordo": E.sharpe(ser(v + "_lordo", "x") - c_s) if False else E.sharpe(pd.Series(sim[v + "_lordo"]["x"][idx_ok] - c[idx_ok], index=ix)),
                 "lordo_per_operazione": float(lord.sum() / max(1, len(runs))), "costo_per_operazione": float((cst.sum() + pr.sum()) / max(1, len(runs))),
                 "giorni_tetto": sim[v]["tetto"], "quota_guadagno_vix_sopra_25": quota_vix}
        per[v] = {"2017_2020": sotto_periodo(x, c_s, spy_s, "2017-01-01", "2020-12-31"), "2021_2024": sotto_periodo(x, c_s, spy_s, "2021-01-01", "2024-12-31"),
                  "prestito": {lab: {"sharpe": E.esame(pd.Series(sim[k]["x"][idx_ok], index=ix), spy_s, contanti=c_s)["misure"]["sharpe"]}
                               for lab, k in (("0%/0%", v + "_p0"), ("2%/1% (regola)", v), ("3%/1%", v + "_p3"))}}
    out = pd.DataFrame(index=ix)
    for v in fin:
        out[f"conto_{v}"] = ser(v); out[f"oltre_contanti_{v}"] = ser(v) - c_s
    out["SPY_tenuto_conto"] = spy_s; out["SPY_tenuto_oltre_contanti"] = spy_s - c_s; out["contanti"] = c_s
    vault.controlla_serie(out)
    out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    scrivi_controllo(M, ev, caso, errori, ix)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "accanto": ev, "periodi_e_prestito": per, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "costo_lato": LATO, "scarto_titoli": SLIP_T, "scarto_spy": SLIP_S, "sec_vendite": SEC, "prestito_titoli": PREST_T,
               "prestito_spy": PREST_S, "peso": PESO, "max_per_lato": MAX_LATO, "fattori": N_FATTORI, "finestre": [FIN_CORR, FIN_RES], "b_max": B_MAX,
               "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            if caso is None:
                if registrare:
                    registra(riga_da(v, par, None, 0, errore=errori.get("V6", "?")))
                continue
            rg = {"giorni": len(ix), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto9": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=91": float("nan")}, "prob_battere_spy": float("nan"),
                  "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; "
                    + "; ".join(f"{k} {s:.3f} rango {caso['rango'][k]:.3f}" for k, s in caso["sharpe"].items()))
            if registrare:
                registra(riga_da(v, par, rg, 0, seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                note = "prestito: " + "; ".join(f"{k} Sharpe {p['sharpe']:.2f}" for k, p in per[v]["prestito"].items())
                registra(riga_da(v, par, ris[v], sim[v]["ordini"], note=note))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p9 {rs['prob_sconto9']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris[next(iter(ris))]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    if caso:
        print(f"caso ({n_caso}): mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} rango " + " ".join(f"{k} {r:.2f}" for k, r in caso["rango"].items()))
    print("errori", {k: v[:150] for k, v in errori.items()})


def scrivi_controllo(M, ev, caso, errori, ix):
    righe = ["# Controllo dei dati (prova 93)", "",
             f"* Calendario: {M.cal[0].date()} - {M.cal[-1].date()} ({M.n} giorni); giudizio {ix[0].date()} - {ix[-1].date()} ({len(ix)} giorni); ultimo giorno <= 31/12/2024: {bool(M.cal[-1] <= vault.FINE_SVILUPPO)}.",
             f"* Azioni nel pannello: {len(M.simboli)-1}; con vendibile allo scoperto oggi: {int(M.vendibile.sum())}; fondi settoriali usati: {', '.join(ETF)} (XLRE e XLC non in casa, non usati).",
             "", "| variante | operazioni | al giorno | durata media | lordo annuo | costo annuo | prestito annuo | Sharpe lordo | giorni tetto | quota VIX>25 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for v, d in ev.items():
        righe.append(f"| {v} | {d['operazioni']} | {d['scambi_al_giorno']:.2f} | {d['durata_media_giorni']:.1f} | {d['lordo_annuo']*100:.1f}% | {d['costo_annuo']*100:.1f}% | "
                     f"{d['prestito_annuo']*100:.1f}% | {d['sharpe_lordo']:.2f} | {d['giorni_tetto']} | {d['quota_guadagno_vix_sopra_25']:.2f} |")
    if caso:
        righe += ["", f"* Controllo a caso: {caso['estrazioni']} estrazioni, seme {SEME}, operazioni capovolte a caso della V1: {caso['operazioni_V1']}."]
    if errori:
        righe += ["", "* Errori: " + json.dumps({k: v[:200] for k, v in errori.items()}, ensure_ascii=False)]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


if __name__ == "__main__":
    poche = "--poche" in sys.argv
    principale(registrare=not ("--prova" in sys.argv or poche), n_caso=20 if poche else N_CASO)
