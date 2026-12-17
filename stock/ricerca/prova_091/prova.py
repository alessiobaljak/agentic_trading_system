"""Prova 91: i conti del primo del settore parlano per i colleghi non ancora usciti. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_091.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_091.prova --prova    # come sopra senza registrare
    python3 -m stock.ricerca.prova_091.prova --poche    # solo per provare: 20 estrazioni del controllo, senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024 (stock/VAULT.md). Seme 7 (controllo a caso).
"""
from __future__ import annotations

import csv
import gzip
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
COMMIT_REGOLE = "(da REGOLE.md del 17/12/2026)"
INIZIO = "2016-01-04"
LATO = 0.0001
SLIP_T, SLIP_S = 0.0002, 0.0001
SEC = 0.0000206
PREST_T, PREST_S = 0.02, 0.01
GIORNI = 252
PESO_EVENTO = 0.05
TENUTA_MAX = 25
MIN_SETTORE = 4
GIORNI_NON_USCITO = 40
FINESTRA_CORR, MIN_CORR, N_CORR = 252, 200, 5
SEME, N_CASO, MAX_RIPESCA = 7, 1000, 20
N_SCONTO, N_ALTRI = 11, {"N=6": 6, "N=88": 88}
SCALA = "giorni di borsa (righe di SPY.csv); entrata all'apertura di R+1, uscita alla chiusura; conto su 252 giorni"
VARIANTI = {"V1": "con, T=5%, SIC3, uscita prima dei conti del collega (max 25 giorni)", "V2": "contro, T=5%, come la 1",
            "V3": "con, T=3%", "V4": "con, T=5%, 5 colleghi per correlazione dei residui (252 giorni prima)",
            "V5": "con, T=5%, tenuta fissa 5 giorni", "V6": "controllo a caso: colleghi di un altro settore SIC3, 1000 estrazioni, seme 7"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto11", "prob_N6", "prob_N88",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ giorno di reazione
def data_reazione(accettato: str, filed: str | None = None) -> np.datetime64:
    """Giorno di reazione: accettato (UTC) in ora di New York; dalle 16:00 in poi = giorno dopo; sabato e domenica = lunedi';
    se la data di deposito e' piu' tarda si usa quella (prudente). Le feste si risolvono con le date di borsa (searchsorted)."""
    t = pd.Timestamp(accettato)
    t = t.tz_localize("UTC") if t.tzinfo is None else t
    t = t.tz_convert("America/New_York")
    g = np.datetime64(t.date(), "D")
    if (t.hour, t.minute) >= (16, 0):
        g = g + np.timedelta64(1, "D")
    if filed is not None:
        g = max(g, np.datetime64(filed, "D"))
    while (g.astype("datetime64[D]").astype(int) + 3) % 7 >= 5:
        g = g + np.timedelta64(1, "D")
    return g


def data_accettazione_ny(accettato: str) -> np.datetime64:
    t = pd.Timestamp(accettato)
    t = t.tz_localize("UTC") if t.tzinfo is None else t
    return np.datetime64(t.tz_convert("America/New_York").date(), "D")


def pulisci(comunicati: list) -> tuple[np.ndarray, np.ndarray]:
    """comunicati = [(giorno_reazione, data_accettazione_ny)]; ordinati, tenuto il primo se due reazioni sono a meno di 20 giorni (catena)."""
    comunicati = sorted(comunicati)
    rd, ad, ultimo = [], [], None
    for r, a in comunicati:
        if ultimo is not None and (r - ultimo).astype(int) < 20:
            continue
        rd.append(r); ad.append(a); ultimo = r
    return np.array(rd, dtype="datetime64[D]"), np.array(ad, dtype="datetime64[D]")


def carica_comunicati(ciks: set) -> dict:
    out = {}
    for cik in ciks:
        f = DATI / "p22_sec" / f"sub_{cik:010d}.json.gz"
        if not f.exists():
            continue
        righe = json.loads(gzip.open(f, "rt").read())
        lista = []
        for modulo, voci, filed, acc, _num in righe:
            if modulo != "8-K" or "2.02" not in voci.split(",") or filed > "2024-12-31":
                continue
            lista.append((data_reazione(acc, filed), data_accettazione_ny(acc)))
        if lista:
            out[cik] = pulisci(lista)
    return out


# ------------------------------------------------------------------ mercato
class Mondo:
    """Pannelli di apertura e chiusura (aggiustati) con SPY come ultima colonna; comunicati, SIC, universo del mese."""

    def __init__(self):
        spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(spy)
        spy = vault.taglia(spy)
        spy = spy[spy.index >= INIZIO]
        self.cal = spy.index
        n = len(self.cal)
        g = pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", usecols=["simbolo", "ora", "Open", "Close"], dtype={"simbolo": str},
                        keep_default_na=False, parse_dates=["ora"])
        g = vault.taglia(g.set_index("ora")).reset_index()
        Cc = g.pivot(index="ora", columns="simbolo", values="Close").reindex(self.cal)
        O = g.pivot(index="ora", columns="simbolo", values="Open").reindex(self.cal, columns=Cc.columns)
        self.simboli = list(Cc.columns) + ["__SPY__"]
        self.spy = len(self.simboli) - 1
        self.col = {s: i for i, s in enumerate(self.simboli)}
        adj = spy["Adj Close"]
        Cc = Cc.copy(); O = O.copy()
        Cc["__SPY__"] = adj; O["__SPY__"] = spy["Open"] * adj / spy["Close"]
        vault.controlla_serie(Cc)
        self.O, self.Cn = O.to_numpy(float), Cc.to_numpy(float)
        self.CF = Cc.ffill().to_numpy(float)
        prev = np.vstack([np.full((1, self.CF.shape[1]), np.nan), self.CF[:-1]])
        with np.errstate(divide="ignore", invalid="ignore"):
            self.RET = np.nan_to_num(self.CF / prev - 1.0)
            self.ENTRY = np.nan_to_num(self.CF / self.O - 1.0)
            prevn = np.vstack([np.full((1, self.Cn.shape[1]), np.nan), self.Cn[:-1]])
            self.RETN = self.Cn / prevn - 1.0                      # chiusura su chiusura, NaN dove manca un prezzo (per le correlazioni)
        ok = np.isfinite(self.Cn)
        self.ultimo = np.where(ok.any(0), np.where(ok, np.arange(n)[:, None], -1).max(0), -1)
        self.date = self.cal.to_numpy("datetime64[D]")
        # settore e CIK
        sc = {k: int(v) for k, v in json.loads((DATI / "p22_sec" / "simboli_cik.json").read_text()).items()}
        sic = pd.read_csv(DATI / "sec_sic.csv", dtype=str)
        sic3 = dict(zip(sic["cik"].astype(int), sic["sic"].str[:3]))
        self.cik = {j: sc[s] for s, j in self.col.items() if s in sc}
        self.sic3 = {j: sic3[c] for j, c in self.cik.items() if c in sic3}
        tit = dc.elenco_titoli().set_index("simbolo")
        self.vendibile = {j: bool(tit["vendibile_scoperto"].get(s, False)) for s, j in self.col.items() if s in tit.index}
        self.slip = np.array([SLIP_T] * (len(self.simboli) - 1) + [SLIP_S])
        self.rea = carica_comunicati(set(self.cik.values()))
        # universo del mese: per ogni mese {cik: colonna} (una volta per CIK, primo simbolo in ordine alfabetico) e membri per SIC3
        u = dc.universo_mensile(500)
        u = u[u["mese"] <= vault.FINE_SVILUPPO].sort_values(["mese", "simbolo"])
        self.univ_cik, self.sic_membri, self.righe_universo = {}, {}, []
        for mese, gr in u.groupby("mese"):
            d = {}
            for s in gr["simbolo"]:
                j = self.col.get(s)
                self.righe_universo.append((mese, s, j is not None and j in self.cik, j is not None and j in self.sic3))
                if j is None or j not in self.cik or self.cik[j] in d:
                    continue
                d[self.cik[j]] = j
            self.univ_cik[mese] = d
            for c, j in d.items():
                if j in self.sic3:
                    self.sic_membri.setdefault((mese, self.sic3[j]), []).append(j)
        self.settori_mese = {}
        for (m, sec), v in self.sic_membri.items():
            if len(v) >= MIN_SETTORE:
                self.settori_mese.setdefault(m, []).append(sec)
        for m in self.settori_mese:
            self.settori_mese[m].sort()
        self.mese_riga = pd.PeriodIndex(self.cal, freq="M").to_timestamp()
        self.n = n

    def ordinabile(self, a: int, j: int) -> bool:
        return bool(a < self.n and np.isfinite(self.O[a, j]) and self.O[a, j] > 0 and np.isfinite(self.CF[a, j]))


# ------------------------------------------------------------------ eventi e colleghi
def eventi(M: Mondo, T: float) -> list[dict]:
    """Un evento per ogni conto della prima societa' (nell'universo del mese di R) con |A| >= T. A = rendimento di R meno SPY."""
    out = []
    n = M.n
    for j, cik in M.cik.items():
        if cik not in M.rea or j == M.spy:
            continue
        rd = M.rea[cik][0]
        for d in rd:
            R = int(np.searchsorted(M.date, d, side="left"))
            if R < 1 or R + 1 > n - 1:
                continue
            mese = M.mese_riga[R]
            if M.univ_cik.get(mese, {}).get(cik) != j:
                continue
            c1, c0, s1, s0 = M.Cn[R, j], M.Cn[R - 1, j], M.Cn[R, M.spy], M.Cn[R - 1, M.spy]
            if not (np.isfinite(c1) and np.isfinite(c0) and c0 > 0 and np.isfinite(s1) and np.isfinite(s0)):
                continue
            A = (c1 / c0 - 1.0) - (s1 / s0 - 1.0)
            if abs(A) >= T:
                out.append({"R": R, "e": R + 1, "A": float(A), "col": j, "cik": cik, "sic3": M.sic3.get(j), "mese": mese})
    out.sort(key=lambda v: (v["R"], M.simboli[v["col"]]))
    return out


def non_ancora_usciti(M: Mondo, cols, R: int, escludi_cik: int, e: int) -> list:
    """Dei titoli dati: quelli con ultimo comunicato (reazione <= R) a piu' di 40 giorni da R, con prezzo di apertura a R+1.
    Ritorna (colonna, riga di reazione del prossimo comunicato o None)."""
    dR = M.date[R]
    out = []
    for j in cols:
        cik = M.cik.get(j)
        if cik is None or cik == escludi_cik or cik not in M.rea:
            continue
        rd, ad = M.rea[cik]
        k = int(np.searchsorted(rd, dR, side="right"))
        if k == 0 or int((dR - ad[k - 1]).astype(int)) <= GIORNI_NON_USCITO:
            continue
        if not M.ordinabile(e, j):
            continue
        prox = int(np.searchsorted(M.date, rd[k], side="left")) if k < len(rd) else None
        out.append((j, prox))
    return out


def correlazioni(RETN: np.ndarray, spy_col: int, R: int, prima: int, cand: list) -> np.ndarray:
    """Correlazione dei residui (rendimento - beta*SPY) fra la prima e ogni candidato sui 252 giorni PRIMA di R (righe R-252..R-1)
    in cui entrambi hanno prezzo; NaN se i giorni in comune sono meno di 200."""
    a, b = max(1, R - FINESTRA_CORR), R
    X = RETN[a:b][:, list(cand) + [prima]]
    s = RETN[a:b, spy_col]
    valid = np.isfinite(X) & np.isfinite(s)[:, None]
    n = valid.sum(0).clip(min=1)
    Xz = np.where(valid, X, 0.0); Sz = np.where(valid, s[:, None], 0.0)
    dx = np.where(valid, X - Xz.sum(0) / n, 0.0); ds = np.where(valid, s[:, None] - Sz.sum(0) / n, 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        beta = (dx * ds).sum(0) / (ds * ds).sum(0)
    res = np.where(valid, dx - beta * ds, 0.0)
    f = res.shape[1] - 1
    pm = valid[:, :f] & valid[:, [f]]
    npair = pm.sum(0)
    rj, rf = np.where(pm, res[:, :f], 0.0), np.where(pm, res[:, [f]], 0.0)
    m = np.clip(npair, 1, None)
    rj = np.where(pm, rj - rj.sum(0) / m, 0.0); rf = np.where(pm, rf - rf.sum(0) / m, 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        c = (rj * rf).sum(0) / np.sqrt((rj * rj).sum(0) * (rf * rf).sum(0))
    c = np.where((npair >= MIN_CORR) & np.isfinite(c), c, np.nan)
    return c


def colleghi_evento(M: Mondo, ev: dict, var: str, dire: int, settore: str | None = None) -> list:
    """Colleghi che entrano davvero: [(colonna, ultimo giorno tenuto)]. dire = +1 lunghi, -1 corti (per il filtro «vendibile allo scoperto»)."""
    R, e, j0, mese = ev["R"], ev["e"], ev["col"], ev["mese"]
    if var == "V4":
        pool = [j for c, j in M.univ_cik.get(mese, {}).items() if c != ev["cik"]]
        cand = non_ancora_usciti(M, pool, R, ev["cik"], e)
        if not cand:
            return []
        cs = correlazioni(M.RETN, M.spy, R, j0, [j for j, _ in cand])
        ordine = sorted([(-cs[i], M.simboli[j], i) for i, (j, _) in enumerate(cand) if np.isfinite(cs[i])])[:N_CORR]
        scelti = [cand[i] for _, _, i in ordine]
    else:
        sec = settore if settore is not None else ev["sic3"]
        if sec is None:
            return []
        membri = M.sic_membri.get((mese, sec), [])
        if settore is None and len(membri) < MIN_SETTORE:
            return []
        scelti = non_ancora_usciti(M, membri, R, ev["cik"], e)
    out = []
    for j, prox in scelti:
        if dire < 0 and not M.vendibile.get(j, False):
            continue
        if var == "V5":
            x = e + 4
        else:
            x = e + TENUTA_MAX - 1
            if prox is not None:
                x = min(x, prox - 1)
        x = min(x, int(M.ultimo[j]), M.n - 1)
        if x < e:
            continue
        out.append((j, x))
    return out


def intervalli(M: Mondo, evs: list, var: str, inverso: bool, rng=None, dettaglio: bool = False):
    """Intervalli (colonna, entrata, uscita, peso con segno) di tutti gli eventi. Con rng: controllo a caso (settore diverso).
    dettaglio: ritorna anche per ogni evento i colleghi e il lordo per eta' (giorni dall'entrata)."""
    ci, ei, xi, wi, info = [], [], [], [], []
    saltati = 0
    for k, ev in enumerate(evs):
        dire = 1 if ev["A"] > 0 else -1
        if inverso:
            dire = -dire
        if rng is None:
            col = colleghi_evento(M, ev, var, dire)
        else:
            col = []
            altri = [s for s in M.settori_mese.get(ev["mese"], []) if s != ev["sic3"]]
            for _ in range(MAX_RIPESCA):
                if not altri:
                    break
                s = altri[int(rng.integers(0, len(altri)))]
                col = colleghi_evento(M, ev, var, dire, settore=s)
                if col:
                    break
            if not col:
                saltati += 1
        if not col:
            info.append({"evento": k, "n": 0, "lordo_eta": None})
            continue
        w = dire * PESO_EVENTO / len(col)
        lordo = np.zeros(TENUTA_MAX) if dettaglio else None
        for j, x in col:
            ci.append(j); ei.append(ev["e"]); xi.append(x); wi.append(w)
            if dettaglio:
                a, b = ev["e"], x
                r = M.RET[a:b + 1, j].copy(); r[0] = M.ENTRY[a, j]
                s = M.RET[a:b + 1, M.spy].copy(); s[0] = M.ENTRY[a, M.spy]
                lordo[:len(r)] += w * (r - s)
        info.append({"evento": k, "n": len(col), "lordo_eta": lordo})
    return np.array(ci, int), np.array(ei, int), np.array(xi, int), np.array(wi, float), info, saltati


# ------------------------------------------------------------------ motore
def simula(M: Mondo, ci, ei, xi, wi, c: np.ndarray, prest=(PREST_T, PREST_S)) -> dict:
    """Portafoglio giornaliero dagli intervalli. H[t, j] = esposizione (frazione del conto) tenuta durante il giorno t.
    Pesi di segno opposto sullo stesso collega lo stesso giorno: il collega non c'e'. Tetti: lunghi <= 1, corti <= 1. SPY = opposto della somma.
    Nuovo = entra all'apertura di t; chi esce vende alla chiusura di t-1. Ritorna x = rendimento sul conto di ogni giorno."""
    n = M.n
    if len(ci) == 0:
        z = np.zeros(n)
        return {"x": pd.Series(c[1:], index=M.cal[1:]), "g": pd.Series(z[1:], index=M.cal[1:]), "costo": pd.Series(z[1:], index=M.cal[1:]),
                "prestito": pd.Series(z[1:], index=M.cal[1:]), "ordini": 0, "H": None, "cols": np.array([], int), "giorni_tetto": 0, "giorni_conflitto": 0}
    cols = np.unique(ci)
    pos_in = {int(j): i for i, j in enumerate(cols)}
    m = len(cols)
    Hp, Hn = np.zeros((n, m)), np.zeros((n, m))
    for j, a, b, w in zip(ci, ei, xi, wi):
        if w > 0:
            Hp[a:b + 1, pos_in[int(j)]] += w
        else:
            Hn[a:b + 1, pos_in[int(j)]] += -w
    conflitto = (Hp > 0) & (Hn > 0)
    H = np.where(conflitto, 0.0, Hp - Hn)
    L = np.where(H > 0, H, 0.0).sum(1); S = np.where(H < 0, -H, 0.0).sum(1)
    fL = np.minimum(1.0, 1.0 / np.maximum(L, 1e-12)); fS = np.minimum(1.0, 1.0 / np.maximum(S, 1e-12))
    H = np.where(H > 0, H * fL[:, None], H * fS[:, None])
    hs = -H.sum(1)
    Hm = np.hstack([H, hs[:, None]])
    idx = np.append(cols, M.spy)
    slip = M.slip[idx]
    rate = np.where(np.arange(m + 1) == m, prest[1], prest[0]) / GIORNI
    RET, ENT = M.RET[:, idx], M.ENTRY[:, idx]
    Hf = np.vstack([Hm, np.zeros((1, m + 1))])
    Hp_ = np.vstack([np.zeros((1, m + 1)), Hm])
    stesso = (np.sign(Hf) == np.sign(Hp_)) & (Hf != 0)
    carr = np.where(stesso, np.sign(Hf) * np.minimum(np.abs(Hf), np.abs(Hp_)), 0.0)
    extra = Hf - carr                      # entra all'apertura del giorno t
    uscita = Hp_ - carr                    # esce alla chiusura del giorno t-1
    unit = LATO + slip
    c_ent = (np.abs(extra) * unit).sum(1) + SEC * np.where(extra < 0, -extra, 0.0).sum(1)
    c_usc = (np.abs(uscita) * unit).sum(1) + SEC * np.where(uscita > 0, uscita, 0.0).sum(1)
    costo = c_ent[:n].copy()
    costo += c_usc[1:n + 1]
    lordo = (carr[:n] * RET).sum(1) + (extra[:n] * ENT).sum(1)
    pr = (np.where(Hm < 0, -Hm, 0.0) * rate).sum(1)
    x = c + lordo - costo - pr
    ordini = int((np.abs(extra) > 1e-12).sum() + (np.abs(uscita) > 1e-12).sum())
    s = lambda v: pd.Series(v[1:], index=M.cal[1:])
    return {"x": s(x), "g": s(lordo), "costo": s(costo), "prestito": s(pr), "ordini": ordini, "H": Hm, "cols": cols,
            "giorni_tetto": int(((L > 1 + 1e-12) | (S > 1 + 1e-12)).sum()), "giorni_conflitto": int(conflitto.any(1).sum())}


def sharpe_np(v: np.ndarray) -> float:
    return float(v.mean() / v.std(ddof=1) * np.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti, caso) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p11 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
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
    if not p11 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=11 {p11:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f}; con sconto {p_spy_s:.2f})")
    xo, so = x - c.reindex(x.index), spy_r - c.reindex(spy_r.index)
    beta = float(np.cov(xo, so.reindex(xo.index))[0, 1] / np.var(so.reindex(xo.index), ddof=1))
    corr = float(np.corrcoef(xo, so.reindex(xo.index))[0, 1])
    mix = 0.8 * so.reindex(xo.index) + 0.2 * xo
    mm = E.misure(mix)
    n_mix = max(3, int(round(len(mix) * E.rapporto_robusto(mix, E.RITARDI))))
    p_mix = E.prob_non_fortuna(mm["sharpe"], n_mix, mm["asimmetria"], mm["curtosi"], soglia_annua=msp["sharpe"])
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    anni3 = {int(y): {"variante": composto(xo[xo.index.year == y]), "spy": composto(so[so.index.year == y])} for y in (2018, 2020, 2022)}
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto11": p11, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"],
            "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_s, "soglia_sconto_N11": sconto, "sharpe_spy": msp["sharpe"],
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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 91, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto11": _f(r["prob_sconto11"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N88": _f(r["prob_altri_N"]["N=88"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r.get("prob_battere_spy_con_sconto", float("nan"))),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True, n_caso: int = N_CASO):
    RIS.mkdir(exist_ok=True)
    M = Mondo()
    cal, n = M.cal, M.n
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c = c_all.to_numpy(float)
    c_s = c_all.iloc[1:]
    spy_s = pd.Series(M.RET[1:, M.spy], index=cal[1:])
    ev5, ev3 = eventi(M, 0.05), eventi(M, 0.03)
    spec = {"V1": (ev5, "V1", False), "V2": (ev5, "V2", True), "V3": (ev3, "V3", False), "V4": (ev5, "V4", False), "V5": (ev5, "V5", False)}
    sim, inte, errori = {}, {}, {}
    for v, (evs, var, inv) in spec.items():
        try:
            ci, ei, xi, wi, info, _ = intervalli(M, evs, var, inv, dettaglio=True)
            inte[v] = (evs, ci, ei, xi, wi, info)
            sim[v] = simula(M, ci, ei, xi, wi, c)
            sim[v + "_p0"] = simula(M, ci, ei, xi, wi, c, prest=(0.0, 0.0))
            sim[v + "_p3"] = simula(M, ci, ei, xi, wi, c, prest=(0.03, 0.01))
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in spec if v in sim]
    # controllo a caso (seme 7): gli stessi eventi della V1, settore diverso
    caso, sh_caso = None, None
    try:
        rng = np.random.default_rng(SEME)
        sh_caso = np.empty(n_caso); saltati_tot = 0
        for q in range(n_caso):
            ci, ei, xi, wi, _, salt = intervalli(M, ev5, "V1", False, rng=rng)
            saltati_tot += salt
            s = simula(M, ci, ei, xi, wi, c)
            sh_caso[q] = E.sharpe(s["x"] - c_s)
        sh1 = {v: E.sharpe(sim[v]["x"] - c_s) for v in ("V1", "V2") if v in sim}
        caso = {"mediana": float(np.median(sh_caso)), "p5": float(np.percentile(sh_caso, 5)), "p95": float(np.percentile(sh_caso, 95)), "min": float(sh_caso.min()),
                "max": float(sh_caso.max()), "sharpe": sh1, "rango": {v: float((sh_caso < s).mean()) for v, s in sh1.items()},
                "estrazioni": n_caso, "eventi_saltati_medi": saltati_tot / n_caso}
        pd.DataFrame({"sharpe_oltre_contanti": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v]["x"] - c_s), "giorni": len(c_s)} for v in fin]
    ris = {}
    for v in fin:
        try:
            ris[v] = valuta(v, sim[v]["x"], c_s, spy_s, tutti, caso)
            ris[v]["controllo_sopra_p95"] = bool(caso and ris[v]["sharpe"] > caso["p95"])
            if v in ("V1", "V2"):
                if not ris[v]["controllo_sopra_p95"]:
                    ris[v]["motivi"].append(f"Sharpe sotto il 95 percentile del controllo ({ris[v]['sharpe']:.2f} contro {caso['p95'] if caso else float('nan'):.2f})")
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # la regola: la migliore fra 1 e 2 sopra il 95 percentile; un motivo solo se nessuna delle due lo supera
    if "V1" in ris and "V2" in ris:
        migliore = max(("V1", "V2"), key=lambda v: ris[v]["sharpe"])
        for v in ("V1", "V2"):
            ris[v]["motivi"] = [mm for mm in ris[v]["motivi"] if not mm.startswith("Sharpe sotto il 95")]
        if not ris[migliore]["controllo_sopra_p95"]:
            ris[migliore]["motivi"].append(f"la migliore fra 1 e 2 ({migliore}) non supera il 95 percentile del controllo ({ris[migliore]['sharpe']:.2f} contro {caso['p95'] if caso else float('nan'):.2f})")
        for v in ("V1", "V2"):
            ris[v]["passa"] = not ris[v]["motivi"]
    # ----- accanto, senza giudicare
    ev_info = {}
    for v in fin:
        evs, ci, ei, xi, wi, info = inte[v]
        righe = []
        for ev, inf in zip(evs, info):
            righe.append({"anno": int(cal[ev["R"]].year), "sic3": ev["sic3"], "R": str(cal[ev["R"]].date()), "A": ev["A"], "n_colleghi": inf["n"],
                          "lordo": float(inf["lordo_eta"].sum()) if inf["lordo_eta"] is not None else 0.0,
                          "lordo_3gg": float(inf["lordo_eta"][:3].sum()) if inf["lordo_eta"] is not None else 0.0})
        d = pd.DataFrame(righe)
        d.to_csv(RIS / f"eventi_{v}.csv", index=False)
        ent = d[d["n_colleghi"] > 0]
        costo_evento = PESO_EVENTO * 2 * ((LATO + SLIP_T) + SEC / 2 + (LATO + SLIP_S) + SEC / 2)       # stima per evento: dentro e fuori, titoli + SPY
        ev_info[v] = {"eventi_con_soglia": len(d), "eventi_con_colleghi": len(ent), "colleghi_medio": float(ent["n_colleghi"].mean()) if len(ent) else float("nan"),
                      "colleghi_mediano": float(ent["n_colleghi"].median()) if len(ent) else float("nan"),
                      "eventi_per_anno": ent.groupby("anno").size().to_dict(), "settori_distinti": int(ent["sic3"].nunique()),
                      "settori_top5": ent.groupby("sic3").size().sort_values(ascending=False).head(5).to_dict(),
                      "lordo_medio_per_evento": float(ent["lordo"].mean()) if len(ent) else float("nan"),
                      "costo_stimato_per_evento": float(costo_evento),
                      "quota_lordo_primi3giorni": float(ent["lordo_3gg"].sum() / ent["lordo"].sum()) if len(ent) and ent["lordo"].sum() != 0 else float("nan"),
                      "costo_reale_annuo": float(sim[v]["costo"].mean() * GIORNI), "prestito_reale_annuo": float(sim[v]["prestito"].mean() * GIORNI),
                      "lordo_reale_annuo": float(sim[v]["g"].mean() * GIORNI), "giorni_tetto": sim[v]["giorni_tetto"], "giorni_conflitto": sim[v]["giorni_conflitto"],
                      "ordini": sim[v]["ordini"]}
    per = {}
    for v in fin:
        x = sim[v]["x"]
        per[v] = {"2016_2019": sotto_periodo(x, c_s, spy_s, "2016-01-01", "2019-12-31"), "2020_2024": sotto_periodo(x, c_s, spy_s, "2020-01-01", "2024-12-31"),
                  "prestito": {lab: {"sharpe": E.esame(sim[k]["x"], spy_s, contanti=c_s)["misure"]["sharpe"],
                                      "annuo_composto_oltre": E.esame(sim[k]["x"], spy_s, contanti=c_s)["misure"]["annuo_composto"],
                                      "anni_non_positivi": E.esame(sim[k]["x"], spy_s, contanti=c_s)["esame"]["anni_non_positivi"]}
                               for lab, k in (("0%/0%", v + "_p0"), ("2%/1% (regola)", v), ("3%/1%", v + "_p3"))}}
    ser = pd.DataFrame(index=cal[1:])
    for v in fin:
        ser[f"conto_{v}"] = sim[v]["x"]; ser[f"oltre_contanti_{v}"] = sim[v]["x"] - c_s
    ser["SPY_tenuto_conto"] = spy_s; ser["SPY_tenuto_oltre_contanti"] = spy_s - c_s; ser["contanti"] = c_s
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    scrivi_controllo(M, ev5, ev3, inte, ev_info, caso)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "eventi": ev_info, "periodi_e_prestito": per, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "costo_lato": LATO, "scarto_titoli": SLIP_T, "scarto_spy": SLIP_S, "sec_vendite": SEC, "prestito_titoli": PREST_T,
               "prestito_spy": PREST_S, "peso_evento": PESO_EVENTO, "tenuta_max": TENUTA_MAX, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            if caso is None:
                if registrare:
                    registra(riga_da(v, par, None, 0, errore=errori.get("V6", "?")))
                continue
            rg = {"giorni": len(c_s), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto11": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=88": float("nan")}, "prob_battere_spy": float("nan"),
                  "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; "
                    f"V1 {caso['sharpe'].get('V1', float('nan')):.3f} rango {caso['rango'].get('V1', float('nan')):.3f}; V2 {caso['sharpe'].get('V2', float('nan')):.3f} rango {caso['rango'].get('V2', float('nan')):.3f}")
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
              f"p11 {rs['prob_sconto11']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris[next(iter(ris))]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    if caso:
        print(f"caso ({n_caso}): mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} rango V1 {caso['rango'].get('V1', float('nan')):.2f} V2 {caso['rango'].get('V2', float('nan')):.2f}")
    print("errori", errori)


def scrivi_controllo(M, ev5, ev3, inte, ev_info, caso):
    u = pd.DataFrame(M.righe_universo, columns=["mese", "simbolo", "cik", "sic"])
    u = u[u["mese"] >= pd.Timestamp("2016-02-01")]
    giorni_mese = pd.Series(1, index=M.cal).groupby(M.cal.to_period("M").to_timestamp()).sum()
    u["g"] = u["mese"].map(giorni_mese).fillna(0)
    q_cik = float((u["g"] * u["cik"]).sum() / u["g"].sum()); q_sic = float((u["g"] * u["sic"]).sum() / u["g"].sum())
    n_com = sum(len(v[0]) for v in M.rea.values())
    righe = ["# Controllo dei dati (prova 91)", "",
             f"* Quota di azioni-giorno dell'universo (feb 2016 - dic 2024) con CIK: {q_cik*100:.1f}%; con CIK e SIC: {q_sic*100:.1f}% (le altre non sono ne' prime ne' colleghe: limite scritto, solo societa' quotate oggi).",
             f"* Calendario: {M.cal[0].date()} - {M.cal[-1].date()} ({M.n} giorni); ultimo giorno <= 31/12/2024: {bool(M.cal[-1] <= vault.FINE_SVILUPPO)}; universo da {min(M.univ_cik).date()} a {max(M.univ_cik).date()} (gennaio 2016 senza universo: nessun evento).",
             f"* Societa' con comunicati 2.02 (8-K, ripuliti a 20 giorni): {len(M.rea)}; comunicati: {n_com}.",
             f"* Eventi con |A| >= 5%: {len(ev5)}; con |A| >= 3%: {len(ev3)}.", "", "## Eventi per anno e colleghi per evento", "",
             "| variante | eventi con colleghi | colleghi medio / mediano | settori | eventi per anno | giorni tetto | giorni conflitto | ordini |", "|---|---|---|---|---|---|---|---|"]
    for v, d in ev_info.items():
        righe.append(f"| {v} | {d['eventi_con_colleghi']} su {d['eventi_con_soglia']} | {d['colleghi_medio']:.1f} / {d['colleghi_mediano']:.0f} | {d['settori_distinti']} | "
                     f"{', '.join(f'{a}:{k}' for a, k in d['eventi_per_anno'].items())} | {d['giorni_tetto']} | {d['giorni_conflitto']} | {d['ordini']} |")
    if caso:
        righe += ["", f"* Controllo a caso: {caso['estrazioni']} estrazioni, seme {SEME}, eventi saltati per estrazione (nessun collega dopo {MAX_RIPESCA} ripescate): {caso['eventi_saltati_medi']:.1f}."]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


if __name__ == "__main__":
    poche = "--poche" in sys.argv
    principale(registrare=not ("--prova" in sys.argv or poche), n_caso=20 if poche else N_CASO)
