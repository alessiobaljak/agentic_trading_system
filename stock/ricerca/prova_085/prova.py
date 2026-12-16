"""Prova 85: il mese a metà, i giorni di paga e la prima metà del mese sullo SPY, lungo e corto. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_085.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_085.prova --prova    # come sopra senza registrare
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
COMMIT_REGOLE = "3c7b824"
INIZIO, FINE = "2016-01-04", "2024-12-31"
LATO = 0.0001                 # 0,01% per lato
SEC = 0.0000206               # 0,00206% sulle vendite
PRESTITO = 0.01               # 1% l'anno
GIORNI = 252
SPOSTA = 10                   # placebo
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 8, {"N=6": 6, "N=82": 82}
SCALA = "giorni di borsa (righe di SPY.csv); ordini alla chiusura, rendimento chiusura aggiustata su chiusura aggiustata; conto su 252 giorni"
VARIANTI = {"V1": "prima meta (Ariel): lungo da T0 a M", "V2": "lungo e corto: lungo T0->M, corto M->T0", "V3": "giorni di paga: lungo da M-1 a M+2",
            "V4": "da T-4 al giro: lungo da T-5 a T0+3", "V5": "placebo: V1 con date spostate di 10 giorni", "V6": "controllo a caso: 1000 calendari, seme 7"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto8", "prob_N6", "prob_N82",
           "prob_battere_spy", "prob_battere_placebo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ calendario
def carica():
    d = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(d, prova=85)
    d = vault.taglia(d)
    return d.index, d["Adj Close"].pct_change()


def calendario(cal: pd.DatetimeIndex) -> dict:
    """Per ogni mese di calendario (in ordine): T0 = ultima riga, M = prima riga con giorno >= 15 (indici di riga)."""
    per = cal.to_period("M")
    mesi = list(pd.unique(per))
    T0, M, prima = [], [], []
    for m in mesi:
        righe = np.flatnonzero(per == m)
        T0.append(int(righe[-1])); prima.append(int(righe[0]))
        M.append(int(righe[np.flatnonzero(cal[righe].day >= 15)[0]]))
    return {"mesi": mesi, "T0": T0, "M": M, "prima": prima}


def finestre(var: str, cal, sposta: int = 0) -> list:
    """Elenco (a, b, segno): posizione dalla chiusura di a alla chiusura di b (rendimenti dei giorni a+1..b). Solo finestre complete."""
    k = calendario(cal); n = len(cal); T0, M = k["T0"], k["M"]
    out = []
    for j in range(len(T0)):
        if var in ("V1", "V2", "V5"):
            s = sposta if var == "V5" else 0
            if j >= 1:
                out.append((T0[j - 1] + s, M[j] + s, 1))
            if var == "V2":
                out.append((M[j], T0[j], -1))
        elif var == "V3":
            out.append((M[j] - 1, M[j] + 2, 1))
        elif var == "V4":
            out.append((T0[j] - 5, T0[j] + 3, 1))
    return [(a, b, s) for a, b, s in out if a >= 0 and b <= n - 1 and a < b]


def posizione(fin: list, n: int) -> np.ndarray:
    """pos[i] = posizione tenuta durante il giorno i (presa alla chiusura di i-1)."""
    p = np.zeros(n)
    for a, b, s in fin:
        assert (p[a + 1:b + 1] == 0).all(), "finestre sovrapposte"
        p[a + 1:b + 1] = s
    return p


def simula(pos: np.ndarray, r: pd.Series, c: pd.Series, prestito: float = PRESTITO) -> dict:
    """x = rendimento netto giornaliero (contanti dentro: oltre i contanti si toglie c); g = lordo oltre i contanti; costi alla chiusura del giorno dell'ordine."""
    rv, cv = r.to_numpy(float), c.to_numpy(float)
    prossima = np.append(pos[1:], 0.0)
    delta = prossima - pos
    costo = np.abs(delta) * LATO + np.maximum(-delta, 0.0) * SEC
    lordo = np.where(pos == 1, rv, np.where(pos == -1, cv - rv - prestito / GIORNI, cv))
    x = pd.Series(lordo - costo, index=r.index).iloc[1:]
    g = pd.Series(lordo - cv, index=r.index).iloc[1:]
    return {"x": x, "g": g, "costo": pd.Series(costo, index=r.index).iloc[1:], "ordini": pd.Series(delta != 0, index=r.index).iloc[1:], "pos": pos}


def caso_posizioni(pos1: np.ndarray, cal, rng) -> np.ndarray:
    """Un calendario casuale: per ogni mese in cui la V1 e' a mercato, un blocco contiguo con lo stesso numero di giorni, posto a caso nel mese."""
    per = cal.to_period("M")
    p = np.zeros(len(cal))
    for m in pd.unique(per):
        righe = np.flatnonzero(per == m)
        n = int((pos1[righe] == 1).sum())
        if n == 0:
            continue
        s = int(rng.integers(0, len(righe) - n + 1))
        p[righe[s:s + n]] = 1.0
    return p


def sharpe_np(v: np.ndarray) -> float:
    return float(v.mean() / v.std(ddof=1) * np.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


# ------------------------------------------------------------------ esame
def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 85, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto8": _f(r["prob_sconto8"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N82": _f(r["prob_altri_N"]["N=82"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "prob_battere_placebo": _f(r["prob_battere_placebo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, r = carica()
    n = len(cal)
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    k = calendario(cal)
    fin = {v: finestre(v, cal, SPOSTA if v == "V5" else 0) for v in ("V1", "V2", "V3", "V4", "V5")}
    pos = {v: posizione(fin[v], n) for v in fin}
    sim = {v: simula(pos[v], r, c) for v in fin}
    sim["V2_p0"] = simula(pos["V2"], r, c, 0.0); sim["V2_p3"] = simula(pos["V2"], r, c, 0.03)
    # controllo a caso (seme 7): stessi giorni per mese della V1, blocchi contigui
    rng = np.random.default_rng(SEME)
    rv, cv = r.to_numpy(float), c.to_numpy(float)
    i16 = np.flatnonzero((cal >= INIZIO) & (cal <= FINE)); i93 = np.flatnonzero((cal < INIZIO) & (np.arange(n) >= 1))
    sh16, sh93 = np.empty(N_CASO), np.empty(N_CASO)
    for q in range(N_CASO):
        pq = caso_posizioni(pos["V1"], cal, rng)
        xq = simula(pq, r, c)["x"].to_numpy() - cv[1:]
        sh16[q] = sharpe_np(xq[i16 - 1]); sh93[q] = sharpe_np(xq[i93 - 1])
    x16 = {v: sim[v]["x"][sim[v]["x"].index >= INIZIO] for v in fin}
    spy16 = r[(r.index >= INIZIO) & (r.index <= FINE)]
    c16 = c[(c.index >= INIZIO) & (c.index <= FINE)]
    sh_v1 = E.sharpe(x16["V1"] - c16.reindex(x16["V1"].index))
    x93v1 = sim["V1"]["x"][sim["V1"]["x"].index < INIZIO]
    sh_v1_93 = E.sharpe(x93v1 - c.reindex(x93v1.index))
    caso = {"mediana": float(np.median(sh16)), "p10": float(np.percentile(sh16, 10)), "p90": float(np.percentile(sh16, 90)), "min": float(sh16.min()), "max": float(sh16.max()),
            "rango_v1": float((sh16 < sh_v1).mean()), "v1": sh_v1,
            "mediana_93": float(np.median(sh93)), "p90_93": float(np.percentile(sh93, 90)), "rango_v1_93": float((sh93 < sh_v1_93).mean()), "v1_93": sh_v1_93}
    pd.DataFrame({"sharpe_2016_2024": sh16, "sharpe_1993_2015": sh93}).to_csv(RIS / "controllo_a_caso.csv", index_label="calendario")
    tutti = [{"sharpe": E.sharpe(x16[v] - c16.reindex(x16[v].index)), "giorni": len(x16[v])} for v in fin]
    ris, errori = {}, {}
    for v in fin:
        try:
            ris[v] = valuta(v, x16[v], c16, spy16, tutti, x16["V5"] if v != "V5" else None, caso)
            if v == "V5":
                ris[v]["motivi"] = ["placebo: non si giudica"]; ris[v]["passa"] = False
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto
    accanto = {}
    per_mese = {"prima_meta": [], "seconda_meta": []}
    metà = np.zeros(n, int)                         # 1 = prima meta (T0+1..M), 2 = seconda (M+1..T0)
    for j in range(len(k["T0"])):
        metà[(k["prima"][j]):(k["M"][j] + 1)] = 1
        metà[(k["M"][j] + 1):(k["T0"][j] + 1)] = 2
    rr = pd.Series(r.to_numpy(), index=cal); cc = c
    medie = {}
    for nome, ini, fi in (("2016_2024", INIZIO, FINE), ("1993_2015", "1993-01-01", "2015-12-31")):
        sel = (cal >= ini) & (cal <= fi) & (np.arange(n) >= 1)
        d = {}
        for h, lab in ((1, "prima_meta"), (2, "seconda_meta")):
            s = sel & (metà == h)
            d[lab] = {"giorni": int(s.sum()), "lordo_pb_giorno": float(rr[s].mean() * 1e4), "oltre_contanti_pb_giorno": float((rr[s] - cc[s]).mean() * 1e4)}
        medie[nome] = d
    anni_v = {}
    for v in list(fin) + ["SPY"]:
        z = (spy16 - c16) if v == "SPY" else (sim[v]["x"] - c.reindex(sim[v]["x"].index))
        anni_v[v] = {int(y): composto(z[z.index.year == y]) for y in (2018, 2020, 2022)}
    per2 = {}
    for v in fin:
        s = sim[v]
        sel16 = s["x"].index >= INIZIO
        ordini = int(s["ordini"][sel16].sum()); anni = (pd.Timestamp(FINE) - pd.Timestamp(INIZIO)).days / 365.25
        per2[v] = {"cambi_l_anno": ordini / anni, "ordini": ordini, "lordo_per_ordine": float(s["g"][sel16].sum() / max(ordini, 1)),
                   "costo_per_ordine": float(s["costo"][sel16].sum() / max(ordini, 1)),
                   "periodo_2016_2024": periodo(s["x"], c, r, INIZIO, FINE), "periodo_1993_2015": periodo(s["x"], c, r, "1993-01-01", "2015-12-31"),
                   "periodo_2006_2015": periodo(s["x"], c, r, "2006-01-03", "2015-12-31")}
        e93 = E.esame(s["x"][s["x"].index < INIZIO], r[(r.index < INIZIO) & (r.index >= s["x"].index[0])], contanti=c)
        per2[v]["esame_1993_2015"] = {"t_robusto": e93["in_vigore"]["t_robusto"], "anni_non_positivi": e93["esame"]["anni_non_positivi"],
                                      "prob_battere_spy": e93["confronto_spy"]["probabilita_di_battere_lo_spy"], "sharpe": e93["misure"]["sharpe"]}
    prestito = []
    for lab, kk in (("0%", "V2_p0"), ("1%", "V2"), ("3%", "V2_p3")):
        xs = sim[kk]["x"][sim[kk]["x"].index >= INIZIO]
        e = E.esame(xs, spy16, contanti=c16)
        prestito.append({"prestito": lab, "sharpe": e["misure"]["sharpe"], "annuo_composto_oltre": e["misure"]["annuo_composto"], "discesa": e["misure"]["discesa_max"],
                         "t_robusto": e["in_vigore"]["t_robusto"], "anni_non_positivi": ",".join(map(str, e["esame"]["anni_non_positivi"]))})
    pd.DataFrame(prestito).to_csv(RIS / "prestito_accanto.csv", index=False)
    pd.DataFrame({v: sim[v]["x"] for v in fin}).pipe(lambda d: d[d.index >= "1993-01-01"]).to_csv(RIS / "rendimenti_giornalieri_conto.csv")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri_conto.csv", index_col=0, parse_dates=True))
    ctrl = [f"# Controllo dei dati e del calendario (prova 85)", "",
            f"* SPY.csv: {n} righe, {cal[0].date()} - {cal[-1].date()}, ultimo giorno <= 31/12/2024: {bool(cal[-1] <= vault.FINE_SVILUPPO)}",
            f"* mesi: {len(k['T0'])}; M e' sempre dal 15 in poi: {all(cal[m].day >= 15 for m in k['M'])}; prima riga prima di M e' < 15: "
            f"{all(m == k['prima'][j] or cal[m - 1].day < 15 for j, m in enumerate(k['M']))}",
            *[f"* {v}: {len(fin[v])} finestre, prima {cal[fin[v][0][0]].date()} -> {cal[fin[v][0][1]].date()}, ultima {cal[fin[v][-1][0]].date()} -> {cal[fin[v][-1][1]].date()}" for v in fin],
            f"* giorni a mercato: " + ", ".join(f"{v} {int((pos[v] != 0).sum())}" for v in fin),
            f"* controllo a caso: seme {SEME}, {N_CASO} calendari, giorni a mercato per calendario = {int((pos['V1'] == 1).sum())} (come la V1)"]
    (RIS / "controllo_dati.md").write_text("\n".join(ctrl) + "\n", encoding="utf-8")
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "medie_meta_mese": medie, "anni_2018_2020_2022": anni_v, "per_variante": per2,
                                                    "prestito_V2": prestito, "errori": errori}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "costo_lato": LATO, "sec_vendite": SEC, "prestito": PRESTITO, "sposta_placebo": SPOSTA, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            rg = {"giorni": len(i16), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                  "t_robusto": float("nan"), "prob_sconto8": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=82": float("nan")}, "prob_battere_spy": float("nan"),
                  "prob_battere_placebo": float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = f"Sharpe mediano; p90 {caso['p90']:.3f}; V1 {caso['v1']:.3f} rango {caso['rango_v1']:.3f}; 1993-2015 mediana {caso['mediana_93']:.3f} p90 {caso['p90_93']:.3f} V1 {caso['v1_93']:.3f} rango {caso['rango_v1_93']:.3f}"
            if registrare:
                registra(riga_da(v, par, rg, len(fin["V1"]), seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            ops = int(sim[v]["ordini"][sim[v]["x"].index >= INIZIO].sum())
            if registrare:
                note = "prestito 0%/3%: " + "; ".join(f"{p['prestito']} Sharpe {p['sharpe']:.2f}" for p in prestito) if v == "V2" else ""
                registra(riga_da(v, par, ris[v], ops, controllo=(v == "V5"), note=note))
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
