"""Prova 99: classi gemelle dello stesso titolo, il rapporto dei prezzi torna alla sua media. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_099.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_099.prova --prova    # come sopra senza registrare
    python3 -m stock.ricerca.prova_099.prova --poche    # solo per provare: 20 estrazioni del placebo, senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024 (stock/VAULT.md). Seme 7 (placebo).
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
COMMIT_REGOLE = "(da REGOLE.md del 18/12/2026)"
INIZIO = "2016-01-04"
COPPIE = [("GOOG", "GOOGL"), ("FOX", "FOXA"), ("NWS", "NWSA"), ("UA", "UAA"), ("BF.A", "BF.B"), ("LEN", "LEN.B"), ("DISCA", "DISCK"),
          ("LBTYA", "LBTYK"), ("VIA", "VIAB"), ("HEI", "HEI.A"), ("Z", "ZG"), ("CWEN", "CWEN.A"), ("RDS.A", "RDS.B")]
LATO, SLIP, SEC, PREST = 0.0001, 0.0002, 0.0000206, 0.02
PESO = 0.20
MAX_COPPIE = 5
TENUTA_MAX = 10
USCITA = 0.5
SALTO = math.log(1.15)
MIN_GIORNI, MIN_VOLUME, FIN_VOLUME = 200, 200_000, 60
SOGLIA_DIFF = 0.01
GIORNI = 252
SEME, N_CASO = 7, 1000
N_COPPIE_CASO, TENTATIVI = 13, 50
N_SCONTO, N_ALTRI = 7, {"N=6": 6, "N=98": 98}
SCALA = "giorni di borsa (righe di SPY.csv); segnale alla chiusura di t, entrata all'apertura di t+1, uscita alla chiusura; conto su 252 giorni"
VARIANTI = {"V1": dict(Z=2.0, W=60, modo="0.5", d="Z=2, finestra 60, uscita a |z|<=0,5"),
            "V2": dict(Z=1.5, W=60, modo="0.5", d="Z=1,5, come la 1"),
            "V3": dict(Z=2.5, W=60, modo="0.5", d="Z=2,5, come la 1"),
            "V4": dict(Z=2.0, W=120, modo="0.5", d="Z=2, finestra 120"),
            "V5": dict(Z=2.0, W=60, modo="zero", d="Z=2, uscita solo a z=0 (o 10 giorni)"),
            "V6": dict(Z=2.0, W=60, modo="0.5", d="placebo: 13 coppie di societa' diverse, stesso SIC3, prezzo simile, regola della 1, 1000 estrazioni, seme 7")}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto7", "prob_N6", "prob_N98",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def _leggi(simbolo: str, tipo: str):
    f = DATI / f"alpaca_{simbolo}_1Day_2015-01-01_2024-12-31_{tipo}.csv.gz"
    if not f.exists():
        return None
    d = pd.read_csv(f)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    d = vault.taglia(d.set_index("ora"))
    return d[~d.index.duplicated()]


def calendario():
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(spy)
    spy = vault.taglia(spy)
    return spy[spy.index >= INIZIO]


class Coppia:
    """Una coppia di classi: prezzi sul calendario di SPY, rapporto usato, segnale z, idoneita' del mese, fine della coppia."""

    def __init__(self, a: str, b: str, cal: pd.DatetimeIndex, vendibile: dict):
        self.a, self.b, self.n = a, b, len(cal)
        ra, rb, aa, ab = _leggi(a, "raw"), _leggi(b, "raw"), _leggi(a, "all"), _leggi(b, "all")
        self.nota_bf = False
        if aa is None:                                     # BF.A: fattore di aggiustamento di BF.B (stesso frazionamento e dividendo)
            f = (ab["Close"] / rb["Close"]).reindex(ra.index).ffill().bfill()
            aa = ra[["Open", "Close"]].mul(f, axis=0)
            self.nota_bf = True
        g = lambda d, c: d[c].reindex(cal).to_numpy(float)
        self.rawA, self.rawB = g(ra, "Close"), g(rb, "Close")
        self.cA, self.cB = g(aa, "Close"), g(ab, "Close")
        fa, fb = g(aa, "Close") / g(ra, "Close"), g(ab, "Close") / g(rb, "Close")
        self.oA, self.oB = g(ra, "Open") * fa, g(rb, "Open") * fb
        self.volA, self.volB = g(ra, "Volume"), g(rb, "Volume")
        self.vend = (bool(vendibile.get(a, False)), bool(vendibile.get(b, False)))
        ok = np.isfinite(self.rawA) & np.isfinite(self.rawB) & np.isfinite(self.cA) & np.isfinite(self.cB)
        with np.errstate(divide="ignore", invalid="ignore"):
            xr = np.where(ok, np.log(self.rawA / self.rawB), np.nan)
            xa = np.where(ok, np.log(self.cA / self.cB), np.nan)
        diff = xa - xr
        self.scarto = float(np.nanmax(diff) - np.nanmin(diff)) if ok.any() else float("nan")
        self.usa_aggiustato = bool((not self.nota_bf) and self.scarto > SOGLIA_DIFF)
        self.x = xa if self.usa_aggiustato else xr
        self.ok = ok
        self.imposta_salto_e_idoneita(cal)

    def imposta_salto_e_idoneita(self, cal):
        v = np.flatnonzero(self.ok)
        self.fine = int(v[-1]) if len(v) else -1
        self.salto = None
        if len(v) > 1:
            dx = np.abs(np.diff(self.x[v]))
            j = np.flatnonzero(dx > SALTO)
            if len(j):
                self.salto = int(v[j[0] + 1])
                self.fine = min(self.fine, self.salto - 1)
        self.idoneo = idoneita(cal, self.rawA, self.rawB, self.volA, self.volB)

    def z(self, W: int) -> np.ndarray:
        return zscore(self.x, W)


def zscore(x: np.ndarray, W: int) -> np.ndarray:
    """z_t = (x_t - media delle W righe t-W..t-1) / deviazione standard (ddof 1) delle stesse; NaN se manca una riga o la deviazione e' 0."""
    n = len(x)
    z = np.full(n, np.nan)
    if n <= W:
        return z
    fin = np.lib.stride_tricks.sliding_window_view(x, W)[:-1]           # fin[k] = x[k..k+W-1] -> per t = k+W
    m = fin.mean(axis=1)
    s = fin.std(axis=1, ddof=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        zz = (x[W:] - m) / s
    zz[~np.isfinite(zz)] = np.nan
    z[W:] = zz
    return z


def idoneita(cal, pa, pb, va, vb) -> np.ndarray:
    """Per ogni giorno: la coppia e' idonea nel suo mese (dati fino all'ultimo giorno prima del mese): 200 giorni di prezzi e volume mediano 60 giorni > 200.000."""
    n = len(cal)
    mese = pd.PeriodIndex(cal, freq="M")
    out = np.zeros(n, bool)
    ca, cb = np.cumsum(np.isfinite(pa)), np.cumsum(np.isfinite(pb))
    starts = np.flatnonzero(np.r_[True, mese[1:] != mese[:-1]])
    fine = np.r_[starts[1:], n]
    for s, e in zip(starts, fine):
        if s < FIN_VOLUME or ca[s - 1] < MIN_GIORNI or cb[s - 1] < MIN_GIORNI:
            continue
        wa, wb = va[s - FIN_VOLUME:s], vb[s - FIN_VOLUME:s]
        if np.isfinite(wa).all() and np.isfinite(wb).all() and np.median(wa) > MIN_VOLUME and np.median(wb) > MIN_VOLUME:
            out[s:e] = True
    return out


# ------------------------------------------------------------------ operazioni di una coppia
def operazioni(z, ok, fine, idoneo, oA, oB, cA, cB, vend, Z, modo, nome="") -> list:
    """Operazioni di una coppia: (entrata, uscita, verso, |z|, coppia). verso +1: z>0 -> corto A, lungo B."""
    n = len(z)
    az = np.abs(z)
    segnale = np.flatnonzero((az >= Z) & np.isfinite(az))
    ops, cur = [], 0
    k = np.searchsorted(segnale, 0)
    while True:
        k = np.searchsorted(segnale, cur)
        if k >= len(segnale):
            break
        t = int(segnale[k])
        e0 = t + 1
        if e0 > fine or e0 >= n or not idoneo[e0] or t > fine:
            cur = t + 1
            continue
        verso = 1 if z[t] > 0 else -1
        corto_ok = vend[0] if verso > 0 else vend[1]
        if not corto_ok or not (np.isfinite(oA[e0]) and np.isfinite(oB[e0]) and oA[e0] > 0 and oB[e0] > 0 and ok[e0]):
            cur = t + 1
            continue
        ultimo = min(t + TENUTA_MAX, fine)
        e1 = ultimo
        for d in range(e0, ultimo + 1):
            if not ok[d]:
                e1 = d - 1
                break
            zd = z[d]
            if modo == "0.5" and np.isfinite(zd) and abs(zd) <= USCITA:
                e1 = d
                break
            if modo == "zero" and np.isfinite(zd) and ((verso > 0 and zd <= 0) or (verso < 0 and zd >= 0)):
                e1 = d
                break
        if e1 < e0:
            cur = t + 1
            continue
        ops.append((e0, e1, verso, float(az[t]), nome))
        cur = e1
    return ops


def applica_tetto(ops: list) -> tuple[list, int]:
    """Al massimo MAX_COPPIE coppie aperte insieme: si tengono le prime per entrata (a parita' |z| piu' grande); le altre si contano come tolte."""
    if not ops:
        return [], 0
    n = max(o[1] for o in ops) + 2
    aperte = np.zeros(n, int)
    tenute, tolte = [], 0
    for o in sorted(ops, key=lambda o: (o[0], -o[3], o[4])):
        if aperte[o[0]:o[1] + 1].max() < MAX_COPPIE:
            aperte[o[0]:o[1] + 1] += 1
            tenute.append(o)
        else:
            tolte += 1
    return tenute, tolte


def serie(ops_per_coppia: dict, prezzi: dict, n: int, slip=SLIP, prest=PREST) -> dict:
    """Costruisce guadagno lordo, costi e prestito di ogni giorno (frazioni del conto) dalle operazioni.
    prezzi[nome] = (oA, oB, cA, cB). Entrata all'apertura (rende C/O-1), poi C/C; costi all'entrata e all'uscita."""
    g, costo, pres = np.zeros(n), np.zeros(n), np.zeros(n)
    righe = []
    for nome, ops in ops_per_coppia.items():
        oA, oB, cA, cB = prezzi[nome]
        for (e0, e1, verso, az, _n) in ops:
            lordo = 0.0
            for d in range(e0, e1 + 1):
                if d == e0:
                    ra, rb = cA[d] / oA[d] - 1, cB[d] / oB[d] - 1
                else:
                    ra = cA[d] / cA[d - 1] - 1 if np.isfinite(cA[d - 1]) else 0.0
                    rb = cB[d] / cB[d - 1] - 1 if np.isfinite(cB[d - 1]) else 0.0
                r = PESO * (rb - ra) * verso              # verso +1: corto A, lungo B
                r = r if np.isfinite(r) else 0.0
                g[d] += r
                lordo += r
                pres[d] += PESO * prest / GIORNI
            c_lato = PESO * 2 * (LATO + slip) + PESO * SEC
            costo[e0] += c_lato
            costo[e1] += c_lato
            righe.append({"coppia": nome, "entrata": e0, "uscita": e1, "giorni": e1 - e0 + 1, "verso": verso, "az": az, "lordo": lordo,
                          "costo": 2 * c_lato + (e1 - e0 + 1) * PESO * prest / GIORNI})
    return {"g": g, "costo": costo, "prestito": pres, "righe": righe}


def conto_netto(s: dict) -> np.ndarray:
    return s["g"] - s["costo"] - s["prestito"]


# ------------------------------------------------------------------ esame
def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def valuta(nome, netto: pd.Series, c: pd.Series, spy_r: pd.Series, tutti: list) -> dict:
    x = c + netto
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
    tot = float((1 + x).prod() ** (GIORNI / len(x)) - 1)
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p7 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=7 {p7:.2f} sotto 0,80")
    if not m["annuo_composto"] >= 0.02:
        motivi.append(f"sotto il 2% l'anno sul capitale intero ({m['annuo_composto']*100:.2f}%): troppo piccolo per il conto")
    xo, so = netto, spy_r - c.reindex(spy_r.index)
    anni3 = {int(y): {"variante": composto(xo[xo.index.year == y]), "spy": composto(so[so.index.year == y])} for y in (2018, 2020, 2022)}
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": tot, "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto7": p7, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"],
            "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_s, "soglia_sconto_N7": sconto, "sharpe_spy": msp["sharpe"],
            "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"], "per_anno_somma": ex["per_anno"],
            "anni_non_positivi": neg, "anni_2018_2020_2022": anni3, "motivi": motivi, "passa": not motivi}


def sotto_periodo(netto: pd.Series, spy_r, c, ini, fin) -> dict:
    a = netto[(netto.index >= ini) & (netto.index <= fin)]
    s = (spy_r - c.reindex(spy_r.index))
    s = s[(s.index >= ini) & (s.index <= fin)]
    ma, mb = E.misure(a), E.misure(s)
    return {"giorni": len(a), "sharpe_oltre": ma["sharpe"], "annuo_composto_oltre": ma["annuo_composto"], "discesa": ma["discesa_max"],
            "spy_sharpe_oltre": mb["sharpe"]}


# ------------------------------------------------------------------ placebo
class Universo:
    def __init__(self, cal: pd.DatetimeIndex, vendibile: dict):
        g = pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", usecols=["simbolo", "ora", "Open", "Close"], dtype={"simbolo": str},
                        keep_default_na=False, parse_dates=["ora"])
        g = vault.taglia(g.set_index("ora")).reset_index()
        C_ = g.pivot(index="ora", columns="simbolo", values="Close").reindex(cal)
        O_ = g.pivot(index="ora", columns="simbolo", values="Open").reindex(cal, columns=C_.columns)
        self.sim = list(C_.columns)
        self.C, self.O = C_.to_numpy(float), O_.to_numpy(float)
        sc = {k: int(v) for k, v in json.loads((DATI / "p22_sec" / "simboli_cik.json").read_text()).items()}
        sic = pd.read_csv(DATI / "sec_sic.csv", dtype=str)
        sic3 = dict(zip(sic["cik"].astype(int), sic["sic"].str[:3]))
        self.cik = {j: sc[s] for j, s in enumerate(self.sim) if s in sc}
        self.sic3 = {j: sic3[c] for j, c in self.cik.items() if isinstance(sic3.get(c), str)}
        self.vend = np.array([bool(vendibile.get(s, False)) for s in self.sim])
        self.med = np.nanmedian(self.C, axis=0)
        gr = {}
        for j, s3 in self.sic3.items():
            if np.isfinite(self.med[j]) and len(self.sim[j]) > 0:
                gr.setdefault(s3, []).append(j)
        self.gruppi = {s: v for s, v in gr.items() if len({self.cik[j] for j in v}) >= 2}
        self.settori = sorted(self.gruppi)
        # appartenenza all'universo del mese
        u = dc.universo_mensile(500)
        u = u[u["mese"] <= vault.FINE_SVILUPPO]
        mese_riga = pd.PeriodIndex(cal, freq="M").to_timestamp()
        col = {s: j for j, s in enumerate(self.sim)}
        self.in_univ = np.zeros(C_.shape, bool)
        riga_mese = {m: np.flatnonzero(mese_riga == m) for m in mese_riga.unique()}
        for m, gg in u.groupby("mese"):
            rr = riga_mese.get(m)
            if rr is None:
                continue
            for s in gg["simbolo"]:
                if s in col:
                    self.in_univ[rr, col[s]] = True
        self.conta = np.cumsum(np.isfinite(self.C), axis=0)
        mese = pd.PeriodIndex(cal, freq="M")
        self.starts = np.flatnonzero(np.r_[True, mese[1:] != mese[:-1]])
        self.fine_mese = np.r_[self.starts[1:], len(cal)]

    def pesca(self, rng):
        for _ in range(TENTATIVI):
            s3 = self.settori[int(rng.integers(len(self.settori)))]
            v = self.gruppi[s3]
            i, j = (int(v[k]) for k in rng.choice(len(v), 2, replace=False))
            if self.cik[i] == self.cik[j]:
                continue
            r = self.med[i] / self.med[j]
            if 0.8 <= r <= 1.25:
                return (i, j) if self.sim[i] < self.sim[j] else (j, i)
        return None

    def coppia(self, i, j):
        ok = np.isfinite(self.C[:, i]) & np.isfinite(self.C[:, j])
        with np.errstate(divide="ignore", invalid="ignore"):
            x = np.where(ok, np.log(self.C[:, i] / self.C[:, j]), np.nan)
        v = np.flatnonzero(ok)
        fine = int(v[-1]) if len(v) else -1
        if len(v) > 1:
            jmp = np.flatnonzero(np.abs(np.diff(x[v])) > SALTO)
            if len(jmp):
                fine = min(fine, int(v[jmp[0] + 1]) - 1)
        idon = np.zeros(len(x), bool)
        for s, e in zip(self.starts, self.fine_mese):
            if s >= 1 and self.conta[s - 1, i] >= MIN_GIORNI and self.conta[s - 1, j] >= MIN_GIORNI and self.in_univ[s, i] and self.in_univ[s, j]:
                idon[s:e] = True
        return x, ok, fine, idon


def placebo(U: Universo, cal, c_s: pd.Series, n_est: int, par: dict) -> dict | None:
    rng = np.random.default_rng(SEME)
    n = len(cal)
    sh, saltate = [], 0
    for _ in range(n_est):
        ops, prezzi = {}, {}
        usate = set()
        for k in range(N_COPPIE_CASO):
            p = U.pesca(rng)
            if p is None or p in usate:
                saltate += 1
                continue
            usate.add(p)
            i, j = p
            x, ok, fine, idon = U.coppia(i, j)
            z = zscore(x, par["W"])
            nome = f"{U.sim[i]}/{U.sim[j]}"
            o = operazioni(z, ok, fine, idon, U.O[:, i], U.O[:, j], U.C[:, i], U.C[:, j], (U.vend[i], U.vend[j]), par["Z"], par["modo"], nome)
            if o:
                ops[nome] = o
                prezzi[nome] = (U.O[:, i], U.O[:, j], U.C[:, i], U.C[:, j])
        todo = [o for v in ops.values() for o in v]
        tenute, _ = applica_tetto(todo)
        per = {}
        for o in tenute:
            per.setdefault(o[4], []).append(o)
        s = serie(per, prezzi, n)
        sh.append(E.sharpe(pd.Series(conto_netto(s)[1:], index=cal[1:])))
    a = np.array(sh)
    return {"sharpe": a, "mediana": float(np.median(a)), "p5": float(np.percentile(a, 5)), "p95": float(np.percentile(a, 95)), "min": float(a.min()),
            "max": float(a.max()), "estrazioni": n_est, "coppie_saltate": saltate}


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


def riga_da(nome, r, ops, seme="nessuno", errore=None, controllo=False, note="") -> dict:
    par = {**{k: v for k, v in VARIANTI[nome].items()}, "costo_lato": LATO, "scarto": SLIP, "sec_vendite": SEC, "prestito": PREST, "peso_gamba": PESO,
           "max_coppie": MAX_COPPIE, "tenuta_max": TENUTA_MAX, "uscita_z": USCITA, "N_sconto": N_SCONTO, "seme": SEME}
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 99, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto7": _f(r["prob_sconto7"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N98": _f(r["prob_altri_N"]["N=98"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": _f(r.get("prob_battere_spy_con_sconto", float("nan"))),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def prepara(cal):
    tit = dc.elenco_titoli().set_index("simbolo")
    vend = {s: bool(v) for s, v in tit["vendibile_scoperto"].items()}
    coppie = {f"{a}/{b}": Coppia(a, b, cal, vend) for a, b in COPPIE}
    return vend, coppie


def esegui(par: dict, coppie: dict, n: int, slip=SLIP, prest=PREST, dettaglio=False):
    ops, prezzi = {}, {}
    for nome, cp in coppie.items():
        o = operazioni(cp.z(par["W"]), cp.ok, cp.fine, cp.idoneo, cp.oA, cp.oB, cp.cA, cp.cB, cp.vend, par["Z"], par["modo"], nome)
        ops[nome] = o
        prezzi[nome] = (cp.oA, cp.oB, cp.cA, cp.cB)
    todo = [o for v in ops.values() for o in v]
    tenute, tolte = applica_tetto(todo)
    per = {}
    for o in tenute:
        per.setdefault(o[4], []).append(o)
    s = serie(per, prezzi, n, slip=slip, prest=prest)
    s["tolte"], s["candidate"] = tolte, len(todo)
    s["ops"] = tenute
    return s


def principale(registrare: bool = True, n_caso: int = N_CASO):
    RIS.mkdir(exist_ok=True)
    spy = calendario()
    cal = spy.index
    n = len(cal)
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c_s = c_all.iloc[1:]
    spy_s = spy["Adj Close"].pct_change().iloc[1:]
    vend, coppie = prepara(cal)
    errori, sim = {}, {}
    for v in ("V1", "V2", "V3", "V4", "V5"):
        try:
            par = VARIANTI[v]
            sim[v] = esegui(par, coppie, n)
            sim[v + "_slip1"] = esegui(par, coppie, n, slip=0.0001)
            sim[v + "_p0"] = esegui(par, coppie, n, prest=0.0)
            sim[v + "_p5"] = esegui(par, coppie, n, prest=0.05)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in ("V1", "V2", "V3", "V4", "V5") if v in sim]
    net = {k: pd.Series(conto_netto(s)[1:], index=cal[1:]) for k, s in sim.items()}
    tutti = [{"sharpe": E.sharpe(net[v]), "giorni": len(c_s)} for v in fin]
    caso = None
    try:
        U = Universo(cal, vend)
        caso = placebo(U, cal, c_s, n_caso, VARIANTI["V6"])
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    ris = {}
    for v in fin:
        try:
            ris[v] = valuta(v, net[v], c_s, spy_s, tutti)
            ris[v]["sopra_p95_placebo"] = bool(caso and ris[v]["sharpe"] > caso["p95"])
            ris[v]["rango_placebo"] = float((caso["sharpe"] < ris[v]["sharpe"]).mean()) if caso else float("nan")
            if v == "V1" and not ris[v]["sopra_p95_placebo"]:
                ris[v]["motivi"].append(f"Sharpe sotto il 95 percentile del placebo ({ris[v]['sharpe']:.2f} contro {caso['p95'] if caso else float('nan'):.2f})")
            ris[v]["passa"] = not ris[v]["motivi"]
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # ----- accanto, senza giudicare
    acc = {}
    for v in fin:
        s = sim[v]
        d = pd.DataFrame(s["righe"])
        if len(d):
            d["anno"] = cal[d["entrata"].to_numpy()].year
            d["guadagno_netto"] = d["lordo"] - d["costo"]
        acc[v] = {"operazioni": len(d), "candidate_prima_del_tetto": s["candidate"], "tolte_per_tetto": s["tolte"],
                  "coppie_con_operazioni": int(d["coppia"].nunique()) if len(d) else 0,
                  "per_coppia": d.groupby("coppia").size().to_dict() if len(d) else {}, "per_anno": {int(k): int(x) for k, x in d.groupby("anno").size().items()} if len(d) else {},
                  "durata_media": float(d["giorni"].mean()) if len(d) else float("nan"), "lordo_medio_per_operazione": float(d["lordo"].mean()) if len(d) else float("nan"),
                  "costo_medio_per_operazione": float(d["costo"].mean()) if len(d) else float("nan"),
                  "quota_netto_per_coppia": (d.groupby("coppia")["guadagno_netto"].sum() / d["guadagno_netto"].sum()).round(3).to_dict() if len(d) and d["guadagno_netto"].sum() != 0 else {},
                  "2016_2019": sotto_periodo(net[v], spy_s, c_s, "2016-01-01", "2019-12-31"), "2020_2024": sotto_periodo(net[v], spy_s, c_s, "2020-01-01", "2024-12-31"),
                  "varianti_di_costo": {lab: {"sharpe": E.sharpe(net[k]), "annuo_composto_oltre": E.misure(net[k])["annuo_composto"]}
                                        for lab, k in (("prestito 0%", v + "_p0"), ("prestito 2% (regola)", v), ("prestito 5%", v + "_p5"), ("scarto 0,01%", v + "_slip1"))}}
        d.to_csv(RIS / f"operazioni_{v}.csv", index=False)
    ser = pd.DataFrame(index=cal[1:])
    for v in fin:
        ser[f"conto_{v}"] = c_s + net[v]
        ser[f"oltre_contanti_{v}"] = net[v]
    ser["SPY_tenuto_conto"] = spy_s
    ser["SPY_tenuto_oltre_contanti"] = spy_s - c_s
    ser["contanti"] = c_s
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    scrivi_controllo(coppie, cal, caso, acc)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "placebo": {k: v for k, v in (caso or {}).items() if k != "sharpe"}, "accanto": acc, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        if v == "V6":
            if caso is None:
                if registrare:
                    registra(riga_da(v, None, 0, errore=errori.get("V6", "?")))
                continue
            rg = {"giorni": len(c_s), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto7": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=98": float("nan")}, "prob_battere_spy": float("nan"),
                  "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; coppie saltate {caso['coppie_saltate']}; "
                    f"V1 {ris['V1']['sharpe']:.3f} rango {ris['V1']['rango_placebo']:.3f}" if "V1" in ris else "")
            if registrare:
                registra(riga_da(v, rg, 0, seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                note = "; ".join(f"{k}: Sharpe {p['sharpe']:.2f}" for k, p in acc[v]["varianti_di_costo"].items())
                registra(riga_da(v, ris[v], acc[v]["operazioni"], note=note))
        elif registrare:
            registra(riga_da(v, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.2f}% dd {rs['discesa_max']*100:.1f}% t {rs['t_robusto']:.2f} "
              f"p7 {rs['prob_sconto7']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} ops {acc[v]['operazioni']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris[next(iter(ris))]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    if caso:
        print(f"placebo ({n_caso}): mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} rango V1 {ris.get('V1', {}).get('rango_placebo', float('nan')):.2f}")
    print("errori", errori)


def scrivi_controllo(coppie, cal, caso, acc):
    righe = ["# Controllo dei dati (prova 99)", "", f"* Calendario {cal[0].date()} - {cal[-1].date()} ({len(cal)} giorni); ultimo giorno <= 31/12/2024: {bool(cal[-1] <= vault.FINE_SVILUPPO)}.", "",
             "| coppia | giorni con entrambi | primo - ultimo | rapporto usato | scarto aggiustato-grezzo (max-min) | salto >15% | fine | giorni idonei | corti vendibili (A,B) |", "|---|---|---|---|---|---|---|---|---|"]
    for nome, cp in coppie.items():
        v = np.flatnonzero(cp.ok)
        righe.append(f"| {nome} | {len(v)} | {cal[v[0]].date() if len(v) else '-'} - {cal[v[-1]].date() if len(v) else '-'} | {'aggiustato' if cp.usa_aggiustato else 'grezzo'}"
                     f"{' (BF.A: fattore di BF.B)' if cp.nota_bf else ''} | {cp.scarto:.4f} | {cal[cp.salto].date() if cp.salto is not None else 'no'} | "
                     f"{cal[cp.fine].date() if cp.fine >= 0 else '-'} | {int(cp.idoneo.sum())} | {cp.vend} |")
    righe += ["", "* Salto: la coppia esce da quel giorno per sempre. UA/UAA: i prezzi dei due simboli si scambiano il 2016-12-07 (prima non ha 200 giorni in comune): mai in posizione.",
              "* Corti vendibili = elenco Alpaca di oggi (prudente); assenti dall'elenco = non vendibili."]
    if caso:
        righe.append(f"* Placebo: {caso['estrazioni']} estrazioni, seme {SEME}, coppie saltate (nessuna coppia trovata in {TENTATIVI} tentativi o ripetuta): {caso['coppie_saltate']}.")
    for v, d in acc.items():
        righe.append(f"* {v}: operazioni {d['operazioni']} (prima del tetto {d['candidate_prima_del_tetto']}, tolte {d['tolte_per_tetto']}), coppie con operazioni {d['coppie_con_operazioni']}.")
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


if __name__ == "__main__":
    poche = "--poche" in sys.argv
    principale(registrare=not ("--prova" in sys.argv or poche), n_caso=20 if poche else N_CASO)
