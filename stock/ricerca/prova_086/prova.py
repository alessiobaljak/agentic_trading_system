"""Prova 86: lo SPY sempre tenuto, quota piu' alta nella prima meta' del mese e piu' bassa nella seconda. Regole: REGOLE.md; letture: VERIFICA.md.
Calendario e controllo a caso riusati dalla prova 85 (non modificata).

    python3 -m stock.ricerca.prova_086.prova            # 7 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_086.prova --prova    # come sopra senza registrare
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
from stock.ricerca.prova_085 import prova as P85

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "85002af"
INIZIO, FINE = "2016-01-04", "2024-12-31"
LATO, SEC = 0.0001, 0.0000206
SPREAD = 0.01                  # DFF + 1,0%
GIORNI = 252
LEVA_MAX = 1.5
SPOSTA = 10
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 9, {"N=7": 7, "N=85": 85}
QUOTE = {"V1": (1.5, 0.5), "V2": (1.25, 0.75), "V3": (1.5, 1.0), "V4": (1.0, 0.5), "V5": (1.5, 0.5), "V7": (0.5, 1.5)}
VARIANTI = {"V1": "quote 1,5 / 0,5", "V2": "quote 1,25 / 0,75", "V3": "quote 1,5 / 1,0", "V4": "quote 1,0 / 0,5",
            "V5": "placebo: V1 con date spostate di 10 giorni di borsa", "V6": "controllo a caso: 1000 calendari, seme 7, stessi giorni a 1,5 per mese",
            "V7": "contrario 0,5 / 1,5"}
SCALA = "giorni di borsa (righe di SPY.csv); quota riportata ogni sera alla chiusura, rendimento chiusura aggiustata su chiusura aggiustata; conto su 252 giorni; prestito 360 giorni di calendario"
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto9", "prob_N7", "prob_N85",
           "prob_battere_spy", "prob_battere_placebo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati e quote
def tasso_dff(indice) -> pd.Series:
    """DFF del giorno di borsa prima (nessuno sguardo avanti), in frazione annua; prima del 2006 manca: 0 (solo lo spread)."""
    d = pd.read_csv(DATI / "p61_fred_DFF.csv", index_col=0, parse_dates=True)["DFF"]
    d = vault.taglia(d)
    indice = pd.DatetimeIndex(indice)
    t = d.reindex(d.index.union(indice)).ffill().shift(1)
    return (t.reindex(indice) / 100.0).fillna(0.0)


def quote_giorno(cal: pd.DatetimeIndex, qa: float, qb: float, sposta: int = 0):
    """E[i] = quota tenuta durante il giorno i (NaN fuori dall'intervallo coperto) e (lo, hi) = primo e ultimo giorno coperto.
    A: giorni di rendimento T0(mese prima)+1..M; B: M+1..T0. Placebo: tutte le date + sposta; finestre incomplete cadono."""
    k = P85.calendario(cal); n = len(cal); T0, M = k["T0"], k["M"]
    E_ = np.full(n, np.nan)
    for j in range(1, len(T0)):
        a, m, b = T0[j - 1] + sposta, M[j] + sposta, T0[j] + sposta
        if b > n - 1:
            continue
        E_[a + 1:m + 1] = qa
        E_[m + 1:b + 1] = qb
    ok = np.flatnonzero(~np.isnan(E_))
    return E_, int(ok[0]), int(ok[-1])


def simula(E_: np.ndarray, r: pd.Series, c: pd.Series, dff: pd.Series, gc: np.ndarray, lo: int, hi: int, spread: float = SPREAD) -> dict:
    """Serie giornaliera sul conto (interessi dentro) dal giorno lo al giorno hi. Quota tenuta nel giorno i = E[i].
    x = E r + max(1-E,0) c - max(E-1,0)(DFF+spread) gc/360 - costo dell'ordine della sera dopo (riportare la quota derivata al valore del giorno dopo)."""
    rv, cv, dv = r.to_numpy(float), c.to_numpy(float), dff.to_numpy(float)
    e = E_[lo:hi + 1]; rr = rv[lo:hi + 1]; cc = cv[lo:hi + 1]; g = gc[lo:hi + 1]; d = dv[lo:hi + 1]
    assert np.nanmax(e) <= LEVA_MAX + 1e-12 and np.nanmin(e) >= 0, "quota fuori dai limiti"
    prest = np.maximum(e - 1.0, 0.0) * (d + spread) * g / 360.0
    inter = np.maximum(1.0 - e, 0.0) * cc
    pre = e * rr + inter - prest                                # rendimento del giorno prima dei costi di scambio
    deriva = e * (1 + rr) / (1 + pre)                           # quota a fine giorno, prima di riportarla
    delta = np.append(e[1:] - deriva[:-1], 0.0)                 # ordine alla chiusura del giorno (per la quota del giorno dopo)
    costo = np.abs(delta) * LATO + np.maximum(-delta, 0.0) * SEC
    x = pd.Series(pre - costo, index=r.index[lo:hi + 1])
    return {"x": x, "costo": pd.Series(costo, index=x.index), "prestito": pd.Series(prest, index=x.index), "quota": pd.Series(e, index=x.index),
            "ordini": pd.Series(np.abs(delta) > 1e-12, index=x.index)}


def sharpe_np(v: np.ndarray) -> float:
    return P85.sharpe_np(v)


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti, placebo_x, contrario_x, caso) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p9 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    mp = E.misure(placebo_x - c.reindex(placebo_x.index)) if placebo_x is not None else None
    mc = E.misure(contrario_x - c.reindex(contrario_x.index)) if contrario_x is not None else None
    p_pla = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=mp["sharpe"]) if mp else float("nan")
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p9 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=9 {p9:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1":
        if not m["sharpe"] > caso["p90"]:
            motivi.append(f"Sharpe sotto il 90 percentile del controllo ({m['sharpe']:.2f} contro {caso['p90']:.2f})")
        if not (mp and m["sharpe"] > mp["sharpe"]):
            motivi.append("non sopra il placebo")
        if not (mc and m["sharpe"] > mc["sharpe"]):
            motivi.append("non sopra il contrario")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto9": p9, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"],
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "prob_battere_placebo": p_pla, "sharpe_placebo": mp["sharpe"] if mp else None,
            "sharpe_contrario": mc["sharpe"] if mc else None,
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "motivi": motivi, "passa": not motivi}


def periodo(x, c, spy_r, ini, fin) -> dict:
    s = lambda z: z[(z.index >= ini) & (z.index <= fin)]
    xs, ss = s(x), s(spy_r)
    a = xs - c.reindex(xs.index)
    b = ss - c.reindex(ss.index)
    e = E.esame(xs, ss, contanti=c)
    ma, mb = E.misure(a), E.misure(b)
    return {"giorni": len(xs), "sharpe_oltre": ma["sharpe"], "annuo_composto_oltre": ma["annuo_composto"], "discesa": ma["discesa_max"],
            "spy_sharpe_oltre": mb["sharpe"], "spy_annuo_composto_oltre": mb["annuo_composto"], "spy_discesa": mb["discesa_max"],
            "t_robusto": e["in_vigore"]["t_robusto"], "anni_non_positivi": e["esame"]["anni_non_positivi"],
            "prob_battere_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"]}


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 86, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto9": _f(r["prob_sconto9"]),
            "prob_N7": _f(r["prob_altri_N"]["N=7"]), "prob_N85": _f(r["prob_altri_N"]["N=85"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_placebo": _f(r["prob_battere_placebo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, r = P85.carica()
    n = len(cal)
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    dff = tasso_dff(cal)
    gc = np.append(1.0, np.diff(cal.values.astype("datetime64[D]").astype(int))).astype(float)   # giorni di calendario dal giorno di borsa prima
    vault.controlla_serie(dff)

    Eq, lohi = {}, {}
    for v in ("V1", "V2", "V3", "V4", "V7"):
        Eq[v], *l = quote_giorno(cal, *QUOTE[v]); lohi[v] = tuple(l)
    Eq["V5"], *l = quote_giorno(cal, *QUOTE["V5"], sposta=SPOSTA); lohi["V5"] = tuple(l)
    sim = {v: simula(Eq[v], r, c, dff, gc, *lohi[v]) for v in Eq}
    for lab, sp in (("V1_p0", 0.0), ("V1_p2", 0.02)):
        sim[lab] = simula(Eq["V1"], r, c, dff, gc, *lohi["V1"], spread=sp)
    lo1, hi1 = lohi["V1"]

    # controllo a caso: stessi giorni a quota 1,5 per mese della V1, blocco contiguo, quota 0,5 altrove
    rng = np.random.default_rng(SEME)
    cv = c.to_numpy(float)
    pos1 = np.where(Eq["V1"] == QUOTE["V1"][0], 1.0, 0.0); pos1[np.isnan(Eq["V1"])] = 0.0
    i16 = np.flatnonzero((cal[lo1:hi1 + 1] >= INIZIO) & (cal[lo1:hi1 + 1] <= FINE))
    i93 = np.flatnonzero(cal[lo1:hi1 + 1] < INIZIO)
    sh16, sh93 = np.empty(N_CASO), np.empty(N_CASO)
    for q in range(N_CASO):
        pq = P85.caso_posizioni(pos1, cal, rng)
        Eqq = np.full(n, np.nan); Eqq[lo1:hi1 + 1] = np.where(pq[lo1:hi1 + 1] == 1.0, 1.5, 0.5)
        xq = simula(Eqq, r, c, dff, gc, lo1, hi1)["x"].to_numpy() - cv[lo1:hi1 + 1]
        sh16[q] = sharpe_np(xq[i16]); sh93[q] = sharpe_np(xq[i93])
    x16 = {v: sim[v]["x"][sim[v]["x"].index >= INIZIO] for v in Eq}
    spy16 = r[(r.index >= INIZIO) & (r.index <= FINE)]
    c16 = c[(c.index >= INIZIO) & (c.index <= FINE)]
    sh_v1 = E.sharpe(x16["V1"] - c16.reindex(x16["V1"].index))
    x93v1 = sim["V1"]["x"][sim["V1"]["x"].index < INIZIO]
    sh_v1_93 = E.sharpe(x93v1 - c.reindex(x93v1.index))
    caso = {"mediana": float(np.median(sh16)), "p10": float(np.percentile(sh16, 10)), "p90": float(np.percentile(sh16, 90)), "min": float(sh16.min()), "max": float(sh16.max()),
            "rango_v1": float((sh16 < sh_v1).mean()), "v1": sh_v1,
            "mediana_93": float(np.median(sh93)), "p90_93": float(np.percentile(sh93, 90)), "rango_v1_93": float((sh93 < sh_v1_93).mean()), "v1_93": sh_v1_93}
    pd.DataFrame({"sharpe_2016_2024": sh16, "sharpe_1993_2015": sh93}).to_csv(RIS / "controllo_a_caso.csv", index_label="calendario")

    giudicate = ("V1", "V2", "V3", "V4", "V5", "V7")
    tutti = [{"sharpe": E.sharpe(x16[v] - c16.reindex(x16[v].index)), "giorni": len(x16[v])} for v in giudicate]
    ris, errori = {}, {}
    for v in giudicate:
        try:
            ris[v] = valuta(v, x16[v], c16, spy16, tutti, x16["V5"] if v not in ("V5", "V7") else None, x16["V7"] if v not in ("V5", "V7") else None, caso)
            if v in ("V5", "V7"):
                ris[v]["motivi"] = ["controllo: non si giudica"]; ris[v]["passa"] = False
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")

    # accanto
    anni_v = {}
    for v in list(Eq) + ["SPY"]:
        z = (spy16 - c16) if v == "SPY" else (sim[v]["x"] - c.reindex(sim[v]["x"].index))
        anni_v[v] = {int(y): composto(z[z.index.year == y]) for y in (2018, 2020, 2022)}
    mesi2020 = {}
    for v in list(Eq) + ["SPY"]:
        z = spy16 if v == "SPY" else sim[v]["x"]
        mesi2020[v] = {"marzo_2020": composto(z[(z.index.year == 2020) & (z.index.month == 3)]), "aprile_2020": composto(z[(z.index.year == 2020) & (z.index.month == 4)])}
    per2 = {}
    for v in Eq:
        s = sim[v]; sel = s["x"].index >= INIZIO
        sel_s = sel & (s["x"].index <= FINE)
        anni_ = s["x"][sel_s].index.year
        costo_op = s["costo"][sel_s]; prest = s["prestito"][sel_s]
        per_anno = {int(y): {"costo_operazioni": float(costo_op[anni_ == y].sum()), "costo_prestito": float(prest[anni_ == y].sum())} for y in sorted(set(anni_))}
        q = s["quota"][sel_s]
        per2[v] = {"quota_media": float(q.mean()), "giorni_quota_sopra_1": int((q > 1).sum()), "quota_massima": float(q.max()),
                   "ordini": int(s["ordini"][sel_s].sum()), "costo_operazioni_medio_anno": float(costo_op.sum() / (len(costo_op) / GIORNI)),
                   "costo_prestito_medio_anno": float(prest.sum() / (len(prest) / GIORNI)), "per_anno": per_anno,
                   "periodo_2016_2024": periodo(s["x"], c, r, INIZIO, FINE), "periodo_1993_2015": periodo(s["x"], c, r, "1993-01-01", "2015-12-31"),
                   "periodo_2006_2015": periodo(s["x"], c, r, "2006-01-03", "2015-12-31"), "discesa_max_2016_2024": periodo(s["x"], c, r, INIZIO, FINE)["discesa"]}
    prestito = []
    for lab, kk in (("0%", "V1_p0"), ("1%", "V1"), ("2%", "V1_p2")):
        xs = sim[kk]["x"][sim[kk]["x"].index >= INIZIO]
        e = E.esame(xs, spy16, contanti=c16)
        prestito.append({"spread_prestito": lab, "sharpe": e["misure"]["sharpe"], "annuo_composto_oltre": e["misure"]["annuo_composto"], "discesa": e["misure"]["discesa_max"],
                         "t_robusto": e["in_vigore"]["t_robusto"], "anni_non_positivi": ",".join(map(str, e["esame"]["anni_non_positivi"]))})
    pd.DataFrame(prestito).to_csv(RIS / "prestito_accanto.csv", index=False)
    # correlazione con la V1 della 85 (codice 85, non modificato)
    f85 = P85.finestre("V1", cal)
    s85 = P85.simula(P85.posizione(f85, n), r, c)["x"]
    j = pd.concat([x16["V1"], s85[(s85.index >= INIZIO) & (s85.index <= FINE)]], axis=1, keys=["v86", "v85"]).dropna()
    corr85 = float(j.corr().iloc[0, 1])
    # rendimenti giornalieri, SUL CONTO (interessi dentro)
    ser = pd.DataFrame({v: sim[v]["x"] for v in Eq})
    ser.to_csv(RIS / "rendimenti_giornalieri.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    ctrl = ["# Controllo dei dati e del calendario (prova 86)", "",
            f"* SPY.csv: {n} righe, {cal[0].date()} - {cal[-1].date()}, ultimo giorno <= 31/12/2024: {bool(cal[-1] <= vault.FINE_SVILUPPO)}",
            f"* DFF: {int((dff > 0).sum())} giorni con tasso > 0 (dal 2006, nessun vuoto; prima 0 = solo lo spread); contanti DTB3: {int((c > 0).sum())} giorni > 0",
            *[f"* {v}: serie dal {sim[v]['x'].index[0].date()} al {sim[v]['x'].index[-1].date()}, {len(sim[v]['x'])} giorni, quota min {np.nanmin(Eq[v]):.2f} max {np.nanmax(Eq[v]):.2f} (limite {LEVA_MAX})" for v in Eq],
            f"* controllo a caso: seme {SEME}, {N_CASO} calendari, giorni a 1,5 per calendario = {int(pos1[lo1:hi1 + 1].sum())} (come la V1)",
            f"* correlazione giornaliera 2016-2024 con la V1 della 85 (sul conto): {corr85:.3f}"]
    (RIS / "controllo_dati.md").write_text("\n".join(ctrl) + "\n", encoding="utf-8")
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "anni_2018_2020_2022": anni_v, "mesi_2020": mesi2020, "per_variante": per2,
                                                    "prestito_V1": prestito, "correlazione_V1_con_V1_della_85": corr85, "errori": errori}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "quote_A_B": QUOTE.get(v, QUOTE["V1"]), "costo_lato": LATO, "sec_vendite": SEC, "spread_prestito": SPREAD, "sposta_placebo": SPOSTA,
               "N_sconto": N_SCONTO, "seme": SEME, "leva_max": LEVA_MAX}
        if v == "V6":
            rg = {"giorni": len(i16), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto9": float("nan"), "prob_altri_N": {"N=7": float("nan"), "N=85": float("nan")}, "prob_battere_spy": float("nan"),
                  "prob_battere_placebo": float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = f"Sharpe mediano; p90 {caso['p90']:.3f}; V1 {caso['v1']:.3f} rango {caso['rango_v1']:.3f}; 1993-2015 mediana {caso['mediana_93']:.3f} p90 {caso['p90_93']:.3f} V1 {caso['v1_93']:.3f} rango {caso['rango_v1_93']:.3f}"
            if registrare:
                registra(riga_da(v, par, rg, int(pos1[lo1:hi1 + 1].sum()), seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            ops = int(sim[v]["ordini"][sim[v]["x"].index >= INIZIO].sum())
            if registrare:
                note = "spread prestito 0%/2%: " + "; ".join(f"{p['spread_prestito']} Sharpe {p['sharpe']:.2f}" for p in prestito) if v == "V1" else ""
                registra(riga_da(v, par, ris[v], ops, controllo=(v in ("V5", "V7")), note=note))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p9 {rs['prob_sconto9']:.2f} spy {rs['prob_battere_spy']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris["V1"]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    print(f"caso: mediana {caso['mediana']:.2f} p90 {caso['p90']:.2f} V1 {caso['v1']:.2f} rango {caso['rango_v1']:.2f}; corr con 85 {corr85:.2f}")
    print("errori", errori)


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
