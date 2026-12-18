"""Prova 106: RSP (pesi uguali) contro SPY (capitalizzazione), scelta a fine mese, ordine all'apertura dopo. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_106.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_106.prova --prova    # come sopra senza registrare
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
NOTA_RUN = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--nota=")), "")
COMMIT_REGOLE = "(REGOLE.md del 18/12/2026, nessuna modifica in sospeso)"
INIZIO, FINE = "2016-01-04", "2024-12-31"
PRIMO_SEGNALE, ULTIMO_SEGNALE = "2015-12", "2024-11"
COMM = 0.0005
SCARTO = {"RSP": 0.0002, "SPY": 0.0001}
PRESTITO = 0.01
GIORNI = 252
SEME = 7
N_CASO, SPOSTA_MIN = 1000, 6
N_SCONTO, N_ALTRI = 6, {"N=8": 8, "N=105": 105}
SCALA = "giorni di borsa (righe di SPY.csv); segnale a fine mese dopo la chiusura, ordine all'apertura del giorno dopo; conto su 252 giorni"
VARIANTI = {
    "V1": "tendenza relativa 12 mesi: RSP se D>0 altrimenti SPY",
    "V2": "come V1 con 6 mesi",
    "V3": "il contrario della V1: SPY se D>0 altrimenti RSP",
    "V4": "lungo-corto in pari 12 mesi: D>0 lungo RSP corto SPY, altrimenti il rovescio; prestito 1%",
    "V5": "RSP se SPY sopra media 200 giorni, contanti altrimenti",
    "V6": "controllo a caso: sequenza mensile dei pesi della V1 sfasata (1000 sfasamenti >= 6 mesi, seme 7)",
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto6", "prob_N8", "prob_N105",
           "prob_battere_spy", "prob_battere_controllo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def carica(fonte_rsp: str = "alpaca"):
    """spy (DataFrame), rsp_tot (livello di rendimento totale sul calendario SPY dal 2014-11), apertura e chiusura aggiustate di RSP."""
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    y = pd.read_csv(DATI / "yahoo_RSP.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(spy, prova=106)
    vault.controlla_serie(y, prova=106)
    spy, y = vault.taglia(spy), vault.taglia(y)
    cal = spy.index[spy.index >= "2014-11-01"]
    assert cal.isin(y.index).all(), "Yahoo RSP ha giorni mancanti"
    if fonte_rsp == "yahoo":
        adj = y["AdjClose"].reindex(cal)
        ap = (y["Open"] * y["AdjClose"] / y["Close"]).reindex(cal)
        return spy, adj, ap, adj
    a = pd.read_csv(DATI / "alpaca_RSP_1Day_2016-01-01_2024-12-31_all.csv.gz", index_col=0)
    a.index = pd.to_datetime(a.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    vault.controlla_serie(a, prova=106)
    a = vault.taglia(a)
    assert not a[["Open", "Close"]].isna().any().any() and (a[["Open", "Close"]] > 0).all().all()
    assert spy.index[spy.index >= INIZIO].isin(a.index).all(), "Alpaca RSP ha giorni mancanti"
    chiusura = a["Close"].reindex(cal)
    primo = pd.Timestamp(INIZIO)
    scala = a["Close"].loc[primo] / y["AdjClose"].loc[primo]
    tot = chiusura.copy()
    prima = cal < primo
    tot[prima] = y["AdjClose"].reindex(cal)[prima] * scala          # solo per i segnali (finestre prima del 2016)
    ap = a["Open"].reindex(cal)
    return spy, tot, ap, tot          # la chiusura del 31/12/2015 (agganciata) serve alla notte del primo giorno


# ------------------------------------------------------------------ segnali
def ultimi_di_mese(cal, dal=PRIMO_SEGNALE, al=ULTIMO_SEGNALE):
    per = cal.to_period("M")
    return [int(np.flatnonzero(per == m)[-1]) for m in pd.unique(per) if pd.Period(dal, "M") <= m <= pd.Period(al, "M")]


def differenza(rsp_tot: np.ndarray, spy_tot: np.ndarray, cal, i0: int, mesi: int) -> float:
    """D = rendimento totale RSP - SPY dal fine mese di `mesi` mesi prima fino alla chiusura di T0 (riga i0), usando SOLO le righe fino a i0."""
    per = cal.to_period("M")
    m0 = per[i0] - mesi
    j = np.flatnonzero(per == m0)
    if len(j) == 0 or j[-1] >= i0:
        raise ValueError("finestra non disponibile")
    j0 = int(j[-1])
    return float((rsp_tot[i0] / rsp_tot[j0] - 1) - (spy_tot[i0] / spy_tot[j0] - 1))


def sopra_media(spy_adj: np.ndarray, i0: int, n: int = 200) -> bool:
    return bool(spy_adj[i0] > spy_adj[i0 - n + 1:i0 + 1].mean())


# pesi (RSP, SPY)
def peso_tendenza(D: float, contrario: bool = False) -> tuple:
    rsp = (D <= 0) if contrario else (D > 0)
    return (1.0, 0.0) if rsp else (0.0, 1.0)


def peso_lungo_corto(D: float) -> tuple:
    return (1.0, -1.0) if D > 0 else (-1.0, 1.0)


def posizioni(n: int, segnali: dict, iniziale=(0.0, 0.0)) -> np.ndarray:
    """pos[t] = (peso RSP, peso SPY) dall'APERTURA della riga t alla chiusura; il segnale della riga i0 vale dall'apertura di i0+1."""
    pos = np.zeros((n, 2))
    cur = iniziale
    righe = sorted(segnali)
    k = 0
    for t in range(n):
        while k < len(righe) and righe[k] < t:
            cur = segnali[righe[k]]
            k += 1
        pos[t] = cur
    return pos


def serie_conto(pos, rn, ri, c, prima, prestito=PRESTITO):
    """rn, ri = rendimenti notte (chiusura t-1 -> apertura t) e giorno (apertura -> chiusura), colonne (RSP, SPY).
    Conto = notte con posizione vecchia + giorno con la nuova + contanti sulla quota netta non investita (ricavato dello scoperto compreso) - costi - prestito."""
    pv = np.vstack([prima[None, :], pos[:-1]])
    lordo = (pv * rn).sum(axis=1) + (pos * ri).sum(axis=1)
    liquidi = 1.0 - (pv.sum(axis=1) + pos.sum(axis=1)) / 2.0
    delta = np.abs(pos - pv)
    costo = delta[:, 0] * (COMM + SCARTO["RSP"]) + delta[:, 1] * (COMM + SCARTO["SPY"])
    corto = (np.minimum(pv, 0).sum(axis=1) + np.minimum(pos, 0).sum(axis=1)) / 2.0
    pres = -corto * prestito / GIORNI
    return lordo + liquidi * c - costo - pres, costo, delta.sum(axis=1) > 1e-12


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti, soglia_controllo, caso) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p6 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    p_ctr = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=soglia_controllo) if soglia_controllo is not None else float("nan")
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
    if nome == "V1" and caso is not None and not m["sharpe"] > caso["p95"]:
        motivi.append(f"Sharpe sotto il 95 percentile del controllo ({m['sharpe']:.2f} contro {caso['p95']:.2f})")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto6": p6, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "prob_battere_controllo": p_ctr, "asimmetria": m["asimmetria"], "curtosi": m["curtosi"],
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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 106, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300] + (" | " + NOTA_RUN if NOTA_RUN else "")}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto6": _f(r["prob_sconto6"]),
            "prob_N8": _f(r["prob_altri_N"]["N=8"]), "prob_N105": _f(r["prob_altri_N"]["N=105"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_controllo": _f(r["prob_battere_controllo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "") + (" | " + NOTA_RUN if NOTA_RUN else "")
    return riga


# ------------------------------------------------------------------ principale
def prepara(fonte="alpaca"):
    spy, rsp_tot, rsp_ap, rsp_cl = carica(fonte)
    cal = spy.index[spy.index >= "2014-11-01"]
    s = spy.reindex(cal)
    spy_adj = s["Adj Close"]
    spy_ap = s["Open"] * s["Adj Close"] / s["Close"]
    rn = np.column_stack([(rsp_ap / rsp_cl.shift(1) - 1).to_numpy(), (spy_ap / spy_adj.shift(1) - 1).to_numpy()])
    ri = np.column_stack([(rsp_cl / rsp_ap - 1).to_numpy(), (spy_adj / spy_ap - 1).to_numpy()])
    return cal, rsp_tot.to_numpy(float), spy_adj.to_numpy(float), rn, ri


def segnali_pesi(cal, rsp_tot, spy_adj):
    T0 = ultimi_di_mese(cal)
    seg = {v: {} for v in ("V1", "V2", "V3", "V4", "V5")}
    for t0 in T0:
        d12, d6 = differenza(rsp_tot, spy_adj, cal, t0, 12), differenza(rsp_tot, spy_adj, cal, t0, 6)
        seg["V1"][t0] = peso_tendenza(d12)
        seg["V2"][t0] = peso_tendenza(d6)
        seg["V3"][t0] = peso_tendenza(d12, contrario=True)
        seg["V4"][t0] = peso_lungo_corto(d12)
        seg["V5"][t0] = (1.0, 0.0) if sopra_media(spy_adj, t0) else (0.0, 0.0)
    return T0, seg


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, rsp_tot, spy_adj, rn_all, ri_all = prepara("alpaca")
    n = len(cal)
    T0, seg = segnali_pesi(cal, rsp_tot, spy_adj)
    assert cal[T0[0]] == pd.Timestamp("2015-12-31") and cal[T0[-1]] <= pd.Timestamp("2024-11-30")
    j0 = int(np.flatnonzero(cal >= INIZIO)[0])
    assert T0[0] == j0 - 1
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    idx = cal[j0:]
    rn, ri, c_t = rn_all[j0:], ri_all[j0:], c_all.to_numpy(float)[j0:]
    prima = np.zeros(2)
    pos, x, costo, ordini, ris, errori = {}, {}, {}, {}, {}, {}
    for v in seg:
        p = posizioni(n, seg[v])[j0:]
        pos[v] = p
        xv, cv_, ov = serie_conto(p, rn, ri, c_t, prima)
        x[v], costo[v], ordini[v] = pd.Series(xv, index=idx), pd.Series(cv_, index=idx), pd.Series(ov, index=idx)
    spy16 = pd.Series(spy_adj[j0:] / spy_adj[j0 - 1:-1] - 1, index=idx)
    rsp16 = pd.Series(rsp_tot[j0:] / rsp_tot[j0 - 1:-1] - 1, index=idx)
    c16 = c_all.iloc[j0:]
    # controllo a caso (V6): sequenza mensile dei pesi della V1 spostata in modo circolare
    rng = np.random.default_rng(SEME)
    W = np.array([seg["V1"][t] for t in T0])
    shs = np.empty(N_CASO)
    for q in range(N_CASO):
        s = int(rng.integers(SPOSTA_MIN, len(W) - SPOSTA_MIN + 1))
        Wq = np.roll(W, s, axis=0)
        pq = posizioni(n, {t: tuple(Wq[k]) for k, t in enumerate(T0)})[j0:]
        xq, _, _ = serie_conto(pq, rn, ri, c_t, prima)
        shs[q] = E.sharpe(pd.Series(xq - c_t))
    sh_v1 = E.sharpe(x["V1"] - c16)
    caso = {"mediana": float(np.median(shs)), "p5": float(np.percentile(shs, 5)), "p95": float(np.percentile(shs, 95)), "min": float(shs.min()), "max": float(shs.max()),
            "rango_v1": float((shs < sh_v1).mean()), "v1": sh_v1}
    pd.DataFrame({"sharpe_oltre_contanti": shs}).to_csv(RIS / "controllo_a_caso.csv", index_label="sfasamento")
    tutti = [{"sharpe": E.sharpe(x[v] - c16), "giorni": len(x[v])} for v in x]
    for v in x:
        try:
            ris[v] = valuta(v, x[v], c16, spy16, tutti, caso["p95"] if v == "V1" else None, caso)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    accanto = {}
    sz = spy16 - c16
    rz = rsp16 - c16
    for nome, serie in (("RSP_tenuto", rsp16), ("SPY_tenuto", spy16)):
        e = E.esame(serie, spy16, contanti=c16)
        accanto[nome] = {"sharpe": e["misure"]["sharpe"], "annuo_composto_oltre": e["misure"]["annuo_composto"], "discesa": e["misure"]["discesa_max"],
                         "t_robusto": e["in_vigore"]["t_robusto"], "anni_non_positivi": e["esame"]["anni_non_positivi"]}
    sh_rsp = accanto["RSP_tenuto"]["sharpe"]
    for v in ris:
        z = x[v] - c16
        anni = {int(a): float((1 + z[z.index.year == a]).prod() - 1) for a in (2018, 2020, 2022, 2023)}
        anni_spy = {int(a): float((1 + sz[sz.index.year == a]).prod() - 1) for a in (2018, 2020, 2022, 2023)}
        anni_rsp = {int(a): float((1 + rz[rz.index.year == a]).prod() - 1) for a in (2018, 2020, 2022, 2023)}
        accanto[v] = {"cambi_per_anno": {int(a): int(g.sum()) for a, g in ordini[v].groupby(ordini[v].index.year)}, "cambi_totali": int(ordini[v].sum()),
                      "anni_variante": anni, "anni_spy": anni_spy, "anni_rsp": anni_rsp, "corr_con_spy": float(z.corr(sz)),
                      "costo_medio_per_anno": float(costo[v].sum() / (len(costo[v]) / GIORNI)),
                      "prob_battere_rsp_tenuto": E.prob_non_fortuna(ris[v]["sharpe"], ris[v]["giorni_efficaci"], ris[v]["asimmetria"], ris[v]["curtosi"], soglia_annua=sh_rsp),
                      "quota_rsp_media": float(pos[v][:, 0].mean()), "quota_spy_media": float(pos[v][:, 1].mean())}
    # V4 con prestito 0% e 3%
    for pr in (0.0, 0.03):
        xp, _, _ = serie_conto(pos["V4"], rn, ri, c_t, prima, prestito=pr)
        accanto[f"V4_prestito_{int(pr*100)}%"] = {"sharpe": E.sharpe(pd.Series(xp - c_t)), "annuo_composto_oltre": float((1 + pd.Series(xp - c_t)).prod() ** (GIORNI / len(xp)) - 1)}
    # V1 con RSP tutto Yahoo (controllo dei dati)
    cal_y, rt_y, sa_y, rn_y, ri_y = prepara("yahoo")
    _, seg_y = segnali_pesi(cal_y, rt_y, sa_y)
    py = posizioni(len(cal_y), seg_y["V1"])[j0:]
    xy, _, _ = serie_conto(py, rn_y[j0:], ri_y[j0:], c_t, prima)
    accanto["V1_RSP_Yahoo"] = {"sharpe": E.sharpe(pd.Series(xy - c_t)), "mesi_diversi": int(sum(seg_y["V1"][t] != seg["V1"][t] for t in T0))}
    # salvataggi
    pd.DataFrame({v: x[v] for v in x}).assign(contanti=c16, SPY=spy16, RSP=rsp16).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame({f"{v}_{k}": pos[v][:, i] for v in pos for i, k in enumerate(("RSP", "SPY"))}, index=idx).to_csv(RIS / "posizioni.csv", index_label="Date")
    json.dump({"risultati": ris, "accanto": accanto, "caso": caso, "errori": errori}, (RIS / "risultati.json").open("w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in VARIANTI:
            par = {"descrizione": VARIANTI[v], "comm": COMM, "scarto": SCARTO, "prestito": PRESTITO if v == "V4" else 0, "N_sconto": N_SCONTO, "seme": SEME}
            if v == "V6":
                registra(riga_da(v, par, ris.get("V1") and {**ris["V1"], "motivi": [], "anni_non_positivi": ris["V1"]["anni_non_positivi"]}, "", controllo=True,
                                 note=f"controllo a caso: V1 rango {caso['rango_v1']:.3f}, p95 {caso['p95']:.2f}, mediana {caso['mediana']:.2f}"))
            elif v in ris:
                registra(riga_da(v, par, ris[v], int(ordini[v].sum())))
            else:
                registra(riga_da(v, par, None, 0, errore=errori.get(v, "non eseguita")))
    r0 = ris[next(iter(ris))]
    print("SPY tenuto: Sharpe oltre %.2f, annuo oltre %.2f%%, discesa %.1f%% | RSP tenuto: Sharpe %.2f annuo %.2f%%" % (
        r0["sharpe_spy"], r0["annuo_composto_spy_oltre"] * 100, r0["discesa_spy"] * 100, sh_rsp, accanto["RSP_tenuto"]["annuo_composto_oltre"] * 100))
    for v, rr in ris.items():
        print(f"{v}: Sh {rr['sharpe']:.2f} annuo_oltre {rr['annuo_composto_oltre']*100:.2f}% disc {rr['discesa_max']*100:.1f}% t {rr['t_robusto']:.2f} p6 {rr['prob_sconto6']:.2f} spy {rr['prob_battere_spy']:.2f} neg {rr['anni_non_positivi']} cambi {accanto[v]['cambi_totali']}")
    print("V6: V1 rango %.3f p95 %.2f mediana %.2f | V1 con RSP Yahoo: Sh %.2f" % (caso["rango_v1"], caso["p95"], caso["mediana"], accanto["V1_RSP_Yahoo"]["sharpe"]))
    if errori:
        print("ERRORI:", {k: v[:120] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
