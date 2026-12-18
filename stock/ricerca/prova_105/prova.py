"""Prova 105: il petrolio (WTI, Brent) anticipa lo SPY, segnale di fine mese, esecuzione all'apertura dopo. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_105.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_105.prova --prova    # come sopra senza registrare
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

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
FRED = QUI / "dati_fred"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "(REGOLE.md del 18/12/2026, nessuna modifica in sospeso)"
INIZIO, FINE = "2016-01-04", "2024-12-31"
COMM, SCARTO = 0.0005, 0.0001
GIORNI = 252
SEME = 7
N_CASO, SPOSTA_MIN = 1000, 6
FINESTRA_RANGO, MIN_STORIA = 60, 12
N_DECIDE, N_ALTRI = 6, {"N=8": 8, "N=104": 104}
SCALA = "mesi (segnale all'ultimo giorno di borsa del mese, prezzo del petrolio del giorno di borsa prima); conto su giorni di borsa, 252 l'anno"
VARIANTI = {
    "V1": "SPY se la variazione mensile del WTI <= 0, contanti altrimenti",
    "V2": "come V1 con il Brent",
    "V3": "come V1 con la variazione a 3 mesi del WTI",
    "V4": "il contrario della V1: SPY solo se il WTI e' salito",
    "V5": "quota continua: peso = 1 - rango percentile della variazione mensile del WTI nei 60 mesi prima",
    "V6": "controllo a caso: V1 con i mesi sfasati (1000 sfasamenti >= 6 mesi, seme 7)",
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto6", "prob_N8", "prob_N104",
           "prob_battere_spy", "prob_battere_controllo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def leggi_fred(nome: str) -> pd.Series:
    """Serie FRED fino al 31/12/2024; valori '.' e prezzi <= 0 sono mancanti (e non si usano: vale l'ultimo valido)."""
    d = pd.read_csv(FRED / f"fred_{nome}.csv")
    s = pd.Series(pd.to_numeric(d[nome], errors="coerce").to_numpy(float), index=pd.to_datetime(d["observation_date"]))
    vault.controlla_serie(s, prova=105)
    s = vault.taglia(s)
    s[s <= 0] = np.nan
    return s.dropna()


def carica():
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(spy, prova=105)
    spy = vault.taglia(spy)
    return spy, {"WTI": leggi_fred("DCOILWTICO"), "BRENT": leggi_fred("DCOILBRENTEU")}


# ------------------------------------------------------------------ segnale
def prezzo_fino(s: pd.Series, data) -> float:
    """Ultimo valore valido con data <= data (nessuno sguardo avanti)."""
    i = s.index.searchsorted(pd.Timestamp(data), side="right") - 1
    return float(s.iloc[i]) if i >= 0 else np.nan


def variazione(s: pd.Series, D, mesi: int) -> float:
    """prezzo a D / prezzo del corrispondente giorno `mesi` mesi prima - 1 (giorno non esistente: ultimo del mese)."""
    D = pd.Timestamp(D)
    a, b = prezzo_fino(s, D), prezzo_fino(s, D - pd.DateOffset(months=mesi))
    return float(a / b - 1.0) if np.isfinite(a) and np.isfinite(b) and b > 0 else np.nan


def segnali_mensili(cal: pd.DatetimeIndex, da="1986-01", a="2024-11") -> pd.DataFrame:
    """Per ogni mese: T0 = ultimo giorno di borsa, D = giorno di borsa precedente (ritardo di un giorno).
    Prima di febbraio 1993 (SPY comincia il 29/1/1993) si usano i giorni lavorativi lunedi-venerdi."""
    righe = []
    for m in pd.period_range(da, a, freq="M"):
        if m <= pd.Period("1993-01", "M"):
            g = pd.bdate_range(m.start_time, m.end_time)
        else:
            g = cal[(cal >= m.start_time) & (cal <= m.end_time)]
        t0 = g[-1]
        D = g[-2]
        righe.append({"mese": m, "T0": t0, "D": D})
    return pd.DataFrame(righe)


def rango(passati: list, x: float) -> float:
    p = np.asarray(passati, float)
    return float(((p < x).sum() + 0.5 * (p == x).sum()) / len(p))


def pesi_mensili(sig: pd.DataFrame, serie: dict) -> pd.DataFrame:
    """Variazioni e pesi (SPY) di V1..V5 per ogni mese. La V5 usa solo i mesi PRIMA (mese in corso escluso)."""
    v = {"wti1": [variazione(serie["WTI"], d, 1) for d in sig["D"]],
         "brent1": [variazione(serie["BRENT"], d, 1) for d in sig["D"]],
         "wti3": [variazione(serie["WTI"], d, 3) for d in sig["D"]]}
    out = sig.copy()
    for k, x in v.items():
        out[k] = x
    out["V1"] = np.where(out["wti1"] <= 0, 1.0, 0.0)
    out["V2"] = np.where(out["brent1"] <= 0, 1.0, 0.0)
    out["V3"] = np.where(out["wti3"] <= 0, 1.0, 0.0)
    out["V4"] = 1.0 - out["V1"]
    w5 = []
    var = out["wti1"].to_numpy(float)
    for i in range(len(out)):
        prima = var[max(0, i - FINESTRA_RANGO):i]
        prima = prima[np.isfinite(prima)]
        w5.append(1.0 - rango(prima, var[i]) if len(prima) >= MIN_STORIA and np.isfinite(var[i]) else np.nan)
    out["V5"] = w5
    return out


# ------------------------------------------------------------------ posizioni e conto
def posizioni(cal: pd.DatetimeIndex, T0: list, pesi: np.ndarray) -> np.ndarray:
    """pos[t] = peso SPY tenuto dall'APERTURA del giorno t alla chiusura di t. Il segnale a T0 (righe) vale dall'apertura della riga dopo."""
    n = len(cal)
    pos = np.zeros(n)
    righe = [int(cal.get_loc(t)) for t in T0]
    for k, i0 in enumerate(righe):
        fine = n if k + 1 == len(righe) else righe[k + 1] + 1
        pos[i0 + 1:fine] = pesi[k]
    return pos


def serie_conto(pos: np.ndarray, rn: np.ndarray, ri: np.ndarray, c: np.ndarray, prima: float = 0.0) -> tuple:
    """Conto: notte con la posizione vecchia + giorno con la nuova + interessi sulla quota non investita - costi dell'ordine all'apertura."""
    pv = np.concatenate([[prima], pos[:-1]])
    lordo = pv * rn + pos * ri
    liquidi = 1.0 - (pv + pos) / 2.0
    delta = np.abs(pos - pv)
    return lordo + liquidi * c - delta * (COMM + SCARTO), delta * (COMM + SCARTO), delta > 1e-12


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti, p95, giudica_controllo) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p6 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_DECIDE)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    p_ctl = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=p95) if p95 is not None else float("nan")
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p6 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=6 {p6:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if giudica_controllo and p95 is not None and not m["sharpe"] > p95:
        motivi.append(f"Sharpe sotto il 95 percentile del controllo ({m['sharpe']:.2f} contro {p95:.2f})")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto6": p6, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "prob_battere_controllo": p_ctl,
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


def riga_da(nome, par, r, ops, errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 105, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": str(SEME)}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto6": _f(r["prob_sconto6"]),
            "prob_N8": _f(r["prob_altri_N"]["N=8"]), "prob_N104": _f(r["prob_altri_N"]["N=104"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_controllo": _f(r["prob_battere_controllo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


def controllo_a_caso(w_mensili: np.ndarray, cal, T0, rn, ri, c, j0):
    """Sfasa in modo circolare di s mesi (s a caso fra 6 e m-6, seme 7) i pesi mensili; ritorna gli Sharpe oltre i contanti."""
    rng = np.random.default_rng(SEME)
    m = len(w_mensili)
    sh = np.empty(N_CASO)
    for q in range(N_CASO):
        s = int(rng.integers(SPOSTA_MIN, m - SPOSTA_MIN + 1))
        p = posizioni(cal, T0, np.roll(w_mensili, s))[j0:]
        xq, _, _ = serie_conto(p, rn, ri, c)
        sh[q] = E.sharpe(pd.Series(xq - c))
    return sh


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    spy, serie = carica()
    cal = spy.index
    adj = spy["Adj Close"]
    ap = spy["Open"] * adj / spy["Close"]
    rn_all = (ap / adj.shift(1) - 1).to_numpy(float)
    ri_all = (adj / ap - 1).to_numpy(float)
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    j0 = int(np.flatnonzero(cal >= INIZIO)[0])
    sig = segnali_mensili(cal)
    tab = pesi_mensili(sig, serie)
    ok = tab[(tab["T0"] >= pd.Timestamp("2015-12-01")) & (tab["T0"] <= pd.Timestamp("2024-11-30"))].reset_index(drop=True)
    assert len(ok) == 108 and ok["T0"].iloc[0] == pd.Timestamp("2015-12-31"), "i segnali veri devono essere 108, da fine dicembre 2015"
    assert ok[["V1", "V2", "V3", "V4", "V5"]].notna().all().all(), "pesi mancanti nei segnali veri"
    T0 = list(ok["T0"])
    idx, rn, ri, c = cal[j0:], rn_all[j0:], ri_all[j0:], c_all.to_numpy(float)[j0:]
    spy_r = pd.Series(adj.pct_change().to_numpy(float)[j0:], index=idx)
    c16 = c_all.iloc[j0:]
    pos, x, costo, ordini, errori, ris = {}, {}, {}, {}, {}, {}
    for v in ("V1", "V2", "V3", "V4", "V5"):
        try:
            p = posizioni(cal, T0, ok[v].to_numpy(float))[j0:]
            xv, cv_, ov = serie_conto(p, rn, ri, c)
            pos[v], x[v], costo[v], ordini[v] = p, pd.Series(xv, index=idx), pd.Series(cv_, index=idx), pd.Series(ov, index=idx)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
    caso = None
    if "V1" in x:
        sh = controllo_a_caso(ok["V1"].to_numpy(float), cal, T0, rn, ri, c, j0)
        sh4 = controllo_a_caso(ok["V4"].to_numpy(float), cal, T0, rn, ri, c, j0)
        s1, s4 = E.sharpe(x["V1"] - c16), E.sharpe(x["V4"] - c16)
        caso = {"mediana": float(np.median(sh)), "p5": float(np.percentile(sh, 5)), "p95": float(np.percentile(sh, 95)), "min": float(sh.min()), "max": float(sh.max()),
                "rango_v1": float((sh < s1).mean()), "v1": s1,
                "V4_accanto": {"p95": float(np.percentile(sh4, 95)), "mediana": float(np.median(sh4)), "rango_v4": float((sh4 < s4).mean()), "v4": s4}}
        pd.DataFrame({"sharpe_V1": sh, "sharpe_V4": sh4}).to_csv(RIS / "controllo_a_caso.csv", index_label="sfasamento")
    tutti = [{"sharpe": E.sharpe(x[v] - c16), "giorni": len(x[v])} for v in x]
    for v in x:
        try:
            p95 = caso["p95"] if caso else None
            if v == "V4" and caso:
                p95 = caso["V4_accanto"]["p95"]
            ris[v] = valuta(v, x[v], c16, spy_r, tutti, p95, giudica_controllo=(v == "V1"))
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    try:
        p82 = pd.read_csv(QUI.parent / "prova_082" / "risultati" / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True)["V1"]
        vault.controlla_serie(p82)
    except Exception:
        p82 = None
    sz = spy_r - c16
    accanto = {"SPY_tenuto": {"sharpe": E.sharpe(sz), "anni": {int(a): float((1 + sz[sz.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}}}
    for v in ris:
        z = x[v] - c16
        q = pd.concat([z, sz], axis=1).dropna()
        corr_spy = float(np.corrcoef(q.iloc[:, 0], q.iloc[:, 1])[0, 1])
        corr82 = None
        if p82 is not None:
            q = pd.concat([z, p82.reindex(z.index) - c16], axis=1).dropna()
            corr82 = float(np.corrcoef(q.iloc[:, 0], q.iloc[:, 1])[0, 1]) if len(q) > 100 else None
        mix = 0.5 * spy_r + 0.5 * x[v]
        em = E.esame(mix, spy_r, contanti=c16)
        accanto[v] = {"anni": {int(a): float((1 + z[z.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)},
                      "corr_spy": corr_spy, "corr_82": corr82, "mesi_in_spy": int((ok[v] > 0).sum()), "quota_media_spy": float(pos[v].mean()),
                      "cambi_totali": int(ordini[v].sum()), "costo_medio_per_anno": float(costo[v].sum() / (len(costo[v]) / GIORNI)),
                      "miscela50": {"sharpe": em["misure"]["sharpe"], "annuo_composto_oltre": em["misure"]["annuo_composto"], "discesa": em["misure"]["discesa_max"],
                                    "sharpe_spy": em["confronto_spy"]["misure"]["sharpe"], "discesa_spy": em["confronto_spy"]["misure"]["discesa_max"]}}
    pd.DataFrame({v: x[v] for v in x}).assign(contanti=c16, SPY=spy_r).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame({v: pos[v] for v in pos}, index=idx).to_csv(RIS / "posizioni.csv", index_label="Date")
    ok.assign(mese=ok["mese"].astype(str)).to_csv(RIS / "segnali_mensili.csv", index=False)
    json.dump({"risultati": ris, "accanto": accanto, "caso": caso, "errori": errori}, (RIS / "risultati.json").open("w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in VARIANTI:
            par = {"descrizione": VARIANTI[v], "comm": COMM, "scarto": SCARTO, "N_decide": N_DECIDE, "seme": SEME}
            if v == "V6":
                registra(riga_da(v, par, ris.get("V1") and {**ris["V1"], "motivi": []}, "", controllo=True,
                                 note=f"controllo a caso: V1 rango {caso['rango_v1']:.3f}, p95 {caso['p95']:.2f}, mediana {caso['mediana']:.2f}" if caso else "non eseguito"))
            elif v in ris:
                registra(riga_da(v, par, ris[v], int(ordini[v].sum())))
            else:
                registra(riga_da(v, par, None, 0, errore=errori.get(v, "non eseguita")))
    r0 = ris[next(iter(ris))]
    print("SPY tenuto 2016-2024: Sharpe oltre contanti %.2f, annuo oltre %.2f%%, discesa %.1f%%" % (r0["sharpe_spy"], r0["annuo_composto_spy_oltre"] * 100, r0["discesa_spy"] * 100))
    for v, rr in ris.items():
        print(f"{v}: Sh {rr['sharpe']:.2f} annuo_oltre {rr['annuo_composto_oltre']*100:.2f}% disc {rr['discesa_max']*100:.1f}% t {rr['t_robusto']:.2f} p6 {rr['prob_sconto6']:.2f} p8 {rr['prob_altri_N']['N=8']:.2f} spy {rr['prob_battere_spy']:.2f} neg {rr['anni_non_positivi']} cambi {accanto[v]['cambi_totali']}")
    if caso:
        print("V6: V1 rango %.3f p95 %.2f mediana %.2f | V4 rango %.3f p95 %.2f" % (caso["rango_v1"], caso["p95"], caso["mediana"], caso["V4_accanto"]["rango_v4"], caso["V4_accanto"]["p95"]))
    if errori:
        print("ERRORI:", {k: v[:120] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
