"""Prova 88: i titoli di Stato (IEF, TLT) negli ultimi giorni del mese, solo lungo. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_088.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_088.prova --prova    # come sopra senza registrare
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
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "85002af"
INIZIO, FINE = "2016-01-04", "2024-12-31"
LATO = 0.0001                 # 0,01% per lato
SEC = 0.0000206               # 0,00206% sulle vendite
GIORNI = 252
SPOSTA = 10                   # placebo
SEME, N_CASO, BLOCCO = 7, 1000, 5
N_SCONTO, N_ALTRI = 8, {"N=6": 6, "N=85": 85}
SCALA = "giorni di borsa (righe di p28_yahoo_IEF.csv); ordini alla chiusura, rendimento AdjClose su AdjClose; conto su 252 giorni"
VARIANTI = {"V1": "IEF: lungo da T-5 a T0 (5 giorni)", "V2": "TLT: lungo da T-5 a T0", "V3": "IEF: lungo da T-3 a T0 (3 giorni)",
            "V4": "IEF: lungo da T-5 al secondo giorno dopo T0 (7 giorni, attraversa lo stacco)", "V5": "placebo: V1 con date spostate di 10 giorni",
            "V6": "controllo a caso: 1000 calendari, 5 giorni consecutivi per mese, seme 7"}
ETF = {"V1": "IEF", "V2": "TLT", "V3": "IEF", "V4": "IEF", "V5": "IEF"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto8", "prob_N6", "prob_N85",
           "prob_battere_spy", "prob_battere_placebo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati e calendario
def carica():
    """Calendario = righe di IEF; ritorna cal, rendimenti AdjClose (IEF, TLT, SPY), rendimenti Close (IEF, TLT)."""
    ief = pd.read_csv(DATI / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True)
    tlt = pd.read_csv(DATI / "p28_yahoo_TLT.csv", index_col=0, parse_dates=True)
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    for d in (ief, tlt, spy):
        vault.controlla_serie(d, prova=88)
    ief, tlt, spy = vault.taglia(ief), vault.taglia(tlt), vault.taglia(spy)
    cal = ief.index
    assert cal.equals(tlt.index), "IEF e TLT hanno date diverse"
    spy = spy.reindex(cal)
    assert not spy["Adj Close"].isna().any(), "SPY ha giorni mancanti sul calendario di IEF"
    r = {"IEF": ief["AdjClose"].pct_change(), "TLT": tlt["AdjClose"].pct_change(), "SPY": spy["Adj Close"].pct_change()}
    rc = {"IEF": ief["Close"].pct_change(), "TLT": tlt["Close"].pct_change()}
    return cal, r, rc


def calendario(cal: pd.DatetimeIndex) -> dict:
    """Per ogni mese di calendario: T0 = ultima riga del mese (indice di riga)."""
    per = cal.to_period("M")
    mesi = list(pd.unique(per))
    T0 = [int(np.flatnonzero(per == m)[-1]) for m in mesi]
    return {"mesi": mesi, "T0": T0}


def finestre(var: str, cal, sposta: int = 0) -> list:
    """Elenco (a, b): lungo dalla chiusura di a alla chiusura di b (rendimenti dei giorni a+1..b). Solo finestre complete."""
    k = calendario(cal); n = len(cal)
    out = []
    for t0 in k["T0"]:
        if var in ("V1", "V2"):
            out.append((t0 - 5, t0))
        elif var == "V3":
            out.append((t0 - 3, t0))
        elif var == "V4":
            out.append((t0 - 5, t0 + 2))
        elif var == "V5":
            out.append((t0 - 5 + sposta, t0 + sposta))
    return [(a, b) for a, b in out if a >= 0 and b <= n - 1 and a < b]


def posizione(fin: list, n: int) -> np.ndarray:
    """pos[i] = 1 se si tiene il titolo durante il giorno i (comprato alla chiusura di i-1)."""
    p = np.zeros(n)
    for a, b in fin:
        assert (p[a + 1:b + 1] == 0).all(), "finestre sovrapposte"
        p[a + 1:b + 1] = 1.0
    return p


def simula(pos: np.ndarray, r: pd.Series, c: pd.Series) -> dict:
    """x = rendimento netto giornaliero sul conto (contanti quando fuori); g = lordo oltre i contanti; costi alla chiusura del giorno dell'ordine."""
    rv, cv = r.to_numpy(float), c.to_numpy(float)
    prossima = np.append(pos[1:], 0.0)
    delta = prossima - pos
    costo = np.abs(delta) * LATO + np.maximum(-delta, 0.0) * SEC
    lordo = np.where(pos == 1, rv, cv)
    x = pd.Series(lordo - costo, index=r.index).iloc[1:]
    g = pd.Series(lordo - cv, index=r.index).iloc[1:]
    return {"x": x, "g": g, "costo": pd.Series(costo, index=r.index).iloc[1:], "ordini": pd.Series(delta != 0, index=r.index).iloc[1:],
            "entrate": pd.Series(delta > 0, index=r.index).iloc[1:], "pos": pos}


def caso_posizioni(cal, rng, blocco: int = BLOCCO) -> np.ndarray:
    """Un calendario casuale: per ogni mese un blocco di `blocco` giorni di rendimento consecutivi, tutti dentro il mese."""
    per = cal.to_period("M")
    p = np.zeros(len(cal))
    for m in pd.unique(per):
        righe = np.flatnonzero(per == m)
        if len(righe) < blocco:
            continue
        s = int(rng.integers(0, len(righe) - blocco + 1))
        p[righe[s:s + blocco]] = 1.0
    return p


def sharpe_np(v: np.ndarray) -> float:
    return float(v.mean() / v.std(ddof=1) * np.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti, placebo_x, caso) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p8 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    mp = E.misure(placebo_x - c.reindex(placebo_x.index)) if placebo_x is not None else None
    p_pla = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=mp["sharpe"]) if mp else float("nan")
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p8 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=8 {p8:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1":
        if not m["sharpe"] > caso["p90"]:
            motivi.append(f"Sharpe sotto il 90 percentile del controllo ({m['sharpe']:.2f} contro {caso['p90']:.2f})")
        if not (mp and m["sharpe"] > mp["sharpe"]):
            motivi.append("non sopra il placebo")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto8": p8, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "prob_battere_placebo": p_pla, "sharpe_placebo": mp["sharpe"] if mp else None,
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "motivi": motivi, "passa": not motivi,
            "controllo_sopra_p90": bool(nome == "V1" and m["sharpe"] > caso["p90"])}


def periodo(x, c, spy_r, ini, fin) -> dict:
    s = lambda z: z[(z.index >= ini) & (z.index <= fin)]
    xs, cs, ss = s(x), s(c), s(spy_r)
    a, b = xs - cs.reindex(xs.index), ss - cs.reindex(ss.index)
    ma, mb = E.misure(a), E.misure(b)
    return {"giorni": len(xs), "sharpe_oltre": ma["sharpe"], "annuo_composto_oltre": ma["annuo_composto"], "discesa": ma["discesa_max"],
            "spy_sharpe_oltre": mb["sharpe"], "spy_annuo_composto_oltre": mb["annuo_composto"], "spy_discesa": mb["discesa_max"]}


def compagna(x, spy_r, c) -> dict:
    """Solo accanto: 80% SPY + 20% variante, quote fisse (ribilanciate ogni giorno), sul conto; contro SPY 100%."""
    port = 0.8 * spy_r + 0.2 * x
    mp, ms = E.misure(port - c.reindex(port.index)), E.misure(spy_r - c.reindex(spy_r.index))
    return {"sharpe_80_20": mp["sharpe"], "sharpe_spy": ms["sharpe"], "annuo_80_20": mp["annuo_composto"], "annuo_spy": ms["annuo_composto"],
            "discesa_80_20": E.misure(port)["discesa_max"], "discesa_spy": E.misure(spy_r)["discesa_max"],
            "meglio_su_tutto": bool(mp["sharpe"] > ms["sharpe"] and mp["annuo_composto"] > ms["annuo_composto"]
                                    and E.misure(port)["discesa_max"] >= E.misure(spy_r)["discesa_max"])}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 88, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto8": _f(r["prob_sconto8"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N85": _f(r["prob_altri_N"]["N=85"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_placebo": _f(r["prob_battere_placebo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, rr, rc = carica()
    n = len(cal)
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    k = calendario(cal)
    fin = {v: finestre(v, cal, SPOSTA if v == "V5" else 0) for v in ETF}
    pos = {v: posizione(fin[v], n) for v in fin}
    sim = {v: simula(pos[v], rr[ETF[v]], c) for v in fin}
    spy_all = rr["SPY"]
    # controllo a caso (seme 7)
    rng = np.random.default_rng(SEME)
    cv = c.to_numpy(float)
    i16 = np.flatnonzero((cal >= INIZIO) & (cal <= FINE)); i03 = np.flatnonzero((cal < INIZIO) & (np.arange(n) >= 1))
    sh16, sh03 = np.empty(N_CASO), np.empty(N_CASO)
    for q in range(N_CASO):
        pq = caso_posizioni(cal, rng)
        xq = simula(pq, rr["IEF"], c)["x"].to_numpy() - cv[1:]
        sh16[q] = sharpe_np(xq[i16 - 1]); sh03[q] = sharpe_np(xq[i03 - 1])
    x16 = {v: sim[v]["x"][sim[v]["x"].index >= INIZIO] for v in fin}
    spy16 = spy_all[(spy_all.index >= INIZIO) & (spy_all.index <= FINE)]
    c16 = c[(c.index >= INIZIO) & (c.index <= FINE)]
    sh_v1 = E.sharpe(x16["V1"] - c16.reindex(x16["V1"].index))
    x03v1 = sim["V1"]["x"][sim["V1"]["x"].index < INIZIO]
    sh_v1_03 = E.sharpe(x03v1 - c.reindex(x03v1.index))
    caso = {"mediana": float(np.median(sh16)), "p10": float(np.percentile(sh16, 10)), "p90": float(np.percentile(sh16, 90)), "min": float(sh16.min()), "max": float(sh16.max()),
            "rango_v1": float((sh16 < sh_v1).mean()), "v1": sh_v1,
            "mediana_03": float(np.median(sh03)), "p90_03": float(np.percentile(sh03, 90)), "rango_v1_03": float((sh03 < sh_v1_03).mean()), "v1_03": sh_v1_03}
    pd.DataFrame({"sharpe_2016_2024": sh16, "sharpe_2002_2015": sh03}).to_csv(RIS / "controllo_a_caso.csv", index_label="calendario")
    tutti = [{"sharpe": E.sharpe(x16[v] - c16.reindex(x16[v].index)), "giorni": len(x16[v])} for v in fin]
    ris, errori = {}, {}
    for v in fin:
        try:
            ris[v] = valuta(v, x16[v], c16, spy16, tutti, x16["V5"] if v != "V5" else None, caso)
            if v == "V5":
                ris[v]["motivi"] = ["placebo: non si giudica"]; ris[v]["passa"] = False
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # ------------------------------------------------ accanto, senza giudicare
    in_fin = pos["V1"] == 1
    mese_di = cal.to_period("M")
    medie = {}
    for nome, ini, fi in (("2016_2024", INIZIO, FINE), ("2002_2015", "2002-01-01", "2015-12-31")):
        sel = (cal >= ini) & (cal <= fi) & (np.arange(n) >= 1)
        d = {}
        for et in ("IEF", "TLT"):
            z = rr[et].to_numpy(float); cz = cv
            w, o = sel & in_fin, sel & ~in_fin
            d[et] = {"giorni_finestra": int(w.sum()), "giorni_altri": int(o.sum()),
                     "lordo_pb_giorno_finestra": float(z[w].mean() * 1e4), "lordo_pb_giorno_altri": float(z[o].mean() * 1e4),
                     "oltre_contanti_pb_giorno_finestra": float((z[w] - cz[w]).mean() * 1e4), "oltre_contanti_pb_giorno_altri": float((z[o] - cz[o]).mean() * 1e4)}
        medie[nome] = d
    corr = {}
    for nome, ini, fi in (("2016_2024", INIZIO, FINE), ("2002_2015", "2002-08-01", "2015-12-31")):
        sel = (cal >= ini) & (cal <= fi) & (np.arange(n) >= 1)
        s = spy_all.to_numpy(float); ief = rr["IEF"].to_numpy(float)
        giu = sel & (s < -0.02)
        xv1 = (sim["V1"]["x"] - c.reindex(sim["V1"]["x"].index)).reindex(cal).to_numpy(float)
        cc = lambda a, b: float(np.corrcoef(a, b)[0, 1]) if len(a) > 2 else float("nan")
        corr[nome] = {"giorni_spy_sotto_2": int(giu.sum()), "di_cui_in_finestra": int((giu & in_fin).sum()), "corr_IEF_spy_giorni_sotto_2": cc(ief[giu], s[giu]),
                      "corr_V1_spy_giorni_sotto_2": cc(xv1[giu], s[giu]), "corr_IEF_spy_tutti": cc(ief[sel], s[sel]),
                      "ief_medio_pb_giorni_sotto_2": float(ief[giu].mean() * 1e4)}
    anni_v = {}
    for v in list(fin) + ["SPY"]:
        z = (spy16 - c16) if v == "SPY" else (sim[v]["x"] - c.reindex(sim[v]["x"].index))
        anni_v[v] = {int(y): composto(z[z.index.year == y]) for y in (2018, 2020, 2022)}
    per2 = {}
    for v in fin:
        s = sim[v]
        sel16 = s["x"].index >= INIZIO
        entrate = int(s["entrate"][sel16].sum()); ordini = int(s["ordini"][sel16].sum())
        per2[v] = {"entrate": entrate, "ordini": ordini, "lordo_per_entrata": float(s["g"][sel16].sum() / max(entrate, 1)),
                   "costo_per_entrata": float(s["costo"][sel16].sum() / max(entrate, 1)),
                   "periodo_2016_2024": periodo(s["x"], c, spy_all, INIZIO, FINE), "periodo_2002_2015": periodo(s["x"], c, spy_all, "2002-01-01", "2015-12-31"),
                   "periodo_2006_2015": periodo(s["x"], c, spy_all, "2006-01-03", "2015-12-31")}
        x02 = s["x"][s["x"].index < INIZIO]
        e02 = E.esame(x02, spy_all[(spy_all.index < INIZIO) & (spy_all.index >= x02.index[0])], contanti=c)
        per2[v]["esame_2002_2015"] = {"t_robusto": e02["in_vigore"]["t_robusto"], "anni_non_positivi": e02["esame"]["anni_non_positivi"],
                                      "prob_battere_spy": e02["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe": e02["misure"]["sharpe"]}
        if v in ("V1", "V2", "V3", "V4"):
            per2[v]["compagna_80_20"] = compagna(x16[v], spy16, c16)
    # finestra senza distribuzione (Close) e stacco
    def rend_finestre(serie, fl):
        z = serie.to_numpy(float)
        return [float(np.prod(1 + z[a + 1:b + 1]) - 1) for a, b in fl if cal[b] >= pd.Timestamp(INIZIO)]
    adj1, clo1 = rend_finestre(rr["IEF"], fin["V1"]), rend_finestre(rc["IEF"], fin["V1"])
    dist = rr["IEF"].to_numpy(float) - rc["IEF"].to_numpy(float)
    giorni_stacco_v1 = int(sum(1 for a, b in fin["V1"] if cal[b] >= pd.Timestamp(INIZIO) and (dist[a + 1:b + 1] > 0.0003).any()))
    t1 = [t + 1 for t in k["T0"] if t + 2 < n and cal[t] >= pd.Timestamp(INIZIO) and cal[t + 2] <= pd.Timestamp(FINE)]
    stacco = {"v1_AdjClose_medio_per_entrata": float(np.mean(adj1)), "v1_Close_medio_per_entrata": float(np.mean(clo1)), "entrate": len(adj1),
              "finestre_v1_con_stacco_dentro": giorni_stacco_v1,
              "v4_giorni_T0piu1_e_T0piu2": len(t1) * 2,
              "v4_adj_pb_giorno_T0piu1": float(rr["IEF"].to_numpy(float)[t1].mean() * 1e4), "v4_close_pb_giorno_T0piu1": float(rc["IEF"].to_numpy(float)[t1].mean() * 1e4),
              "v4_adj_pb_giorno_T0piu2": float(rr["IEF"].to_numpy(float)[[t + 1 for t in t1]].mean() * 1e4),
              "v4_close_pb_giorno_T0piu2": float(rc["IEF"].to_numpy(float)[[t + 1 for t in t1]].mean() * 1e4)}
    # serie giornaliere SUL CONTO (contanti dentro quando fuori)
    out = pd.DataFrame({f"{v}_sul_conto": sim[v]["x"] for v in fin})
    out["contanti"] = c.reindex(out.index)
    out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    ctrl = ["# Controllo dei dati e del calendario (prova 88)", "",
            f"* IEF.csv e TLT.csv: {n} righe, {cal[0].date()} - {cal[-1].date()}, stesse date; SPY sugli stessi giorni; ultimo giorno <= 31/12/2024: {bool(cal[-1] <= vault.FINE_SVILUPPO)}",
            f"* mesi: {len(k['T0'])}; T0 di dicembre 2024 = {cal[k['T0'][-1]].date()}; T0 e' sempre l'ultima riga del suo mese: {all(cal[t].to_period('M') != cal[t + 1].to_period('M') for t in k['T0'][:-1])}",
            *[f"* {v}: {len(fin[v])} finestre, prima {cal[fin[v][0][0]].date()} -> {cal[fin[v][0][1]].date()}, ultima {cal[fin[v][-1][0]].date()} -> {cal[fin[v][-1][1]].date()}" for v in fin],
            f"* giorni a mercato: " + ", ".join(f"{v} {int((pos[v] != 0).sum())}" for v in fin),
            f"* controllo a caso: seme {SEME}, {N_CASO} calendari, {BLOCCO} giorni consecutivi per mese, giorni a mercato nel primo calendario = {int(caso_posizioni(cal, np.random.default_rng(SEME)).sum())}"]
    (RIS / "controllo_dati.md").write_text("\n".join(ctrl) + "\n", encoding="utf-8")
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "medie_finestra_contro_altri": medie, "correlazione_giorni_spy_sotto_2": corr,
                                                    "anni_2018_2020_2022": anni_v, "per_variante": per2, "distribuzione_stacco": stacco, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "costo_lato": LATO, "sec_vendite": SEC, "sposta_placebo": SPOSTA, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            rg = {"giorni": len(i16), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto8": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=85": float("nan")}, "prob_battere_spy": float("nan"),
                  "prob_battere_placebo": float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano; p90 {caso['p90']:.3f}; V1 {caso['v1']:.3f} rango {caso['rango_v1']:.3f}; 2002-2015 mediana {caso['mediana_03']:.3f} "
                    f"p90 {caso['p90_03']:.3f} V1 {caso['v1_03']:.3f} rango {caso['rango_v1_03']:.3f}")
            if registrare:
                registra(riga_da(v, par, rg, len(fin["V1"]), seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            ops = int(sim[v]["ordini"][sim[v]["x"].index >= INIZIO].sum())
            if registrare:
                registra(riga_da(v, par, ris[v], ops, controllo=(v == "V5")))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p8 {rs['prob_sconto8']:.2f} spy {rs['prob_battere_spy']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris["V1"]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    print(f"caso: mediana {caso['mediana']:.2f} p90 {caso['p90']:.2f} V1 {caso['v1']:.2f} rango {caso['rango_v1']:.2f}")
    print("errori", errori)


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
