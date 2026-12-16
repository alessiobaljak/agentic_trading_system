"""Prova 76: il direttore d'orchestra (ogni mese sceglie fra 2.084 serie già provate). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_076.prova            # calcola tutto e registra in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_076.prova --prova    # come sopra senza registrare
"""
from __future__ import annotations

import bisect
import csv
import hashlib
import json
import math
import subprocess
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
RICERCA = QUI.parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "102068d"
GIORNI = 252
FINESTRA = 36
MIN_GIORNI_36 = 700
MIN_DIVERSI = 30
TETTO_V3 = 0.02
COSTO = 0.0010
VOL_OBIETTIVO = 0.10
K_MAX = 2.0
EXTRA_PRESTITO = 0.01
PRIMA_DECISIONE = "2018-12-31"
PRIMA_ESTESA = "2002-12-31"
INIZIO_GIUDIZIO, FINE_GIUDIZIO = "2019-01-02", "2024-12-31"
ANNI = list(range(2019, 2025))
N_UFFICIALE = 6
VARIANTI = ["V1", "V2", "V3", "V4", "V5", "V6"]
TUTTE = VARIANTI + ["V1b"]
GRANDI = ["018->039", "019", "020", "021->039", "022", "028", "031->039"]
SCALA = ("giorni di borsa; decisione all'ultimo giorno di borsa del mese con i soli dati fino a quel giorno; pesi validi dal primo giorno di borsa del mese dopo; "
         "finestra 36 mesi; conto su 252 giorni")
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_N6", "prob_N6_V_sei_varianti",
           "prob_N2084", "prob_N72", "prob_battere_spy", "prob_battere_V6", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ pannello
@dataclass
class Pan:
    cal: pd.DatetimeIndex
    R: np.ndarray            # giorni x serie, rendimento oltre i contanti, NaN dove la serie non ha valore
    nomi: list
    prova: np.ndarray
    tipo: np.ndarray
    vix: np.ndarray          # Close del VIX sui giorni del calendario (NaN prima del 2000)
    spy: np.ndarray          # Adj Close dello SPY
    dff_prec: np.ndarray     # DFF del giorno prima
    c: np.ndarray            # contanti del giorno
    rango: np.ndarray        # posizione del nome in ordine alfabetico (per le parità)

    def colonne(self, idx) -> "Pan":
        idx = np.asarray(idx)
        return Pan(self.cal, self.R[:, idx], [self.nomi[i] for i in idx], self.prova[idx], self.tipo[idx], self.vix, self.spy, self.dff_prec, self.c,
                   np.argsort(np.argsort([self.nomi[i] for i in idx], kind="stable"), kind="stable"))


def _spy_file() -> pd.DataFrame:
    s = pd.read_csv(RICERCA / "dati" / "SPY.csv", index_col=0, parse_dates=True)
    return vault.taglia(s)


def carica_pannello() -> tuple[Pan, pd.Series]:
    u = pd.read_csv(QUI / "universo.csv", dtype=str)
    spy = _spy_file()
    adj = spy["Adj Close"]
    spy_r = adj.pct_change().dropna()
    cal = spy_r.index
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    cols, nomi, prova, tipo = [], [], [], []
    cache = {}
    for _, r in u.iterrows():
        nome = f"{r['prova']}|{r['file']}|{r['colonna']}"
        if r["colonna"] == "SPY_tenuto":
            x = spy_r.copy()
        else:
            if r["file"] not in cache:
                d = pd.read_csv(RICERCA / r["file"], index_col=0)
                d.index = pd.to_datetime(d.index)
                cache = {r["file"]: vault.taglia(d)}            # un file alla volta: il riempimento di memoria resta basso
            x = pd.to_numeric(cache[r["file"]][r["colonna"]], errors="coerce").dropna()
        vault.controlla_serie(x)
        x = x.reindex(cal)
        if r["tipo"] in ("C0", "C1"):
            x = x - c
        cols.append(x.to_numpy(float)); nomi.append(nome); prova.append(r["prova"]); tipo.append(r["tipo"])
    vix = pd.read_csv(RICERCA / "dati" / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True)
    vix = vault.taglia(vix)["Close"]
    f = pd.read_csv(RICERCA / "dati" / "p61_fred_DFF.csv")
    f.columns = ["data", "v"]
    f = pd.Series(pd.to_numeric(f["v"], errors="coerce").to_numpy(), index=pd.to_datetime(f["data"]))
    f = vault.taglia(f)
    dff = f.reindex(f.index.union(cal)).ffill().reindex(cal)
    pan = Pan(cal, np.column_stack(cols), nomi, np.array(prova), np.array(tipo), vix.reindex(cal).to_numpy(float), adj.reindex(cal).to_numpy(float),
              dff.shift(1).to_numpy(float), c.to_numpy(float), np.argsort(np.argsort(nomi, kind="stable"), kind="stable"))
    # lo SPY a 200 giorni ha bisogno anche dei giorni prima del primo rendimento: la media usa la serie intera del file
    return pan, spy_r


# ------------------------------------------------------------------ regime
def regimi(vix: np.ndarray, spy: np.ndarray, ma: int = 200) -> np.ndarray:
    """Regime letto a chiusura di ogni giorno (solo passato): 2*(VIX sopra la mediana espansa dal 3 gennaio 2000) + (SPY sopra la media a 200 giorni). -1 se non calcolabile."""
    n = len(vix)
    out = np.full(n, -1, dtype=int)
    visti: list = []
    media = pd.Series(spy).rolling(ma).mean().to_numpy()
    for d in range(n):
        v = vix[d]
        if np.isnan(v):
            continue
        bisect.insort(visti, v)
        m = len(visti)
        med = visti[m // 2] if m % 2 else 0.5 * (visti[m // 2 - 1] + visti[m // 2])
        if np.isnan(media[d]) or np.isnan(spy[d]):
            continue
        out[d] = 2 * int(v > med) + int(spy[d] > media[d])
    return out


# ------------------------------------------------------------------ pesi
def normalizza(inv: np.ndarray, scelte: np.ndarray, n: int) -> np.ndarray:
    w = np.zeros(n)
    if scelte.sum() == 0:
        return w
    w[scelte] = inv[scelte]
    return w / w.sum()


def minima_varianza(S: np.ndarray, tetto: float) -> tuple[np.ndarray, str]:
    """Minimizza w'Sw con w >= 0, somma 1, w <= tetto: gruppo libero risolto, poi chi esce si porta a 0 o al tetto, finché nessuna violazione."""
    m = S.shape[0]
    if m * tetto < 1 - 1e-12:
        return np.full(m, 1.0 / m), "tetto non raggiungibile: pesi uguali"
    stato = np.zeros(m, dtype=int)                 # 0 libero, 1 a zero, 2 al tetto
    for _ in range(200):
        L = stato == 0
        U = stato == 2
        s = 1.0 - tetto * U.sum()
        if L.sum() == 0:
            break
        SLL = S[np.ix_(L, L)]
        b = tetto * S[np.ix_(L, U)].sum(axis=1) if U.any() else np.zeros(L.sum())
        z = np.linalg.solve(SLL, np.column_stack([np.ones(L.sum()), b]))
        lam = (s + z[:, 1].sum()) / z[:, 0].sum()
        wl = lam * z[:, 0] - z[:, 1]
        w = np.zeros(m); w[U] = tetto; w[L] = wl
        sotto, sopra = (wl < -1e-12), (wl > tetto + 1e-12)
        if not sotto.any() and not sopra.any():
            w = np.clip(w, 0.0, tetto)
            if abs(w.sum() - 1.0) > 1e-9:
                break
            return w, ""
        idx = np.flatnonzero(L)
        stato[idx[sotto]] = 1
        stato[idx[sopra]] = 2
    # ripiego: pesi uguali tagliati al tetto e ridistribuiti
    w = np.full(m, 1.0 / m)
    return w, "ripiego: pesi uguali"


def decidi(pan: Pan, i: int, finestra: int = FINESTRA, mut: int = 0, soglia_giorni: float | None = None, varianti=TUTTE, inizio_obbligato: bool = True) -> dict:
    """Pesi di ogni variante a chiusura del giorno i (indice nel calendario) con i soli dati fino a quel giorno.
    `mut` serve solo al test della mutazione: con mut=1 il codice guarda anche il giorno dopo (sguardo avanti voluto)."""
    e = i + mut
    t = pan.cal[i]
    ws = (t.to_period("M") - (finestra - 1)).start_time               # finestra = `finestra` mesi interi di calendario che finiscono nel mese di t
    a = int(pan.cal.searchsorted(ws, side="left"))
    X = np.ascontiguousarray(pan.R[a:e + 1])
    M = ~np.isnan(X)
    Z = np.where(M, X, 0.0)
    n = M.sum(0).astype(float)
    nn = np.maximum(n, 1.0)
    mu = Z.sum(0) / nn
    dev = np.where(M, X - mu, 0.0)
    var = (dev ** 2).sum(0) / np.maximum(n - 1.0, 1.0)
    sd = np.sqrt(var)
    nz = ((Z != 0.0) & M).sum(0)
    ultimo = np.where(n > 0, (len(X) - 1) - M[::-1].argmax(0), -1)
    ultima_data = pan.cal[a + np.maximum(ultimo, 0)]
    minimo = soglia_giorni if soglia_giorni is not None else MIN_GIORNI_36 * finestra / 36.0
    if inizio_obbligato:
        # la serie deve esistere dal primo mese della finestra (nessuna serie entra con meno di `finestra` mesi): primo valore (solo dati fino a t) entro la fine di quel mese
        passato = ~np.isnan(pan.R[:e + 1])
        primo = np.where(passato.any(0), passato.argmax(0), len(passato))
        dal_primo_mese = (pan.cal[np.minimum(primo, len(passato) - 1)] <= ws + pd.offsets.MonthEnd(0)) & (primo < len(passato))
    else:
        dal_primo_mese = np.ones(X.shape[1], bool)
    amm = dal_primo_mese & (n >= minimo) & (nz >= MIN_DIVERSI) & (sd > 0) & (ultimo >= 0) & (ultima_data >= t - pd.Timedelta(days=10))
    sharpe = np.where(sd > 0, mu / np.where(sd > 0, sd, 1.0) * math.sqrt(GIORNI), 0.0)
    sigma = sd * math.sqrt(GIORNI)
    N = X.shape[1]
    inv = np.where(amm & (sigma > 0), 1.0 / np.where(sigma > 0, sigma, 1.0), 0.0)
    out = {"ammesse": int(amm.sum()), "note": ""}
    pos = amm & (sharpe > 0)
    w1 = normalizza(inv, pos, N)
    if "V1" in varianti or "V5" in varianti:
        out["V1"] = w1
    if "V2" in varianti:
        cand = np.flatnonzero(pos)
        ordine = cand[np.lexsort((pan.rango[cand], -sharpe[cand]))][:10]
        sc = np.zeros(N, bool); sc[ordine] = True
        out["V2"] = normalizza(inv, sc, N)
    if "V6" in varianti:
        out["V6"] = (amm / amm.sum()).astype(float) if amm.any() else np.zeros(N)
    if "V5" in varianti:
        if w1.sum() == 0:
            out["V5"] = np.zeros(N)
        else:
            s = float((Z @ w1).std(ddof=1) * math.sqrt(GIORNI))
            k = K_MAX if s <= 0 else min(VOL_OBIETTIVO / s, K_MAX)
            out["V5"] = w1 * k
    if "V1b" in varianti:
        w = np.zeros(N)
        gr = pd.Series(pan.prova)[np.flatnonzero(pos)] if pos.any() else pd.Series(dtype=str)
        if len(gr):
            gruppi = list(gr.unique())
            for g in gruppi:
                ii = np.flatnonzero(pos & (pan.prova == g))
                w[ii] = (inv[ii] / inv[ii].sum()) / len(gruppi)
        out["V1b"] = w
    if "V3" in varianti:
        A = np.flatnonzero(amm)
        if len(A) == 0:
            out["V3"] = np.zeros(N)
        else:
            Xa = Z[:, A]; Ma = M[:, A].astype(float)
            nij = Ma.T @ Ma
            S = Xa.T @ Ma                                   # S[i,j] = somma di x_i sui giorni in cui anche j ha un valore
            P = Xa.T @ Xa
            cov = (P - S * S.T / np.maximum(nij, 1.0)) / np.maximum(nij - 1.0, 1.0)
            cov[nij < 3] = 0.0
            Ss = 0.5 * cov + 0.5 * np.diag(np.diag(cov))
            wA, nota = minima_varianza(Ss, TETTO_V3)
            w = np.zeros(N); w[A] = wA
            out["V3"] = w
            if nota:
                out["note"] += "V3 " + nota + "; "
    if "V4" in varianti:
        reg = regimi(pan.vix[:e + 1], pan.spy[:e + 1])
        out["regime"] = int(reg[e])
        reg_giorno = np.concatenate([[-1], reg[:-1]])[a:e + 1]          # il regime del giorno d è quello letto a chiusura di d-1
        g = reg[e]
        sel_giorni = reg_giorno == g
        if g < 0 or sel_giorni.sum() < 100:
            out["V4"] = w1.copy()
            out["note"] += "V4 usa i pesi di V1 (regime con meno di 100 giorni); "
        else:
            Mg = M[sel_giorni]; Zg = Z[sel_giorni]
            ng = Mg.sum(0).astype(float)
            mug = Zg.sum(0) / np.maximum(ng, 1.0)
            vg = (np.where(Mg, Zg - mug, 0.0) ** 2).sum(0) / np.maximum(ng - 1.0, 1.0)
            sdg = np.sqrt(vg)
            shg = np.where(sdg > 0, mug / np.where(sdg > 0, sdg, 1.0) * math.sqrt(GIORNI), 0.0)
            sg = amm & (ng >= 60) & (sdg > 0) & (shg > 0)
            invg = np.where(sdg > 0, 1.0 / (np.where(sdg > 0, sdg, 1.0) * math.sqrt(GIORNI)), 0.0)
            out["V4"] = normalizza(invg, sg, N)
    out.setdefault("regime", None)
    return out


def giorni_di_decisione(cal: pd.DatetimeIndex, prima: str, ultimo_incluso: bool = False) -> list:
    """Indici dell'ultimo giorno di borsa di ogni mese da `prima` in poi; il 31 dicembre 2024 non è una decisione (nessun giorno dopo)."""
    s = pd.Series(np.arange(len(cal)), index=cal)
    fm = s.groupby([cal.year, cal.month]).last().to_numpy()
    fm = [int(i) for i in fm if cal[i] >= pd.Timestamp(prima)]
    return fm if ultimo_incluso else [i for i in fm if i + 1 < len(cal)]


def tutte_le_decisioni(pan: Pan, prima: str, finestra: int = FINESTRA, varianti=TUTTE, soglia_giorni=None, inizio_obbligato: bool = True) -> list:
    return [(i, decidi(pan, i, finestra=finestra, varianti=varianti, soglia_giorni=soglia_giorni, inizio_obbligato=inizio_obbligato)) for i in giorni_di_decisione(pan.cal, prima)]


# ------------------------------------------------------------------ rendimenti
def simula(pan: Pan, decisioni: list, var: str, costo: float = COSTO, inizio: str | None = None, leva_sul_conto: bool = False) -> tuple[pd.Series, list, np.ndarray]:
    """Serie `d` (oltre i contanti) di una variante. I pesi decisi a i valgono dai giorni i+1 fino alla decisione dopo; costo di passaggio sul primo giorno.
    `inizio`: prima decisione usata (peso precedente = 0). Ritorna (serie, rotazioni, contributo per serie nel periodo, per riga: vedi `contributi`)."""
    dec = [(i, d) for i, d in decisioni if inizio is None or pan.cal[i] >= pd.Timestamp(inizio)]
    T = len(pan.cal)
    righe, vals, rot = [], [], []
    prev = np.zeros(pan.R.shape[1])
    for k, (i, d) in enumerate(dec):
        w = d[var]
        j_fine = dec[k + 1][0] if k + 1 < len(dec) else T - 1
        r = np.arange(i + 1, j_fine + 1)
        blocco = np.nan_to_num(pan.R[i + 1:j_fine + 1], nan=0.0)
        x = blocco @ w
        lev = max(w.sum() - 1.0, 0.0)
        if lev > 0:
            fin = pan.dff_prec[i + 1:j_fine + 1] / 100.0 / GIORNI + EXTRA_PRESTITO / GIORNI
            if leva_sul_conto:                  # lettura accanto: la parte oltre 1 si finanzia a DFF+1% sul conto, i contanti propri rendono c: oltre i contanti costa DFF+1%-c
                fin = fin - pan.c[i + 1:j_fine + 1]
            x = x - lev * fin
        delta = float(np.abs(w - prev).sum())
        x[0] -= costo * delta
        rot.append(delta)
        prev = w
        righe.append(r); vals.append(x)
    idx = pan.cal[np.concatenate(righe)]
    return pd.Series(np.concatenate(vals), index=idx), rot


def contributi(pan: Pan, decisioni: list, var: str, inizio: str) -> pd.DataFrame:
    """Somma dei rendimenti giornalieri w_i*r_i (prima del costo di passaggio) per anno e per prova."""
    dec = [(i, d) for i, d in decisioni if pan.cal[i] >= pd.Timestamp(inizio)]
    T = len(pan.cal)
    prove = sorted(set(pan.prova))
    pos = {p: k for k, p in enumerate(prove)}
    G = np.zeros((len(pan.prova), len(prove)))
    for n, p in enumerate(pan.prova):
        G[n, pos[p]] = 1.0
    acc: dict = {}
    for k, (i, d) in enumerate(dec):
        j_fine = dec[k + 1][0] if k + 1 < len(dec) else T - 1
        blocco = np.nan_to_num(pan.R[i + 1:j_fine + 1], nan=0.0)
        anni = pan.cal[i + 1:j_fine + 1].year
        for a in np.unique(anni):
            s = (blocco[anni == a] * d[var]).sum(0) @ G
            acc[a] = acc.get(a, 0.0) + s
    return pd.DataFrame(acc, index=prove).T


# ------------------------------------------------------------------ misure
def discesa(x: pd.Series) -> float:
    eq = (1 + x).cumprod()
    return float((eq / eq.cummax() - 1).min())


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def serie_universo_giudicate(pan: Pan) -> list:
    """Sharpe oltre i contanti, sul periodo giudicato, di ogni serie dell'universo con almeno 252 giorni (E.misure)."""
    sel = (pan.cal >= pd.Timestamp(INIZIO_GIUDIZIO)) & (pan.cal <= pd.Timestamp(FINE_GIUDIZIO))
    out = []
    for j in range(pan.R.shape[1]):
        x = pan.R[sel, j]
        x = x[~np.isnan(x)]
        if len(x) >= 252:
            out.append({"nome": pan.nomi[j], "sharpe": E.misure(pd.Series(x))["sharpe"], "giorni": len(x)})
    return out


def valuta(d: pd.Series, c: pd.Series, spy_r: pd.Series, sr_prove: list, sr_sei: list | None, d_v6: pd.Series | None, n_fam: int) -> dict:
    """d = rendimento oltre i contanti della variante nel periodo giudicato; c = contanti; spy_r = SPY sul conto."""
    y = d + c.reindex(d.index)
    ex = E.esame(y, spy_r.reindex(d.index), contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    p = lambda N, v=sr_prove: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], v, N)
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    spy_oltre = spy_r.reindex(d.index) - c.reindex(d.index)
    sharpe_sopra = m["sharpe"] > msp["sharpe"]
    dd_meno = discesa(d) >= discesa(spy_oltre) + 0.08
    batte_spy = bool(p_spy >= E.SOGLIA_PROBABILITA or (sharpe_sopra and dd_meno))
    if d_v6 is not None:
        m6 = E.misure(d_v6.reindex(d.index))
        p_v6 = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=m6["sharpe"])
    else:
        p_v6 = float("nan")
    return {"giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_oltre": m["annuo_composto"], "annuo_somma_oltre": m["annuo_somma"],
            "annuo_composto_conto": float((1 + y).prod() ** (GIORNI / len(y)) - 1), "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "p_N6": p(N_UFFICIALE), "p_N6_sei": p(N_UFFICIALE, sr_sei) if sr_sei else float("nan"), "p_N2084": p(2084), "p_Nfam": p(n_fam),
            "p_spy": p_spy, "batte_spy": batte_spy, "sharpe_spy": msp["sharpe"], "annuo_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "p_v6": p_v6, "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": ex["esame"]["anni_non_positivi"],
            "asim": m["asimmetria"], "curt": m["curtosi"]}


def motivi_di(r: dict, controllo: bool) -> list:
    mo = []
    if not r["annuo_somma_oltre"] > 0:
        mo.append("oltre i contanti non positivo")
    if r["anni_non_positivi"]:
        mo.append("anni non positivi " + ",".join(map(str, r["anni_non_positivi"])))
    if r["t_robusto"] < E.SOGLIA_T:
        mo.append(f"t robusto {r['t_robusto']:.2f} sotto 3")
    if not r["p_N6"] >= E.SOGLIA_PROBABILITA:
        mo.append(f"probabilita' con sconto N=6 {r['p_N6']:.2f} sotto 0,80")
    if not controllo:
        if not r["batte_spy"]:
            mo.append(f"non batte lo SPY (probabilita' {r['p_spy']:.2f})")
        if not r["p_v6"] >= E.SOGLIA_PROBABILITA:
            mo.append(f"non batte V6 (probabilita' {r['p_v6']:.2f})")
    return mo


# ------------------------------------------------------------------ registro
def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome, par, r, ops, esito, note, errore=None) -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 76, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    return {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_N6": _f(r["p_N6"]),
            "prob_N6_V_sei_varianti": _f(r["p_N6_sei"]), "prob_N2084": _f(r["p_N2084"]), "prob_N72": _f(r["p_Nfam"]), "prob_battere_spy": _f(r["p_spy"]),
            "prob_battere_V6": _f(r["p_v6"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])), "esito": esito, "note": note}


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    pan, spy_r = carica_pannello()
    cal = pan.cal
    c = pd.Series(pan.c, index=cal)
    N = len(pan.nomi)
    assert N == 2084 and sum(len(x) for x in [pan.nomi]) == 2084
    giud = (cal >= pd.Timestamp(INIZIO_GIUDIZIO)) & (cal <= pd.Timestamp(FINE_GIUDIZIO))
    c_g = c[giud]
    spy_g = spy_r[giud]
    # --- sconto: sr_prove su tutte le serie dell'universo
    tutti = serie_universo_giudicate(pan)
    vl = C.v_simmetrica(tutti)
    sr0 = C.soglia_sharpe(vl, 2084)
    sr0_6 = C.soglia_sharpe(vl, N_UFFICIALE)
    pd.DataFrame(tutti).to_csv(RIS / "sharpe_serie_universo.csv", index=False)
    n_fam = 72
    # --- decisioni principali (finestra 36, dall'estesa: le decisioni del periodo giudicato sono le ultime)
    dec_est = tutte_le_decisioni(pan, PRIMA_ESTESA)
    dec = [(i, d) for i, d in dec_est if cal[i] >= pd.Timestamp(PRIMA_DECISIONE)]
    assert len(dec) == 72, len(dec)
    errori, fall = {}, {}
    series = {}
    rotaz = {}
    for v in TUTTE:
        try:
            s, rot = simula(pan, dec, v, inizio=PRIMA_DECISIONE)
            vault.controlla_serie(s)
            series[v] = s
            rotaz[v] = rot
        except Exception as e:
            fall[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    d6 = series["V6"]
    # prima le sei varianti, per la dispersione di N=6
    sh6 = [{"sharpe": E.misure(series[v][(series[v].index >= INIZIO_GIUDIZIO) & (series[v].index <= FINE_GIUDIZIO)])["sharpe"], "giorni": int(giud.sum())} for v in VARIANTI if v in series]
    vl6 = C.v_simmetrica(sh6)
    sr_sei = vl6 if len(vl6) >= 2 else [t["sharpe"] for t in sh6]
    ris = {}
    for v in TUTTE:
        if v not in series:
            continue
        try:
            dj = series[v][(series[v].index >= INIZIO_GIUDIZIO) & (series[v].index <= FINE_GIUDIZIO)]
            r = valuta(dj, c_g, spy_g, vl, sr_sei, None if v == "V6" else d6[d6.index.isin(dj.index)], n_fam)
            r["motivi"] = motivi_di(r, v == "V6")
            r["passa"] = (not r["motivi"]) and v not in ("V6", "V1b")
            r["controllo"] = v == "V6"
            ris[v] = r
        except Exception as e:
            fall[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # --- file di base
    y = pd.DataFrame({v: series[v] + c.reindex(series[v].index) for v in series})
    y["SPY"] = spy_r.reindex(y.index)
    y = y[(y.index >= INIZIO_GIUDIZIO) & (y.index <= FINE_GIUDIZIO)]
    y.index.name = "Date"
    vault.controlla_serie(y)
    y.to_csv(RIS / "rendimenti_giornalieri_conto.csv")
    righe_p = []
    for i, d in dec:
        for v in TUTTE:
            if v in d:
                for j in np.flatnonzero(d[v] > 0):
                    righe_p.append((str(cal[i].date()), v, pan.nomi[j], float(d[v][j])))
    pd.DataFrame(righe_p, columns=["data", "variante", "serie", "peso"]).to_csv(RIS / "pesi_mensili.csv.gz", index=False)
    # --- letture accanto
    accanto = {}
    def lettura(nome, par, serie_d, ops, esito="lettura accanto (non giudica)"):
        dj = serie_d[(serie_d.index >= INIZIO_GIUDIZIO) & (serie_d.index <= FINE_GIUDIZIO)]
        r = valuta(dj, c_g, spy_g, vl, sr_sei, d6[d6.index.isin(dj.index)], n_fam)
        accanto[nome] = (par, r, ops, esito)
    for costo in (0.0, 0.002):
        for v in VARIANTI:
            try:
                s, _ = simula(pan, dec, v, costo=costo, inizio=PRIMA_DECISIONE)
                lettura(f"{v}_costo{costo*100:.2f}", {"costo": costo, "base": v}, s, len(dec))
            except Exception as e:
                errori[f"{v}_costo{costo}"] = repr(e)
    for fin in (24, 60):
        try:
            dec_f = tutte_le_decisioni(pan, PRIMA_DECISIONE, finestra=fin, varianti=VARIANTI + ["V1b"])
            for v in VARIANTI + ["V1b"]:
                s, _ = simula(pan, dec_f, v, inizio=PRIMA_DECISIONE)
                lettura(f"{v}_finestra{fin}", {"finestra_mesi": fin, "soglia_giorni": MIN_GIORNI_36 * fin / 36}, s, len(dec_f))
        except Exception as e:
            errori[f"finestra{fin}"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    try:
        dec_7 = tutte_le_decisioni(pan, PRIMA_DECISIONE, inizio_obbligato=False)
        for v in TUTTE:
            s7, _ = simula(pan, dec_7, v, inizio=PRIMA_DECISIONE)
            lettura(f"{v}_solo700", {"ammissione": "solo 700 giorni, senza il vincolo del primo mese"}, s7, len(dec_7))
    except Exception as e:
        errori["solo700"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    try:
        grandi = np.isin(pan.prova, GRANDI)
        ridotto = pan.colonne(np.flatnonzero(~grandi))
        assert ridotto.R.shape[1] == 376, ridotto.R.shape
        dec_r = tutte_le_decisioni(ridotto, PRIMA_DECISIONE)
        for v in VARIANTI + ["V1b"]:
            s, _ = simula(ridotto, dec_r, v, inizio=PRIMA_DECISIONE)
            lettura(f"{v}_universo_ridotto", {"serie": 376}, s, len(dec_r))
    except Exception as e:
        errori["ridotto"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # --- lettura estesa 2003-2024 (nessun esame, solo misure)
    estesa = {}
    try:
        for v in TUTTE:
            s, _ = simula(pan, dec_est, v, inizio=PRIMA_ESTESA)
            x = s[(s.index >= "2003-01-02")]
            ye = x + c.reindex(x.index)
            m = E.misure(x)
            estesa[v] = {"giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_oltre": m["annuo_composto"], "discesa": m["discesa_max"],
                         "t_robusto": E.esame(ye, spy_r.reindex(x.index), contanti=c)["in_vigore"]["t_robusto"],
                         "per_anno_composto_oltre": {int(a): composto(g) for a, g in x.groupby(x.index.year)}}
        xs = spy_r[spy_r.index >= "2003-01-02"] - c[c.index >= "2003-01-02"]
        estesa["SPY"] = {"giorni": len(xs), "sharpe": E.sharpe(xs), "annuo_composto_oltre": E.misure(xs)["annuo_composto"], "discesa": E.misure(xs)["discesa_max"],
                         "per_anno_composto_oltre": {int(a): composto(g) for a, g in xs.groupby(xs.index.year)}}
    except Exception as e:
        errori["estesa"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # --- diagnostica
    diag = {}
    gi = np.isin(pan.prova, GRANDI)
    for v in TUTTE:
        W = np.array([d[v] for _, d in dec])
        diag[v] = {"serie_medie": float((W > 0).sum(1).mean()), "rotazione_media": float(np.mean(rotaz[v][1:])), "somma_pesi_media": float(W.sum(1).mean()),
                   "quota_gruppi_grandi": float(W[:, gi].sum(1).mean() / max(W.sum(1).mean(), 1e-12)), "quota_resto": float(W[:, ~gi].sum(1).mean() / max(W.sum(1).mean(), 1e-12)),
                   "peso_tipo_E": float(W[:, pan.tipo == "E"].sum(1).mean()), "peso_tipo_C0": float(W[:, pan.tipo == "C0"].sum(1).mean()), "peso_tipo_C1": float(W[:, pan.tipo == "C1"].sum(1).mean()),
                   "decisioni_tutto_contanti": int((W.sum(1) == 0).sum())}
        pp = pd.Series(W.mean(0), index=pan.prova).groupby(level=0).sum().sort_values(ascending=False)
        diag[v]["prove_che_pesano_di_piu"] = {k: round(float(x), 4) for k, x in pp.head(6).items()}
    dj = y.drop(columns=["SPY"]).sub(c_g, axis=0)
    corr = {v: {"SPY": float(dj[v].corr(spy_g - c_g)), "V6": float(dj[v].corr(dj["V6"]))} for v in ["V1", "V2", "V3", "V4", "V5", "V1b"] if v in dj}
    note_dec = [{"data": str(cal[i].date()), "ammesse_36": d["ammesse"], "regime": d["regime"], "note": d["note"]} for i, d in dec_est]
    # ammesse a 24 e 60 mesi sulle decisioni del periodo giudicato
    for fin in (24, 60):
        amm = {}
        for i, _ in dec:
            amm[str(cal[i].date())] = decidi(pan, i, finestra=fin, varianti=["V6"])["ammesse"]
        for r_ in note_dec:
            r_[f"ammesse_{fin}"] = amm.get(r_["data"], "")
    pd.DataFrame(note_dec).to_csv(RIS / "universo_per_data.csv", index=False)
    # per anno
    rows = []
    for v in list(series) + ["SPY"]:
        x = (y[v] - c_g) if v != "SPY" else (spy_g - c_g)
        for a in ANNI:
            xa, ya = x[x.index.year == a], (y[v] if v != "SPY" else spy_g)[x.index.year == a]
            rows.append({"variante": v, "anno": a, "giorni": len(xa), "sharpe_oltre": E.sharpe(xa), "composto_oltre": composto(xa), "composto_conto": composto(ya), "discesa_oltre": discesa(xa)})
        m3 = x[(x.index >= "2020-03-01") & (x.index <= "2020-03-31")]
        rows.append({"variante": v, "anno": "2020-03", "giorni": len(m3), "sharpe_oltre": float("nan"), "composto_oltre": composto(m3),
                     "composto_conto": composto((y[v] if v != "SPY" else spy_g)[m3.index]), "discesa_oltre": discesa(m3)})
    pd.DataFrame(rows).to_csv(RIS / "per_anno.csv", index=False)
    # contributi per prova
    contr = {}
    for v in VARIANTI + ["V1b"]:
        ct = contributi(pan, dec, v, PRIMA_DECISIONE)
        ct.to_csv(RIS / f"contributi_per_prova_{v}.csv")
        contr[v] = ct.sum().sort_values(key=lambda s: -s.abs()).head(6).round(4).to_dict()
    json.dump({"ris": ris, "accanto": {k: v[1] for k, v in accanto.items()}, "estesa": estesa, "diag": diag, "corr": corr, "contributi": contr, "errori": errori, "fall": fall,
               "sr_prove_n": len(vl), "sr0_annuo_N2084": sr0, "sr0_annuo_N6": sr0_6, "serie_giudicate": len(tutti), "sr_sei": sr_sei},
              open(RIS / "varianti.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    # registro
    if registrare:
        for v in TUTTE:
            par = {"variante": v, "finestra_mesi": FINESTRA, "costo_passaggio": COSTO, "tetto_V3": TETTO_V3, "N_sconto": N_UFFICIALE}
            if v in ris:
                esito = "controllo (non conta fra le varianti da giudicare)" if v == "V6" else ("letto accanto (V1b non giudica)" if v == "V1b" else ("passa esame" if ris[v]["passa"] else "non promettente"))
                registra(riga_da(v, par, ris[v], len(dec), esito, "; ".join(ris[v]["motivi"])))
            else:
                registra(riga_da(v, par, None, 0, "", "", fall.get(v, "?")))
        for k, (par, r, ops, esito) in accanto.items():
            registra(riga_da(k, par, r, ops, esito, ""))
        for k, e_ in errori.items():
            registra(riga_da(k, {}, None, 0, "", "", e_))
    for v in TUTTE:
        if v in ris:
            r = ris[v]
            print(f"{v}: sharpe {r['sharpe']:.2f} annuo oltre {r['annuo_composto_oltre']*100:.1f}% (conto {r['annuo_composto_conto']*100:.1f}%) dd {r['discesa_max']*100:.0f}% t {r['t_robusto']:.2f} "
                  f"pN6 {r['p_N6']:.2f} spy {r['p_spy']:.2f} v6 {r['p_v6']:.2f} neg {r['anni_non_positivi']} {'passa' if r['passa'] else 'no'}")
    if ris:
        r0 = ris["V1"]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%; sr0 annuo N=2084 {sr0:.2f}, N=6 {sr0_6:.2f}; serie per V: {len(vl)}/{len(tutti)}")
    print("errori", errori, "fallite", list(fall))


def leva_sul_conto(registrare: bool = True):
    """Lettura accanto di V5 scritta dopo il primo calcolo (non cambia nessun risultato già registrato): il prestito oltre 1 pagato sul conto e non sui rendimenti oltre i contanti."""
    pan, spy_r = carica_pannello()
    cal = pan.cal
    c = pd.Series(pan.c, index=cal)
    giud = (cal >= pd.Timestamp(INIZIO_GIUDIZIO)) & (cal <= pd.Timestamp(FINE_GIUDIZIO))
    vl = C.v_simmetrica(serie_universo_giudicate(pan))
    dec = tutte_le_decisioni(pan, PRIMA_DECISIONE, varianti=["V1", "V5", "V6"])
    d6, _ = simula(pan, dec, "V6", inizio=PRIMA_DECISIONE)
    s, _ = simula(pan, dec, "V5", inizio=PRIMA_DECISIONE, leva_sul_conto=True)
    dj = s[(s.index >= INIZIO_GIUDIZIO) & (s.index <= FINE_GIUDIZIO)]
    r = valuta(dj, c[giud], spy_r[giud], vl, None, d6[d6.index.isin(dj.index)], 72)
    r["motivi"] = motivi_di(r, False)
    print(f"V5_leva_sul_conto: sharpe {r['sharpe']:.2f} annuo oltre {r['annuo_composto_oltre']*100:.1f}% dd {r['discesa_max']*100:.0f}% t {r['t_robusto']:.2f} pN6 {r['p_N6']:.2f} neg {r['anni_non_positivi']}")
    if registrare:
        registra(riga_da("V5_leva_sul_conto", {"leva": "DFF+1% meno i contanti"}, r, len(dec), "lettura accanto (non giudica)", "; ".join(r["motivi"])))
    return r


if __name__ == "__main__":
    if "--leva-sul-conto" in sys.argv:
        leva_sul_conto(registrare="--prova" not in sys.argv)
    else:
        principale(registrare="--prova" not in sys.argv)
