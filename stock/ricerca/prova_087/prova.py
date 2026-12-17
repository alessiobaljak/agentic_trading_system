"""Prova 87: i cambi del dividendo (chi lo alza, chi lo taglia), coperti con lo SPY. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_087.prova            # 5 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_087.prova --prova    # come sopra senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024 (stock/VAULT.md). Seme 7 (controllo a caso).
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

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_087 import dati087 as dd

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "85002af"
LATO = 0.0001                 # 0,01% per lato a mercato all'apertura
SLIP_T, SLIP_S = 0.0002, 0.0001   # scarto: 0,02% titoli, 0,01% SPY
SEC = 0.0000206               # tassa SEC sulle vendite (0,00206%)
PREST_T, PREST_S = 0.02, 0.01     # prestito del corto, all'anno
GIORNI = 252
TETTO = 0.10                  # nessun titolo oltre il 10% della gamba
MIN_LUNGO, MIN_CORTO = 10, 5
SOGLIA = 0.10                 # d >= +10% / d <= -10%
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 7, {"N=5": 5, "N=85": 85}
SCALA = "giorni di borsa (righe di SPY.csv); ordini all'apertura del giorno dopo la decisione trimestrale; conto su 252 giorni"
VARIANTI = {"V1": "lungo il quinto piu' alto di d (d>0), corto SPY", "V2": "V1 + corto i titoli con d<=-10% (min 5, se no SPY)",
            "V3": "lungo tutti i d>=+10%, corto SPY", "V4": "corto i d<=-10% (min 5), lungo SPY",
            "V5": "controllo a caso: 1000 estrazioni (seme 7) della gamba lunga della V1, corto SPY"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto7", "prob_N5",
           "prob_N85", "prob_battere_spy", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ mercato
class Mercato:
    """Pannelli di apertura e chiusura (aggiustati) con SPY come ultima colonna, e i tre tipi di rendimento di un giorno."""

    def __init__(self):
        self.cal, O, Cc, self.raw, self.F, spy_o, spy_c = dd.carica_prezzi()
        self.simboli = list(Cc.columns) + ["__SPY__"]
        self.col = {s: i for i, s in enumerate(self.simboli)}
        self.spy = len(self.simboli) - 1
        Cc = Cc.copy(); O = O.copy()
        Cc["__SPY__"] = spy_c.reindex(self.cal); O["__SPY__"] = spy_o.reindex(self.cal)
        self.O, self.Cn = O.to_numpy(float), Cc.to_numpy(float)
        CF = Cc.ffill().to_numpy(float)
        self.CF = CF
        n = len(self.cal)
        prev = np.vstack([np.full((1, CF.shape[1]), np.nan), CF[:-1]])
        with np.errstate(divide="ignore", invalid="ignore"):
            self.RET = np.nan_to_num(CF / prev - 1.0)                 # chiusura su chiusura di ieri
            self.ENTRY = np.nan_to_num(CF / self.O - 1.0)             # chiusura su apertura dello stesso giorno
            self.EXIT = np.nan_to_num(self.O / prev - 1.0)            # apertura su chiusura di ieri
        ok = np.isfinite(self.Cn)
        self.ultimo = np.where(ok.any(0), np.where(ok, np.arange(n)[:, None], -1).max(0), -1)
        tit = dd.titoli()
        self.vendibile = tit["vendibile_scoperto"].astype(bool).to_dict()
        self.facile = tit["facile_prestito"].astype(bool).to_dict()
        self.slip = np.array([SLIP_T] * (len(self.simboli) - 1) + [SLIP_S])
        vault.controlla_serie(pd.DataFrame(index=self.cal))

    def ordinabile(self, a: int, j: int) -> bool:
        return bool(np.isfinite(self.O[a, j]) and self.O[a, j] > 0 and np.isfinite(self.CF[a, j]))


# ------------------------------------------------------------------ gambe
def tabella_candidati(M: Mercato, sg: pd.DataFrame, u: pd.DataFrame, decisioni) -> dict:
    """Per ogni decisione: titoli dell'universo del mese con d calcolabile e prezzo di apertura il giorno dell'ordine."""
    um = {(m, s) for m, s in zip(u["mese"], u["simbolo"])}
    out, conti = {}, []
    ok = sg[sg["motivo"] == ""].copy()
    for D in decisioni:
        a = M.cal.get_loc(D) + 1
        g = ok[ok["decisione"] == D].copy()
        mese = D.to_period("M").to_timestamp()
        n0 = len(g)
        g = g[np.array([(mese, s) in um for s in g["simbolo"]], dtype=bool)]
        n_univ = len(g)
        g = g[np.isfinite(g["d"])]
        g = g[np.array([s in M.col for s in g["simbolo"]], dtype=bool)].copy()
        g["col"] = [M.col[s] for s in g["simbolo"]]
        tradabile = np.array([M.ordinabile(a, j) for j in g["col"]], dtype=bool)
        senza_open = int((~tradabile).sum())
        g = g[tradabile].copy()
        g["vendibile"] = [bool(M.vendibile.get(s, False)) for s in g["simbolo"]]
        g["facile"] = [bool(M.facile.get(s, False)) for s in g["simbolo"]]
        out[D] = g
        conti.append({"decisione": str(D.date()), "ordine": str(M.cal[a].date()), "con_d_e_stacchi": n0, "in_universo": n_univ, "senza_apertura": senza_open,
                      "candidati": len(g), "con_d_positivo": int((g["d"] > 0).sum()), "d_ge_10": int((g["d"] >= SOGLIA).sum()),
                      "d_le_meno10": int((g["d"] <= -SOGLIA).sum()), "d_le_meno10_vendibili": int(((g["d"] <= -SOGLIA) & g["vendibile"]).sum()),
                      "d_le_meno10_facili": int(((g["d"] <= -SOGLIA) & g["vendibile"] & g["facile"]).sum())})
    return {"cand": out, "conti": pd.DataFrame(conti)}


def quinto(g: pd.DataFrame) -> pd.DataFrame | None:
    pos = g[g["d"] > 0].sort_values(["d", "simbolo"], ascending=[False, True])
    k = int(math.ceil(len(pos) / 5))
    return pos.head(k) if k >= MIN_LUNGO else None


def corti_tagli(g: pd.DataFrame) -> pd.DataFrame | None:
    t = g[(g["d"] <= -SOGLIA) & g["vendibile"]].sort_values(["d", "simbolo"])
    return t if len(t) >= MIN_CORTO else None


def pesi(variante: str, g: pd.DataFrame, spy: int):
    """(pesi {colonna: peso con segno, frazione del conto}, info) oppure (None, info) se il trimestre si sta fuori."""
    info = {"n_lunghi": 0, "n_corti": 0, "d_lunghi": np.nan, "d_corti": np.nan, "corti_spy": False}
    if variante in ("V1", "V2"):
        L = quinto(g)
        if L is None:
            return None, info
        w = {int(j): 1.0 / len(L) for j in L["col"]}
        info.update(n_lunghi=len(L), d_lunghi=float(L["d"].mean()))
        w[spy] = -1.0
        if variante == "V2":
            S = corti_tagli(g)
            if S is not None:
                ws = min(1.0 / len(S), TETTO)
                for j in S["col"]:
                    w[int(j)] = w.get(int(j), 0.0) - ws
                w[spy] = -(1.0 - ws * len(S))
                info.update(n_corti=len(S), d_corti=float(S["d"].mean()))
            else:
                info["corti_spy"] = True
        return w, info
    if variante == "V3":
        L = g[g["d"] >= SOGLIA]
        if len(L) < MIN_LUNGO:
            return None, info
        w = {int(j): 1.0 / len(L) for j in L["col"]}
        w[spy] = -1.0
        info.update(n_lunghi=len(L), d_lunghi=float(L["d"].mean()))
        return w, info
    if variante == "V4":
        S = corti_tagli(g)
        if S is None:
            return None, info
        ws = min(1.0 / len(S), TETTO)
        w = {int(j): -ws for j in S["col"]}
        w[spy] = ws * len(S)
        info.update(n_corti=len(S), d_corti=float(S["d"].mean()))
        return w, info
    raise ValueError(variante)


# ------------------------------------------------------------------ motore
def righe_blocco(M: Mercato, a: int, e: int, ultimo: bool, cols: list) -> np.ndarray:
    """Rendimenti dei giorni a..e per le colonne: giorno a = chiusura/apertura, in mezzo chiusura/chiusura, giorno e = apertura/chiusura di ieri
    (uscita all'apertura del giorno della decisione dopo); nell'ultimo blocco il giorno e e' una chiusura normale (uscita alla chiusura)."""
    R = M.RET[a:e + 1][:, cols].copy()
    R[0] = M.ENTRY[a, cols]
    if not ultimo:
        R[-1] = M.EXIT[e, cols]
    return R


def costo_scambi(M: Mercato, vecchi: dict, nuovi: dict) -> tuple[float, int, float]:
    """Costo in dollari per portare le posizioni dai valori 'vecchi' ai 'nuovi' (colonna -> valore con segno), numero di ordini, valore scambiato."""
    tot, n, vol = 0.0, 0, 0.0
    for j in set(vecchi) | set(nuovi):
        dlt = nuovi.get(j, 0.0) - vecchi.get(j, 0.0)
        if abs(dlt) < 1e-12:
            continue
        n += 1
        vol += abs(dlt)
        tot += abs(dlt) * (LATO + M.slip[j]) + (abs(dlt) * SEC if dlt < 0 else 0.0)
    return tot, n, vol


def simula(M: Mercato, blocchi: list, c: np.ndarray, prest=(PREST_T, PREST_S), dettaglio: bool = True) -> dict:
    """blocchi = [{'a','b','ultimo','w' o None}]: il conto parte da 1 il giorno prima del primo blocco. Ritorna le serie giornaliere (sul conto)."""
    a0 = blocchi[0]["a"]
    n = len(M.cal)
    E_chiusura = np.full(n, np.nan)
    E_chiusura[a0 - 1] = 1.0
    ex_l, ex_s = np.zeros(n), np.zeros(n)
    costo_d, prest_d = np.zeros(n), np.zeros(n)
    ordini, valore_scambiato = 0, 0.0
    vecchi: dict = {}              # valori in dollari delle posizioni all'apertura del giorno di cambio
    E_mid = None
    br_t, br_s = prest[0] / GIORNI, prest[1] / GIORNI
    for k, bl in enumerate(blocchi):
        a, e, ultimo, w = bl["a"], bl["b"], bl["ultimo"], bl["w"]
        # equity all'apertura del giorno a (dopo l'uscita delle vecchie posizioni, per k > 0)
        if k == 0:
            E_mid = E_chiusura[a - 1] * (1.0 + c[a])
        u = E_mid
        cols = list(w) if w else []
        nuovi = {j: w[j] * u for j in cols}
        cs, no, vol = costo_scambi(M, vecchi, nuovi)
        ordini += no; valore_scambiato += vol
        costo_d[a] += cs
        if cols:
            R = righe_blocco(M, a, e, ultimo, cols)
            g = np.cumprod(1.0 + R, axis=0)
            gprev = np.vstack([np.ones((1, len(cols))), g[:-1]])
            wv = np.array([w[j] for j in cols])
            V = gprev * wv                                       # valori all'inizio di ogni giorno, in unita' u
            P = (V * R).sum(1)
            corto = wv < 0
            brate = np.array([br_s if j == M.spy else br_t for j in cols])
            Bw = (np.abs(V[:, corto]) * brate[corto]).sum(1) if corto.any() else np.zeros(len(P))
            Bw[0] = 0.0
            fine = wv * g[-1]
            if dettaglio:
                rs = M.RET[a:e + 1, M.spy].copy(); rs[0] = M.ENTRY[a, M.spy]
                if not ultimo:
                    rs[-1] = M.EXIT[e, M.spy]
                tit = np.array([j != M.spy for j in cols])
                lun = tit & (wv > 0); cor = tit & (wv < 0)
                xl = (V[:, lun] * (R[:, lun] - rs[:, None])).sum(1) if lun.any() else np.zeros(len(P))
                xs = (np.abs(V[:, cor]) * (rs[:, None] - R[:, cor])).sum(1) if cor.any() else np.zeros(len(P))
                ex_l[a:e + 1] += u * xl; ex_s[a:e + 1] += u * xs
        else:
            P = np.zeros(e - a + 1); Bw = np.zeros(e - a + 1); fine = np.zeros(0)
        # giorno a
        E_chiusura[a] = E_mid - cs + u * P[0]
        # giorni a+1 .. (e-1) oppure fino a e se ultimo
        ultimo_normale = e if ultimo else e - 1
        for t in range(a + 1, ultimo_normale + 1):
            E_chiusura[t] = E_chiusura[t - 1] * (1.0 + c[t]) + u * (P[t - a] - Bw[t - a])
            prest_d[t] += u * Bw[t - a]
        if ultimo:
            fin = {j: u * fine[i] for i, j in enumerate(cols)}
            cs2, no2, vol2 = costo_scambi(M, fin, {})
            E_chiusura[e] -= cs2; costo_d[e] += cs2; ordini += no2; valore_scambiato += vol2
            break
        # giorno e: uscita all'apertura, poi si entra nel blocco dopo
        E_mid = E_chiusura[e - 1] * (1.0 + c[e]) + u * (P[e - a] - Bw[e - a])
        prest_d[e] += u * Bw[e - a]
        vecchi = {j: u * fine[i] for i, j in enumerate(cols)}
    idx = M.cal[a0:]
    Ec = pd.Series(E_chiusura[a0 - 1:], index=M.cal[a0 - 1:])
    x = (Ec / Ec.shift(1) - 1.0).iloc[1:]
    prev = Ec.shift(1).iloc[1:].to_numpy()
    return {"x": x, "exc_lungo": pd.Series(ex_l[a0:] / prev, index=idx), "exc_corto": pd.Series(ex_s[a0:] / prev, index=idx),
            "costo": pd.Series(costo_d[a0:] / prev, index=idx), "prestito": pd.Series(prest_d[a0:] / prev, index=idx),
            "ordini": ordini, "scambiato": valore_scambiato, "equity": Ec}


def costruisci_blocchi(M: Mercato, variante: str, cand: dict, decisioni: list):
    blocchi, info = [], []
    for i, D in enumerate(decisioni):
        a = M.cal.get_loc(D) + 1
        ultimo = i == len(decisioni) - 1
        b = len(M.cal) - 1 if ultimo else M.cal.get_loc(decisioni[i + 1]) + 1
        w, inf = pesi(variante, cand[D], M.spy)
        blocchi.append({"a": a, "b": b, "ultimo": ultimo, "w": w})
        info.append({"decisione": str(D.date()), "ordine": str(M.cal[a].date()), "a_mercato": w is not None, **inf})
    return blocchi, info


# ------------------------------------------------------------------ controllo a caso
def controllo_a_caso(M: Mercato, cand: dict, decisioni: list, blocchi_v1: list, c: np.ndarray, rng) -> np.ndarray:
    """1.000 estrazioni: stesso numero di titoli della V1 a trimestre, fra tutti i candidati con d calcolabile; ritorna lo Sharpe oltre i contanti."""
    sh = np.empty(N_CASO)
    a0, n = blocchi_v1[0]["a"], len(M.cal)
    c_ser = c[a0:]
    k_v1 = []
    for D, bl in zip(decisioni, blocchi_v1):
        k_v1.append(0 if bl["w"] is None else len(bl["w"]) - 1)
    pool = {D: cand[D]["col"].to_numpy() for D in decisioni}
    for q in range(N_CASO):
        bls = []
        for D, bl, k in zip(decisioni, blocchi_v1, k_v1):
            if k == 0:
                w = None
            else:
                scelti = rng.choice(pool[D], size=k, replace=False)
                w = {int(j): 1.0 / k for j in scelti}
                w[M.spy] = -1.0
            bls.append({"a": bl["a"], "b": bl["b"], "ultimo": bl["ultimo"], "w": w})
        s = simula(M, bls, c, dettaglio=False)
        sh[q] = E.sharpe(s["x"] - pd.Series(c_ser, index=s["x"].index))
    return sh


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


def riga_da(nome, par, r, ops, seme="nessuno", errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 87, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]),
            "prob_sconto7": _f(r["prob_sconto7"]), "prob_N5": _f(r["prob_altri_N"]["N=5"]), "prob_N85": _f(r["prob_altri_N"]["N=85"]),
            "prob_battere_spy": _f(r["prob_battere_spy"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ esame
def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def valuta(nome, x, c, spy_r, tutti, caso) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p7 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    neg = ex["esame"]["anni_non_positivi"]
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
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1" and not m["sharpe"] > caso["p90"]:
        motivi.append(f"Sharpe sotto il 90 percentile del controllo ({m['sharpe']:.2f} contro {caso['p90']:.2f})")
    xo = x - c.reindex(x.index)
    so = spy_r - c.reindex(spy_r.index)
    beta = float(np.cov(xo, so.reindex(xo.index))[0, 1] / np.var(so.reindex(xo.index), ddof=1))
    mix = 0.8 * so.reindex(xo.index) + 0.2 * xo
    mm = E.misure(mix)
    n_mix = max(3, int(round(len(mix) * E.rapporto_robusto(mix, E.RITARDI))))
    p_mix = E.prob_non_fortuna(mm["sharpe"], n_mix, mm["asimmetria"], mm["curtosi"], soglia_annua=msp["sharpe"])
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    anni3 = {int(y): {"variante": composto(xo[xo.index.year == y]), "spy": composto(so[so.index.year == y])} for y in (2018, 2020, 2022)}
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "volatilita": m["volatilita"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto7": p7, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"],
            "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"], "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"],
            "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "anni_2018_2020_2022": anni3,
            "beta_spy": beta, "mix_20_80": {"sharpe": mm["sharpe"], "annuo_composto_oltre": mm["annuo_composto"], "prob_battere_spy": p_mix},
            "motivi": motivi, "passa": not motivi}


def trimestri(x_o: pd.Series, blocchi: list, cal) -> dict:
    q = []
    for bl in blocchi:
        s = x_o[(x_o.index >= cal[bl["a"]]) & (x_o.index <= cal[bl["b"]] if bl["ultimo"] else x_o.index < cal[bl["b"]])]
        q.append(composto(s))
    q = np.array(q)
    return {"guadagno_medio": float(q.mean()), "quota_positivi": float((q > 0).mean()), "n": len(q), "valori": q.tolist()}


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    M = Mercato()
    cal = M.cal
    div = dd.carica_dividendi()
    decisioni = dd.giorni_decisione(cal)
    sg = dd.segnali(div, cal, M.F, decisioni)
    u = dd.universo()
    T = tabella_candidati(M, sg, u, decisioni)
    cand = T["cand"]
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c = c_all.to_numpy(float)
    spy_ret = pd.Series(M.RET[:, M.spy], index=cal)
    sim, blocchi, info, errori = {}, {}, {}, {}
    for v in ("V1", "V2", "V3", "V4"):
        try:
            blocchi[v], info[v] = costruisci_blocchi(M, v, cand, decisioni)
            sim[v] = simula(M, blocchi[v], c)
            sim[v + "_p0"] = simula(M, blocchi[v], c, prest=(0.0, 0.0), dettaglio=False)
            sim[v + "_p3"] = simula(M, blocchi[v], c, prest=(0.03, 0.01), dettaglio=False)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    a0 = blocchi["V1"][0]["a"] if "V1" in blocchi else None
    idx = cal[a0:]
    c_s = pd.Series(c[a0:], index=idx)
    spy_s = spy_ret.reindex(idx)
    # controllo a caso (seme 7)
    caso = None
    try:
        rng = np.random.default_rng(SEME)
        sh = controllo_a_caso(M, cand, decisioni, blocchi["V1"], c, rng)
        sh1 = E.sharpe(sim["V1"]["x"] - c_s)
        caso = {"mediana": float(np.median(sh)), "p10": float(np.percentile(sh, 10)), "p90": float(np.percentile(sh, 90)), "min": float(sh.min()),
                "max": float(sh.max()), "v1": sh1, "rango_v1": float((sh < sh1).mean())}
        pd.DataFrame({"sharpe_oltre_contanti": sh}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V5"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in ("V1", "V2", "V3", "V4") if v in sim]
    tutti = [{"sharpe": E.sharpe(sim[v]["x"] - c_s), "giorni": len(sim[v]["x"])} for v in fin]
    ris = {}
    for v in fin:
        try:
            ris[v] = valuta(v, sim[v]["x"], c_s, spy_s, tutti, caso or {"p90": float("inf")})
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto
    accanto = {}
    for v in ris:
        xo = sim[v]["x"] - c_s
        qq = trimestri(xo, blocchi[v], cal)
        inf = pd.DataFrame(info[v])
        mercato_q = inf["a_mercato"]
        accanto[v] = {"trimestri_a_mercato": int(mercato_q.sum()), "trimestri": len(inf), "n_lunghi_medio": float(inf.loc[mercato_q, "n_lunghi"].mean()),
                      "n_corti_medio": float(inf.loc[mercato_q, "n_corti"].mean()), "d_lunghi_medio": float(inf["d_lunghi"].mean()),
                      "d_corti_medio": float(inf["d_corti"].mean()), "trimestri_corto_spy": int(inf["corti_spy"].sum()),
                      "guadagno_medio_trimestre_oltre": qq["guadagno_medio"], "quota_trimestri_positivi": qq["quota_positivi"],
                      "contributo_lungo_annuo": float(sim[v]["exc_lungo"].mean() * GIORNI), "contributo_corto_annuo": float(sim[v]["exc_corto"].mean() * GIORNI),
                      "costo_annuo": float(sim[v]["costo"].mean() * GIORNI), "prestito_annuo": float(sim[v]["prestito"].mean() * GIORNI),
                      "ordini": sim[v]["ordini"], "scambiato_su_conto_medio": sim[v]["scambiato"] / len(cal[a0:]) * GIORNI}
    prestito = []
    for v in ris:
        for lab, kk in (("0%", v + "_p0"), ("2%/1% (regola)", v), ("3%/1%", v + "_p3")):
            xo = sim[kk]["x"] - c_s
            e = E.esame(sim[kk]["x"], spy_s, contanti=c_s)
            prestito.append({"variante": v, "prestito": lab, "sharpe": e["misure"]["sharpe"], "annuo_composto_oltre": e["misure"]["annuo_composto"],
                             "discesa": e["misure"]["discesa_max"], "t_robusto": e["in_vigore"]["t_robusto"], "anni_non_positivi": ",".join(map(str, e["esame"]["anni_non_positivi"]))})
    pd.DataFrame(prestito).to_csv(RIS / "prestito_accanto.csv", index=False)
    # serie giornaliere
    ser = pd.DataFrame(index=idx)
    for v in fin:
        ser[f"conto_{v}"] = sim[v]["x"]
        ser[f"oltre_contanti_{v}"] = sim[v]["x"] - c_s
    ser["SPY_tenuto_conto"] = spy_s
    ser["SPY_tenuto_oltre_contanti"] = spy_s - c_s
    ser["contanti"] = c_s
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    # tabelle dei segnali e dei trimestri
    inf_all = pd.concat([pd.DataFrame(info[v]).assign(variante=v) for v in info])
    inf_all.to_csv(RIS / "trimestri.csv", index=False)
    T["conti"].to_csv(RIS / "titoli_per_trimestre.csv", index=False)
    sg.to_csv(RIS / "segnali_d.csv.gz", index=False)
    scrivi_controllo(M, div, sg, T, info, blocchi, decisioni)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "accanto": accanto, "errori": errori}, indent=1, ensure_ascii=False, default=str),
                                       encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "costo_lato": LATO, "scarto_titoli": SLIP_T, "scarto_spy": SLIP_S, "sec_vendite": SEC, "prestito_titoli": PREST_T,
               "prestito_spy": PREST_S, "gamba": "100% del conto per lato", "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V5":
            if caso is None:
                if registrare:
                    registra(riga_da(v, par, None, 0, errore=errori.get("V5", "?")))
                continue
            rg = {"giorni": len(idx), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"),
                  "discesa_max": float("nan"), "t_robusto": float("nan"), "prob_sconto7": float("nan"), "prob_altri_N": {"N=5": float("nan"), "N=85": float("nan")},
                  "prob_battere_spy": float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle 1000 estrazioni; p10 {caso['p10']:.3f}; p90 {caso['p90']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; "
                    f"V1 {caso['v1']:.3f} rango {caso['rango_v1']:.3f}")
            if registrare:
                registra(riga_da(v, par, rg, 0, seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                note = "prestito 0%/3%-1%: " + "; ".join(f"{p['prestito']} Sharpe {p['sharpe']:.2f}" for p in prestito if p["variante"] == v)
                registra(riga_da(v, par, ris[v], sim[v]["ordini"], note=note))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% (conto {rs['annuo_composto_conto']*100:.1f}%) dd {rs['discesa_max']*100:.0f}% "
              f"t {rs['t_robusto']:.2f} p7 {rs['prob_sconto7']:.2f} spy {rs['prob_battere_spy']:.2f} beta {rs['beta_spy']:.2f} neg {rs['anni_non_positivi']} "
              f"{'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris[next(iter(ris))]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    if caso:
        print(f"caso: mediana {caso['mediana']:.2f} p90 {caso['p90']:.2f} V1 {caso['v1']:.2f} rango {caso['rango_v1']:.2f}")
    print("errori", errori)


def scrivi_controllo(M, div, sg, T, info, blocchi, decisioni):
    reg = div[~div["special"] & ~div["foreign"]]
    ok = sg[sg["motivo"] == ""]
    age = (ok["decisione"] - ok["ex_prima"]).dt.days
    dgr = (ok["d_grezzo"] - ok["d"]).abs()
    conti = T["conti"]
    mor = []
    for v, b in blocchi.items():
        morti = 0
        for bl in b:
            if bl["w"]:
                morti += sum(1 for j in bl["w"] if j != M.spy and M.ultimo[j] < bl["b"] - 1)
        mor.append(f"{v}: {morti}")
    righe = ["# Controllo dei dati (prova 87)", "",
             f"* Dividendi tagliati all'ex_date <= 31/12/2024: {len(div)} righe, {div['symbol'].nunique()} simboli; speciali {int(div['special'].sum())}, estere {int(div['foreign'].sum())}; "
             f"regolari usate {len(reg)} (stacchi unici simbolo+giorno {len(reg.drop_duplicates(['symbol', 'ex_date']))}); ultima ex_date {div['ex_date'].max().date()}.",
             f"* Decisioni: {len(decisioni)}, dal {decisioni[0].date()} al {decisioni[-1].date()}; primo ordine {M.cal[blocchi['V1'][0]['a']].date()}; ultimo trimestre chiuso alla chiusura del {M.cal[-1].date()}.",
             f"* Righe segnale (decisione x simbolo con almeno 2 stacchi in 13 mesi): {len(sg)}; senza rate_prima: {int((sg['motivo'] == 'senza rate_prima').sum())}; "
             f"senza prezzi per i frazionamenti: {int((sg['motivo'] == 'senza prezzi per i frazionamenti').sum())}; con d: {len(ok)}.",
             f"* rate_prima piu' vecchio di 500 giorni: {int((age > 500).sum())} righe; d grezzo diverso dall'aggiustato per piu' di 2 punti: {int((dgr > 0.02).sum())} righe.",
             f"* Titoli per decisione (candidati: universo del mese, d calcolabile, prezzo di apertura il giorno dell'ordine): min {conti['candidati'].min()}, mediana {int(conti['candidati'].median())}, max {conti['candidati'].max()}.",
             f"* In universo ma senza prezzo di apertura il giorno dell'ordine (scartati): totale {int(conti['senza_apertura'].sum())} su {int(conti['in_universo'].sum())}.",
             f"* d <= -10% in totale {int(conti['d_le_meno10'].sum())}; vendibili allo scoperto (oggi) {int(conti['d_le_meno10_vendibili'].sum())}; anche facili da prendere in prestito {int(conti['d_le_meno10_facili'].sum())}.",
             f"* Titoli senza prezzi prima della fine della tenuta (chiusi all'ultimo prezzo): {', '.join(mor)}.",
             f"* Test del codice: `test_prova087_regole.py` (nessuno stacco dopo la decisione, rate_prima a 330 giorni, speciali ed estere fuori, ordine all'apertura, gambe uguali, prestito, seme 7, nessun dato dopo il 31/12/2024).", "",
             "## Titoli per trimestre (tabella intera: `titoli_per_trimestre.csv`)", "",
             "| decisione | ordine | in universo | candidati | d>0 | d>=+10% | d<=-10% | vendibili |", "|---|---|---|---|---|---|---|---|"]
    for _, r in conti.iterrows():
        righe.append(f"| {r['decisione']} | {r['ordine']} | {r['in_universo']} | {r['candidati']} | {r['con_d_positivo']} | {r['d_ge_10']} | {r['d_le_meno10']} | {r['d_le_meno10_vendibili']} |")
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
