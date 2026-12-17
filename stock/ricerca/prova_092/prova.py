"""Prova 92: il momento fra azioni con il rischio dosato. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_092.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_092.prova --prova    # come sopra senza registrare
    python3 -m stock.ricerca.prova_092.prova --poche    # solo per provare: 20 estrazioni del controllo, senza registrare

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
COMMIT_REGOLE = "(da REGOLE.md del 17/12/2026)"
INIZIO_DATI = "2016-01-04"
PRIMO_MESE = pd.Timestamp("2017-01-01")
LATO, SLIP, SEC = 0.0001, 0.0002, 0.0000206
PREST = 0.02
GIORNI = 252
FIN_12_1, FIN_SALTO = 252, 21
FIN_6_1 = 126
FIN_VOL = 126
SIGMA_BERSAGLIO, QUOTA_MAX = 0.12, 1.5
SPY_RIBASSO = 504
MIN_VALIDI = 200
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 10, {"N=6": 6, "N=91": 91}
SCALA = "giorni di borsa (righe di SPY.csv); ribilancio mensile all'apertura del primo giorno; conto su 252 giorni"
VARIANTI = {"V1": "12-1 grezzo, nessun dosaggio (riferimento)", "V2": "12-1 dosato (Barroso e Santa-Clara)",
            "V3": "12-1 dosato, meta' quota se SPY 24 mesi < 0", "V4": "momento sui residui (beta 252 giorni) dosato",
            "V5": "6-1 dosato", "V6": "controllo a caso: come la 2 con decili a caso (1000 estrazioni, seme 7)"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto10", "prob_N6", "prob_N91",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dosaggio (funzioni pure, provate nei test)
def quota_dosata(raw: np.ndarray, a: int, a0: int) -> float:
    """Quota del mese che comincia alla riga a: sigma_bersaglio / sigma_stimata, sigma_stimata = std annua dei rendimenti lordi grezzi
    delle SOLE 126 righe a-126..a-1. Prima che ci siano 126 giorni di coppia grezza (a - a0 < 126) la quota e' 1,0 (VERIFICA.md punto 7)."""
    if a - a0 < FIN_VOL:
        return 1.0
    sd = float(np.std(raw[a - FIN_VOL:a], ddof=1)) * np.sqrt(GIORNI)
    if not sd > 0:
        return QUOTA_MAX
    return float(min(QUOTA_MAX, SIGMA_BERSAGLIO / sd))


def segnale_momento(CN: np.ndarray, r: int, lungo: int) -> np.ndarray:
    """Rendimento da `lungo` a 21 giorni prima di r (solo righe <= r-21: salta il mese piu' recente)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return CN[r - FIN_SALTO] / CN[r - lungo] - 1.0


def segnale_residui(RETN: np.ndarray, spy: int, r: int, cols: np.ndarray) -> np.ndarray:
    """Momento sui residui (Blitz e altri): beta sulle righe r-252..r-1 (da 1), residuo = rendimento - beta*SPY, somma sulle righe
    r-251..r-21 divisa per la deviazione standard dei residui. NaN se i giorni validi sono meno di 200."""
    a, b = max(1, r - FIN_12_1), r
    X, s = RETN[a:b][:, cols], RETN[a:b, spy]
    valid = np.isfinite(X) & np.isfinite(s)[:, None]
    n = valid.sum(0)
    Xz = np.where(valid, X, 0.0); Sz = np.where(valid, s[:, None], 0.0)
    nn = np.clip(n, 1, None)
    dx = np.where(valid, X - Xz.sum(0) / nn, 0.0); ds = np.where(valid, s[:, None] - Sz.sum(0) / nn, 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        beta = (dx * ds).sum(0) / (ds * ds).sum(0)
    res = np.where(valid, X - beta * s[:, None], np.nan)
    ini, fin = max(1, r - FIN_12_1 + 1) - a, r - FIN_SALTO - a + 1          # righe r-251 .. r-21 dentro la finestra
    w = res[ini:fin]
    nw = np.isfinite(w).sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        tot = np.nansum(w, axis=0)
        sd = np.nanstd(w, axis=0, ddof=1)
        out = tot / sd
    return np.where((n >= MIN_VALIDI) & (nw >= MIN_VALIDI) & np.isfinite(out) & (sd > 0), out, np.nan)


def gamba(segnale: np.ndarray, vendibile: np.ndarray, nomi_ord: np.ndarray):
    """Decili: n/10 per gamba (parte intera, almeno 1). Ritorna (lunghi, corti) come indici dentro `segnale`; i corti non vendibili escono
    dopo che il decile e' formato. Parita': ordine alfabetico (nomi_ord = rango alfabetico)."""
    n = len(segnale)
    k = max(1, n // 10)
    ordine = np.lexsort((nomi_ord, segnale))
    corti = ordine[:k]
    lunghi = ordine[::-1][:k]
    return lunghi, corti[vendibile[corti]]


# ------------------------------------------------------------------ mercato
class Mondo:
    def __init__(self):
        spy_full = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(spy_full)
        spy_full = vault.taglia(spy_full)
        self.spy_adj_full = spy_full["Adj Close"]
        spy = spy_full[spy_full.index >= INIZIO_DATI]
        self.cal = spy.index
        n = len(self.cal)
        g = pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", usecols=["simbolo", "ora", "Open", "Close"], dtype={"simbolo": str},
                        keep_default_na=False, parse_dates=["ora"])
        g = vault.taglia(g.set_index("ora")).reset_index()
        Cc = g.pivot(index="ora", columns="simbolo", values="Close").reindex(self.cal)
        O = g.pivot(index="ora", columns="simbolo", values="Open").reindex(self.cal, columns=Cc.columns)
        self.simboli = list(Cc.columns)
        self.N = len(self.simboli)
        self.col = {s: i for i, s in enumerate(self.simboli)}
        self.rango = np.argsort(np.argsort(np.array(self.simboli, dtype=object)))   # rango alfabetico
        adj = spy["Adj Close"]
        vault.controlla_serie(Cc)
        self.O = O.to_numpy(float)
        self.CN = Cc.to_numpy(float)
        self.CF = Cc.ffill().to_numpy(float)
        prev = np.vstack([np.full((1, self.N), np.nan), self.CF[:-1]])
        with np.errstate(divide="ignore", invalid="ignore"):
            self.RET = np.nan_to_num(self.CF / prev - 1.0)
            self.ENT = np.nan_to_num(self.CF / self.O - 1.0)
            gap = self.O / prev - 1.0
            self.GAP = np.where(np.isfinite(gap), gap, self.RET)
            prevn = np.vstack([np.full((1, self.N), np.nan), self.CN[:-1]])
            self.RETN = self.CN / prevn - 1.0
        self.spy_ret = np.concatenate([[0.0], (adj.iloc[1:].to_numpy() / adj.iloc[:-1].to_numpy() - 1.0)])
        self.spy_retn = np.where(np.arange(n) == 0, np.nan, self.spy_ret)
        self.RETN_S = np.hstack([self.RETN, self.spy_retn[:, None]])       # ultima colonna = SPY
        tit = dc.elenco_titoli().set_index("simbolo")
        self.vendibile = np.array([bool(tit["vendibile_scoperto"].get(s, False)) for s in self.simboli])
        self.n = n
        # ribilanci: primo giorno di borsa di ogni mese da gennaio 2017
        mesi = pd.PeriodIndex(self.cal, freq="M").to_timestamp()
        primo = pd.Series(np.arange(n), index=self.cal).groupby(mesi).first()
        primo = primo[primo.index >= PRIMO_MESE]
        self.A = primo.to_numpy(int)
        self.mesi = list(primo.index)
        u = dc.universo_mensile(500)
        u = u[u["mese"] <= vault.FINE_SVILUPPO]
        self.univ = {m: np.array(sorted({self.col[s] for s in gr["simbolo"] if s in self.col}), dtype=int) for m, gr in u.groupby("mese")}
        # SPY a 24 mesi: stato di ribasso alla riga a (chiusura di a-1 contro 504 giorni di borsa prima)
        sa = self.spy_adj_full
        self.ribasso = []
        for a in self.A:
            d = self.cal[a]
            pos = int(sa.index.searchsorted(d, side="left")) - 1
            self.ribasso.append(bool(sa.iloc[pos] / sa.iloc[pos - SPY_RIBASSO] - 1.0 < 0))

    def ordinabile(self, r: int, cols: np.ndarray) -> np.ndarray:
        o = self.O[r, cols]
        return np.isfinite(o) & (o > 0) & np.isfinite(self.CF[r, cols])


# ------------------------------------------------------------------ selezioni (non dipendono dal dosaggio)
def selezioni(M: Mondo, tipo: str):
    """Per ogni mese (lunghi, corti) come indici di colonna. tipo: '12-1', '6-1', 'residui'."""
    out, eleg = [], []
    for k, (a, m) in enumerate(zip(M.A, M.mesi)):
        u = M.univ.get(m, np.array([], int))
        if tipo == "residui":
            sg = segnale_residui(M.RETN_S, M.N, a, u) if len(u) else np.array([])
        else:
            sg = segnale_momento(M.CN, a, FIN_6_1 if tipo == "6-1" else FIN_12_1)[u] if len(u) else np.array([])
        ok = np.isfinite(sg) & M.ordinabile(a, u) if len(u) else np.array([], bool)
        cols, sg = u[ok], sg[ok]
        eleg.append(cols)
        if len(cols) < 10:
            out.append((np.array([], int), np.array([], int)))
            continue
        L, S = gamba(sg, M.vendibile[cols], M.rango[cols])
        out.append((cols[L], cols[S]))
    return out, eleg


def pesi_grezzi(M: Mondo, sel) -> list:
    W = []
    for L, S in sel:
        w = np.zeros(M.N)
        if len(L):
            w[L] = 0.5 / len(L)
        if len(S):
            w[S] = -0.5 / len(S)
        W.append(w)
    return W


# ------------------------------------------------------------------ motore
def percorso(M: Mondo, W: list, quote: np.ndarray, costi: bool = True, prest: float = PREST) -> dict:
    """Guadagno giornaliero (righe tutte; zero prima del primo ribilancio) del portafoglio mensile con pesi quota*W.
    Giorno di ribilancio a: la parte che resta ha il rendimento chiusura/chiusura, la parte nuova apertura-chiusura, la parte che esce
    il buco apertura/chiusura di ieri; costi sul valore scambiato; prestito sul corto per ogni giorno tenuto."""
    n, K = M.n, len(M.A)
    g, cs, pr = np.zeros(n), np.zeros(n), np.zeros(n)
    wp = np.zeros(M.N)
    ordini = 0
    unit = LATO + SLIP
    for k in range(K):
        a = M.A[k]
        b = M.A[k + 1] if k + 1 < K else n
        w = quote[k] * W[k]
        stesso = (np.sign(w) == np.sign(wp)) & (w != 0)
        carr = np.where(stesso, np.sign(w) * np.minimum(np.abs(w), np.abs(wp)), 0.0)
        extra, usc = w - carr, wp - carr
        g[a] = carr @ M.RET[a] + extra @ M.ENT[a] + usc @ M.GAP[a]
        idx = np.flatnonzero(w)
        if b > a + 1 and len(idx):
            g[a + 1:b] = M.RET[a + 1:b][:, idx] @ w[idx]
        if costi:
            cs[a] = (np.abs(extra).sum() + np.abs(usc).sum()) * unit + SEC * (-extra[extra < 0].sum() + usc[usc > 0].sum())
            pr[a:b] = -w[w < 0].sum() * prest / GIORNI
            ordini += int((np.abs(extra) > 1e-12).sum() + (np.abs(usc) > 1e-12).sum())
        wp = w
    return {"g": g, "costo": cs, "prestito": pr, "ordini": ordini}


def quote_variante(M: Mondo, raw: np.ndarray, ribasso: bool) -> np.ndarray:
    a0 = M.A[0]
    q = np.array([quota_dosata(raw, a, a0) for a in M.A])
    if ribasso:
        q = q * np.where(np.array(M.ribasso), 0.5, 1.0)
    return q


def sharpe_np(v: np.ndarray) -> float:
    return float(v.mean() / v.std(ddof=1) * np.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


# ------------------------------------------------------------------ controllo a caso
def controllo_a_caso(M: Mondo, eleg: list, c: np.ndarray, n_caso: int, seme: int = SEME) -> np.ndarray:
    rng = np.random.default_rng(seme)
    a0 = M.A[0]
    sh = np.empty(n_caso)
    for q in range(n_caso):
        W = []
        for cols in eleg:
            w = np.zeros(M.N)
            if len(cols) >= 10:
                k = max(1, len(cols) // 10)
                p = rng.permutation(len(cols))
                L, S = cols[p[:k]], cols[p[k:2 * k]]
                S = S[M.vendibile[S]]
                if len(L):
                    w[L] = 0.5 / len(L)
                if len(S):
                    w[S] = -0.5 / len(S)
            W.append(w)
        raw = percorso(M, W, np.ones(len(W)), costi=False)["g"]
        s = percorso(M, W, quote_variante(M, raw, False))
        x = (s["g"] - s["costo"] - s["prestito"])[a0:]
        sh[q] = E.sharpe(pd.Series(x))                  # oltre i contanti: i contanti si tolgono dal conto, qui c'e' solo il guadagno
    return sh


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p10 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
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
    if not p10 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=10 {p10:.2f} sotto 0,80")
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
    anni3 = {int(y): {"variante": composto(xo[xo.index.year == y]), "spy": composto(so[so.index.year == y])} for y in (2018, 2020, 2022)}
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto10": p10, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"],
            "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_s, "soglia_sconto_N10": sconto, "sharpe_spy": msp["sharpe"],
            "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "anni_2018_2020_2022": anni3,
            "beta_spy": beta, "corr_spy": corr, "mix_20_80": {"sharpe": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"], "prob_battere_spy": p_mix},
            "motivi": motivi, "passa": not motivi}


def da_2018(x, c, spy_r) -> dict:
    s = lambda z: z[z.index >= "2018-01-01"]
    xs = s(x); a = xs - c.reindex(xs.index); b = s(spy_r) - c.reindex(s(spy_r).index)
    ma, mb = E.misure(a), E.misure(b)
    return {"giorni": len(xs), "sharpe_oltre": ma["sharpe"], "annuo_composto_oltre": ma["annuo_composto"], "spy_sharpe_oltre": mb["sharpe"]}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 92, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto10": _f(r["prob_sconto10"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N91": _f(r["prob_altri_N"]["N=91"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r.get("prob_battere_spy_con_sconto", float("nan"))),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("riferimento (non si giudica)" if nome == "V1" else ("passa esame" if r["passa"] else "non promettente"))
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True, n_caso: int = N_CASO):
    RIS.mkdir(exist_ok=True)
    M = Mondo()
    cal, n, a0 = M.cal, M.n, int(M.A[0])
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c_s = c_all.iloc[a0:]
    idx = cal[a0:]
    spy_s = pd.Series(M.spy_ret[a0:], index=idx)
    tipi = {"V1": ("12-1", False, False), "V2": ("12-1", True, False), "V3": ("12-1", True, True), "V4": ("residui", True, False), "V5": ("6-1", True, False)}
    cache, sim, quote, errori, info = {}, {}, {}, {}, {}
    for v, (tipo, dose, rib) in tipi.items():
        try:
            if tipo not in cache:
                sel, eleg = selezioni(M, tipo)
                W = pesi_grezzi(M, sel)
                raw = percorso(M, W, np.ones(len(W)), costi=False)["g"]
                cache[tipo] = (sel, eleg, W, raw)
            sel, eleg, W, raw = cache[tipo]
            q = quote_variante(M, raw, rib) if dose else np.ones(len(W))
            quote[v] = q
            s = percorso(M, W, q)
            s0 = percorso(M, W, q, prest=0.0)
            s3 = percorso(M, W, q, prest=0.03)
            sim[v] = {"x": pd.Series(c_s.to_numpy() + (s["g"] - s["costo"] - s["prestito"])[a0:], index=idx), "g": s["g"][a0:], "costo": s["costo"][a0:],
                      "prestito": s["prestito"][a0:], "ordini": s["ordini"],
                      "p0": pd.Series(c_s.to_numpy() + (s0["g"] - s0["costo"] - s0["prestito"])[a0:], index=idx),
                      "p3": pd.Series(c_s.to_numpy() + (s3["g"] - s3["costo"] - s3["prestito"])[a0:], index=idx)}
            nl = [len(L) for L, _ in sel]; ns = [len(S) for _, S in sel]
            info[v] = {"quota_media": float(q.mean()), "quota_max": float(q.max()), "quota_min": float(q.min()), "quota_media_da_2018": float(q[np.array([m.year >= 2018 for m in M.mesi])].mean()),
                       "lunghi_medio": float(np.mean(nl)), "corti_medio": float(np.mean(ns)), "scambi_al_mese": sim[v]["ordini"] / len(M.A),
                       "lordo_annuo": float(sim[v]["g"].mean() * GIORNI), "costo_annuo": float(sim[v]["costo"].mean() * GIORNI),
                       "prestito_annuo": float(sim[v]["prestito"].mean() * GIORNI), "mesi_senza_selezione": int(sum(1 for L, S in sel if len(L) == 0))}
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in tipi if v in sim]
    caso = None
    try:
        sh_caso = controllo_a_caso(M, cache["12-1"][1], c_s.to_numpy(), n_caso)
        caso = {"mediana": float(np.median(sh_caso)), "p5": float(np.percentile(sh_caso, 5)), "p95": float(np.percentile(sh_caso, 95)),
                "min": float(sh_caso.min()), "max": float(sh_caso.max()), "estrazioni": n_caso}
        pd.DataFrame({"sharpe_oltre_contanti": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v]["x"] - c_s), "giorni": len(c_s)} for v in fin]
    ris = {}
    for v in fin:
        try:
            ris[v] = valuta(v, sim[v]["x"], c_s, spy_s, tutti)
            ris[v]["controllo_sopra_p95"] = bool(caso and ris[v]["sharpe"] > caso["p95"])
            ris[v]["rango_nel_caso"] = float((sh_caso < ris[v]["sharpe"]).mean()) if caso else float("nan")
            ris[v]["da_2018"] = da_2018(sim[v]["x"], c_s, spy_s)
            ris[v]["prestito"] = {lab: {"sharpe": E.sharpe(sim[v][k] - c_s), "annuo_composto_oltre": E.misure(sim[v][k] - c_s)["annuo_composto"]}
                                  for lab, k in (("0%", "p0"), ("2% (regola)", "x"), ("3%", "p3"))}
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    cand = [v for v in ("V2", "V3", "V4", "V5") if v in ris]
    migliore = max(cand, key=lambda v: ris[v]["sharpe"]) if cand else None
    for v in cand:
        if v == migliore and not ris[v]["controllo_sopra_p95"]:
            ris[v]["motivi"].append(f"la migliore fra 2-5 ({v}) non supera il 95 percentile del controllo ({ris[v]['sharpe']:.2f} contro {caso['p95'] if caso else float('nan'):.2f})")
        ris[v]["passa"] = not ris[v]["motivi"]
    if "V1" in ris:
        ris["V1"]["passa"] = False
    ser = pd.DataFrame(index=idx)
    for v in fin:
        ser[f"conto_{v}"] = sim[v]["x"]; ser[f"oltre_contanti_{v}"] = sim[v]["x"] - c_s
    ser["SPY_tenuto_conto"] = spy_s; ser["SPY_tenuto_oltre_contanti"] = spy_s - c_s; ser["contanti"] = c_s
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    pd.DataFrame({v: quote[v] for v in quote}, index=M.mesi).to_csv(RIS / "quote_mensili.csv", index_label="mese")
    scrivi_controllo(M, cache, info, caso, errori)
    (RIS / "varianti.json").write_text(json.dumps({"migliore_2_5": migliore, "risultati": ris, "caso": caso, "info": info, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "costo_lato": LATO, "scarto": SLIP, "sec_vendite": SEC, "prestito": PREST, "sigma_bersaglio": SIGMA_BERSAGLIO,
               "finestra_vol": FIN_VOL, "quota_max": QUOTA_MAX, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            if caso is None:
                if registrare:
                    registra(riga_da(v, par, None, 0, errore=errori.get("V6", "?")))
                continue
            rg = {"giorni": len(c_s), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto10": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=91": float("nan")}, "prob_battere_spy": float("nan"),
                  "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; "
                    + "; ".join(f"{k} {ris[k]['sharpe']:.3f} rango {ris[k]['rango_nel_caso']:.3f}" for k in cand))
            if registrare:
                registra(riga_da(v, par, rg, 0, seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                note = "prestito: " + "; ".join(f"{k} Sharpe {p['sharpe']:.2f}" for k, p in ris[v]["prestito"].items())
                registra(riga_da(v, par, ris[v], sim[v]["ordini"], note=note))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p10 {rs['prob_sconto10']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris[next(iter(ris))]
        print(f"SPY: sharpe {r0['sharpe_spy']:.3f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    if caso:
        print(f"caso ({n_caso}): mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f}; migliore 2-5: {migliore}")
    print("errori", errori)


def scrivi_controllo(M, cache, info, caso, errori):
    righe = ["# Controllo dei dati (prova 92)", "",
             f"* Calendario: {M.cal[0].date()} - {M.cal[-1].date()} ({M.n} giorni); ultimo giorno <= 31/12/2024: {bool(M.cal[-1] <= vault.FINE_SVILUPPO)}.",
             f"* Ribilanci: {len(M.A)} (dal {M.cal[M.A[0]].date()} al {M.cal[M.A[-1]].date()}); simboli con prezzi: {M.N}; vendibili allo scoperto (oggi): {int(M.vendibile.sum())}.",
             f"* Mesi dell'universo: {len(M.univ)}; titoli validi per mese (12-1): medio {np.mean([len(e) for e in cache['12-1'][1]]):.0f}, minimo {min(len(e) for e in cache['12-1'][1])}.",
             "", "| variante | quota media / min / max | quota media dal 2018 | lunghi / corti medi | scambi al mese | lordo annuo | costo annuo | prestito annuo |", "|---|---|---|---|---|---|---|---|"]
    for v, d in info.items():
        righe.append(f"| {v} | {d['quota_media']:.2f} / {d['quota_min']:.2f} / {d['quota_max']:.2f} | {d['quota_media_da_2018']:.2f} | {d['lunghi_medio']:.0f} / {d['corti_medio']:.0f} | "
                     f"{d['scambi_al_mese']:.0f} | {d['lordo_annuo']*100:.1f}% | {d['costo_annuo']*100:.1f}% | {d['prestito_annuo']*100:.1f}% |")
    if caso:
        righe += ["", f"* Controllo a caso: {caso['estrazioni']} estrazioni, seme {SEME}."]
    if errori:
        righe += ["", f"* Errori: {errori}"]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


if __name__ == "__main__":
    poche = "--poche" in sys.argv
    principale(registrare=not ("--prova" in sys.argv or poche), n_caso=20 if poche else N_CASO)
