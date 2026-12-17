"""Prova 90: balzi con e senza notizia (8-K veri come filtro), in pari con lo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_090.prova            # 6 varianti registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_090.prova --prova    # come sopra senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024 (stock/VAULT.md). Nessun elemento casuale (seme 7 scritto per forma).
"""
from __future__ import annotations

import csv
import gzip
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

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_087 import dati087 as dd

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
DATI = Path(__file__).resolve().parents[1] / "dati"
SEC = DATI / "p27_sec"
SIMBOLI_CIK = DATI / "p22_sec" / "simboli_cik.json"
COMMIT_REGOLE = "committate (17/12/2026, brief)"
LATO = 0.0001
SLIP_T, SLIP_S = 0.0002, 0.0001
SEC_TASSA = 0.0000206
PREST_T, PREST_S = 0.02, 0.01
GIORNI = 252
SOGLIA_A, SOGLIA_SIGMA, FINESTRA_SIGMA = 0.04, 2.5, 20
PESO_MAX = 0.025
SPOSTA = 30
GIORNI_8K = 365
INIZIO = 25                    # prima riga del conto (circa 9/2/2016)
SEME = 7
N_SCONTO, N_ALTRI = 9, {"N=6": 6, "N=88": 88}
SCALA = "giorni di borsa (righe di SPY.csv); ordine all'apertura di t+1, uscita alla chiusura di t+h; conto su 252 giorni"
VARIANTI = {"V1": "senza notizia, contro il balzo, tenuta 5 giorni", "V2": "con notizia, nel verso del balzo, tenuta 5 giorni",
            "V3": "V1 + V2 insieme, quota meta' ciascuna", "V4": "senza notizia, solo balzi in giu' (lungo), tenuta 5",
            "V5": "senza notizia, contro il balzo, tenuta 2 giorni", "V6": "controllo del filtro: come la V3 con la notizia di 30 giorni di borsa prima"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto9", "prob_senza_sconto",
           "prob_N6", "prob_N88", "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ tempi e notizie (funzioni pure, provate in test)
def limiti_16(cal) -> np.ndarray:
    """Per ogni giorno di borsa le 16:00 di New York in UTC (ora legale compresa), datetime64[ns] senza fuso."""
    ts = (pd.DatetimeIndex(cal).normalize() + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    return ts.to_numpy("datetime64[ns]")


def tipo_8k(voci: str) -> str:
    """'N' = notizia, 'X' = 8-K escluso (solo 9.01 o solo 5.07)."""
    s = {v.strip() for v in str(voci).split(",") if v.strip()}
    return "X" if s == {"9.01"} or s == {"5.07"} else "N"


def conta_finestre(tempi: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Depositi accettati in (B[i-1], B[i]] per ogni riga i (riga 0: 0)."""
    cnt = np.searchsorted(tempi, B, side="right")
    out = np.zeros(len(B), int)
    out[1:] = cnt[1:] - cnt[:-1]
    return out


def classe_societa(tn, tx, tt, B) -> np.ndarray:
    """Per ogni riga i: 1 = con notizia, 0 = senza notizia, -1 = ne' l'una ne' l'altra, nan = societa' senza 8-K negli ultimi 365 giorni."""
    n, x, t = conta_finestre(tn, B), conta_finestre(tx, B), conta_finestre(tt, B)
    tutti = np.sort(np.concatenate([tn, tx]))
    out = np.full(len(B), np.nan)
    cls = np.where(n > 0, 1.0, np.where((x == 0) & (t == 0), 0.0, -1.0))
    prev = np.empty(len(B), dtype="datetime64[ns]"); prev[0] = B[0]; prev[1:] = B[:-1]
    att = np.searchsorted(tutti, prev, side="right") - np.searchsorted(tutti, prev - np.timedelta64(GIORNI_8K, "D"), side="right")
    ok = att > 0
    ok[0] = False
    out[ok] = cls[ok]
    return out


def sposta_righe(cls: np.ndarray, k: int) -> np.ndarray:
    """Classe di k righe di borsa prima (controllo 6)."""
    out = np.full_like(cls, np.nan)
    out[k:] = cls[:-k]
    return out


def carica_depositi(simboli: list, B: np.ndarray):
    sc = json.loads(SIMBOLI_CIK.read_text())
    cls = np.full((len(B), len(simboli)), np.nan)
    ore, conti = [], {"con_cik": 0, "con_8k": 0}
    cache = {}
    for j, s in enumerate(simboli):
        c = sc.get(s)
        if c is None:
            continue
        conti["con_cik"] += 1
        if c not in cache:
            f = SEC / f"sub_{c:010d}.json.gz"
            if not f.exists():
                cache[c] = None
            else:
                with gzip.open(f, "rt") as fh:
                    righe = json.load(fh)
                n, x, t, h = [], [], [], []
                for r in righe:
                    if r[3] is None or r[2] is None or r[2] > "2024-12-31":
                        continue
                    ts = r[3]
                    if r[0] == "8-K":
                        (n if tipo_8k(r[1]) == "N" else x).append(ts)
                        h.append(ts)
                    elif r[0] in ("NT 10-Q", "NT 10-K"):
                        t.append(ts)
                conv = lambda L: np.sort(pd.to_datetime(L, utc=True).tz_localize(None).to_numpy("datetime64[ns]")) if L else np.array([], dtype="datetime64[ns]")
                cache[c] = (conv(n), conv(x), conv(t), conv(h))
        if cache[c] is None:
            continue
        tn, tx, tt, th = cache[c]
        if len(th):
            conti["con_8k"] += 1
        cls[:, j] = classe_societa(tn, tx, tt, B)
    # depositi per ora (New York), tutti gli 8-K
    for c, v in cache.items():
        if v is not None and len(v[3]):
            ore.append(pd.DatetimeIndex(v[3]).tz_localize("UTC").tz_convert("America/New_York").hour.to_numpy())
    ore = np.concatenate(ore) if ore else np.array([], int)
    return cls, np.bincount(ore, minlength=24), conti


# ------------------------------------------------------------------ mercato
class Mercato:
    def __init__(self):
        self.cal, O, Cc, _raw, _F, spy_o, spy_c = dd.carica_prezzi()
        self.simboli = list(Cc.columns)
        self.n = len(self.simboli)
        self.spy = self.n
        Cc = Cc.copy(); O = O.copy()
        Cc["__SPY__"] = spy_c.reindex(self.cal); O["__SPY__"] = spy_o.reindex(self.cal)
        self.On = O.to_numpy(float); self.Cn = Cc.to_numpy(float)
        self.CF = Cc.ffill().to_numpy(float)
        prev = np.vstack([np.full((1, self.CF.shape[1]), np.nan), self.CF[:-1]])
        self.PREV = prev
        self.Oeff = np.where(np.isfinite(self.On) & (self.On > 0), self.On, prev)
        with np.errstate(divide="ignore", invalid="ignore"):
            self.OVN = np.nan_to_num(self.Oeff / prev - 1.0)
            self.INTRA = np.nan_to_num(self.CF / self.Oeff - 1.0)
        tit = dd.titoli()
        self.vendibile = np.array([bool(tit["vendibile_scoperto"].get(s, False)) for s in self.simboli] + [False])
        vault.controlla_serie(pd.DataFrame(index=self.cal))
        # rendimenti anomali
        cn = self.Cn
        with np.errstate(divide="ignore", invalid="ignore"):
            ret = cn[1:] / cn[:-1] - 1.0
        R = np.full(cn.shape, np.nan); R[1:] = ret
        self.RET = R
        self.A = R[:, :self.n] - R[:, [self.spy]]
        a = pd.DataFrame(self.A)
        self.SIG = a.shift(1).rolling(FINESTRA_SIGMA, min_periods=FINESTRA_SIGMA).std(ddof=1).to_numpy()
        # universo del mese e rango
        u = dd.universo().copy()
        u["rango"] = u.groupby("mese").cumcount() + 1
        col = {s: i for i, s in enumerate(self.simboli)}
        mesi = self.cal.to_period("M").to_timestamp()
        self.UM = np.zeros((len(self.cal), self.n), bool)
        self.RK = np.full((len(self.cal), self.n), np.nan)
        per_mese = {m: g for m, g in u.groupby("mese")}
        for m in pd.unique(mesi):
            g = per_mese.get(m)
            if g is None:
                continue
            righe = np.where(mesi == m)[0]
            for s, r in zip(g["simbolo"], g["rango"]):
                j = col.get(s)
                if j is not None:
                    self.UM[righe, j] = True; self.RK[righe, j] = r
        self.B = limiti_16(self.cal)
        self.CLS, self.ore, self.conti_sec = carica_depositi(self.simboli, self.B)


def balzi(M: Mercato) -> pd.DataFrame:
    """Tutti i balzi (riga t, colonna j): |a| >= 4% e |a| >= 2,5 sigma20, titolo nell'universo, con classe (con/senza) nota; l'ordine e' a t+1."""
    T = len(M.cal)
    ok = np.isfinite(M.A) & np.isfinite(M.SIG) & (M.SIG > 0) & (np.abs(M.A) >= SOGLIA_A) & (np.abs(M.A) >= SOGLIA_SIGMA * M.SIG) & M.UM
    ok[:FINESTRA_SIGMA + 1] = False
    ok[T - 1:] = False
    ti, tj = np.where(ok)
    cls0 = M.CLS[ti, tj]
    cls30 = sposta_righe(M.CLS, SPOSTA)[ti, tj]
    return pd.DataFrame({"riga": ti, "col": tj, "simbolo": [M.simboli[j] for j in tj], "data": M.cal[ti], "a": M.A[ti, tj], "verso": np.sign(M.A[ti, tj]).astype(int),
                         "classe": cls0, "classe_30": cls30, "rango": M.RK[ti, tj], "entrata_ok": [bool(np.isfinite(M.On[i + 1, j]) and M.On[i + 1, j] > 0) for i, j in zip(ti, tj)]})


# ------------------------------------------------------------------ operazioni per variante
def operazioni(M: Mercato, bz: pd.DataFrame, variante: str, invertita: bool = False) -> list:
    """Lista di ordini: dict(entrata, uscita, col, lato (+1 lungo), etichetta, quota)."""
    T = len(M.cal)
    out = []
    if variante in ("V1", "V5", "V4"):
        regole = [(0, "S", -1, 1.0, "classe")]
    elif variante == "V2":
        regole = [(1, "C", +1 if not invertita else -1, 1.0, "classe")]
    elif variante == "V3":
        regole = [(0, "S", -1, 0.5, "classe"), (1, "C", +1, 0.5, "classe")]
    elif variante == "V6":
        regole = [(0, "S", -1, 0.5, "classe_30"), (1, "C", +1, 0.5, "classe_30")]
    else:
        raise ValueError(variante)
    h = 2 if variante == "V5" else 5
    for cl, et, segno, q, campo in regole:
        g = bz[(bz[campo] == cl) & bz["entrata_ok"]]
        if variante == "V4":
            g = g[g["verso"] == -1]
        for r in g.itertuples():
            lato = int(segno * r.verso)
            if lato < 0 and not M.vendibile[r.col]:
                continue
            a = r.riga + 1
            out.append({"entrata": a, "uscita": min(a + h - 1, T - 1), "col": int(r.col), "lato": lato, "et": et, "quota": q, "rango": r.rango, "t": int(r.riga)})
    out.sort(key=lambda o: (o["entrata"], o["col"]))
    return out


# ------------------------------------------------------------------ motore
def fascia(rango) -> int:
    if not np.isfinite(rango):
        return 3
    return 0 if rango <= 25 else 1 if rango <= 100 else 2 if rango <= 250 else 3


def simula(M: Mercato, ops: list, c: np.ndarray, prest=(PREST_T, PREST_S), tabella30: dict | None = None, inizio: int = INIZIO, fine: int | None = None) -> dict:
    """Conto giornaliero dal giorno `inizio`. Ogni giorno: contanti, notte, ordini all'apertura, copertura SPY all'apertura, prestito, giorno, uscite alla chiusura.
    tabella30 = {(fascia, anno, 'a'|'u'): costo per lato} per il costo accanto della prova 30 (entrata 'a' = 10:00, uscita 'u' = 15:59:50)."""
    T = len(M.cal)
    fine = T - 1 if fine is None else fine
    sp = M.spy
    per_riga: dict = {}
    for o in ops:
        per_riga.setdefault(o["entrata"], []).append(o)
    Eq = np.full(T, np.nan); Eq[inizio - 1] = 1.0
    costo_d, prest_d = np.zeros(T), np.zeros(T)
    netto_max = 0.0
    aperte: list = []          # dict(col, lato, v, et, fac, e_ent, fasc)
    H = 0.0
    chiuse = []
    saltate = {"occupato": 0, "senza_spazio": 0}
    br_t, br_s = prest[0] / GIORNI, prest[1] / GIORNI
    anni = M.cal.year.to_numpy()

    def costo_lato(kind, col, lato_vendita, fasc, giorno):
        if tabella30 is not None and col != sp:
            base = tabella30[(fasc, int(anni[giorno]), kind)]
        else:
            base = LATO + (SLIP_S if col == sp else SLIP_T)
        return base + (SEC_TASSA if lato_vendita else 0.0)

    for d in range(inizio, fine + 1):
        Eb = Eq[d - 1] * (1.0 + c[d])
        # notte
        pnl = 0.0
        for p in aperte:
            g = p["v"] * M.OVN[d, p["col"]]
            pnl += g; p["v"] += g; p["fac"] *= 1.0 + M.OVN[d, p["col"]]
        gh = H * M.OVN[d, sp]; pnl += gh; H += gh
        E_open = Eb + pnl
        # ordini
        nuove = per_riga.get(d, [])
        aperti_col = {p["col"] for p in aperte}
        costi = 0.0
        if nuove:
            gruppi: dict = {}
            for o in nuove:
                if o["col"] in aperti_col:
                    saltate["occupato"] += 1; continue
                aperti_col.add(o["col"])
                gruppi.setdefault((o["et"], o["lato"]), []).append(o)
            for (et, lato), L in gruppi.items():
                q = L[0]["quota"]
                esistente = sum(abs(p["v"]) for p in aperte if p["et"] == et and p["lato"] == lato) / E_open
                spazio = max(0.0, q - esistente)
                w = min(PESO_MAX * q, spazio / len(L))
                if w <= 0:
                    saltate["senza_spazio"] += len(L); continue
                for o in L:
                    v = lato * w * E_open
                    fasc = fascia(o["rango"])
                    costi += abs(v) * costo_lato("a", o["col"], lato < 0, fasc, d)
                    aperte.append({"col": o["col"], "lato": lato, "v": v, "et": et, "fac": 1.0, "e_ent": d, "fasc": fasc, "e_usc": o["uscita"], "t": o["t"]})
        # copertura SPY all'apertura
        netto = sum(p["v"] for p in aperte)
        H_nuovo = -netto
        dH = H_nuovo - H
        if abs(dH) > 1e-15:
            costi += abs(dH) * (LATO + SLIP_S) + (abs(dH) * SEC_TASSA if dH < 0 else 0.0)
        H = H_nuovo
        netto_max = max(netto_max, abs(netto + H) / E_open)
        # prestito sul valore all'apertura
        pr = sum(abs(p["v"]) for p in aperte if p["lato"] < 0) * br_t + (abs(H) * br_s if H < 0 else 0.0)
        # giorno (apertura -> chiusura)
        pnl2 = 0.0
        for p in aperte:
            g = p["v"] * M.INTRA[d, p["col"]]
            pnl2 += g; p["v"] += g; p["fac"] *= 1.0 + M.INTRA[d, p["col"]]
        g = H * M.INTRA[d, sp]; pnl2 += g; H += g
        Ec = E_open - costi - pr + pnl2
        # uscite alla chiusura
        resto = []
        cu = 0.0
        for p in aperte:
            if p["e_usc"] == d:
                cu += abs(p["v"]) * costo_lato("u", p["col"], p["lato"] > 0, p["fasc"], d)
                chiuse.append({"riga_t": p["t"], "entrata": p["e_ent"], "uscita": d, "col": p["col"], "lato": p["lato"], "et": p["et"],
                               "lordo": p["lato"] * (p["fac"] - 1.0), "valore_uscita": abs(p["v"]), "costo_uscita": abs(p["v"]) * costo_lato("u", p["col"], p["lato"] > 0, p["fasc"], d)})
            else:
                resto.append(p)
        aperte = resto
        Ec -= cu
        Eq[d] = Ec
        costo_d[d] = (costi + cu) / Eq[d - 1]; prest_d[d] = pr / Eq[d - 1]
    idx = M.cal[inizio:fine + 1]
    ec = pd.Series(Eq[inizio - 1:fine + 1], index=M.cal[inizio - 1:fine + 1])
    x = (ec / ec.shift(1) - 1.0).iloc[1:]
    return {"x": x, "costo": pd.Series(costo_d[inizio:fine + 1], index=idx), "prestito": pd.Series(prest_d[inizio:fine + 1], index=idx),
            "chiuse": pd.DataFrame(chiuse), "netto_max": netto_max, "saltate": saltate, "ordini": len(chiuse) * 2}


# ------------------------------------------------------------------ esame
def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def valuta(nome, x, c, spy_r, sr_prove, cond_extra: dict) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    p9 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    soglia9 = C.soglia_sharpe(sr_prove, N_SCONTO)
    p_spy_sc = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"] + soglia9)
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
    for k, (ok, testo) in cond_extra.items():
        if not ok:
            motivi.append(testo)
    xo = x - c.reindex(x.index)
    so = spy_r - c.reindex(spy_r.index)
    so = so.reindex(xo.index)
    beta = float(np.cov(xo, so)[0, 1] / np.var(so, ddof=1))
    corr = float(np.corrcoef(xo, so)[0, 1])
    sotto = so < -0.02
    beta_giu = float(np.cov(xo[sotto], so[sotto])[0, 1] / np.var(so[sotto], ddof=1)) if sotto.sum() > 5 else float("nan")
    corr_giu = float(np.corrcoef(xo[sotto], so[sotto])[0, 1]) if sotto.sum() > 5 else float("nan")
    mix = 0.8 * so + 0.2 * xo
    mm = E.misure(mix)
    n_mix = max(3, int(round(len(mix) * E.rapporto_robusto(mix, E.RITARDI))))
    p_mix = E.prob_non_fortuna(mm["sharpe"], n_mix, mm["asimmetria"], mm["curtosi"], soglia_annua=msp["sharpe"])
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    anni3 = {int(y): {"variante": composto(xo[xo.index.year == y]), "spy": composto(so[so.index.year == y])} for y in (2018, 2020, 2022)}
    per = {}
    for lab, a, b in (("2016-2019", 2016, 2019), ("2020-2024", 2020, 2024)):
        s = xo[(xo.index.year >= a) & (xo.index.year <= b)]
        per[lab] = {"sharpe": E.sharpe(s), "annuo_composto": float((1 + s).prod() ** (GIORNI / len(s)) - 1)}
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto9": p9, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "soglia_sconto9": soglia9,
            "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_sc, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg,
            "anni_2018_2020_2022": anni3, "beta_spy": beta, "corr_spy": corr, "beta_giorni_sotto_2": beta_giu, "corr_giorni_sotto_2": corr_giu,
            "mix_20_80": {"sharpe": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"], "prob_battere_spy": p_mix}, "periodi": per,
            "motivi": motivi, "passa": not motivi}


# ------------------------------------------------------------------ misura dell'effetto
def effetto(M: Mercato, bz: pd.DataFrame) -> pd.DataFrame:
    """Rendimento medio (apertura t+1 -> chiusura t+k, meno SPY, senza costi) per classe e verso del balzo, k = 1, 2, 5, 10."""
    righe = []
    spyO, spyC = M.On[:, M.spy], M.CF[:, M.spy]
    for cl, nome in ((0, "senza notizia"), (1, "con notizia")):
        for vs, nv in ((-1, "balzo in giu'"), (1, "balzo in su")):
            g = bz[(bz["classe"] == cl) & (bz["verso"] == vs) & bz["entrata_ok"]]
            for k in (1, 2, 5, 10):
                r = []
                for t, j in zip(g["riga"], g["col"]):
                    if t + k > len(M.cal) - 1:
                        continue
                    a = M.CF[t + k, j] / M.On[t + 1, j] - 1.0 - (spyC[t + k] / spyO[t + 1] - 1.0)
                    if np.isfinite(a):
                        r.append(a)
                r = np.array(r)
                righe.append({"classe": nome, "verso": nv, "giorni": k, "n": len(r), "medio_pct": float(r.mean() * 100) if len(r) else np.nan,
                              "mediano_pct": float(np.median(r) * 100) if len(r) else np.nan,
                              "t_semplice": float(r.mean() / (r.std(ddof=1) / math.sqrt(len(r)))) if len(r) > 2 and r.std() > 0 else np.nan})
    return pd.DataFrame(righe)


def tabella_prova30() -> dict:
    d = pd.read_csv(Path(__file__).resolve().parents[1] / "prova_030" / "risultati" / "costi_per_fascia.csv")
    nomi = {"rango 1-25": 0, "rango 26-100": 1, "rango 101-250": 2, "rango 251-500": 3}
    out = {}
    for _, r in d.iterrows():
        if r["finestra"] == "10:00:00":
            out[(nomi[r["fascia"]], int(r["anno"]), "a")] = float(r["costo_per_lato"])
        elif r["finestra"] == "15:59:50":
            out[(nomi[r["fascia"]], int(r["anno"]), "u")] = float(r["costo_per_lato"])
    return out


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
    for f in (REGISTRO, RIS / "varianti.csv"):
        nuovo = not f.exists()
        with f.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLONNE)
            if nuovo:
                w.writeheader()
            w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome, par, r, ops, errore=None, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 90, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": SEME}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto9": _f(r["prob_sconto9"]), "prob_senza_sconto": _f(r["prob_senza_sconto"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]),
            "prob_N88": _f(r["prob_altri_N"]["N=88"]), "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r["prob_battere_spy_con_sconto"]),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if nome == "V6" else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    M = Mercato()
    cal = M.cal
    bz = balzi(M)
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c = c_all.to_numpy(float)
    c_s = pd.Series(c[INIZIO:], index=cal[INIZIO:])
    spy_s = pd.Series(M.RET[INIZIO:, M.spy], index=cal[INIZIO:])
    errori, sim, ops = {}, {}, {}
    tab30 = tabella_prova30()
    for v in VARIANTI:
        try:
            ops[v] = operazioni(M, bz, v)
            sim[v] = simula(M, ops[v], c)
            sim[v + "_p0"] = simula(M, ops[v], c, prest=(0.0, 0.0))
            sim[v + "_p3"] = simula(M, ops[v], c, prest=(0.03, 0.01))
            sim[v + "_c30"] = simula(M, ops[v], c, tabella30=tab30)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in VARIANTI if v in sim]
    sr_prove = C.v_simmetrica([{"sharpe": E.sharpe(sim[v]["x"] - c_s), "giorni": len(sim[v]["x"])} for v in fin])
    if len(sr_prove) < 2:
        sr_prove = [E.sharpe(sim[v]["x"] - c_s) for v in fin]
    inv = None
    try:
        o_inv = operazioni(M, bz, "V2", invertita=True)
        inv = simula(M, o_inv, c)
    except Exception as e:
        errori["V2inv"] = repr(e)
    ris = {}
    for v in fin:
        extra = {}
        if v == "V3" and "V6" in sim:
            s3, s6 = E.sharpe(sim["V3"]["x"] - c_s), E.sharpe(sim["V6"]["x"] - c_s)
            extra["3>6"] = (s3 > s6, f"la 3 non sta sopra la 6 (Sharpe {s3:.2f} contro {s6:.2f})")
        if v == "V1" and inv is not None:
            s1, si = E.sharpe(sim["V1"]["x"] - c_s), E.sharpe(inv["x"] - c_s)
            extra["1>2inv"] = (s1 > si, f"la 1 non sta sopra la 2 invertita (Sharpe {s1:.2f} contro {si:.2f})")
        try:
            ris[v] = valuta(v, sim[v]["x"], c_s, spy_s, sr_prove, extra)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    accanto = {}
    for v in ris:
        ch = sim[v]["chiuse"]
        lordo = float(ch["lordo"].mean()) if len(ch) else float("nan")
        costo_op = float((ch["costo_uscita"] / ch["valore_uscita"]).mean() * 2) if len(ch) else float("nan")
        accanto[v] = {"operazioni": len(ch), "lordo_medio_per_operazione": lordo, "costo_medio_giro_titolo": costo_op,
                      "costo_annuo_conto": float(sim[v]["costo"].mean() * GIORNI), "prestito_annuo_conto": float(sim[v]["prestito"].mean() * GIORNI),
                      "netto_max_dopo_copertura": sim[v]["netto_max"], "saltate": sim[v]["saltate"]}
    prestito = []
    for v in ris:
        for lab, kk in (("0%", v + "_p0"), ("2%/1% (regola)", v), ("3%/1%", v + "_p3"), ("costi prova 30", v + "_c30")):
            e = E.esame(sim[kk]["x"], spy_s, contanti=c_s)
            prestito.append({"variante": v, "accanto": lab, "sharpe": e["misure"]["sharpe"], "annuo_composto_oltre": e["misure"]["annuo_composto"],
                             "discesa": e["misure"]["discesa_max"], "t_robusto": e["in_vigore"]["t_robusto"], "anni_non_positivi": ",".join(map(str, e["esame"]["anni_non_positivi"]))})
    pd.DataFrame(prestito).to_csv(RIS / "accanto_prestito_costi.csv", index=False)
    if inv is not None:
        e = E.esame(inv["x"], spy_s, contanti=c_s)
        pd.DataFrame([{"variante": "V2 invertita (controllo dell'esame, non variante)", "sharpe": e["misure"]["sharpe"], "annuo_composto_oltre": e["misure"]["annuo_composto"],
                       "t_robusto": e["in_vigore"]["t_robusto"], "discesa": e["misure"]["discesa_max"]}]).to_csv(RIS / "controllo_V2_invertita.csv", index=False)
    ser = pd.DataFrame(index=cal[INIZIO:])
    for v in fin:
        ser[f"conto_{v}"] = sim[v]["x"]; ser[f"oltre_contanti_{v}"] = sim[v]["x"] - c_s
    ser["SPY_tenuto_conto"] = spy_s; ser["SPY_tenuto_oltre_contanti"] = spy_s - c_s; ser["contanti"] = c_s
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    eff = effetto(M, bz)
    eff.to_csv(RIS / "effetto_dopo_il_balzo.csv", index=False)
    bz.to_csv(RIS / "balzi.csv.gz", index=False)
    scrivi_controllo(M, bz, ops)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "accanto": accanto, "errori": errori}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "balzo_min": SOGLIA_A, "sigma_min": SOGLIA_SIGMA, "finestra_sigma": FINESTRA_SIGMA, "peso_max": PESO_MAX,
               "costo_lato": LATO, "scarto_titoli": SLIP_T, "scarto_spy": SLIP_S, "sec": SEC_TASSA, "prestito_titoli": PREST_T, "prestito_spy": PREST_S, "N_sconto": N_SCONTO}
        if v in ris:
            if registrare:
                note = "accanto: " + "; ".join(f"{p['accanto']} Sharpe {p['sharpe']:.2f}" for p in prestito if p["variante"] == v)
                registra(riga_da(v, par, ris[v], accanto[v]["operazioni"], note=note))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p9 {rs['prob_sconto9']:.2f} p0 {rs['prob_senza_sconto']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} beta {rs['beta_spy']:.2f} "
              f"neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = next(iter(ris.values()))
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}%")
    print("errori", errori)


def scrivi_controllo(M, bz, ops):
    T, n = len(M.cal), M.n
    um = M.UM
    cik = np.isfinite(M.CLS).any(0)
    cik_sc = json.loads(SIMBOLI_CIK.read_text())
    ha_cik = np.array([s in cik_sc for s in M.simboli])
    giorni_univ = int(um[INIZIO:].sum())
    giorni_cik = int((um[INIZIO:] & ha_cik[None, :]).sum())
    giorni_cls = int((um[INIZIO:] & np.isfinite(M.CLS[INIZIO:])).sum())
    q = giorni_cik / giorni_univ
    b = bz.copy(); b["anno"] = b["data"].dt.year
    b["cls"] = b["classe"].map({1.0: "con", 0.0: "senza", -1.0: "ne' con ne' senza"}).fillna("non classificabile")
    righe = ["# Controllo dei dati (prova 90)", ""]
    righe.append(f"* Azioni-giorno dell'universo (dal giorno {M.cal[INIZIO].date()}): {giorni_univ}; con CIK {giorni_cik} ({q*100:.1f}%); con CIK e almeno un 8-K nell'anno prima (classificabili) {giorni_cls} ({giorni_cls/giorni_univ*100:.1f}%)."
                 + (" **Sotto il 70% con CIK: avviso.**" if q < 0.70 else ""))
    righe.append(f"* Simboli dei prezzi con CIK {int(ha_cik.sum())} su {n}; con un file SEC e almeno un 8-K {M.conti_sec['con_8k']}.")
    righe.append(f"* Balzi (|a| >= 4% e >= 2,5 sigma20, nell'universo, dal giorno {M.cal[FINESTRA_SIGMA+1].date()}): {len(bz)}; con classe nota (con o senza) {int(bz['classe'].isin([0.0, 1.0]).sum())}; "
                 f"ne' l'una ne' l'altra {int((bz['classe'] == -1).sum())}; senza CIK o senza 8-K nell'anno {int(bz['classe'].isna().sum())}.")
    righe.append(f"* Balzi con |a| oltre il 50% (possibili errori di dati o fusioni): {int((bz['a'].abs() > 0.5).sum())}; senza prezzo di apertura il giorno dopo: {int((~bz['entrata_ok']).sum())}.")
    righe += ["", "## Balzi per anno e classe (verso: su/giu)", "", "| anno | con su | con giu | senza su | senza giu | nessuna classe |", "|---|---|---|---|---|---|"]
    for a, g in b.groupby("anno"):
        f = lambda cl, vs: int(((g["classe"] == cl) & (g["verso"] == vs)).sum())
        righe.append(f"| {a} | {f(1.0, 1)} | {f(1.0, -1)} | {f(0.0, 1)} | {f(0.0, -1)} | {int((~g['classe'].isin([0.0, 1.0])).sum())} |")
    righe += ["", "## Depositi 8-K per ora di accettazione (New York, tutti i depositi 2014-2024)", "", "| ora | depositi |", "|---|---|"]
    for h, v in enumerate(M.ore):
        if v:
            righe.append(f"| {h:02d} | {int(v)} |")
    righe += ["", "Test: `test_prova090_regole.py` (nessun deposito dopo le 16:00 di t, entrata all'apertura di t+1, ora legale, voci 9.01 sola e 5.07 sola escluse, copertura SPY, controllo 6 a 30 giorni, nessun dato dal 2025)."]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
