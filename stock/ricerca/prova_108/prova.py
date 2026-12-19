"""Prova 108: la rotazione con la leva (SPY sopra la media a 200 giorni = fondo a leva, sotto = contanti o IEF). Regole: REGOLE.md.

    python3 -m stock.ricerca.prova_108.prova            # 7 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_108.prova --prova    # come sopra senza registrare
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
from stock.ricerca.dati_comuni import giornalieri_yahoo
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
NOTA_RUN = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--nota=")), "")
COMMIT_REGOLE = "951b648 (REGOLE.md del 19/12/2026)"
INIZIO, FINE = "2016-01-04", "2024-12-31"
COMM = 0.0005
SCARTO = {"SPY": 0.0001, "IEF": 0.0001, "SSO": 0.0002, "SPXL": 0.0002}
ATTIVI = ["SPY", "SSO", "SPXL", "IEF"]
GIORNI = 252
SEME = 108
N_CASO, SPOSTA_MIN = 1000, 126
N_SCONTO = 7
N_ALTRI = {"N=10": 10, "N=107": 107}
MEDIA, BANDA = 200, 0.01
SCALA = "giorni di borsa (righe di SPY.csv); stato alla chiusura di t, ordine all'apertura di t+1; conto su 252 giorni"
VARIANTI = {
    "V1": "SSO se ACCESO, contanti altrimenti",
    "V2": "SPXL se ACCESO, contanti altrimenti",
    "V3": "SSO se ACCESO, IEF altrimenti",
    "V4": "SPXL se ACCESO, IEF altrimenti",
    "V5": "SSO con banda 1% (entra sopra media*1,01, esce sotto media*0,99), contanti fuori",
    "V6": "SPY senza leva se ACCESO, contanti altrimenti",
    "V7": "controllo a caso: stato ACCESO della V1 sfasato (1000 sfasamenti >= 126 giorni, seme 108)",
}
# pesi (SPY, SSO, SPXL, IEF) quando ACCESO / SPENTO
PESI = {
    "V1": ((0, 1, 0, 0), (0, 0, 0, 0)), "V2": ((0, 0, 1, 0), (0, 0, 0, 0)), "V3": ((0, 1, 0, 0), (0, 0, 0, 1)),
    "V4": ((0, 0, 1, 0), (0, 0, 0, 1)), "V5": ((0, 1, 0, 0), (0, 0, 0, 0)), "V6": ((1, 0, 0, 0), (0, 0, 0, 0)),
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto7", "prob_N10", "prob_N107",
           "prob_battere_spy", "prob_battere_controllo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def carica():
    """Calendario = righe di SPY.csv fino al 31/12/2024; prezzi aggiustati (apertura e chiusura) di SPY, SSO, SPXL, IEF sullo stesso calendario."""
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(spy, prova=108)
    spy = vault.taglia(spy)
    cal = spy.index
    yh = giornalieri_yahoo(["SSO", "SPXL"])
    ief = pd.read_csv(DATI / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(ief, prova=108)
    ief = vault.taglia(ief)
    ief["AdjOpen"] = ief["Open"] * ief["AdjClose"] / ief["Close"]
    cl = pd.DataFrame(index=cal)
    ap = pd.DataFrame(index=cal)
    cl["SPY"], ap["SPY"] = spy["Adj Close"], spy["Open"] * spy["Adj Close"] / spy["Close"]
    for s, d in (("SSO", yh["SSO"]), ("SPXL", yh["SPXL"]), ("IEF", ief)):
        vault.controlla_serie(d, prova=108)
        cl[s], ap[s] = d["AdjClose"].reindex(cal), d["AdjOpen"].reindex(cal)
    return cal, cl, ap


# ------------------------------------------------------------------ segnali
def media_200(adj: np.ndarray, n: int = MEDIA) -> np.ndarray:
    """Media semplice delle ultime n chiusure comprese t; NaN prima della riga n-1. Usa solo righe <= t."""
    s = pd.Series(adj).rolling(n).mean().to_numpy()
    return s


def stato_acceso(adj: np.ndarray) -> np.ndarray:
    """ACCESO alla chiusura di t se AdjClose > media delle ultime 200 AdjClose (t compreso); prima della 200a riga SPENTO."""
    m = media_200(adj)
    return np.where(np.isnan(m), False, adj > m)


def stato_banda(adj: np.ndarray, banda: float = BANDA) -> np.ndarray:
    """Si entra se > media*(1+banda), si esce se < media*(1-banda), nel mezzo resta lo stato di prima; parte SPENTO; usa solo righe <= t."""
    m = media_200(adj)
    st = np.zeros(len(adj), bool)
    cur = False
    for t in range(len(adj)):
        if not np.isnan(m[t]):
            if adj[t] > m[t] * (1 + banda):
                cur = True
            elif adj[t] < m[t] * (1 - banda):
                cur = False
        st[t] = cur
    return st


def pesi_da_stato(stato: np.ndarray, acceso, spento) -> np.ndarray:
    """target[t] = pesi decisi alla chiusura di t (valgono dall'apertura di t+1)."""
    return np.where(stato[:, None], np.array(acceso, float)[None, :], np.array(spento, float)[None, :])


def posizioni(target: np.ndarray) -> np.ndarray:
    """pos[t] = peso dall'APERTURA della riga t alla sua chiusura = target[t-1]; la riga 0 parte dai contanti."""
    pos = np.zeros_like(target)
    pos[1:] = target[:-1]
    return pos


def serie_conto(pos, rn, ri, c, prima, scarto=SCARTO):
    """rn, ri = rendimenti notte (chiusura t-1 -> apertura t) e giorno (apertura -> chiusura), colonne ATTIVI.
    Conto = notte con la posizione vecchia + giorno con la nuova + contanti sulla quota non investita - costi per gamba."""
    pv = np.vstack([prima[None, :], pos[:-1]])
    lordo = (pv * rn).sum(axis=1) + (pos * ri).sum(axis=1)
    liquidi = 1.0 - (pv.sum(axis=1) + pos.sum(axis=1)) / 2.0
    delta = np.abs(pos - pv)
    ct = np.array([COMM + scarto[a] for a in ATTIVI])
    costo = (delta * ct[None, :]).sum(axis=1)
    return lordo + liquidi * c - costo, costo, delta.sum(axis=1) > 1e-12


def rendimenti(cl: pd.DataFrame, ap: pd.DataFrame):
    rn = (ap / cl.shift(1) - 1).to_numpy(float)
    ri = (cl / ap - 1).to_numpy(float)
    return np.nan_to_num(rn), np.nan_to_num(ri)


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti, caso, sh_spy_ref, cambi_anno) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p7 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    p_ctr = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=caso["p95"]) if nome == "V1" else float("nan")
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not m["sharpe"] >= sh_spy_ref:
        motivi.append(f"Sharpe oltre i contanti {m['sharpe']:.2f} sotto quello dello SPY {sh_spy_ref:.2f}")
    if not p7 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=7 {p7:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1" and not m["sharpe"] > caso["p95"]:
        motivi.append(f"Sharpe sotto il 95 percentile del controllo ({m['sharpe']:.2f} contro {caso['p95']:.2f})")
    if cambi_anno > 12:
        motivi.append(f"{cambi_anno:.1f} cambi l'anno (piu' di 12)")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto7": p7, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "prob_battere_controllo": p_ctr, "asimmetria": m["asimmetria"], "curtosi": m["curtosi"],
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "cambi_anno": cambi_anno,
            "motivi": motivi, "passa": not motivi}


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
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome, par, r, ops, errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 108, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": str(SEME)}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300] + (" | " + NOTA_RUN if NOTA_RUN else "")}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto7": _f(r["prob_sconto7"]),
            "prob_N10": _f(r["prob_altri_N"]["N=10"]), "prob_N107": _f(r["prob_altri_N"]["N=107"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_controllo": _f(r["prob_battere_controllo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "") + (" | " + NOTA_RUN if NOTA_RUN else "")
    return riga


# ------------------------------------------------------------------ principale
def stati_e_pesi(cl: pd.DataFrame):
    adj = cl["SPY"].to_numpy(float)
    ac, ba = stato_acceso(adj), stato_banda(adj)
    tg = {v: pesi_da_stato(ba if v == "V5" else ac, *PESI[v]) for v in PESI}
    return ac, ba, tg


def corsa(x_pos, rn, ri, c, j0, j1, scarto=SCARTO):
    """Serie del conto sulle righe j0..j1-1 partendo dai contanti (prima=0)."""
    p = x_pos[j0:j1]
    return serie_conto(p, rn[j0:j1], ri[j0:j1], c[j0:j1], np.zeros(len(ATTIVI)), scarto)


def misure_semplici(x: pd.Series, c: pd.Series, spy_r: pd.Series) -> dict:
    z = x - c
    m = E.misure(z)
    ms = E.misure(spy_r - c)
    anni = {int(a): float((1 + g).prod() - 1) for a, g in z.groupby(z.index.year)}
    return {"giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_oltre": m["annuo_composto"], "discesa": m["discesa_max"],
            "sharpe_spy": ms["sharpe"], "annuo_spy_oltre": ms["annuo_composto"], "anni_negativi": [a for a, v in anni.items() if not v > 0]}


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, cl, ap = carica()
    assert cal.max() <= pd.Timestamp(FINE)
    n = len(cal)
    ac, ba, tg = stati_e_pesi(cl)
    pos_all = {v: posizioni(tg[v]) for v in tg}
    rn, ri = rendimenti(cl, ap)
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c_np = c_all.to_numpy(float)
    j0 = int(np.flatnonzero(cal >= INIZIO)[0])
    idx = cal[j0:]
    # controlli di copertura dati (2016-2024): niente buchi nei fondi
    assert not cl.iloc[j0 - 1:].isna().any().any() and not ap.iloc[j0:].isna().any().any(), "fondi con giorni mancanti"
    assert ac[j0 - 1] in (True, False) and not np.isnan(media_200(cl["SPY"].to_numpy(float))[j0 - 1]), "media a 200 giorni non disponibile al 31/12/2015"
    x, costo, ordini, ris, errori = {}, {}, {}, {}, {}
    for v in tg:
        xv, cv, ov = corsa(pos_all[v], rn, ri, c_np, j0, n)
        x[v], costo[v], ordini[v] = pd.Series(xv, index=idx), pd.Series(cv, index=idx), pd.Series(ov, index=idx)
    spy16 = pd.Series(cl["SPY"].to_numpy(float)[j0:] / cl["SPY"].to_numpy(float)[j0 - 1:-1] - 1, index=idx)
    sso16 = pd.Series(cl["SSO"].to_numpy(float)[j0:] / cl["SSO"].to_numpy(float)[j0 - 1:-1] - 1, index=idx)
    spxl16 = pd.Series(cl["SPXL"].to_numpy(float)[j0:] / cl["SPXL"].to_numpy(float)[j0 - 1:-1] - 1, index=idx)
    c16 = c_all.iloc[j0:]
    # V7: sequenza dello stato ACCESO (dal 31/12/2015 al 30/12/2024) sfasata in modo circolare
    rng = np.random.default_rng(SEME)
    S = ac[j0 - 1:n - 1]            # stato che vale per le righe j0..n-1 (decisione alla chiusura del giorno prima)
    L = len(S)
    pa, ps = np.array(PESI["V1"][0], float), np.array(PESI["V1"][1], float)
    shs = np.empty(N_CASO)
    for q in range(N_CASO):
        s = int(rng.integers(SPOSTA_MIN, L - SPOSTA_MIN + 1))
        Sq = np.roll(S, s)
        pq = np.where(Sq[:, None], pa[None, :], ps[None, :])     # pq[k] = peso della riga j0+k (gia' decisa)
        xq, _, _ = serie_conto(pq, rn[j0:], ri[j0:], c_np[j0:], np.zeros(len(ATTIVI)))
        shs[q] = E.sharpe(pd.Series(xq - c_np[j0:]))
    sh_v1 = E.sharpe(x["V1"] - c16)
    caso = {"mediana": float(np.median(shs)), "p5": float(np.percentile(shs, 5)), "p95": float(np.percentile(shs, 95)), "min": float(shs.min()), "max": float(shs.max()),
            "rango_v1": float((shs < sh_v1).mean()), "v1": sh_v1}
    pd.DataFrame({"sharpe_oltre_contanti": shs}).to_csv(RIS / "controllo_a_caso.csv", index_label="sfasamento")
    ex_spy = E.misure(spy16 - c16)
    sh_spy = ex_spy["sharpe"]
    tutti = [{"sharpe": E.sharpe(x[v] - c16), "giorni": len(x[v])} for v in x]
    anni_n = len(idx) / GIORNI
    for v in x:
        try:
            ris[v] = valuta(v, x[v], c16, spy16, tutti, caso, sh_spy, float(ordini[v].sum() / anni_n))
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # V6 contro V1: la leva aggiunge?
    if "V1" in ris and "V6" in ris and ris["V6"]["sharpe"] > ris["V1"]["sharpe"]:
        ris["V1"]["motivi"].append("la V6 (senza leva) ha Sharpe piu' alto della V1: la leva non aggiunge")
        ris["V1"]["passa"] = False
    # accanto, senza giudicare
    accanto = {}
    sz = spy16 - c16
    for nome, serie in (("SPY_tenuto", spy16), ("SSO_tenuto", sso16), ("SPXL_tenuto", spxl16)):
        e = E.esame(serie, spy16, contanti=c16)
        accanto[nome] = {"sharpe": e["misure"]["sharpe"], "annuo_composto_oltre": e["misure"]["annuo_composto"], "discesa": e["misure"]["discesa_max"],
                         "t_robusto": e["in_vigore"]["t_robusto"], "anni_non_positivi": e["esame"]["anni_non_positivi"]}
    scarto2 = {k: 2 * v for k, v in SCARTO.items()}
    for v in ris:
        z = x[v] - c16
        anni = {int(a): float((1 + z[z.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
        anni_spy = {int(a): float((1 + sz[sz.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
        x2, _, _ = corsa(pos_all[v], rn, ri, c_np, j0, n, scarto2)
        z2 = pd.Series(x2, index=idx) - c16
        accanto[v] = {"cambi_per_anno": {int(a): int(g.sum()) for a, g in ordini[v].groupby(ordini[v].index.year)}, "cambi_totali": int(ordini[v].sum()),
                      "anni_variante": anni, "anni_spy": anni_spy, "corr_con_spy": float(z.corr(sz)),
                      "costo_medio_per_anno": float(costo[v].sum() / anni_n),
                      "scarto_raddoppiato": {"sharpe": E.sharpe(z2), "annuo_composto_oltre": float((1 + z2).prod() ** (GIORNI / len(z2)) - 1)},
                      "prob_battere_SSO_tenuto": E.prob_non_fortuna(ris[v]["sharpe"], ris[v]["giorni_efficaci"], ris[v]["asimmetria"], ris[v]["curtosi"],
                                                                   soglia_annua=accanto["SSO_tenuto"]["sharpe"]),
                      "prob_battere_SPXL_tenuto": E.prob_non_fortuna(ris[v]["sharpe"], ris[v]["giorni_efficaci"], ris[v]["asimmetria"], ris[v]["curtosi"],
                                                                    soglia_annua=accanto["SPXL_tenuto"]["sharpe"])}
    # seconda storia: V1 2007-2015 e V2 2009-2015 (solo riportata)
    seconda = {}
    for v, ini in (("V1", "2007-01-03"), ("V2", "2009-01-02")):
        a0, a1 = int(np.flatnonzero(cal >= ini)[0]), int(np.flatnonzero(cal >= INIZIO)[0])
        assert not cl[["SPY", "SSO" if v == "V1" else "SPXL"]].iloc[a0 - 1:a1].isna().any().any()
        xv, _, _ = corsa(pos_all[v], rn, ri, c_np, a0, a1)
        ii = cal[a0:a1]
        cc = c_all.iloc[a0:a1]
        sp = pd.Series(cl["SPY"].to_numpy(float)[a0:a1] / cl["SPY"].to_numpy(float)[a0 - 1:a1 - 1] - 1, index=ii)
        seconda[v] = {"dal": str(ii[0].date()), "al": str(ii[-1].date()), **misure_semplici(pd.Series(xv, index=ii), cc, sp)}
    # controllo UPRO contro SPXL (2016-2024, rendimenti giornalieri)
    a = pd.read_csv(DATI / "alpaca_UPRO_1Day_2016-01-01_2024-12-31_all.csv.gz", index_col=0)
    a.index = pd.to_datetime(a.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    vault.controlla_serie(a, prova=108)
    a = vault.taglia(a)
    ru = a["Close"].pct_change().dropna()
    rs = cl["SPXL"].pct_change().reindex(ru.index).dropna()
    corr_upro = float(ru.reindex(rs.index).corr(rs))
    # salvataggi
    pd.DataFrame({v: x[v] for v in x}).assign(contanti=c16, SPY=spy16, SSO=sso16, SPXL=spxl16).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame({f"{v}_{k}": pos_all[v][j0:, i] for v in pos_all for i, k in enumerate(ATTIVI)}, index=idx).to_csv(RIS / "posizioni.csv", index_label="Date")
    json.dump({"risultati": ris, "accanto": accanto, "caso": caso, "seconda_storia": seconda, "corr_upro_spxl": corr_upro, "errori": errori},
              (RIS / "risultati.json").open("w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in VARIANTI:
            par = {"descrizione": VARIANTI[v], "comm": COMM, "scarto": SCARTO, "pesi_acceso_spento": PESI.get(v), "media": MEDIA, "banda": BANDA if v == "V5" else 0,
                   "N_sconto": N_SCONTO, "seme": SEME}
            if v == "V7":
                registra(riga_da(v, par, ris.get("V1") and {**ris["V1"], "motivi": [], "anni_non_positivi": ris["V1"]["anni_non_positivi"]}, "", controllo=True,
                                 note=f"controllo a caso: V1 rango {caso['rango_v1']:.3f}, p95 {caso['p95']:.2f}, mediana {caso['mediana']:.2f} (riga con i numeri della V1)"))
            elif v in ris:
                registra(riga_da(v, par, ris[v], int(ordini[v].sum())))
            else:
                registra(riga_da(v, par, None, 0, errore=errori.get(v, "non eseguita")))
    print("SPY tenuto: Sharpe oltre %.2f, annuo oltre %.2f%%, discesa %.1f%% | SSO tenuto Sh %.2f | SPXL tenuto Sh %.2f" % (
        sh_spy, ex_spy["annuo_composto"] * 100, ex_spy["discesa_max"] * 100, accanto["SSO_tenuto"]["sharpe"], accanto["SPXL_tenuto"]["sharpe"]))
    for v, rr in ris.items():
        print(f"{v}: Sh {rr['sharpe']:.2f} annuo_oltre {rr['annuo_composto_oltre']*100:.1f}% disc {rr['discesa_max']*100:.0f}% t {rr['t_robusto']:.2f} p7 {rr['prob_sconto7']:.2f} spy {rr['prob_battere_spy']:.2f} neg {rr['anni_non_positivi']} cambi/anno {rr['cambi_anno']:.1f} {'PASSA' if rr['passa'] else 'no'}")
    print("V7: V1 rango %.3f p95 %.2f mediana %.2f | UPRO~SPXL corr %.4f" % (caso["rango_v1"], caso["p95"], caso["mediana"], corr_upro))
    print("Seconda storia:", {k: (round(s["sharpe"], 2), round(s["sharpe_spy"], 2), s["anni_negativi"]) for k, s in seconda.items()})
    if errori:
        print("ERRORI:", {k: v[:120] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
