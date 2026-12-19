"""Prova 112: il compenso per fornire liquidita' quando la paura e' alta (rimbalzo fra azioni solo nei giorni di VIX alto).
Regole: REGOLE.md (committate in fbe0b9a). Letture scelte: in fondo a RISULTATI.md.

    python3 -m stock.ricerca.prova_112.prova            # 7 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_112.prova --prova    # come sopra senza registrare
    python3 -m stock.ricerca.prova_112.prova --poche    # solo per provare: 20 estrazioni del controllo, senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024 (stock/VAULT.md). Seme 112.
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

from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = dc.DATI
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
INIZIO = "2016-01-04"
SEME, N_CASO = 112, 200
COMM, SLIP_TOP, SLIP_ALTRE, SLIP_SPY, SEC = 0.0005, 0.0002, 0.0005, 0.0002, 0.0000206
PREST = 0.03
GIORNI = 252
N_SCONTO, N_ALTRI = 7, {"N=11": 11, "N=112": 112}
FINESTRA_VIX = 1000
MIN_POOL = 20
SCALA = "giorni di borsa (righe di SPY.csv); segnale alla chiusura di t, ordine all'apertura di t+1, rendimenti apertura su apertura"
VARIANTI = {
    "V1": dict(descr="VIX sopra p80, rimbalzo a 5 giorni, 10%, tenuta 5, lungo-corto", pct=80, k=5, H=5, F=0.2, frac=0.10, sempre=False, tipo="lc"),
    "V2": dict(descr="come V1 con il 5%", pct=80, k=5, H=5, F=0.2, frac=0.05, sempre=False, tipo="lc"),
    "V3": dict(descr="come V1 con segnale a 2 giorni e tenuta 2 (2 fette)", pct=80, k=2, H=2, F=0.5, frac=0.10, sempre=False, tipo="lc"),
    "V4": dict(descr="come V1 con soglia al percentile 90", pct=90, k=5, H=5, F=0.2, frac=0.10, sempre=False, tipo="lc"),
    "V5": dict(descr="come V1 sempre acceso (nessun filtro del VIX)", pct=80, k=5, H=5, F=0.2, frac=0.10, sempre=True, tipo="lc"),
    "V6": dict(descr="solo le lunghe della V1 coperte con SPY corto", pct=80, k=5, H=5, F=0.2, frac=0.10, sempre=False, tipo="hedge"),
    "V7": dict(descr="controllo a caso: stessi giorni accesi della V1, lunghe e corte a caso, 200 estrazioni, seme 112", pct=80, k=5, H=5, F=0.2,
               frac=0.10, sempre=False, tipo="caso"),
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "giorni_accesi",
           "operazioni", "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto",
           "prob_sconto7", "prob_N11", "prob_N112", "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi",
           "chiusure_forzate", "esito", "note"]


# ------------------------------------------------------------------ dati
class Mondo:
    """Pannello giornaliero 2016-2024: Open e Close aggiustati (Alpaca 'all'); ultima colonna = SPY (non nell'universo)."""

    def __init__(self, cal, O, Cn, inuniv, top100, corto, vix_stato_fn=None, c=None, simboli=None):
        self.cal = pd.DatetimeIndex(cal)
        self.n = len(self.cal)
        self.On, self.Cn = np.asarray(O, float), np.asarray(Cn, float)
        self.Cf = pd.DataFrame(self.Cn).ffill().to_numpy(float)
        self.Of = pd.DataFrame(self.On).ffill().to_numpy(float)
        self.Of = np.where(np.isfinite(self.Of), self.Of, self.Cf)
        self.inuniv, self.top100, self.corto = inuniv, top100, corto
        self.ns = self.Cn.shape[1]
        self.spy = self.ns - 1
        self.c = np.zeros(self.n) if c is None else np.asarray(c, float)
        self.simboli = simboli
        self.gap = np.r_[1, np.diff(self.cal.values).astype("timedelta64[D]").astype(int)]

    @classmethod
    def carica(cls):
        spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(spy)
        spy = vault.taglia(spy)
        spy_all = spy
        spy = spy[spy.index >= INIZIO]
        cal = spy.index
        g = pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", usecols=["simbolo", "ora", "Open", "Close"], dtype={"simbolo": str},
                        keep_default_na=False, parse_dates=["ora"])
        g = vault.taglia(g.set_index("ora")).reset_index()
        Cc = g.pivot(index="ora", columns="simbolo", values="Close").reindex(cal)
        O = g.pivot(index="ora", columns="simbolo", values="Open").reindex(cal, columns=Cc.columns)
        adj = spy["Adj Close"]
        Cc = Cc.copy(); O = O.copy()
        Cc["__SPY__"] = adj
        O["__SPY__"] = spy["Open"] * adj / spy["Close"]
        vault.controlla_serie(Cc)
        u = dc.universo_mensile(500, 5.0)                      # ordine = valore scambiato decrescente nel mese
        u = u[u["simbolo"].isin(Cc.columns)]
        simboli = list(Cc.columns)
        col = {s: i for i, s in enumerate(simboli)}
        mese_giorno = cal.to_period("M").to_timestamp()
        inuniv = np.zeros((len(cal), len(simboli)), bool)
        top100 = np.zeros_like(inuniv)
        for m, gm in u.groupby("mese", sort=False):
            righe = np.flatnonzero(mese_giorno == m)
            if not len(righe):
                continue
            ix = np.array([col[s] for s in gm["simbolo"]])
            inuniv[np.ix_(righe, ix)] = True
            top100[np.ix_(righe, ix[:100])] = True
        t = pd.read_csv(DATI / "titoli_alpaca.csv", dtype={"simbolo": str}, keep_default_na=False)
        sc = dict(zip(t["simbolo"], t["vendibile_scoperto"].astype(str).str.lower() == "true"))
        corto = np.array([bool(sc.get(s, False)) for s in simboli])
        corto[-1] = False
        vix = pd.read_csv(DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"].astype(float)
        vault.controlla_serie(vix)
        vix = vault.taglia(vix)
        m = cls(cal, O.to_numpy(float), Cc.to_numpy(float), inuniv, top100, corto, c=contanti_giornalieri(cal).to_numpy(float), simboli=simboli)
        m.vix = vix
        m.spy_adj = spy_all["Adj Close"]
        return m


def stato_vix(vix: pd.Series, cal, pct: float) -> np.ndarray:
    """Acceso se VIX(t) > percentile pct dei 1.000 giorni di VIX PRIMA di t (t escluso). Su giorni di borsa di `cal`."""
    soglia = vix.shift(1).rolling(FINESTRA_VIX).quantile(pct / 100.0)
    st = (vix > soglia) & soglia.notna()
    return st.reindex(cal).fillna(False).to_numpy(bool)


# ------------------------------------------------------------------ segnali
def piscine(M: Mondo, k: int, lit: np.ndarray) -> dict:
    """Per ogni giorno acceso t: pool delle lunghe (universo del mese dell'ordine, R valido, apertura di t+1 presente) e delle corte (prestabili)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        R = np.full_like(M.Cn, np.nan)
        R[k:] = M.Cn[k:] / M.Cn[:-k] - 1.0
    R[~np.isfinite(R)] = np.nan
    p = {}
    for t in range(k, M.n - 1):
        if not lit[t]:
            continue
        ok = M.inuniv[t + 1] & np.isfinite(R[t]) & np.isfinite(M.On[t + 1])
        ok[M.spy] = False
        L = np.flatnonzero(ok)
        if len(L) < MIN_POOL:
            continue
        S = L[M.corto[L]]
        p[t] = (L, R[t, L], S, R[t, S])
    return p


def scegli(p: dict, frac: float, hedge: bool = False, rng=None) -> dict:
    """Il 10% (frac) con R piu' basso (lunghe) e, fra le prestabili, lo stesso numero con R piu' alto (corte). rng: scelta a caso."""
    sel = {}
    vuoto = np.array([], int)
    for t, (L, RL, S, RS) in p.items():
        q = max(1, int(round(frac * len(L))))
        qs = min(q, len(S))
        if rng is None:
            l = L[np.argsort(RL, kind="stable")[:q]]
            s = vuoto if hedge else S[np.argsort(-RS, kind="stable")[:qs]]
        else:
            l = rng.choice(L, q, replace=False)
            s = vuoto if hedge else (rng.choice(S, qs, replace=False) if qs else vuoto)
        sel[t] = (l, s)
    return sel


# ------------------------------------------------------------------ il conto
class Fetta:
    __slots__ = ("L", "S", "shL", "shS", "hsh", "entry", "exit", "gross", "cost", "prest", "nozionale")


def _margine(M, f, Cd):
    pS = Cd[f.S]
    vS = f.shS * pS
    req = np.where(pS < 5.0, np.maximum(2.5 * f.shS, vS), np.maximum(5.0 * f.shS, 0.30 * vS)).sum()
    req += 0.25 * (f.shL * Cd[f.L]).sum()
    if f.hsh:
        v = f.hsh * Cd[M.spy]
        req += max(5.0 * f.hsh, 0.30 * v) if Cd[M.spy] >= 5 else max(2.5 * f.hsh, v)
    return req


def _costo(M, f, prezzi, d, mult, entrata):
    """Costo di una fetta ai prezzi dati: commissione + scarto (raddoppiato nei giorni accesi) + tassa sulle vendite."""
    cs = 0.0
    sl = np.where(M.top100[d, f.L], SLIP_TOP, SLIP_ALTRE) * mult
    vl = f.shL * prezzi[f.L]
    cs += (vl * (COMM + sl + (0.0 if entrata else SEC))).sum()
    if len(f.S):
        ss = np.where(M.top100[d, f.S], SLIP_TOP, SLIP_ALTRE) * mult
        vs = f.shS * prezzi[f.S]
        cs += (vs * (COMM + ss + (SEC if entrata else 0.0))).sum()
    if f.hsh:
        v = f.hsh * prezzi[M.spy]
        cs += v * (COMM + SLIP_SPY * mult + (SEC if entrata else 0.0))
    return cs


def simula(M: Mondo, sel: dict, H: int, F: float, doppio: np.ndarray, prest: float = PREST, hedge: bool = False, costi: bool = True) -> dict:
    n, O, Cf, c, sp = M.n, M.Of, M.Cf, M.c, M.spy
    x = np.zeros(n); E_ = 1.0
    fette: list[Fetta] = []
    forzate, ultimo_forzato = [], -10
    lev = np.zeros(n)
    stat = {"ops": 0, "lordo_bp": [], "costo_bp": [], "mosse_estreme": []}
    chiuse_per = []
    vuoto = np.array([], int)

    def chiudi(f, d, g_extra=0.0):
        nz = f.nozionale
        stat["lordo_bp"].append(f.gross / nz * 1e4)
        stat["costo_bp"].append((f.cost + f.prest) / nz * 1e4)

    for d in range(n):
        Ep = E_
        if Ep <= 0:
            continue
        mult = 2.0 if doppio[d] else 1.0
        pnl = cost = pre = 0.0
        if d > 0:
            for f in fette:                                               # prestito dei corti tenuti dalla chiusura di d-1
                v = (f.shS * Cf[d - 1, f.S]).sum() + f.hsh * Cf[d - 1, sp]
                pr = v * prest * M.gap[d] / 365.0
                pre += pr; f.prest += pr
            rimaste = []
            for f in fette:                                               # uscite all'apertura di d
                if f.exit == d:
                    g = (f.shL * (O[d, f.L] - Cf[d - 1, f.L])).sum() - (f.shS * (O[d, f.S] - Cf[d - 1, f.S])).sum() - f.hsh * (O[d, sp] - Cf[d - 1, sp])
                    cc = _costo(M, f, O[d], d, mult, False)
                    pnl += g; f.gross += g; cost += cc; f.cost += cc
                    chiudi(f, d)
                else:
                    rimaste.append(f)
            fette = rimaste
        t = d - 1
        if t in sel and t > ultimo_forzato:                               # ordine all'apertura di t+1 = d
            l, s = sel[t]
            f = Fetta()
            f.L, f.S = l, s
            nz_l = Ep * F
            f.shL = nz_l / len(l) / O[d, l]
            f.shS = (nz_l / len(s) / O[d, s]) if len(s) else np.array([])
            f.hsh = nz_l / O[d, sp] if hedge else 0.0
            f.entry, f.exit, f.gross, f.cost, f.prest = d, d + H, 0.0, 0.0, 0.0
            f.nozionale = nz_l * (2.0 if (len(s) or hedge) else 1.0)
            cc = _costo(M, f, O[d], d, mult, True)
            cost += cc; f.cost += cc
            stat["ops"] += len(l) + len(s) + (1 if hedge else 0)
            fette.append(f)
        for f in fette:                                                   # guadagno del giorno fino alla chiusura
            if f.entry == d:
                g = (f.shL * (Cf[d, f.L] - O[d, f.L])).sum() - (f.shS * (Cf[d, f.S] - O[d, f.S])).sum() - f.hsh * (Cf[d, sp] - O[d, sp])
            else:
                g = (f.shL * (Cf[d, f.L] - Cf[d - 1, f.L])).sum() - (f.shS * (Cf[d, f.S] - Cf[d - 1, f.S])).sum() - f.hsh * (Cf[d, sp] - Cf[d - 1, sp])
                for idx, sh in ((f.L, f.shL), (f.S, f.shS)):
                    if len(idx):
                        mv = np.abs(Cf[d, idx] / Cf[d - 1, idx] - 1.0)
                        for j in np.flatnonzero(mv > 1.0):
                            stat["mosse_estreme"].append((int(d), int(idx[j]), float(mv[j])))
            pnl += g; f.gross += g
        if not costi:
            cost = pre = 0.0
        E_ = Ep + pnl - cost - pre + Ep * c[d]
        gross_val = sum((f.shL * Cf[d, f.L]).sum() + (f.shS * Cf[d, f.S]).sum() + f.hsh * Cf[d, sp] for f in fette)
        lev[d] = gross_val / E_ if E_ > 0 else 0.0
        if E_ > 0 and fette:                                              # margine e chiusura forzata alla chiusura del giorno
            req = sum(_margine(M, f, Cf[d]) for f in fette)
            if E_ < req:
                cc = sum(_costo(M, f, Cf[d], d, mult, False) for f in fette) if costi else 0.0
                for f in fette:
                    c1 = _costo(M, f, Cf[d], d, mult, False) if costi else 0.0
                    f.cost += c1
                    chiudi(f, d)
                E_ -= cc
                forzate.append(d); ultimo_forzato = d; fette = []
        E_ = max(E_, 0.0)
        x[d] = E_ / Ep - 1.0
    return {"x": x, "forzate": forzate, "leva": lev, "ops": stat["ops"], "lordo_bp": float(np.mean(stat["lordo_bp"])) if stat["lordo_bp"] else float("nan"),
            "costo_bp": float(np.mean(stat["costo_bp"])) if stat["costo_bp"] else float("nan"), "mosse_estreme": stat["mosse_estreme"],
            "equity_finale": E_, "n_fette": len(stat["lordo_bp"])}


# ------------------------------------------------------------------ esame
def sharpe_np(v) -> float:
    v = np.asarray(v, float)
    return float(v.mean() / v.std(ddof=1) * np.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


def composto(x) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def valuta(nome, x, c, spy_r, tutti) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p7 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    sconto = C.soglia_sharpe(sr_prove, N_SCONTO)
    p_spy_s = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"] + sconto)
    neg = ex["esame"]["anni_non_positivi"]
    xo = x - c.reindex(x.index)
    so = (spy_r - c.reindex(spy_r.index)).reindex(xo.index)
    beta = float(np.cov(xo, so)[0, 1] / np.var(so, ddof=1)) if xo.std() > 0 else float("nan")
    anni = {int(y): {"variante": composto(xo[xo.index.year == y]), "spy": composto(so[so.index.year == y])} for y in (2016, 2018, 2020, 2022)}
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p7 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=7 {p7:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f}; con sconto {p_spy_s:.2f})")
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float((1 + x).prod() ** (GIORNI / len(x)) - 1),
            "annuo_composto_oltre": m["annuo_composto"], "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto7": p7, "prob_altri_N": altri, "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_s,
            "sharpe_spy": msp["sharpe"], "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "per_anno_somma": ex["per_anno"], "anni_non_positivi": neg, "anni_2016_2018_2020_2022": anni, "beta_spy": beta, "motivi": motivi}


# ------------------------------------------------------------------ registro
def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    try:
        cm = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        cm = "?"
    return f"{cm} (regole fbe0b9a; codice della prova non committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True, n_caso: int = N_CASO):
    RIS.mkdir(exist_ok=True)
    M = Mondo.carica()
    cal = M.cal
    c_s = pd.Series(M.c, index=cal)
    vault.controlla_serie(c_s)
    spy_r = M.spy_adj.pct_change().reindex(cal)
    errori, sim, sel_v, lit_v, pool_v = {}, {}, {}, {}, {}
    stati = {80: stato_vix(M.vix, cal, 80), 90: stato_vix(M.vix, cal, 90)}
    doppio_reale = np.r_[False, stati[80][:-1]]                          # stato noto al momento dell'ordine (chiusura precedente), soglia p80
    tutti_giorni = np.ones(M.n, bool)
    pool_cache = {}
    quota_persi = {}
    for v, par in VARIANTI.items():
        try:
            if par["tipo"] == "caso":
                continue
            lit = tutti_giorni if par["sempre"] else stati[par["pct"]]
            chiave = (par["k"], par["sempre"], par["pct"])
            if chiave not in pool_cache:
                pool_cache[chiave] = piscine(M, par["k"], lit)
            p = pool_cache[chiave]
            sel = scegli(p, par["frac"], hedge=par["tipo"] == "hedge")
            pool_v[v], sel_v[v], lit_v[v] = p, sel, lit
            sim[v] = simula(M, sel, par["H"], par["F"], doppio_reale, hedge=par["tipo"] == "hedge")
            if v == "V1":
                sim["V1_p20"] = simula(M, sel, par["H"], par["F"], doppio_reale, prest=0.20)
                sim["V1_lordo"] = simula(M, sel, par["H"], par["F"], doppio_reale, costi=False)
                sim["V5_doppio_sempre"] = None
                quota_persi = {"quota_corte_non_prestabili": float(np.mean([1 - len(S) / len(L) for (L, _a, S, _b) in p.values()]))}
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # V5 con costi doppi sempre (accanto, non e' una variante)
    try:
        if "V5" in sel_v:
            sim["V5_doppio_sempre"] = simula(M, sel_v["V5"], 5, 0.2, np.ones(M.n, bool))
        else:
            sim.pop("V5_doppio_sempre", None)
    except Exception as e:
        errori["V5_doppio"] = repr(e); sim.pop("V5_doppio_sempre", None)
    ser = lambda k: pd.Series(sim[k]["x"], index=cal)
    # controllo a caso V7
    caso = None
    try:
        rng = np.random.default_rng(SEME)
        sh = np.empty(n_caso)
        for q in range(n_caso):
            sq = simula(M, scegli(pool_v["V1"], 0.10, rng=rng), 5, 0.2, doppio_reale)
            sh[q] = E.sharpe(pd.Series(sq["x"] - M.c))
        s1 = E.sharpe(ser("V1") - c_s)
        caso = {"mediana": float(np.median(sh)), "p5": float(np.percentile(sh, 5)), "p95": float(np.percentile(sh, 95)), "min": float(sh.min()),
                "max": float(sh.max()), "sharpe_V1": s1, "rango_V1": float((sh < s1).mean()), "estrazioni": n_caso}
        pd.DataFrame({"sharpe_oltre_contanti": sh}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V7"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in ("V1", "V2", "V3", "V4", "V5", "V6") if v in sim]
    # controllo obbligatorio dei rendimenti giornalieri
    ctrl = {}
    for v in fin:
        s = sim[v]
        x = s["x"]
        ctrl[v] = {"max_giornaliero": float(x.max()), "data_max": str(cal[int(x.argmax())].date()), "min_giornaliero": float(x.min()),
                   "data_min": str(cal[int(x.argmin())].date()), "leva_max": float(s["leva"].max()), "data_leva": str(cal[int(s["leva"].argmax())].date()),
                   "chiusure_forzate": [str(cal[d].date()) for d in s["forzate"]], "mosse_estreme_oltre_100pc": len(s["mosse_estreme"]),
                   "equity_finale": s["equity_finale"], "giorni_conto_zero": int((np.cumprod(1 + x) <= 0).sum())}
    tutti = [{"sharpe": E.sharpe(ser(v) - c_s), "giorni": len(c_s)} for v in fin]
    ris = {}
    for v in fin:
        try:
            ris[v] = valuta(v, ser(v), c_s, spy_r, tutti)
            ris[v]["chiusure_forzate"] = len(sim[v]["forzate"])
            ris[v]["lordo_bp"], ris[v]["costo_bp"] = sim[v]["lordo_bp"], sim[v]["costo_bp"]
            ris[v]["posizioni"] = sim[v]["ops"]
            ris[v]["giorni_accesi"] = int(lit_v[v][pd.Series(cal).dt.year.between(2016, 2024).to_numpy()].sum())
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # regole di bocciatura aggiuntive
    for v, r in ris.items():
        if v not in ("V5",):
            if v != "V5" and not VARIANTI[v]["sempre"] and r["giorni_accesi"] < 120:
                r["motivi"].append(f"meno di 120 giorni accesi ({r['giorni_accesi']}): non misurabile")
        f5 = 0
        fz = sim[v]["forzate"]
        for i, d in enumerate(fz):
            f5 = max(f5, sum(1 for e in fz if 0 <= (cal[e] - cal[d]).days <= 5 * 365))
        if f5 > 1:
            r["motivi"].append(f"{f5} chiusure forzate in cinque anni")
        if np.isfinite(r["lordo_bp"]) and r["lordo_bp"] < r["costo_bp"]:
            r["motivi"].append(f"guadagno lordo per posizione {r['lordo_bp']:.1f} bp sotto i costi {r['costo_bp']:.1f} bp")
        if caso and r["sharpe"] <= caso["p95"]:
            r["motivi"].append(f"non sopra il 95 percentile del controllo a caso ({r['sharpe']:.2f} contro {caso['p95']:.2f})")
        r["controllo_sopra_p95"] = bool(caso and r["sharpe"] > caso["p95"])
    if "V1" in ris and "V5" in ris and not ris["V1"]["sharpe"] > ris["V5"]["sharpe"]:
        ris["V1"]["motivi"].append(f"V1 non meglio della V5 ({ris['V1']['sharpe']:.2f} contro {ris['V5']['sharpe']:.2f})")
    for r in ris.values():
        r["passa"] = not r["motivi"]
    # anni con giorni accesi
    anni_accesi = {v: {int(y): int(((lit_v[v]) & (cal.year == y)).sum()) for y in range(2016, 2025)} for v in fin}
    # sensibilita' prestito e lordo per V1
    sens = {}
    if "V1_p20" in sim:
        for k, lab in (("V1", "3%"), ("V1_p20", "20%"), ("V1_lordo", "senza costi")):
            sens[lab] = E.sharpe(ser(k) - c_s)
    sens["V5_costi_doppi_sempre"] = E.sharpe(ser("V5_doppio_sempre") - c_s) if "V5_doppio_sempre" in sim and sim.get("V5_doppio_sempre") else float("nan")
    out = pd.DataFrame(index=cal)
    for v in fin:
        out[f"conto_{v}"] = ser(v); out[f"oltre_contanti_{v}"] = ser(v) - c_s
    out["SPY_tenuto_conto"] = spy_r; out["SPY_tenuto_oltre_contanti"] = spy_r - c_s; out["contanti"] = c_s
    out["stato_acceso_p80"] = stati[80]; out["stato_acceso_p90"] = stati[90]
    vault.controlla_serie(out)
    out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "controllo_rendimenti": ctrl, "anni_accesi": anni_accesi, "sensibilita": sens,
                                                   "quota_persi": quota_persi, "errori": errori}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v, par in VARIANTI.items():
        pj = {k: val for k, val in par.items()} | {"costi": [COMM, SLIP_TOP, SLIP_ALTRE, SLIP_SPY, SEC], "prestito": PREST, "N_sconto": N_SCONTO, "seme": SEME}
        base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 112, "variante": v, "parametri": json.dumps(pj, ensure_ascii=False),
                "impronta_parametri": impronta(pj), "scala_di_tempo": SCALA, "commit": commit(), "seme": SEME}
        if v == "V7":
            if caso is None:
                riga = {**base, "esito": "FALLITA", "note": errori.get("V7", "?")[:300]}
            else:
                riga = {**base, "giorni": len(cal), "sharpe_oltre_contanti": _f(caso["mediana"]), "esito": "controllo (non si giudica)",
                        "note": f"Sharpe mediano di {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; V1 {caso['sharpe_V1']:.3f} rango {caso['rango_V1']:.3f}"}
        elif v in ris:
            r = ris[v]
            riga = {**base, "giorni": r["giorni"], "giorni_accesi": r["giorni_accesi"], "operazioni": r["posizioni"], "sharpe_oltre_contanti": _f(r["sharpe"]),
                    "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]), "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]),
                    "t_robusto": _f(r["t_robusto"]), "prob_sconto7": _f(r["prob_sconto7"]), "prob_N11": _f(r["prob_altri_N"]["N=11"]), "prob_N112": _f(r["prob_altri_N"]["N=112"]),
                    "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r["prob_battere_spy_con_sconto"]),
                    "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])), "chiusure_forzate": r["chiusure_forzate"],
                    "esito": "promettente" if r["passa"] else "non promettente", "note": "; ".join(r["motivi"])}
        else:
            riga = {**base, "esito": "FALLITA", "note": errori.get(v, "?")[:300]}
        if registrare:
            registra(riga)
    for v, r in ris.items():
        print(f"{v}: sharpe {r['sharpe']:.2f} t {r['t_robusto']:.2f} p7 {r['prob_sconto7']:.2f} spy {r['prob_battere_spy']:.2f} neg {r['anni_non_positivi']} "
              f"acc {r['giorni_accesi']} forz {r['chiusure_forzate']} {'PROMETTENTE' if r['passa'] else 'no'}")
    if ris:
        print(f"SPY: sharpe {ris[fin[0]]['sharpe_spy']:.2f}")
    if caso:
        print(f"caso: mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} rango V1 {caso['rango_V1']:.2f}")
    print("controllo V1:", {k: ctrl['V1'][k] for k in ('max_giornaliero', 'min_giornaliero', 'leva_max')} if 'V1' in ctrl else None)
    print("errori", {k: v[:150] for k, v in errori.items()})


if __name__ == "__main__":
    a = sys.argv[1:]
    principale(registrare="--prova" not in a and "--poche" not in a, n_caso=20 if "--poche" in a else N_CASO)
