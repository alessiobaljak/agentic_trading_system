"""Prova 103: la pendenza della curva dei tassi decide la durata dei titoli di Stato (fine mese, esecuzione all'apertura dopo). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_103.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_103.prova --prova    # come sopra senza registrare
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
FRED = QUI / "dati_fred"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "(REGOLE.md del 18/12/2026, nessuna modifica in sospeso)"
INIZIO = "2016-01-04"
PRIMO_SEGNALE = "2015-12-01"
COMM, SCARTO = 0.0005, 0.0002
GIORNI = 252
FINESTRA = 1000
SEME = 7
N_CASO, SPOSTA_MIN = 1000, 126
N_SCONTO, N_ALTRI = 10, {"N=6": 6, "N=102": 102}
SCALA = "giorni di borsa (righe di SPY.csv); segnale a fine mese dopo la chiusura, ordine all'apertura del giorno dopo; conto su 252 giorni"
VARIANTI = {
    "V1": "TLT se pendenza T10Y3M sopra la mediana dei 1000 giorni prima, contanti altrimenti",
    "V2": "come V1 con IEF",
    "V3": "come V1 con pendenza lunga DGS30-DGS2",
    "V4": "contrario esatto della V1: TLT quando la pendenza non e' sopra la mediana",
    "V5": "quota continua: peso TLT = rango percentile della pendenza nei 1000 giorni",
    "V6": "controllo a caso: pesi della V1 sfasati (1000 sfasamenti >= 126 giorni, seme 7)",
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto10", "prob_N6", "prob_N102",
           "prob_battere_spy", "prob_battere_placebo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def fred(nome: str, cal) -> pd.Series:
    d = pd.read_csv(FRED / f"p103_fred_{nome}.csv")
    s = pd.to_numeric(d.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(d.iloc[:, 0])
    vault.controlla_serie(s, prova=103)
    s = vault.taglia(s).dropna()
    return s.reindex(s.index.union(cal)).ffill().reindex(cal)


def carica():
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    tlt = pd.read_csv(DATI / "p61_yahoo_TLT.csv", index_col=0, parse_dates=True)
    ief = pd.read_csv(DATI / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True)
    for d in (spy, tlt, ief):
        vault.controlla_serie(d, prova=103)
    return vault.taglia(spy), vault.taglia(tlt), vault.taglia(ief)


def apertura_corretta(d: pd.DataFrame, adj: str) -> pd.Series:
    return d["Open"] * d[adj] / d["Close"]


# ------------------------------------------------------------------ segnali
def segnale_binario(pend: np.ndarray, i0: int) -> int:
    """1 se la pendenza del giorno di borsa PRECEDENTE (riga i0-1) e' strettamente sopra la mediana delle 1000 righe i0-1000..i0-1 (i0 escluso)."""
    fin = pend[i0 - FINESTRA:i0]
    return int(pend[i0 - 1] > np.median(fin))


def segnale_rango(pend: np.ndarray, i0: int) -> float:
    """Rango percentile (0..1) della pendenza di i0-1 nelle 1000 righe i0-1000..i0-1 (quota delle righe minori o uguali)."""
    fin = pend[i0 - FINESTRA:i0]
    return float((fin <= pend[i0 - 1]).mean())


def pesi_giornalieri(n: int, segnali: dict) -> np.ndarray:
    """w[t] = peso tenuto dall'APERTURA della riga t. Il segnale della riga i0 vale dall'apertura della riga i0+1. Prima del primo segnale: contanti."""
    w = np.zeros(n)
    righe = sorted(segnali)
    for k, r in enumerate(righe):
        fine = righe[k + 1] + 1 if k + 1 < len(righe) else n
        w[r + 1:fine] = segnali[r]
    return w


def serie_conto(w: np.ndarray, rn: np.ndarray, ri: np.ndarray, c: np.ndarray, prima: float) -> tuple:
    """rn = notte (chiusura t-1 -> apertura t), ri = giorno (apertura t -> chiusura t). Conto = notte con peso vecchio + giorno con peso nuovo + interessi - costi."""
    pv = np.concatenate([[prima], w[:-1]])
    lordo = pv * rn + w * ri
    liquidi = 1.0 - (pv + w) / 2.0
    delta = np.abs(w - pv)
    costo = delta * (COMM + SCARTO)
    return lordo + liquidi * c - costo, costo, delta > 1e-12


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 103, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto10": _f(r["prob_sconto10"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N102": _f(r["prob_altri_N"]["N=102"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_placebo": _f(r["prob_battere_placebo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


def misure_semplici(z: pd.Series) -> dict:
    m = E.misure(z)
    return {"sharpe": m["sharpe"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"]}


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    spy, tlt, ief = carica()
    cal = spy.index
    n = len(cal)
    for nome, d in (("TLT", tlt), ("IEF", ief)):
        assert not d["AdjClose"].reindex(cal[cal >= "2015-01-01"]).isna().any(), f"{nome} ha giorni mancanti"
    adjs = spy["Adj Close"]
    r_spy = adjs.pct_change().to_numpy(float)
    ass = {}
    for nome, d in (("TLT", tlt), ("IEF", ief)):
        dd = d.reindex(cal)
        ap = apertura_corretta(dd, "AdjClose")
        ass[nome] = (( ap / dd["AdjClose"].shift(1) - 1).to_numpy(), (dd["AdjClose"] / ap - 1).to_numpy(), dd["AdjClose"].pct_change().to_numpy())
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    pend = {"curta": fred("T10Y3M", cal).to_numpy(float), "lunga": (fred("DGS30", cal) - fred("DGS2", cal)).to_numpy(float)}
    per = cal.to_period("M")
    T0 = [int(np.flatnonzero(per == m)[-1]) for m in pd.unique(per) if pd.Period(PRIMO_SEGNALE, "M") <= m <= pd.Period("2024-11", "M")]
    j0 = int(np.flatnonzero(cal >= INIZIO)[0])
    assert T0[0] == j0 - 1 and cal[T0[0]] == pd.Timestamp("2015-12-31")
    assert not np.isnan(pend["curta"][T0[0] - FINESTRA:T0[-1]]).any() and not np.isnan(pend["lunga"][T0[0] - FINESTRA:T0[-1]]).any(), "pendenza con vuoti"
    seg = {"V1": {t: segnale_binario(pend["curta"], t) for t in T0}, "V3": {t: segnale_binario(pend["lunga"], t) for t in T0},
           "V5": {t: segnale_rango(pend["curta"], t) for t in T0}}
    seg["V2"] = seg["V1"]
    seg["V4"] = {t: 1 - v for t, v in seg["V1"].items()}
    strumento = {"V1": "TLT", "V2": "IEF", "V3": "TLT", "V4": "TLT", "V5": "TLT"}
    idx = cal[j0:]
    c16 = c_all.iloc[j0:]
    c_t = c16.to_numpy(float)
    spy16 = pd.Series(r_spy[j0:], index=idx)
    pos, x, costo, ordini, ris, errori = {}, {}, {}, {}, {}, {}
    for v in strumento:
        try:
            rn, ri, _ = ass[strumento[v]]
            w = pesi_giornalieri(n, seg[v])[j0:]
            pos[v] = w
            xv, cv_, ov = serie_conto(w, rn[j0:], ri[j0:], c_t, 0.0)
            x[v], costo[v], ordini[v] = pd.Series(xv, index=idx), pd.Series(cv_, index=idx), pd.Series(ov, index=idx)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
    # controllo a caso (V6)
    caso = None
    if "V1" in pos:
        rng = np.random.default_rng(SEME)
        p1, m_ = pos["V1"], len(pos["V1"])
        rn, ri, _ = ass["TLT"]
        shs = np.empty(N_CASO)
        for q in range(N_CASO):
            s = int(rng.integers(SPOSTA_MIN, m_ - SPOSTA_MIN + 1))
            pq = np.roll(p1, s)
            xq, _, _ = serie_conto(pq, rn[j0:], ri[j0:], c_t, pq[-1])
            shs[q] = E.sharpe(pd.Series(xq - c_t))
        sh_v1 = E.sharpe(x["V1"] - c16)
        caso = {"mediana": float(np.median(shs)), "p5": float(np.percentile(shs, 5)), "p95": float(np.percentile(shs, 95)), "min": float(shs.min()), "max": float(shs.max()),
                "rango_v1": float((shs < sh_v1).mean()), "v1": sh_v1}
        pd.DataFrame({"sharpe_oltre_contanti": shs}).to_csv(RIS / "controllo_a_caso.csv", index_label="sfasamento")
    tutti = [{"sharpe": E.sharpe(x[v] - c16), "giorni": len(x[v])} for v in x]
    for v in x:
        try:
            ris[v] = valuta(v, x[v], c16, spy16, tutti, caso["p95"] if (caso and v == "V1") else None, caso)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    sz = spy16 - c16
    def anni(z):
        return {int(a): float((1 + z[z.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
    def lettura(f, col):
        try:
            d = pd.read_csv(f, index_col=0, parse_dates=True)[col]
            vault.controlla_serie(d)
            return d
        except Exception:
            return None
    r88 = lettura(QUI.parent / "prova_088" / "risultati" / "rendimenti_giornalieri.csv", "V3_sul_conto")
    r96 = lettura(QUI.parent / "prova_096" / "risultati" / "rendimenti_giornalieri.csv", "V4")
    accanto = {"SPY": {"anni": anni(sz), **misure_semplici(sz)}}
    for nome, k in (("TLT_sempre", "TLT"), ("IEF_sempre", "IEF")):
        z = pd.Series(ass[k][2][j0:], index=idx) - c16
        accanto[nome] = {"anni": anni(z), "corr_spy": float(np.corrcoef(z, sz)[0, 1]), **misure_semplici(z)}
    for v in ris:
        z = x[v] - c16
        a = {"cambi_totali": int(ordini[v].sum()), "costo_medio_per_anno": float(costo[v].sum() / (len(costo[v]) / GIORNI)), "quota_investita_media": float(pos[v].mean()),
             "anni": anni(z), "corr_spy": float(np.corrcoef(z, sz)[0, 1]), "giorno_peggiore": float(z.min())}
        for nome, s in (("corr_88_V3", r88), ("corr_96_V4", r96)):
            q = pd.concat([z, (s.reindex(z.index) - c16) if s is not None else pd.Series(np.nan, index=z.index)], axis=1).dropna()
            a[nome] = float(np.corrcoef(q.iloc[:, 0], q.iloc[:, 1])[0, 1]) if len(q) > 100 else None
        if v in ("V1", "V4"):
            mix = 0.5 * spy16 + 0.5 * x[v]
            try:
                em = E.esame(mix, spy16, contanti=c16)
                a["miscela_50_50"] = {**misure_semplici(mix - c16), "anni_non_positivi": em["esame"]["anni_non_positivi"], "anni": anni(mix - c16),
                                      "prob_battere_spy": em["confronto_spy"]["probabilita_di_battere_lo_spy"], "corr_spy": float(np.corrcoef(mix - c16, sz)[0, 1])}
            except Exception as e:
                a["miscela_50_50"] = {"errore": repr(e)}
        accanto[v] = a
    # salvataggi
    pd.DataFrame({v: x[v] for v in x}).assign(contanti=c16, SPY=spy16).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame({v: pos[v] for v in pos}, index=idx).to_csv(RIS / "posizioni.csv", index_label="Date")
    json.dump({"risultati": ris, "accanto": accanto, "caso": caso, "errori": errori}, (RIS / "risultati.json").open("w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in VARIANTI:
            par = {"descrizione": VARIANTI[v], "comm": COMM, "scarto": SCARTO, "finestra": FINESTRA, "N_sconto": N_SCONTO, "seme": SEME}
            if v == "V6":
                registra(riga_da(v, par, ris.get("V1") and {**ris["V1"], "motivi": []}, "", controllo=True,
                                 note=f"controllo a caso: V1 rango {caso['rango_v1']:.3f}, p95 {caso['p95']:.2f}, mediana {caso['mediana']:.2f}" if caso else "non eseguito"))
            elif v in ris:
                registra(riga_da(v, par, ris[v], int(ordini[v].sum())))
            else:
                registra(riga_da(v, par, None, 0, errore=errori.get(v, "non eseguita")))
    first = next(iter(ris))
    print("SPY tenuto 2016-2024: Sharpe oltre %.2f, annuo oltre %.2f%%, discesa %.1f%%" % (ris[first]["sharpe_spy"], ris[first]["annuo_composto_spy_oltre"] * 100, ris[first]["discesa_spy"] * 100))
    for v, rr in ris.items():
        print(f"{v}: Sh {rr['sharpe']:.2f} annuo_oltre {rr['annuo_composto_oltre']*100:.2f}% disc {rr['discesa_max']*100:.1f}% t {rr['t_robusto']:.2f} p10 {rr['prob_sconto10']:.2f} spy {rr['prob_battere_spy']:.2f} neg {rr['anni_non_positivi']} cambi {accanto[v]['cambi_totali']} corrSPY {accanto[v]['corr_spy']:.2f}")
    if caso:
        print("V6: V1 rango %.3f p95 %.2f mediana %.2f" % (caso["rango_v1"], caso["p95"], caso["mediana"]))
    if errori:
        print("ERRORI:", {k: v[:120] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
