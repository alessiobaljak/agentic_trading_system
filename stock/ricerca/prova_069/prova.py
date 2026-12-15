"""Prova 69: put vendute su TQQQ e SOXL nei giorni rossi, simulazione con Black-Scholes (regole: REGOLE.md; letture: VERIFICA.md).

    python3 -m stock.ricerca.prova_069.prova            # 6 varianti + 12 controlli, registrati in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_069.prova --prova    # come sopra senza registrare
Nessun caso casuale: nessun seme. Dati fino al 31/12/2024 (vault).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_069 import scarica as SC

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "8549be0"
CAPITALE = 100_000.0
GIORNI_ANNO = 365.0
COMMISSIONE = 0.65            # dollari per contratto per lato (contratto = 100 azioni di allora)
MEZZO_PUT, MEZZO_LEAP, MINIMO = 0.03, 0.08, 0.01
VXN_ALTO = 40.0
SPREAD_AZIONI, SEC = 0.0003, 0.0000206
INCL_PUT, SCONTO_LEAP = 1.05, 0.80
DELTA_PUT, DELTA_LEAP = 0.30, 0.70
SOGLIA_IV, OBIETTIVO = 0.50, 0.05
QUOTA_POS, QUOTA_TOT, QUOTA_CONTANTI = 0.30, 0.70, 0.30
MAX_MESE, DISTANZA = 3, 5
CHIUDI = 0.50
LEAP_QUOTA, LEAP_MAX, LEAP_GIORNI_USCITA = 0.10, 0.20, 60
N_SCONTO = 7
N_ALTRI = {"N=6": 6, "N=71": 71}
SCALA = "giorni di borsa; segnale alla chiusura, ordine all'apertura dopo; put a 30 giorni, LEAP a 365; RSI a 14 settimane; conto su 252 giorni"
D1 = float(norm.ppf(1 - DELTA_PUT))   # N(d1) = 0,70 sia per la put a delta -0,30 sia per la call a delta 0,70
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni",
           "operazioni", "put", "leap", "assegnate", "chiuse_50", "sharpe_oltre_contanti", "sharpe_totale", "annuo_composto_conto", "annuo_composto_oltre_contanti",
           "discesa_max", "marzo2020", "anno_2022", "anno_2018", "anno_2021", "t_robusto", "giorni_efficaci_tetto", "prob_sconto7", "prob_N6", "prob_N71", "prob_senza_sconto",
           "prob_battere_titolo", "prob_battere_spy", "anni_non_positivi", "correlazione_spy", "esito", "note"]

# nome -> (titoli, leap, lettura K, modo)
VARIANTI = {
    "V1": (("TQQQ", "SOXL"), False, "delta", "post"),
    "V2": (("TQQQ", "SOXL"), True, "delta", "post"),
    "V3": (("SOXL",), False, "delta", "post"),
    "V4": (("TQQQ",), False, "delta", "post"),
    "V5": (("TQQQ", "SOXL"), False, "k90", "post"),
    "V6": (("TQQQ", "SOXL"), False, "delta", "mensile"),
}
CONTROLLI = {"spread": {"spread_k": 2.0}, "vol": {"vol_alt": True}}


# ------------------------------------------------------------------ Black-Scholes
def Ncdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def bs_call(S: float, K: float, T: float, r: float, sig: float) -> float:
    if T <= 0:
        return max(S - K, 0.0)
    if sig <= 0:
        return max(S - K * math.exp(-r * T), 0.0)
    v = sig * math.sqrt(T)
    d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / v
    return S * Ncdf(d1) - K * math.exp(-r * T) * Ncdf(d1 - v)


def bs_put(S: float, K: float, T: float, r: float, sig: float) -> float:
    if T <= 0:
        return max(K - S, 0.0)
    if sig <= 0:
        return max(K * math.exp(-r * T) - S, 0.0)
    v = sig * math.sqrt(T)
    d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / v
    return K * math.exp(-r * T) * Ncdf(-(d1 - v)) - S * Ncdf(-d1)


def delta_put(S: float, K: float, T: float, r: float, sig: float) -> float:
    d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / (sig * math.sqrt(T))
    return Ncdf(d1) - 1.0


def strike_delta(S: float, T: float, r: float, sig: float) -> float:
    """K per cui N(d1) = 0,70: put con delta -0,30 e call con delta 0,70."""
    return S * math.exp(-D1 * sig * math.sqrt(T) + (r + 0.5 * sig * sig) * T)


def scadenza(giorno: pd.Timestamp, giorni: int, date: pd.DatetimeIndex) -> pd.Timestamp:
    """Il venerdì più vicino a `giorni` giorni di calendario dopo `giorno`; se non è giorno di borsa (e cade nel campione), l'ultimo giorno di borsa prima."""
    t = giorno + pd.Timedelta(days=giorni)
    ven = t + pd.Timedelta(days=(4 - t.weekday() + 3) % 7 - 3)       # venerdì più vicino (distanza -3..+3)
    if ven <= date[-1] and ven not in date:
        prima = date[date < ven]
        ven = prima[-1]
    return ven


def rsi_wilder(chiusure: np.ndarray, n: int = 14) -> np.ndarray:
    out = np.full(len(chiusure), np.nan)
    if len(chiusure) <= n:
        return out
    d = np.diff(chiusure)
    su, giu = np.clip(d, 0, None), np.clip(-d, 0, None)
    mu, mg = su[:n].mean(), giu[:n].mean()
    out[n] = 100.0 if mg == 0 else 100.0 - 100.0 / (1 + mu / mg)
    for k in range(n, len(d)):
        mu = (mu * (n - 1) + su[k]) / n
        mg = (mg * (n - 1) + giu[k]) / n
        out[k + 1] = 100.0 if mg == 0 else 100.0 - 100.0 / (1 + mu / mg)
    return out


# ------------------------------------------------------------------ mercato
class Mercato:
    """date; per ogni titolo O, C (aggiustati per frazionamenti), F (raw/split), IV (volatilità «al denaro» a fine giorno), IV_pre (del giorno prima del primo);
    vxn (a fine giorno), vxn_pre; c (rendimento giornaliero dei contanti), r (tasso annuo di Black-Scholes = c × 252)."""


def costruisci(date, titoli: dict, vxn: pd.Series, vxn_pre: float, c: pd.Series, vol_alt: bool = False) -> Mercato:
    """titoli = {nome: DataFrame(Open, Close, F)} indicizzati da `date`. Volatilità: TQQQ = 3 × VXN / 100; gli altri = 1,10 × σ20.
    Con vol_alt: TQQQ = 1,10 × σ20; SOXL = 3 × 1,3 × VXN / 100."""
    M = Mercato()
    M.date = pd.DatetimeIndex(date)
    M.n = len(M.date)
    M.vxn = vxn.reindex(M.date).to_numpy(float)
    M.vxn_pre = float(vxn_pre)
    M.c = c.reindex(M.date).to_numpy(float)
    M.r = M.c * 252.0
    M.t = {}
    for nome, d in titoli.items():
        ret = d["Close"].pct_change()
        sig20 = ret.rolling(20).std(ddof=1) * math.sqrt(252)
        reale = 1.10 * sig20
        da_vxn = 3.0 * vxn.reindex(M.date) / 100.0
        if nome == "TQQQ":
            iv = reale if vol_alt else da_vxn
            iv_pre = float("nan") if vol_alt else 3.0 * vxn_pre / 100.0
        else:
            iv = 1.3 * da_vxn if vol_alt else reale
            iv_pre = 1.3 * 3.0 * vxn_pre / 100.0 if vol_alt else float("nan")
        t = {"O": d["Open"].to_numpy(float), "C": d["Close"].to_numpy(float), "F": d["F"].to_numpy(float), "IV": iv.to_numpy(float), "IV_pre": float(iv_pre)}
        # RSI settimanale: ultime chiusure di ogni settimana ISO
        sett = pd.Series(M.date.isocalendar().week.to_numpy() + 100 * M.date.isocalendar().year.to_numpy(), index=M.date)
        ultimo = (sett != sett.shift(-1)).to_numpy()
        idx_w = np.flatnonzero(ultimo)
        rsi = rsi_wilder(t["C"][idx_w])
        t["RSI"] = np.full(M.n, np.nan)
        t["RSI_prima"] = np.full(M.n, np.nan)
        t["RSI"][idx_w] = rsi
        t["RSI_prima"][idx_w[1:]] = rsi[:-1]
        M.t[nome] = t
    return M


def mercato_reale(vol_alt: bool = False) -> Mercato:
    sp = {s: SC.giornalieri(s, "split") for s in SC.SIMBOLI}
    rw = {s: SC.giornalieri(s, "raw") for s in SC.SIMBOLI}
    date = sp["TQQQ"].index
    assert date.equals(sp["SOXL"].index)
    titoli = {}
    for s in SC.SIMBOLI:
        d = sp[s][["Open", "Close"]].copy()
        d["F"] = rw[s]["Close"] / sp[s]["Close"]
        titoli[s] = d
    v = SC.vxn()
    pre = float(v[v.index < date[0]].iloc[-1])
    return costruisci(date, titoli, v.reindex(date), pre, contanti_giornalieri(date), vol_alt)


# ------------------------------------------------------------------ simulazione del conto
def simula(M: Mercato, nomi: tuple, leap: bool, lettura: str, modo: str, spread_k: float = 1.0) -> dict:
    D, n = M.date, M.n
    cash = CAPITALE
    E_prec = CAPITALE
    puts, leaps, pendenti, ops = [], [], [], []
    per_mese: dict = {}
    ultimo_ordine = -10**9
    equity = np.zeros(n)
    cassa = np.zeros(n)
    rend = np.zeros(n)
    espos = np.zeros(n)
    in_pos = np.zeros(n, bool)
    segnali_put, segnali_leap, segnali_uscita_leap = [], [], []
    chiusi_50 = []

    def iv_prima(nome, i):
        return M.t[nome]["IV"][i - 1] if i > 0 else M.t[nome]["IV_pre"]

    def vxn_prima(i):
        return M.vxn[i - 1] if i > 0 else M.vxn_pre

    def mezzo(prezzo, F, quota, vxn):
        m = max(quota * prezzo, MINIMO / F) * spread_k
        return m * (2.0 if vxn > VXN_ALTO else 1.0)

    def comm_az(F):
        return COMMISSIONE / (100.0 * F)

    def chiudi_op(op, i):
        op["chiusura"] = D[i]
        ops.append(op)

    for i in range(n):
        d = D[i]
        cash *= 1.0 + M.c[i]
        r = M.r[i]
        # 1. vendita all'apertura delle azioni assegnate il giorno prima
        for (nome, sh, op) in pendenti:
            px = M.t[nome]["O"][i] * (1.0 - SPREAD_AZIONI * spread_k)
            inc = sh * px * (1.0 - SEC)
            cash += inc
            op["pnl"] += inc
            chiudi_op(op, i)
        pendenti = []
        # 2. riacquisto al 50% (ordinato ieri sera)
        for p in [p for p in puts if p["chiudi"]]:
            t = M.t[p["nome"]]
            S, F = t["O"][i], t["F"][i]
            T = max((p["exp"] - d).days, 0) / GIORNI_ANNO
            teo = bs_put(S, p["K"], T, r, INCL_PUT * iv_prima(p["nome"], i))
            prezzo = teo + mezzo(teo, F, MEZZO_PUT, vxn_prima(i))
            costo = p["sh"] * prezzo + p["sh"] * comm_az(F)
            cash -= costo
            p["pnl"] -= costo
            p["esito"] = "chiusa al 50%"
            puts.remove(p)
            chiudi_op(p, i)
        # 3. uscita delle LEAP (ordinata ieri sera)
        for L in [L for L in leaps if L["chiudi"]]:
            t = M.t[L["nome"]]
            S, F = t["O"][i], t["F"][i]
            T = max((L["exp"] - d).days, 0) / GIORNI_ANNO
            teo = bs_call(S, L["K"], T, r, SCONTO_LEAP * iv_prima(L["nome"], i))
            prezzo = max(teo - mezzo(teo, F, MEZZO_LEAP, vxn_prima(i)), 0.0)
            inc = L["sh"] * prezzo - L["sh"] * comm_az(F)
            cash += inc
            L["pnl"] += inc
            L["esito"] = L["motivo_uscita"]
            leaps.remove(L)
            chiudi_op(L, i)
        # 4. nuove put all'apertura (segnale alla chiusura di ieri)
        ora = (d.year, d.month)
        garanzie = sum(p["K"] * p["sh"] for p in puts)
        costo_leap = sum(L["costo"] for L in leaps)
        pot = []
        if modo == "post":
            ok_tempo = per_mese.get(ora, 0) < MAX_MESE and i - ultimo_ordine >= DISTANZA
            cand = segnali_put if ok_tempo else []
        else:
            primo = i == 0 or D[i - 1].month != d.month
            mesi_dall_inizio = (d.year - D[0].year) * 12 + d.month - D[0].month
            cand = [nomi[0] if len(nomi) == 1 else ("TQQQ" if mesi_dall_inizio % 2 == 0 else "SOXL")] if primo else []
            cand = [x for x in cand if x in nomi]
        for nome in cand:
            t = M.t[nome]
            ivd = iv_prima(nome, i)
            if not np.isfinite(ivd) or ivd <= 0:
                continue
            S, F = t["O"][i], t["F"][i]
            ex = scadenza(d, 30, D)
            T = (ex - d).days / GIORNI_ANNO
            sig = INCL_PUT * ivd
            K = strike_delta(S, T, r, sig) if lettura == "delta" else 0.90 * S
            teo = bs_put(S, K, T, r, sig)
            vendita = teo - mezzo(teo, F, MEZZO_PUT, vxn_prima(i))
            if vendita <= 0:
                continue
            netto_az = vendita - comm_az(F)
            if modo == "post" and not (netto_az / K >= OBIETTIVO):
                continue
            sh = min(QUOTA_POS * E_prec, QUOTA_TOT * E_prec - garanzie - costo_leap) / K
            if not sh > 0:
                continue
            pot.append((ivd, nome, K, ex, sh, vendita, F, S, teo, sig, T))
        if pot:
            ivd, nome, K, ex, sh, vendita, F, S, teo, sig, T = max(pot, key=lambda x: x[0])
            inc = sh * vendita - sh * comm_az(F)
            cash += inc
            op = {"tipo": "put", "nome": nome, "ingresso": d, "exp": ex, "K": K, "sh": sh, "prem": vendita, "chiudi": False, "pnl": inc, "S_apertura": S,
                  "IV_denaro": ivd, "delta": delta_put(S, K, T, r, sig) if T > 0 else float("nan"), "esito": "", "teorico": teo}
            puts.append(op)
            per_mese[ora] = per_mese.get(ora, 0) + 1
            ultimo_ordine = i
            garanzie += K * sh
        # 5. LEAP all'apertura (segnale del giorno prima)
        if leap and segnali_leap:
            for nome in segnali_leap:
                t = M.t[nome]
                ivd = iv_prima(nome, i)
                if not np.isfinite(ivd) or ivd <= 0:
                    continue
                S, F = t["O"][i], t["F"][i]
                ex = scadenza(d, 365, D)
                T = (ex - d).days / GIORNI_ANNO
                sig = SCONTO_LEAP * ivd
                K = strike_delta(S, T, r, sig)
                teo = bs_call(S, K, T, r, sig)
                costo_az = teo + mezzo(teo, F, MEZZO_LEAP, vxn_prima(i)) + comm_az(F)
                costo_leap = sum(L["costo"] for L in leaps)
                spazio = min(LEAP_QUOTA * E_prec, LEAP_MAX * E_prec - costo_leap, QUOTA_TOT * E_prec - garanzie - costo_leap)
                if not spazio > 0:
                    continue
                sh = spazio / costo_az
                spesa = sh * costo_az
                cash -= spesa
                leaps.append({"tipo": "leap", "nome": nome, "ingresso": d, "exp": ex, "K": K, "sh": sh, "prem": costo_az, "costo": spesa, "chiudi": False, "pnl": -spesa,
                              "S_apertura": S, "IV_denaro": ivd, "delta": float("nan"), "esito": "", "teorico": teo, "motivo_uscita": ""})
        segnali_put, segnali_leap = [], []
        # 6. chiusura del giorno: scadenze, assegnazioni, valutazione
        for p in list(puts):
            if p["exp"] == d:
                t = M.t[p["nome"]]
                if t["C"][i] < p["K"]:
                    F = t["F"][i]
                    cash -= p["K"] * p["sh"] + p["sh"] * comm_az(F)
                    p["pnl"] -= p["K"] * p["sh"] + p["sh"] * comm_az(F)
                    p["esito"] = "assegnata"
                    p["assegnazione"] = d
                    pendenti.append((p["nome"], p["sh"], p))
                    puts.remove(p)
                else:
                    p["esito"] = "scaduta senza valore"
                    puts.remove(p)
                    chiudi_op(p, i)
        v_put = v_leap = v_pend = 0.0
        for p in puts:
            t = M.t[p["nome"]]
            T = (p["exp"] - d).days / GIORNI_ANNO
            teo = bs_put(t["C"][i], p["K"], T, r, INCL_PUT * t["IV"][i])
            v_put += p["sh"] * (teo + mezzo(teo, t["F"][i], MEZZO_PUT, M.vxn[i]))
        for L in leaps:
            t = M.t[L["nome"]]
            T = (L["exp"] - d).days / GIORNI_ANNO
            teo = bs_call(t["C"][i], L["K"], T, r, SCONTO_LEAP * t["IV"][i])
            v_leap += L["sh"] * max(teo - mezzo(teo, t["F"][i], MEZZO_LEAP, M.vxn[i]), 0.0)
        for (nome, sh, op) in pendenti:
            v_pend += sh * M.t[nome]["C"][i]
        eq = cash + v_pend + v_leap - v_put
        equity[i] = eq
        cassa[i] = cash
        rend[i] = eq / E_prec - 1.0
        g = sum(p["K"] * p["sh"] for p in puts)
        espos[i] = g / eq if eq > 0 else 0.0
        in_pos[i] = bool(puts or leaps or pendenti)
        E_prec = eq
        # 7. segnali per domani
        for p in puts:
            if p["exp"] > d:
                t = M.t[p["nome"]]
                T = (p["exp"] - d).days / GIORNI_ANNO
                teo = bs_put(t["C"][i], p["K"], T, r, INCL_PUT * t["IV"][i])
                if teo <= CHIUDI * p["prem"]:
                    p["chiudi"] = True
        if modo == "post" and i >= 1:
            for nome in nomi:
                t = M.t[nome]
                if t["C"][i] < t["C"][i - 1] and np.isfinite(t["IV"][i]) and t["IV"][i] > SOGLIA_IV:
                    segnali_put.append(nome)
        if leap:
            for nome in nomi:
                t = M.t[nome]
                if np.isfinite(t["RSI"][i]):
                    if np.isfinite(t["RSI_prima"][i]) and t["RSI"][i] <= 30 < t["RSI_prima"][i]:
                        segnali_leap.append(nome)
                    for L in leaps:
                        if L["nome"] == nome and t["RSI"][i] >= 70 and not L["chiudi"]:
                            L["chiudi"] = True
                            L["motivo_uscita"] = "uscita RSI settimanale >= 70"
        for L in leaps:
            if not L["chiudi"] and (L["exp"] - d).days <= LEAP_GIORNI_USCITA:
                L["chiudi"] = True
                L["motivo_uscita"] = "uscita a 60 giorni dalla scadenza"
    # operazioni ancora aperte alla fine del campione: registrate come aperte
    for p in puts + leaps:
        p["chiusura"] = pd.NaT
        p["esito"] = p["esito"] or "aperta a fine campione"
        ops.append(p)
    for (nome, sh, op) in pendenti:
        op["chiusura"] = pd.NaT
        op["esito"] = "assegnata (azioni da vendere a fine campione)"
        ops.append(op)
    return {"date": D, "equity": pd.Series(equity, index=D), "rend": pd.Series(rend, index=D), "espos": pd.Series(espos, index=D), "in_pos": pd.Series(in_pos, index=D), "cassa": pd.Series(cassa, index=D), "ops": ops}


# ------------------------------------------------------------------ confronti e misure accanto
def titolo_tenuto(M: Mercato, nomi: tuple) -> pd.Series:
    """Un titolo comprato e tenuto; due titoli 50 e 50 ribilanciati all'ultima chiusura di ogni mese. Senza costi. Primo rendimento: 4 gennaio 2016 (chiusura del 31 dicembre 2015 non c'è: parte dal 5)."""
    D = M.date
    rr = pd.DataFrame({s: pd.Series(M.t[s]["C"], index=D).pct_change() for s in nomi})
    if len(nomi) == 1:
        return rr[nomi[0]].fillna(0.0)
    mese = pd.Series(D.year * 100 + D.month, index=D)
    fine_mese = (mese != mese.shift(-1)).to_numpy()
    w = np.array([0.5, 0.5])
    out = np.zeros(len(D))
    for i in range(len(D)):
        x = rr.iloc[i].fillna(0.0).to_numpy()
        out[i] = float(w @ x)
        w = w * (1 + x) / (1 + out[i]) if (1 + out[i]) != 0 else w
        if fine_mese[i]:
            w = np.array([0.5, 0.5])
    return pd.Series(out, index=D)


def spy_rend(date) -> pd.Series:
    d = pd.read_csv(SC.DATI / "SPY.csv", index_col=0, parse_dates=True)
    d = vault.taglia(d)
    return d["Adj Close"].pct_change().reindex(date)


def discesa(x: pd.Series) -> float:
    eq = (1 + x.fillna(0.0)).cumprod()
    return float((eq / eq.cummax() - 1).min())


def finestra(x: pd.Series, a: str, b: str) -> pd.Series:
    return x[(x.index >= a) & (x.index <= b)]


def giorni_sott_acqua(x: pd.Series) -> int:
    eq = (1 + x.fillna(0.0)).cumprod()
    return int((eq < eq.cummax() - 1e-12).sum())


def serie_vittorie(ops: list) -> dict:
    chiuse = sorted([o for o in ops if pd.notna(o.get("chiusura"))], key=lambda o: (o["chiusura"], o["ingresso"]))
    if not chiuse:
        return {"operazioni_chiuse": 0}
    pnl = [o["pnl"] for o in chiuse]
    k = int(np.argmin(pnl))      # la prima peggiore in ordine di tempo
    best = cur = 0
    for v in pnl[:k]:
        cur = cur + 1 if v > 0 else 0
        best = max(best, cur)
    subito = 0
    for v in reversed(pnl[:k]):
        if v > 0:
            subito += 1
        else:
            break
    return {"operazioni_chiuse": len(chiuse), "peggiore_perdita_dollari": float(pnl[k]), "peggiore_data": str(chiuse[k]["chiusura"].date()),
            "peggiore_titolo": chiuse[k]["nome"], "peggiore_tipo": chiuse[k]["tipo"], "serie_vinte_piu_lunga_prima": best, "vinte_subito_prima": subito,
            "operazioni_prima_della_peggiore": k}


def finestra_marzo(sim: dict, ten: pd.Series) -> dict:
    a, b = "2020-02-20", "2020-03-31"
    x = finestra(sim["rend"], a, b)
    ass = [o for o in sim["ops"] if o["esito"] == "assegnata" and a <= str(o.get("assegnazione", pd.NaT))[:10] <= b]
    eq0 = float(sim["equity"][sim["equity"].index < a].iloc[-1])
    ap = [o for o in sim["ops"] if o["tipo"] == "put" and o["ingresso"] <= pd.Timestamp(b) and (pd.isna(o["chiusura"]) or o["chiusura"] >= pd.Timestamp(a))]
    return {"rendimento": float((1 + x).prod() - 1), "discesa_max": discesa(x), "assegnate": len(ass),
            "perdita_assegnate_dollari": float(sum(o["pnl"] for o in ass)), "perdita_assegnate_su_conto": float(sum(o["pnl"] for o in ass) / eq0),
            "put_toccate": len(ap), "titolo_tenuto": float((1 + finestra(ten, a, b)).prod() - 1), "titolo_discesa": discesa(finestra(ten, a, b))}


def anno_2022(sim: dict, ten: pd.Series) -> dict:
    x = finestra(sim["rend"], "2022-01-01", "2022-12-31")
    mesi = {int(m): float((1 + g).prod() - 1) for m, g in x.groupby(x.index.month)}
    ass = [o for o in sim["ops"] if o["esito"] == "assegnata" and str(o.get("assegnazione", ""))[:4] == "2022"]
    eq0 = float(sim["equity"][sim["equity"].index < "2022-01-01"].iloc[-1])
    return {"rendimento": float((1 + x).prod() - 1), "per_mese": mesi, "discesa_max": discesa(x), "assegnate": len(ass),
            "perdita_assegnate_dollari": float(sum(o["pnl"] for o in ass)), "perdita_assegnate_su_conto": float(sum(o["pnl"] for o in ass) / eq0),
            "titolo_tenuto": float((1 + finestra(ten, "2022-01-01", "2022-12-31")).prod() - 1), "titolo_discesa": discesa(finestra(ten, "2022-01-01", "2022-12-31"))}


def valuta(nome: str, sim: dict, M: Mercato, nomi: tuple, c: pd.Series, spy: pd.Series, tutti: list) -> dict:
    x = sim["rend"]
    ten = titolo_tenuto(M, nomi)
    ex = E.esame(x, spy, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    t_rob = m["sharpe"] * math.sqrt(n_eff / E.GIORNI)
    v_lista = C.v_simmetrica(tutti)
    usate_tutte = len(v_lista) < 2
    sr_prove = [g["sharpe"] for g in tutti] if usate_tutte else v_lista
    p7 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO) if len(sr_prove) > 1 else float("nan")
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()} if len(sr_prove) > 1 else {k: float("nan") for k in N_ALTRI}
    p0 = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"])
    mt = E.misure(ten.reindex(x.index) - c)
    p_tit = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=mt["sharpe"])
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    p_spy = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"])
    neg = ex["esame"]["anni_non_positivi"]
    ops = sim["ops"]
    puts_ = [o for o in ops if o["tipo"] == "put"]
    leaps_ = [o for o in ops if o["tipo"] == "leap"]
    ass = [o for o in puts_ if o["esito"] == "assegnata"]
    ch50 = [o for o in puts_ if o["esito"] == "chiusa al 50%"]
    tot = (1 + x).prod() ** (E.GIORNI / len(x)) - 1
    espo = float(sim["espos"].mean())
    stesso = (espo * (ten - c)).reindex(x.index)          # esposizione media in quel titolo, il resto in contanti: oltre i contanti
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if t_rob < E.SOGLIA_T:
        motivi.append(f"t robusto {t_rob:.2f} sotto 3")
    if not (p7 >= E.SOGLIA_PROBABILITA):
        motivi.append(f"probabilita' con sconto N={N_SCONTO} {p7:.2f} sotto 0,80")
    if p_tit < E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte il titolo tenuto (probabilita' {p_tit:.2f})")
    if p_spy < E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    mar, a22 = finestra_marzo(sim, ten), anno_2022(sim, ten)
    per_anno_n = {}
    for o in puts_:
        per_anno_n.setdefault(o["ingresso"].year, {}).setdefault(o["nome"], 0)
        per_anno_n[o["ingresso"].year][o["nome"]] += 1
    rit_op = [o["pnl"] / (o["K"] * o["sh"]) for o in puts_ if pd.notna(o.get("chiusura"))]
    return {"variante": nome, "giorni": m["giorni"], "operazioni": len(ops), "put": len(puts_), "leap": len(leaps_), "assegnate": len(ass), "chiuse_50": len(ch50),
            "quota_assegnate": len(ass) / len(puts_) if puts_ else float("nan"), "rend_medio_per_put_su_garanzia": float(np.mean(rit_op)) if rit_op else float("nan"),
            "sharpe": m["sharpe"], "sharpe_totale": E.sharpe(x), "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"], "annuo_somma_oltre": m["annuo_somma"],
            "discesa_max": discesa(x), "discesa_max_oltre": m["discesa_max"], "giorni_sott_acqua": giorni_sott_acqua(x), "marzo2020": mar, "anno2022": a22,
            "per_anno_composto": ex["per_anno_composto"], "per_anno_somma": ex["per_anno"], "t_robusto": float(t_rob), "t_senza_tetto": iv["t_robusto"], "giorni_efficaci_tetto": n_eff,
            "prob_sconto7": p7, "prob_altri_N": altri, "prob_senza_sconto": p0, "prob_battere_titolo": p_tit, "prob_battere_spy": p_spy, "sharpe_titolo": mt["sharpe"],
            "annuo_composto_titolo": mt["annuo_composto"], "discesa_titolo": discesa(ten), "sharpe_spy": msp["sharpe"], "annuo_composto_spy": msp["annuo_composto"],
            "titolo_stessa_esposizione": {"esposizione_media": espo, "annuo_somma_oltre": float(stesso.mean() * E.GIORNI), "discesa": discesa(stesso), "sharpe": E.sharpe(stesso)},
            "quota_tempo_con_posizione": float(sim["in_pos"].mean()), "quota_tempo_con_garanzia": float((sim["espos"] > 0).mean()),
            "anni_non_positivi": neg, "correlazione_spy": float(x.corr(spy.reindex(x.index))), "operazioni_per_anno_titolo": per_anno_n,
            "serie_vittorie": serie_vittorie(ops), "motivi": motivi, "passa": not motivi}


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


def riga_da(nome: str, par: dict, r: dict | None, errore: str | None = None) -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 69, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, **{k: _f(r[k]) for k in ("giorni", "operazioni", "put", "leap", "assegnate", "chiuse_50", "discesa_max", "t_robusto", "giorni_efficaci_tetto",
                                              "prob_sconto7", "prob_senza_sconto", "prob_battere_titolo", "prob_battere_spy", "correlazione_spy")}}
    riga["sharpe_oltre_contanti"] = _f(r["sharpe"]); riga["sharpe_totale"] = _f(r["sharpe_totale"])
    riga["annuo_composto_conto"] = _f(r["annuo_composto_conto"]); riga["annuo_composto_oltre_contanti"] = _f(r["annuo_composto_oltre"])
    riga["marzo2020"] = _f(r["marzo2020"]["rendimento"]); riga["anno_2022"] = _f(r["anno2022"]["rendimento"])
    riga["anno_2018"] = _f(r["per_anno_composto"].get(2018)); riga["anno_2021"] = _f(r["per_anno_composto"].get(2021))
    riga["prob_N6"] = _f(r["prob_altri_N"]["N=6"]); riga["prob_N71"] = _f(r["prob_altri_N"]["N=71"])
    riga["anni_non_positivi"] = ",".join(map(str, r["anni_non_positivi"]))
    riga["esito"] = ("controllo (non conta nelle varianti): " if nome.startswith("K") else "") + ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"])
    return riga


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    M = mercato_reale()
    M_alt = mercato_reale(vol_alt=True)
    c = contanti_giornalieri(M.date)
    spy = spy_rend(M.date)
    vault.controlla_serie(c)
    sim, falliti = {}, {}
    lavori = [(n, p, M, 1.0) for n, p in VARIANTI.items()]
    for n, p in VARIANTI.items():
        lavori.append((f"K{n[1:]}s", p, M, 2.0))
        lavori.append((f"K{n[1:]}v", p, M_alt, 1.0))
    for nome, p, Mx, sk in lavori:
        try:
            sim[nome] = simula(Mx, p[0], p[1], p[2], p[3], spread_k=sk)
            vault.controlla_serie(sim[nome]["rend"])
        except Exception as e:
            falliti[nome] = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
    principali = [n for n in VARIANTI if n in sim]
    tutti = [{"sharpe": E.sharpe(sim[n]["rend"] - c), "giorni": len(sim[n]["rend"])} for n in principali]
    out = []
    for nome, p, Mx, sk in lavori:
        par = {"titoli": list(p[0]), "leap": p[1], "lettura_K": p[2], "modo": p[3], "spread": sk, "volatilita": "alternativa" if Mx is M_alt else "principale"}
        if nome in falliti:
            out.append({"variante": nome, "errore": falliti[nome]})
            if registrare:
                registra(riga_da(nome, par, None, falliti[nome]))
            continue
        try:
            r = valuta(nome, sim[nome], Mx, p[0], c, spy, tutti)
        except Exception as e:
            err = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
            out.append({"variante": nome, "errore": err})
            if registrare:
                registra(riga_da(nome, par, None, err))
            continue
        out.append(r)
        if registrare:
            registra(riga_da(nome, par, r))
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    pd.DataFrame({n: sim[n]["rend"] for n in sim}).to_csv(RIS / "rendimenti_giornalieri_conto.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True))
    righe = []
    for n in VARIANTI:
        for o in sim.get(n, {}).get("ops", []):
            righe.append({"variante": n, "tipo": o["tipo"], "titolo": o["nome"], "ingresso": o["ingresso"].date(), "scadenza": o["exp"].date(), "K": round(o["K"], 4),
                          "azioni_aggiustate": round(o["sh"], 3), "prezzo_apertura": round(o["S_apertura"], 4), "premio_o_costo_per_azione": round(o["prem"], 4),
                          "IV_denaro": round(o["IV_denaro"], 4), "delta_put": o["delta"], "esito": o["esito"], "chiusura": o["chiusura"].date() if pd.notna(o.get("chiusura")) else "",
                          "assegnazione": str(o["assegnazione"].date()) if o.get("assegnazione") is not None else "", "risultato_dollari": round(o["pnl"], 2)})
    pd.DataFrame(righe).to_csv(RIS / "operazioni.csv", index=False)
    pd.DataFrame({n: sim[n]["espos"] for n in VARIANTI if n in sim}).to_csv(RIS / "esposizione_giornaliera.csv")
    print("giorni", M.n, "falliti", list(falliti))
    for r in out:
        if "errore" in r:
            print(r["variante"], r["errore"][:150]); continue
        print(f"{r['variante']}: op {r['operazioni']} (put {r['put']} ass {r['assegnate']} 50% {r['chiuse_50']}) sharpe {r['sharpe']:.2f} annuo {r['annuo_composto_conto']*100:.1f}% "
              f"dd {r['discesa_max']*100:.0f}% 2020mar {r['marzo2020']['rendimento']*100:.1f}% 2022 {r['anno2022']['rendimento']*100:.1f}% t {r['t_robusto']:.2f} "
              f"p7 {r['prob_sconto7']:.2f} tit {r['prob_battere_titolo']:.2f} spy {r['prob_battere_spy']:.2f} neg {r['anni_non_positivi']} {'passa' if r['passa'] else 'no'}")


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
