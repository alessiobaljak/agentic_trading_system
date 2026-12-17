"""Prova 96: cambio di regime con un modello a stati nascosti sullo SPY (fine mese, esecuzione all'apertura dopo). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_096.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_096.prova --prova    # come sopra senza registrare
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "(REGOLE.md del 17/12/2026, nessuna modifica in sospeso)"
INIZIO, FINE = "2016-01-04", "2024-12-31"
PRIMO_SEGNALE = "2015-12-01"
COMM = 0.0005
SCARTO = {"SPY": 0.0001, "TLT": 0.0002}
GIORNI = 252
SEME = 7
PARTENZE = 10
N_CASO, SPOSTA_MIN = 1000, 63
N_SCONTO, N_ALTRI = 10, {"N=6": 6, "N=95": 95}
SCALA = "giorni di borsa (righe di SPY.csv); segnale a fine mese dopo la chiusura, ordine all'apertura del giorno dopo; conto su 252 giorni"
VARIANTI = {
    "V1": "2 stati, agitato = contanti, finestra 1000",
    "V2": "3 stati, agitato = contanti, medio = SPY a meta, finestra 1000",
    "V3": "come V1 con TLT nello stato agitato",
    "V4": "soglia: volatilita 21 giorni sopra l'80 percentile dei 1000 giorni prima = contanti",
    "V5": "come V1 con finestra di 500 giorni",
    "V6": "controllo a caso: sequenza delle posizioni della V1 sfasata (1000 sfasamenti >= 63 giorni, seme 7)",
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto10", "prob_N6", "prob_N95",
           "prob_battere_spy", "prob_battere_placebo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def carica():
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    tlt = pd.read_csv(DATI / "p61_yahoo_TLT.csv", index_col=0, parse_dates=True)
    for d in (spy, tlt):
        vault.controlla_serie(d, prova=96)
    spy, tlt = vault.taglia(spy), vault.taglia(tlt)
    return spy, tlt


def apertura_corretta(d: pd.DataFrame, adj: str) -> pd.Series:
    return d["Open"] * d[adj] / d["Close"]


# ------------------------------------------------------------------ modello
def filtrata(modello, X: np.ndarray) -> np.ndarray:
    """Probabilita' FILTRATE (solo passata in avanti): riga t = P(stato | dati fino al giorno t). Non lisciate."""
    K = modello.n_components
    mu = modello.means_
    var = np.array([np.diag(np.atleast_2d(modello.covars_[k])) if np.ndim(modello.covars_[k]) else [modello.covars_[k]] * X.shape[1] for k in range(K)])
    logB = np.stack([(-0.5 * (np.log(2 * np.pi * var[k]) + (X - mu[k]) ** 2 / var[k])).sum(axis=1) for k in range(K)], axis=1)
    B = np.exp(logB - logB.max(axis=1, keepdims=True))
    A, out = modello.transmat_, np.zeros((len(X), K))
    a = modello.startprob_ * B[0]
    out[0] = a / a.sum()
    for t in range(1, len(X)):
        a = (out[t - 1] @ A) * B[t]
        out[t] = a / a.sum()
    return out


def variabili(r_pct: np.ndarray) -> np.ndarray:
    return np.column_stack([r_pct, np.log(np.maximum(np.abs(r_pct), 0.01))])


def stima(X: np.ndarray, stati: int):
    """10 partenze, seme 7+i, vince la verosimiglianza piu' alta; stati ordinati dal piu' calmo al piu' agitato (dev. standard del rendimento)."""
    from hmmlearn.hmm import GaussianHMM
    migliore, ll = None, -np.inf
    for i in range(PARTENZE):
        try:
            m = GaussianHMM(n_components=stati, covariance_type="diag", n_iter=100, tol=1e-3, random_state=SEME + i)
            m.fit(X)
            s = m.score(X)
        except Exception:
            continue
        if np.isfinite(s) and s > ll:
            migliore, ll = m, s
    if migliore is None:
        raise RuntimeError("nessuna partenza ha convergito")
    sd = np.array([np.sqrt(np.diag(np.atleast_2d(migliore.covars_[k]))[0]) for k in range(stati)])
    return migliore, np.argsort(sd)           # ordine[0] = piu' calmo


def segnale_hmm(r_pct: np.ndarray, i0: int, finestra: int, stati: int) -> tuple:
    """Stati (0 = calmo ... ultimo = agitato) di T0-1 e T0, con il modello stimato SOLO sulle righe i0-finestra+1 .. i0 (T0 = riga i0)."""
    X = variabili(r_pct[i0 - finestra + 1:i0 + 1])
    m, ordine = stima(X, stati)
    p = filtrata(m, X)[:, ordine]
    return int(np.argmax(p[-2])), int(np.argmax(p[-1]))


def segnale_soglia(r: np.ndarray, i0: int) -> tuple:
    """Volatilita' a 21 giorni sopra l'80 percentile delle 1000 volatilita' dei giorni T0-1000..T0-1 (T0 escluso). Stati 0/1 di T0-1 e T0."""
    vol = pd.Series(r).rolling(21).std().to_numpy()
    soglia = np.percentile(vol[i0 - 1000:i0], 80)
    return int(vol[i0 - 1] > soglia), int(vol[i0] > soglia)


# ------------------------------------------------------------------ posizioni
PESO = {   # peso (SPY, TLT) per stato, per variante
    "V1": {0: (1.0, 0.0), 1: (0.0, 0.0)},
    "V2": {0: (1.0, 0.0), 1: (0.5, 0.0), 2: (0.0, 0.0)},
    "V3": {0: (1.0, 0.0), 1: (0.0, 1.0)},
    "V4": {0: (1.0, 0.0), 1: (0.0, 0.0)},
    "V5": {0: (1.0, 0.0), 1: (0.0, 0.0)},
}


def aggiorna(corrente: tuple, s_prima: int, s_oggi: int, tabella: dict) -> tuple:
    """Due giorni di fila: il bersaglio cambia la posizione solo se T0-1 e T0 danno lo stesso peso e diverso da quello in corso."""
    a, b = tabella[s_prima], tabella[s_oggi]
    return b if (a == b and b != corrente) else corrente


def posizioni(cal, segnali: dict, tabella: dict, iniziale=(0.0, 0.0)) -> np.ndarray:
    """pos[t] = (peso SPY, peso TLT) tenuto dall'APERTURA del giorno t alla chiusura di t. segnali: riga di T0 -> (stato T0-1, stato T0).
    L'ordine del segnale della riga i0 vale dall'apertura della riga i0+1."""
    n = len(cal)
    pos = np.zeros((n, 2))
    cur = iniziale
    righe = sorted(segnali)
    k = 0
    for t in range(n):
        while k < len(righe) and righe[k] < t:                 # un segnale in riga i0 < t e' gia' noto all'apertura di t
            cur = aggiorna(cur, *segnali[righe[k]], tabella)
            k += 1
        pos[t] = cur
    return pos


def serie_conto(pos: np.ndarray, rn: np.ndarray, ri: np.ndarray, c: np.ndarray, prima: np.ndarray) -> tuple:
    """rn[t, a] = notte (chiusura t-1 -> apertura t), ri[t, a] = giorno (apertura t -> chiusura t), a = SPY, TLT.
    Rendimento del conto = notte con la posizione vecchia + giorno con la nuova + interessi sulla quota non investita - costi dell'ordine all'apertura."""
    pv = np.vstack([prima[None, :], pos[:-1]])
    lordo = (pv * rn).sum(axis=1) + (pos * ri).sum(axis=1)
    liquidi = 1.0 - (pv.sum(axis=1) + pos.sum(axis=1)) / 2.0
    delta = np.abs(pos - pv)
    costo = delta[:, 0] * (COMM + SCARTO["SPY"]) + delta[:, 1] * (COMM + SCARTO["TLT"])
    return lordo + liquidi * c - costo, costo, delta.sum(axis=1) > 1e-12


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti, soglia_placebo, caso) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p10 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    p_pla = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=soglia_placebo) if soglia_placebo is not None else float("nan")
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
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1" and caso is not None and not m["sharpe"] > caso["p95"]:
        motivi.append(f"Sharpe sotto il 95 percentile del controllo ({m['sharpe']:.2f} contro {caso['p95']:.2f})")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto10": p10, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "prob_battere_placebo": p_pla,
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "motivi": motivi, "passa": not motivi}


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


def riga_da(nome, par, r, ops, seme="7", errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 96, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto10": _f(r["prob_sconto10"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N95": _f(r["prob_altri_N"]["N=95"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_placebo": _f(r["prob_battere_placebo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    spy, tlt = carica()
    cal = spy.index
    n = len(cal)
    assert not tlt["AdjClose"].reindex(cal[cal >= "2015-01-01"]).isna().any(), "TLT ha giorni mancanti"
    adjs = spy["Adj Close"]
    r = adjs.pct_change().to_numpy(float)
    r_pct = r * 100.0
    # notte / giorno per SPY e TLT (aperture corrette con il fattore di aggiustamento)
    tl = tlt.reindex(cal)
    aS, aT = apertura_corretta(spy, "Adj Close"), apertura_corretta(tl, "AdjClose")
    rn = np.column_stack([(aS / adjs.shift(1) - 1).to_numpy(), (aT / tl["AdjClose"].shift(1) - 1).to_numpy()])
    ri = np.column_stack([(adjs / aS - 1).to_numpy(), (tl["AdjClose"] / aT - 1).to_numpy()])
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    # segnali: ultimo giorno di borsa di ogni mese da dicembre 2015 a novembre 2024 (quello di dicembre 2024 vale per il 2025: fuori)
    per = cal.to_period("M")
    T0 = [int(np.flatnonzero(per == m)[-1]) for m in pd.unique(per) if pd.Period(PRIMO_SEGNALE, "M") <= m <= pd.Period("2024-11", "M")]
    j0 = int(np.flatnonzero(cal >= INIZIO)[0])
    assert T0[0] == j0 - 1 and cal[T0[0]] == pd.Timestamp("2015-12-31")
    seg = {"V1": {}, "V2": {}, "V4": {}, "V5": {}}
    errori = {}
    for t0 in T0:
        for v, (fin, st) in {"V1": (1000, 2), "V2": (1000, 3), "V5": (500, 2)}.items():
            try:
                seg[v][t0] = segnale_hmm(r_pct, t0, fin, st)
            except Exception as e:
                errori[v] = f"{e!r} a {cal[t0].date()} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
                break
        seg["V4"][t0] = segnale_soglia(r, t0)
    seg["V3"] = seg["V1"]
    prima = np.zeros(2)
    rn_t, ri_t, c_t = rn[j0:], ri[j0:], c_all.to_numpy(float)[j0:]
    idx = cal[j0:]
    pos, x, costo, ordini, ris = {}, {}, {}, {}, {}
    for v in PESO:
        if v in errori or (v == "V3" and "V1" in errori):
            continue
        p = posizioni(cal, seg[v], PESO[v])[j0:]
        pos[v] = p
        xv, cv_, ov = serie_conto(p, rn_t, ri_t, c_t, prima)
        x[v], costo[v], ordini[v] = pd.Series(xv, index=idx), pd.Series(cv_, index=idx), pd.Series(ov, index=idx)
    spy16 = pd.Series(r[j0:], index=idx)
    c16 = c_all.iloc[j0:]
    # controllo a caso (V6)
    caso = None
    if "V1" in pos:
        rng = np.random.default_rng(SEME)
        p1 = pos["V1"]
        m_ = len(p1)
        shs = np.empty(N_CASO)
        for q in range(N_CASO):
            s = int(rng.integers(SPOSTA_MIN, m_ - SPOSTA_MIN + 1))
            pq = np.roll(p1, s, axis=0)
            xq, _, _ = serie_conto(pq, rn_t, ri_t, c_t, pq[-1])
            shs[q] = E.sharpe(pd.Series(xq - c_t))
        sh_v1 = E.sharpe(x["V1"] - c16)
        caso = {"mediana": float(np.median(shs)), "p5": float(np.percentile(shs, 5)), "p95": float(np.percentile(shs, 95)), "min": float(shs.min()), "max": float(shs.max()),
                "rango_v1": float((shs < sh_v1).mean()), "v1": sh_v1}
        pd.DataFrame({"sharpe_oltre_contanti": shs}).to_csv(RIS / "controllo_a_caso.csv", index_label="sfasamento")
    tutti = [{"sharpe": E.sharpe(x[v] - c16), "giorni": len(x[v])} for v in x if v in ("V1", "V2", "V3", "V4", "V5")]
    for v in x:
        try:
            ris[v] = valuta(v, x[v], c16, spy16, tutti, caso["p95"] if (caso and v == "V1") else None, caso)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    accanto = {}
    try:
        p75 = pd.read_csv(Path(__file__).resolve().parents[1] / "prova_075" / "risultati" / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)["V1"]
        vault.controlla_serie(p75)
    except Exception:
        p75 = None
    for v in ris:
        z = x[v] - c16
        anni = {int(a): float((1 + z[z.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
        sz = spy16 - c16
        anni_spy = {int(a): float((1 + sz[sz.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
        cambi_anno = {int(a): int(g.sum()) for a, g in ordini[v].groupby(ordini[v].index.year)}
        corr75 = None
        if p75 is not None:
            q = pd.concat([z, p75.reindex(z.index) - c16], axis=1).dropna()
            corr75 = float(np.corrcoef(q.iloc[:, 0], q.iloc[:, 1])[0, 1]) if len(q) > 100 else None
        accanto[v] = {"cambi_per_anno": cambi_anno, "cambi_totali": int(ordini[v].sum()), "giorno_peggiore": float(z.min()), "anni_variante": anni, "anni_spy": anni_spy,
                      "corr_con_75": corr75, "costo_medio_per_anno": float(costo[v].sum() / (len(costo[v]) / GIORNI)),
                      "quota_investita_media": float(pos[v].sum(axis=1).mean())}
    # salvataggi
    pd.DataFrame({v: x[v] for v in x}).assign(contanti=c16, SPY=spy16).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame({f"{v}_{k}": pos[v][:, i] for v in pos for i, k in enumerate(("SPY", "TLT"))}, index=idx).to_csv(RIS / "posizioni.csv", index_label="Date")
    json.dump({"risultati": ris, "accanto": accanto, "caso": caso, "errori": errori}, (RIS / "risultati.json").open("w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in VARIANTI:
            par = {"descrizione": VARIANTI[v], "comm": COMM, "scarto": SCARTO, "finestra": 500 if v == "V5" else 1000, "partenze": PARTENZE, "N_sconto": N_SCONTO, "seme": SEME}
            if v == "V6":
                registra(riga_da(v, par, ris.get("V1") and {**ris["V1"], "motivi": [], "anni_non_positivi": ris["V1"]["anni_non_positivi"]}, "", controllo=True,
                                 note=f"controllo a caso: V1 rango {caso['rango_v1']:.3f}, p95 {caso['p95']:.2f}, mediana {caso['mediana']:.2f}" if caso else "non eseguito"))
            elif v in ris:
                registra(riga_da(v, par, ris[v], int(ordini[v].sum())))
            else:
                registra(riga_da(v, par, None, 0, errore=errori.get(v, "non eseguita")))
    # stampa breve
    print("SPY tenuto 2016-2024: Sharpe oltre contanti %.2f, annuo composto oltre %.2f%%, discesa %.1f%%" % (
        ris[next(iter(ris))]["sharpe_spy"], ris[next(iter(ris))]["annuo_composto_spy_oltre"] * 100, ris[next(iter(ris))]["discesa_spy"] * 100))
    for v, rr in ris.items():
        print(f"{v}: Sh {rr['sharpe']:.2f} annuo_oltre {rr['annuo_composto_oltre']*100:.2f}% disc {rr['discesa_max']*100:.1f}% t {rr['t_robusto']:.2f} p10 {rr['prob_sconto10']:.2f} spy {rr['prob_battere_spy']:.2f} neg {rr['anni_non_positivi']} cambi {accanto[v]['cambi_totali']}")
    if caso:
        print("V6: V1 rango %.3f p95 %.2f mediana %.2f" % (caso["rango_v1"], caso["p95"], caso["mediana"]))
    if errori:
        print("ERRORI:", {k: v[:120] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
