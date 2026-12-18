"""Prova 101: tassi reali e dollaro decidono oro (GLD) ed emergenti (EEM). Fine mese, esecuzione all'apertura dopo. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_101.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_101.prova --prova    # come sopra senza registrare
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
PRIMO_SEGNALE, ULTIMO_SEGNALE = "2015-12", "2024-11"
COMM = 0.0005
SCARTO = 0.0002           # GLD ed EEM
GIORNI = 252
SEME = 7
N_CASO, SPOSTA_MIN = 1000, 126
MEDIA = 5
N_SCONTO, N_ALTRI = 10, {"N=6": 6, "N=101": 101}
RITARDO_DOLLARO = pd.Timedelta(days=7)
SCALA = "giorni di borsa (righe di SPY.csv); segnale a fine mese dopo la chiusura, ordine all'apertura del giorno dopo; conto su 252 giorni"
# variante: (strumento, finestra, quali indicatori devono essere in calo)
VARIANTI = {
    "V1": ("GLD", 63, ("tasso",)),
    "V2": ("GLD", 126, ("tasso",)),
    "V3": ("GLD", 63, ("dollaro",)),
    "V4": ("GLD", 63, ("tasso", "dollaro")),
    "V5": ("EEM", 63, ("dollaro",)),
}
DESCR = {
    "V1": "GLD se il tasso reale e' sceso in 63 giorni", "V2": "come V1 con 126 giorni", "V3": "GLD se l'indice del dollaro e' sceso in 63 giorni",
    "V4": "GLD solo se tasso reale e dollaro in calo a 63 giorni", "V5": "EEM se l'indice del dollaro e' sceso in 63 giorni",
    "V6": "controllo a caso: sequenza di V1 sfasata (1000 sfasamenti >= 126 giorni, seme 7)",
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto10", "prob_N6", "prob_N101",
           "prob_battere_spy", "prob_battere_placebo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def leggi_fred(nome: str) -> pd.Series:
    d = pd.read_csv(FRED / f"p101_fred_{nome}.csv", index_col=0, parse_dates=True)[nome]
    d = pd.to_numeric(d, errors="coerce").dropna()
    vault.controlla_serie(d, prova=101)
    return vault.taglia(d)


def carica() -> dict:
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    gld = pd.read_csv(DATI / "p61_yahoo_GLD.csv", index_col=0, parse_dates=True)
    eem = pd.read_csv(DATI / "alpaca_EEM_1Day_2015-01-01_2024-12-31_all.csv.gz")
    eem.index = pd.to_datetime(eem["ora"].str[:10])
    eem = eem[["Open", "Close"]].rename(columns={"Close": "AdjClose"})
    eem["Close"] = eem["AdjClose"]
    gld_ctrl = pd.read_csv(DATI / "alpaca_GLD_1Day_2015-01-01_2024-12-31_all.csv.gz")
    gld_ctrl.index = pd.to_datetime(gld_ctrl["ora"].str[:10])
    out = {"SPY": spy, "GLD": gld, "EEM": eem, "GLD_ctrl": gld_ctrl[["Close"]], "DFII10": leggi_fred("DFII10"), "DTWEXBGS": leggi_fred("DTWEXBGS")}
    for k, d in out.items():
        vault.controlla_serie(d, prova=101)
        out[k] = vault.taglia(d)
    return out


# ------------------------------------------------------------------ segnali
def variazione(oss: pd.Series, ultima_data, k: int) -> float:
    """Media delle ultime 5 osservazioni con data <= ultima_data meno la media delle 5 osservazioni di k osservazioni prima. Usa solo osservazioni con data <= ultima_data."""
    s = oss[oss.index <= ultima_data]
    if len(s) < k + MEDIA:
        return float("nan")
    m = s.to_numpy(float)
    return float(m[-MEDIA:].mean() - m[-MEDIA - k:-k].mean())


def in_calo(dati: dict, cal, i0: int, k: int, indicatori: tuple) -> bool:
    """Segnale a T0 = riga i0 (dopo la chiusura). Tasso reale: osservazioni fino al giorno di borsa precedente (cal[i0-1]); dollaro: fino a T0 meno 7 giorni."""
    for ind in indicatori:
        if ind == "tasso":
            v = variazione(dati["DFII10"], cal[i0 - 1], k)
        else:
            v = variazione(dati["DTWEXBGS"], cal[i0] - RITARDO_DOLLARO, k)
        if not v < 0:                         # NaN o >= 0: non sceso
            return False
    return True


def posizioni(n: int, segnali: dict) -> np.ndarray:
    """pos[t] = 0/1 tenuto dall'APERTURA del giorno t alla chiusura di t. segnali: riga di T0 -> 0/1. L'ordine della riga i0 vale dall'apertura di i0+1. Prima: contanti."""
    pos, cur, k, righe = np.zeros(n), 0.0, 0, sorted(segnali)
    for t in range(n):
        while k < len(righe) and righe[k] < t:
            cur = float(segnali[righe[k]])
            k += 1
        pos[t] = cur
    return pos


def serie_conto(pos: np.ndarray, rn: np.ndarray, ri: np.ndarray, c: np.ndarray, prima: float) -> tuple:
    """rn = notte (chiusura t-1 -> apertura t), ri = giorno (apertura t -> chiusura t). Conto = notte con la posizione vecchia + giorno con la nuova + interessi sui contanti - costi."""
    pv = np.concatenate([[prima], pos[:-1]])
    lordo = pv * rn + pos * ri
    liquidi = 1.0 - (pv + pos) / 2.0
    delta = np.abs(pos - pv)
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
            "discesa_spy": msp["discesa_max"], "prob_battere_placebo": p_pla, "sopra_promosse_073": bool(m["sharpe"] > 0.73),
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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 101, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto10": _f(r["prob_sconto10"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N101": _f(r["prob_altri_N"]["N=101"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_placebo": _f(r["prob_battere_placebo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


def notte_giorno(d: pd.DataFrame, cal, adj: str) -> tuple:
    d = d.reindex(cal)
    ap = d["Open"] * d[adj] / d["Close"]
    rn, ri = (ap / d[adj].shift(1) - 1).to_numpy(float), (d[adj] / ap - 1).to_numpy(float)
    j = int(np.flatnonzero(cal >= INIZIO)[0])
    rn[j] = 0.0 if np.isnan(rn[j]) else rn[j]      # EEM parte il 4/1/2016: la notte prima non c'e' e la posizione prima e' zero
    return rn, ri


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    D = carica()
    spy = D["SPY"]
    cal = spy.index
    n = len(cal)
    j0 = int(np.flatnonzero(cal >= INIZIO)[0])
    for k in ("GLD", "EEM"):
        assert not D[k].reindex(cal[cal >= INIZIO]).isna().any().any(), f"{k} ha giorni mancanti"
    adjs = spy["Adj Close"]
    r = adjs.pct_change().to_numpy(float)
    rnri = {"GLD": notte_giorno(D["GLD"], cal, "AdjClose"), "EEM": notte_giorno(D["EEM"], cal, "AdjClose")}
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    per = cal.to_period("M")
    T0 = [int(np.flatnonzero(per == m)[-1]) for m in pd.unique(per) if pd.Period(PRIMO_SEGNALE, "M") <= m <= pd.Period(ULTIMO_SEGNALE, "M")]
    assert T0[0] == j0 - 1 and cal[T0[0]] == pd.Timestamp("2015-12-31")
    idx, c16 = cal[j0:], c_all.iloc[j0:]
    c_t = c16.to_numpy(float)
    spy16 = pd.Series(r[j0:], index=idx)
    segnali, errori = {}, {}
    for v, (_, k, ind) in VARIANTI.items():
        try:
            segnali[v] = {t0: in_calo(D, cal, t0, k, ind) for t0 in T0}
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
    pos, x, costo, ordini = {}, {}, {}, {}
    for v in segnali:
        s = VARIANTI[v][0]
        p = posizioni(n, segnali[v])[j0:]
        pos[v] = p
        xv, cv_, ov = serie_conto(p, rnri[s][0][j0:], rnri[s][1][j0:], c_t, 0.0)
        x[v], costo[v], ordini[v] = pd.Series(xv, index=idx), pd.Series(cv_, index=idx), pd.Series(ov, index=idx)
    # sempre tenuti (accanto)
    sempre = {}
    for s in ("GLD", "EEM"):
        xv, _, _ = serie_conto(np.ones(n - j0), rnri[s][0][j0:], rnri[s][1][j0:], c_t, 0.0)
        sempre[s] = pd.Series(xv, index=idx)
    # controllo a caso (V6)
    caso = None
    if "V1" in pos:
        rng = np.random.default_rng(SEME)
        p1, m_ = pos["V1"], len(pos["V1"])
        rn_t, ri_t = rnri["GLD"][0][j0:], rnri["GLD"][1][j0:]
        shs = np.empty(N_CASO)
        for q in range(N_CASO):
            s = int(rng.integers(SPOSTA_MIN, m_ - SPOSTA_MIN + 1))
            pq = np.roll(p1, s)
            xq, _, _ = serie_conto(pq, rn_t, ri_t, c_t, pq[-1])
            shs[q] = E.sharpe(pd.Series(xq - c_t))
        sh_v1 = E.sharpe(x["V1"] - c16)
        caso = {"mediana": float(np.median(shs)), "p5": float(np.percentile(shs, 5)), "p95": float(np.percentile(shs, 95)), "min": float(shs.min()), "max": float(shs.max()),
                "rango_v1": float((shs < sh_v1).mean()), "v1": sh_v1}
        pd.DataFrame({"sharpe_oltre_contanti": shs}).to_csv(RIS / "controllo_a_caso.csv", index_label="sfasamento")
    tutti = [{"sharpe": E.sharpe(x[v] - c16), "giorni": len(x[v])} for v in x]
    ris = {}
    for v in x:
        try:
            ris[v] = valuta(v, x[v], c16, spy16, tutti, caso["p95"] if (caso and v == "V1") else None, caso)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    def serie_altre():
        out = {}
        try:
            a = pd.read_csv(Path(__file__).resolve().parents[1] / "prova_088" / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V3_sul_conto"]
            b = pd.read_csv(Path(__file__).resolve().parents[1] / "prova_096" / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V4"]
            for nm, s in (("p88_V3", a), ("p96_V4", b)):
                vault.controlla_serie(s)
                out[nm] = s
        except Exception:
            pass
        return out
    altre = serie_altre()
    sz = spy16 - c16
    accanto = {}
    def misure_accanto(z, p=None, o=None, cs=None):
        anni = {int(a): float((1 + z[z.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
        cor = {"SPY": float(np.corrcoef(z, sz)[0, 1])}
        for nm, s in altre.items():
            q = pd.concat([z, s.reindex(z.index) - c16], axis=1).dropna()
            cor[nm] = float(np.corrcoef(q.iloc[:, 0], q.iloc[:, 1])[0, 1]) if len(q) > 100 else None
        d = {"anni": anni, "correlazioni": cor, "giorno_peggiore": float(z.min())}
        if p is not None:
            d.update({"giorni_in_posizione": int(p.sum()), "quota_in_posizione": float(p.mean()), "cambi_totali": int(o.sum()),
                      "cambi_per_anno": {int(a): int(g.sum()) for a, g in o.groupby(o.index.year)}, "costo_medio_per_anno": float(cs.sum() / (len(cs) / GIORNI))})
        return d
    for v in ris:
        accanto[v] = misure_accanto(x[v] - c16, pos[v], ordini[v], costo[v])
    for s in sempre:
        accanto[f"{s}_sempre"] = misure_accanto(sempre[s] - c16)
        accanto[f"{s}_sempre"]["sharpe"] = E.sharpe(sempre[s] - c16)
        accanto[f"{s}_sempre"]["annuo_composto_oltre"] = E.misure(sempre[s] - c16)["annuo_composto"]
        accanto[f"{s}_sempre"]["discesa_max"] = E.misure(sempre[s] - c16)["discesa_max"]
    accanto["SPY"] = {"anni": {int(a): float((1 + sz[sz.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}}
    # controllo dati GLD: Yahoo contro Alpaca (rendimenti close-to-close)
    g1 = D["GLD"]["AdjClose"].reindex(cal).pct_change()
    g2 = D["GLD_ctrl"]["Close"].reindex(cal).pct_change()
    dg = (g1 - g2).dropna().abs()
    controllo_gld = {"diff_max": float(dg.max()), "diff_media": float(dg.mean()), "giorni_diff_oltre_0.5pct": int((dg > 0.005).sum())}
    # salvataggi
    pd.DataFrame({v: x[v] for v in x}).assign(contanti=c16, SPY=spy16, GLD_sempre=sempre["GLD"], EEM_sempre=sempre["EEM"]).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame({v: pos[v] for v in pos}, index=idx).to_csv(RIS / "posizioni.csv", index_label="Date")
    json.dump({"risultati": ris, "accanto": accanto, "caso": caso, "errori": errori, "controllo_gld": controllo_gld,
               "segnali": {v: {str(cal[t]).split(" ")[0]: bool(b) for t, b in s.items()} for v, s in segnali.items()}},
              (RIS / "risultati.json").open("w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in DESCR:
            s, k, ind = VARIANTI.get(v, VARIANTI["V1"])
            par = {"descrizione": DESCR[v], "strumento": s, "finestra": k, "indicatori": list(ind), "media_giorni": MEDIA, "comm": COMM, "scarto": SCARTO,
                   "ritardo_dollaro_giorni": 7, "N_sconto": N_SCONTO, "seme": SEME}
            if v == "V6":
                registra(riga_da(v, par, ris.get("V1") and {**ris["V1"], "motivi": []}, "", controllo=True,
                                 note=f"controllo a caso: V1 rango {caso['rango_v1']:.3f}, p95 {caso['p95']:.2f}, mediana {caso['mediana']:.2f}" if caso else "non eseguito"))
            elif v in ris:
                registra(riga_da(v, par, ris[v], int(ordini[v].sum())))
            else:
                registra(riga_da(v, par, None, 0, errore=errori.get(v, "non eseguita")))
    k0 = next(iter(ris))
    print("SPY tenuto 2016-2024: Sharpe oltre %.2f, annuo oltre %.2f%%, discesa %.1f%%" % (ris[k0]["sharpe_spy"], ris[k0]["annuo_composto_spy_oltre"] * 100, ris[k0]["discesa_spy"] * 100))
    for v, rr in ris.items():
        print(f"{v}: Sh {rr['sharpe']:.2f} annuo_oltre {rr['annuo_composto_oltre']*100:.2f}% disc {rr['discesa_max']*100:.1f}% t {rr['t_robusto']:.2f} p10 {rr['prob_sconto10']:.2f} spy {rr['prob_battere_spy']:.2f} neg {rr['anni_non_positivi']} cambi {accanto[v]['cambi_totali']}")
    for s in ("GLD_sempre", "EEM_sempre"):
        print(f"{s}: Sh {accanto[s]['sharpe']:.2f} annuo_oltre {accanto[s]['annuo_composto_oltre']*100:.2f}% disc {accanto[s]['discesa_max']*100:.1f}%")
    if caso:
        print("V6: V1 rango %.3f p95 %.2f mediana %.2f" % (caso["rango_v1"], caso["p95"], caso["mediana"]))
    if errori:
        print("ERRORI:", {k: v[:120] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
