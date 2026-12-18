"""Prova 102: «vendi a maggio» come rotazione dei settori. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_102.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_102.prova --prova    # come sopra senza registrare
"""
from __future__ import annotations

import csv
import hashlib
import itertools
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
COMMIT_REGOLE = "(REGOLE.md del 18/12/2026, nessuna modifica in sospeso)"
INIZIO, FINE = "2016-01-04", "2024-12-31"
COMM = 0.0005
SCARTO_SPY, SCARTO_ALTRI = 0.0001, 0.0002
PRESTITO = 0.003
GIORNI = 252
N_SCONTO, N_ALTRI = 9, {"N=6": 6, "N=101": 101}
INVERNO = (11, 12, 1, 2, 3, 4)
ATTIVI = ["SPY", "IEF", "XLY", "XLI", "XLB", "XLP", "XLV", "XLU"]
CICLICI, DIFENSIVI = ["XLY", "XLI", "XLB"], ["XLP", "XLV", "XLU"]
COSTO = np.array([COMM + (SCARTO_SPY if a == "SPY" else SCARTO_ALTRI) for a in ATTIVI])
SCALA = "giorni di borsa (righe di SPY.csv); cambio all'apertura del primo giorno di novembre e di maggio; conto su 252 giorni"
VARIANTI = {
    "V1": "SPY d'inverno, contanti d'estate",
    "V2": "SPY d'inverno, IEF d'estate",
    "V3": "ciclici d'inverno, difensivi d'estate, sempre investito",
    "V4": "lungo-corto in pari: inverno lunghi ciclici e corti difensivi, estate il contrario; prestito 0,3% l'anno sul corto",
    "V5": "SPY d'inverno, difensivi d'estate",
    "V6": "controllo a caso: tutti i 924 calendari di 6 mesi su 12 applicati come la V1",
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto9", "prob_N6", "prob_N101",
           "prob_battere_spy", "rango_su_924", "anni_non_positivi", "esito", "note"]


def peso(gruppo, v=1.0):
    w = np.zeros(len(ATTIVI))
    for a in gruppo:
        w[ATTIVI.index(a)] = v / len(gruppo)
    return w


def target() -> dict:
    spy, ief = peso(["SPY"]), peso(["IEF"])
    cic, dif = peso(CICLICI), peso(DIFENSIVI)
    return {"V1": (spy, 0 * spy), "V2": (spy, ief), "V3": (cic, dif), "V4": (0.5 * cic - 0.5 * dif, 0.5 * dif - 0.5 * cic), "V5": (spy, dif)}


# ------------------------------------------------------------------ dati
def sector(s: str) -> pd.DataFrame:
    a = pd.read_csv(DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_all.csv.gz", index_col=0)
    a.index = pd.to_datetime(a.index, utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    vault.controlla_serie(a, prova=102)
    return vault.taglia(a)


def carica():
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    ief = pd.read_csv(DATI / "p28_yahoo_IEF.csv", index_col=0, parse_dates=True)
    for d in (spy, ief):
        vault.controlla_serie(d, prova=102)
    spy, ief = vault.taglia(spy), vault.taglia(ief)
    spy = spy[spy.index >= INIZIO]
    cal = spy.index
    ief = ief.reindex(cal)
    sett = {s: sector(s).reindex(cal) for s in CICLICI + DIFENSIVI}
    return cal, spy, ief, sett


def notte_giorno(cal, spy, ief, sett):
    n = len(cal)
    rn, ri = np.zeros((n, len(ATTIVI))), np.zeros((n, len(ATTIVI)))
    adj = spy["Adj Close"]
    ap = spy["Open"] * adj / spy["Close"]
    rn[1:, 0] = (ap / adj.shift(1) - 1).to_numpy()[1:]
    ri[:, 0] = (adj / ap - 1).to_numpy()
    adj = ief["AdjClose"]
    ap = ief["Open"] * adj / ief["Close"]
    rn[1:, 1] = (ap / adj.shift(1) - 1).to_numpy()[1:]
    ri[:, 1] = (adj / ap - 1).to_numpy()
    for s, d in sett.items():
        j = ATTIVI.index(s)
        rn[1:, j] = (d["Open"] / d["Close"].shift(1) - 1).to_numpy()[1:]
        ri[:, j] = (d["Close"] / d["Open"] - 1).to_numpy()
    assert np.isfinite(rn).all() and np.isfinite(ri).all(), "rendimenti non finiti"
    return rn, ri


def stato_stagione(cal, mesi_inverno=INVERNO) -> np.ndarray:
    """0 = stagione 'lunga' (mese nell'insieme), 1 = altra; il cambio vale dall'apertura del primo giorno di borsa del mese."""
    return np.where(np.isin(cal.month, mesi_inverno), 0, 1)


def giorni_di_cambio(stato: np.ndarray) -> np.ndarray:
    cambio = np.zeros(len(stato), bool)
    cambio[0] = True
    cambio[1:] = stato[1:] != stato[:-1]
    return cambio


# ------------------------------------------------------------------ motore
def simula(stato, cambio, W, rn, ri, c) -> tuple:
    """Motore a valore: quote che si spostano con i prezzi, ribilanciamento solo ai cambi. Ritorna (rendimento sul conto, costo, cambi)."""
    h, cash, nav_prec = np.zeros(len(ATTIVI)), 1.0, 1.0
    n = len(stato)
    x, costi = np.zeros(n), np.zeros(n)
    for t in range(n):
        h = h * (1 + rn[t])
        cash_pre = cash
        costo = 0.0
        if cambio[t]:
            nav = h.sum() + cash
            tgt = W[stato[t]] * nav
            costo = float((np.abs(tgt - h) * COSTO).sum())
            cash = nav - tgt.sum() - costo
            h = tgt
        h = h * (1 + ri[t])
        short = float(-h[h < 0].sum())
        cash = cash + c[t] * (cash_pre + cash) / 2.0 - PRESTITO / GIORNI * short
        nav_ora = h.sum() + cash
        x[t] = nav_ora / nav_prec - 1.0
        costi[t] = costo / nav_prec
        nav_prec = nav_ora
    return x, costi, cambio.copy()


def serie_veloce(stato_in_spy: np.ndarray, rn_s, ri_s, c) -> np.ndarray:
    """Solo SPY / contanti, pesi 0-1 (come la 96); usata per i 924 calendari e per il controllo della V1."""
    pos = stato_in_spy.astype(float)
    pv = np.concatenate([[0.0], pos[:-1]])
    lordo = pv * rn_s + pos * ri_s
    liquidi = 1.0 - (pv + pos) / 2.0
    return lordo + liquidi * c - np.abs(pos - pv) * (COMM + SCARTO_SPY)


def tutti_i_calendari():
    return list(itertools.combinations(range(1, 13), 6))


# ------------------------------------------------------------------ esame
def valuta(nome, x, c, spy_r, tutti, caso) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p9 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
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
    if not p9 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=9 {p9:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1" and caso is not None and not caso["rango_v1"] >= 0.95:
        motivi.append(f"V1 non nel 5% piu' alto dei 924 calendari (rango {caso['rango_v1']:.3f}, posizione {caso['posizione_v1']} su {caso['n']})")
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    spy_tot = (1 + spy_r).prod() ** (GIORNI / len(spy_r)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": float(tot), "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto9": p9, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"],
            "annuo_composto_spy_conto": float(spy_tot), "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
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


def riga_da(nome, par, r, ops, errore=None, controllo=False, note="", rango="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 102, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": "nessuno (deterministica)"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto9": _f(r["prob_sconto9"]),
            "prob_N6": _f(r["prob_altri_N"]["N=6"]), "prob_N101": _f(r["prob_altri_N"]["N=101"]), "prob_battere_spy": _f(r["prob_battere_spy"]), "rango_su_924": rango,
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


def stagioni(z: pd.Series, stato: np.ndarray) -> list:
    """Composto oltre i contanti di ogni stagione (serie di giorni consecutivi con lo stesso stato)."""
    blocchi = np.cumsum(giorni_di_cambio(stato))
    out = []
    for b in np.unique(blocchi):
        s = z[blocchi == b]
        out.append({"stato": "inverno" if stato[blocchi == b][0] == 0 else "estate", "dal": str(s.index[0].date()), "al": str(s.index[-1].date()),
                    "giorni": int(len(s)), "composto": float((1 + s).prod() - 1)})
    return out


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    cal, spy, ief, sett = carica()
    rn, ri = notte_giorno(cal, spy, ief, sett)
    c = contanti_giornalieri(cal)
    vault.controlla_serie(c)
    cv = c.to_numpy(float)
    completo = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True))["Adj Close"]
    spy_r = completo.pct_change().reindex(cal)          # SPY tenuto: chiusura aggiustata su chiusura aggiustata, come nelle prove 88 e 96
    stato = stato_stagione(cal)
    cambio = giorni_di_cambio(stato)
    W = target()
    x, costo, ordini, ris, errori = {}, {}, {}, {}, {}
    for v, w in W.items():
        try:
            xv, cv_, ov = simula(stato, cambio, w, rn, ri, cv)
            x[v], costo[v], ordini[v] = pd.Series(xv, index=cal), pd.Series(cv_, index=cal), pd.Series(ov, index=cal)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
    # controllo a caso: i 924 calendari
    caso = None
    try:
        shs, cal_list = [], tutti_i_calendari()
        for mesi in cal_list:
            st = stato_stagione(cal, mesi)
            xq = serie_veloce((st == 0), rn[:, 0], ri[:, 0], cv)
            shs.append(E.sharpe(pd.Series(xq - cv)))
        shs = np.array(shs)
        k1 = cal_list.index(tuple(sorted(INVERNO)))
        sh_v1_veloce = float(shs[k1])
        rango = float((shs < sh_v1_veloce).mean() + 0.5 * ((shs == sh_v1_veloce).sum() - 1) / len(shs))
        posiz = int((shs > sh_v1_veloce).sum() + 1)
        caso = {"n": len(shs), "mediana": float(np.median(shs)), "p5": float(np.percentile(shs, 5)), "p95": float(np.percentile(shs, 95)), "min": float(shs.min()),
                "max": float(shs.max()), "v1_veloce": sh_v1_veloce, "rango_v1": rango, "posizione_v1": posiz, "positivi": int((shs > 0).sum()),
                "calendari_distinti": len(set(cal_list)), "migliore": list(cal_list[int(shs.argmax())]), "sharpe_migliore": float(shs.max())}
        pd.DataFrame({"mesi": [",".join(map(str, m)) for m in cal_list], "sharpe_oltre_contanti": shs}).to_csv(RIS / "calendari_924.csv", index=False)
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(x[v] - c), "giorni": len(x[v])} for v in x if v in ("V1", "V2", "V3", "V4", "V5")]
    for v in x:
        try:
            ris[v] = valuta(v, x[v], c, spy_r, tutti, caso)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    accanto = {}
    try:
        p20 = pd.read_csv(QUI.parent / "prova_020" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True)
        p20 = p20["CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo"]
        vault.controlla_serie(p20)
    except Exception:
        p20 = None
    sz = spy_r - c
    for v in ris:
        z = x[v] - c
        anni = {int(a): float((1 + z[z.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
        anni_spy = {int(a): float((1 + sz[sz.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)}
        corr_spy = float(np.corrcoef(z, sz)[0, 1])
        beta = float(np.cov(z, sz)[0, 1] / np.var(sz, ddof=1))
        corr20 = None
        if p20 is not None:
            q = pd.concat([z, p20.reindex(z.index)], axis=1).dropna()
            corr20 = float(np.corrcoef(q.iloc[:, 0], q.iloc[:, 1])[0, 1]) if len(q) > 100 else None
        accanto[v] = {"cambi_totali": int(ordini[v].sum()), "costo_medio_per_anno": float(costo[v].sum() / (len(costo[v]) / GIORNI)), "giorno_peggiore": float(z.min()),
                      "anni_variante": anni, "anni_spy": anni_spy, "corr_spy": corr_spy, "beta_spy": beta, "corr_con_20": corr20, "stagioni": stagioni(z, stato)}
    accanto["SPY"] = {"stagioni": stagioni(sz, stato)}
    # salvataggi
    pd.DataFrame({v: x[v] for v in x}).assign(contanti=c, SPY=spy_r).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    json.dump({"risultati": ris, "accanto": accanto, "caso": caso, "errori": errori}, (RIS / "risultati.json").open("w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in VARIANTI:
            par = {"descrizione": VARIANTI[v], "comm": COMM, "scarto_spy": SCARTO_SPY, "scarto_altri": SCARTO_ALTRI, "prestito": PRESTITO, "N_sconto": N_SCONTO, "inverno": list(INVERNO)}
            if v == "V6":
                if caso:
                    riga = riga_da(v, par, ris.get("V1") and {**ris["V1"], "motivi": [], "anni_non_positivi": ris["V1"]["anni_non_positivi"]}, "", controllo=True,
                                   note=f"924 calendari: V1 rango {caso['rango_v1']:.3f}, posizione {caso['posizione_v1']}, p95 {caso['p95']:.2f}, mediana {caso['mediana']:.2f}, migliore {caso['sharpe_migliore']:.2f}",
                                   rango=f"{caso['posizione_v1']}/{caso['n']}")
                else:
                    riga = riga_da(v, par, None, 0, errore=errori.get("V6", "non eseguita"))
                registra(riga)
            elif v in ris:
                registra(riga_da(v, par, ris[v], int(ordini[v].sum())))
            else:
                registra(riga_da(v, par, None, 0, errore=errori.get(v, "non eseguita")))
    r0 = next(iter(ris.values()))
    print("SPY tenuto 2016-2024: Sharpe oltre contanti %.2f, annuo composto oltre %.2f%%, discesa %.1f%%" % (r0["sharpe_spy"], r0["annuo_composto_spy_oltre"] * 100, r0["discesa_spy"] * 100))
    for v, rr in ris.items():
        print(f"{v}: Sh {rr['sharpe']:.2f} annuo_oltre {rr['annuo_composto_oltre']*100:.2f}% disc {rr['discesa_max']*100:.1f}% t {rr['t_robusto']:.2f} p9 {rr['prob_sconto9']:.2f} spy {rr['prob_battere_spy']:.2f} neg {rr['anni_non_positivi']} cambi {accanto[v]['cambi_totali']}")
    if caso:
        print("V6: V1 rango %.3f posizione %d/%d p95 %.2f mediana %.2f" % (caso["rango_v1"], caso["posizione_v1"], caso["n"], caso["p95"], caso["mediana"]))
    if errori:
        print("ERRORI:", {k: v[:120] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
