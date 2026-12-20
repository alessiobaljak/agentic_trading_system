"""Prova 116: DIX (mercati oscuri) e GEX (gamma dei grandi operatori) come luci per lo SPY. Regole: REGOLE.md (con il chiarimento della variante 4).

    python3 -m stock.ricerca.prova_116.prova            # 8 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_116.prova --prova    # come sopra senza registrare
Il segnale del giorno t esce dopo la chiusura: l'ordine e' all'apertura del giorno di borsa t+2 (LAG = 2).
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
from stock.ricerca.dati_comuni import barre_alpaca
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
DATI = QUI / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
INIZIO, FINE = "2016-01-04", "2024-12-31"
FINESTRA = 504
LAG = 2
SEME = 116
N_CASO = 200
GIORNI = 252
SCARTO = 0.0002           # per lato su SPY
TASSA_SEC = 20.60e-6      # sulle vendite (anche i corti aperti)
PRESTITO = 0.03           # l'anno, sui corti e sulla parte oltre il 100%
MARGINE_LUNGO, MARGINE_CORTO = 0.25, 0.30
N_SCONTO = {"N=6": 6, "N=12": 12, "N=tutte(116)": 116}
SCALA = "giorni di borsa (righe delle barre di SPY); segnale a t dopo la chiusura, ordine all'apertura di t+2; conto su 252 giorni"
VARIANTI = {
    "V1": "DIX: SPY se D50, contanti altrimenti",
    "V2": "GEX: SPY se non G20, contanti altrimenti",
    "V3": "due luci: SPY sempre, contanti con G20 e non D50",
    "V4": "lungo-corto: corto 100% con G20 e D20; contanti con G20, non D50, non D20; lungo negli altri",
    "V5": "quota dosata: 125% se non G20 e D50; 50% se G20; 100% altrimenti",
    "V6": "voto delle tre luci: (D50 + non G20 + dD)/3",
    "V7": "controllo a caso: stessa frazione fuori della V3, blocchi della stessa lunghezza media (200 estrazioni, seme 116)",
    "V8": "controllo spostato: V3 con segnale ritardato di altri 20 giorni di borsa",
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto", "prob_N6", "prob_N12", "prob_Ntutte",
           "prob_battere_spy", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def carica_dix() -> pd.DataFrame:
    d = pd.read_csv(DATI / "DIX_raw.csv", index_col=0, parse_dates=True)
    d = vault.taglia(d)          # subito: niente dopo il 31 dicembre 2024
    vault.controlla_serie(d, prova=116)
    return d


def carica_spy() -> pd.DataFrame:
    b = barre_alpaca("SPY", "1Day", "2015-01-01", FINE)
    b.index = pd.DatetimeIndex(b.index.tz_localize(None) if b.index.tz is not None else b.index).normalize()
    b = vault.taglia(b)
    vault.controlla_serie(b, prova=116)
    return b


# ------------------------------------------------------------------ segnali
def segnali(dix: np.ndarray, gex: np.ndarray, finestra: int = FINESTRA) -> pd.DataFrame:
    """Per ogni riga t: soglie dai soli `finestra` valori PRECEDENTI (t escluso). Righe senza finestra intera: valido = False."""
    n = len(dix)
    D50 = np.zeros(n, bool); D20 = np.zeros(n, bool); G20 = np.zeros(n, bool); dD = np.zeros(n, bool); ok = np.zeros(n, bool)
    for t in range(finestra, n):
        wd, wg = dix[t - finestra:t], gex[t - finestra:t]
        D50[t] = dix[t] > np.percentile(wd, 50)
        D20[t] = dix[t] < np.percentile(wd, 20)
        G20[t] = gex[t] < np.percentile(wg, 20)
        dD[t] = dix[t] - dix[t - 20:t + 1].mean() > 0
        ok[t] = True
    return pd.DataFrame({"D50": D50, "D20": D20, "G20": G20, "dD": dD, "valido": ok})


def bersagli(s: pd.DataFrame) -> dict:
    """Quota di SPY (con segno, frazione del conto) decisa dal segnale di ogni riga, per ogni variante."""
    D50, D20, G20, dD = s["D50"].to_numpy(), s["D20"].to_numpy(), s["G20"].to_numpy(), s["dD"].to_numpy()
    out = {}
    out["V1"] = np.where(D50, 1.0, 0.0)
    out["V2"] = np.where(~G20, 1.0, 0.0)
    out["V3"] = np.where(G20 & ~D50, 0.0, 1.0)
    out["V4"] = np.where(G20 & D20, -1.0, np.where(G20 & ~D50 & ~D20, 0.0, 1.0))
    out["V5"] = np.where(G20, 0.5, np.where(D50, 1.25, 1.0))
    out["V6"] = (D50.astype(float) + (~G20).astype(float) + dD.astype(float)) / 3.0
    ok = s["valido"].to_numpy()
    return {k: pd.Series(np.where(ok, v, np.nan), index=s.index) for k, v in out.items()}


def sul_calendario(tgt: pd.Series, cal: pd.DatetimeIndex, lag: int = LAG) -> pd.Series:
    """Il segnale della riga t vale dall'apertura della riga t+lag; ripete l'ultimo valore sui giorni senza riga del file."""
    return tgt.shift(lag).reindex(tgt.index.union(cal)).ffill().reindex(cal)


# ------------------------------------------------------------------ conto
def simula(w: np.ndarray, rn: np.ndarray, ri: np.ndarray, c: np.ndarray, mezzi_costi: bool = False) -> dict:
    """Conto in valore. w[t] = quota bersaglio dall'apertura di t. Ogni apertura si riporta al bersaglio (costo sullo scambio).
    Margine controllato alla chiusura: sotto il minimo, chiusura forzata alla chiusura. Conto mai sotto zero (a zero resta zero)."""
    k = 0.5 if mezzi_costi else 1.0
    n = len(w)
    E_, P = 1.0, 0.0
    x = np.zeros(n); costo = np.zeros(n); lev = np.zeros(n); cambi = np.zeros(n, bool); forzate = []
    morto = False
    for t in range(n):
        E0 = E_
        if morto:
            continue
        E_ += P * rn[t]; P *= (1 + rn[t])
        T = w[t] * E_
        tr = T - P
        cs = k * (abs(tr) * SCARTO + max(-tr, 0.0) * TASSA_SEC)
        E_ -= cs
        T = w[t] * E_
        P = T
        cambi[t] = abs(w[t] - (w[t - 1] if t else 0.0)) > 1e-12
        lev[t] = abs(P) / E_ if E_ > 0 else 0.0
        liquidi = max(0.0, E_ - max(P, 0.0))
        presta = max(-P, 0.0) + max(P - E_, 0.0)
        E_ += liquidi * c[t] - presta * PRESTITO / GIORNI
        E_ += P * ri[t]; P *= (1 + ri[t])
        minimo = MARGINE_LUNGO * max(P, 0.0) + MARGINE_CORTO * max(-P, 0.0)
        if E_ < minimo - 1e-15 and P != 0.0:          # chiusura forzata alla chiusura del giorno
            cf = k * (abs(P) * SCARTO + max(-P, 0.0) * TASSA_SEC)
            E_ -= cf; cs += cf; P = 0.0; forzate.append(t)
        if E_ <= 0:
            E_, P, morto = 0.0, 0.0, True
        costo[t] = cs / E0 if E0 > 0 else 0.0
        x[t] = E_ / E0 - 1 if E0 > 0 else 0.0
    return {"x": x, "costo": costo, "leva_max": float(lev.max()), "cambi": cambi, "forzate": forzate, "morto": morto}


def caso_blocchi(out: np.ndarray, rng) -> np.ndarray:
    """Stessa frazione di giorni fuori della V3, in blocchi di lunghezza media uguale, a posizioni a caso. out: bool (True = fuori)."""
    n, F = len(out), int(out.sum())
    k = max(1, int(((np.diff(out.astype(int)) == 1).sum()) + (1 if out[0] else 0)))
    L = F / k
    lung, tot = [], 0
    while tot < F:
        b = int(min(rng.geometric(1.0 / L), F - tot)); lung.append(b); tot += b
    m = len(lung)
    tagli = np.sort(rng.integers(0, n - F + 1, size=m))            # gli m blocchi si inseriscono fra i giorni "dentro"
    res = np.zeros(n, bool); pos = 0; dentro_visti = 0
    for b, tg in zip(lung, tagli):
        pos += int(tg - dentro_visti); dentro_visti = int(tg)
        res[pos:pos + b] = True; pos += b
    return res


# ------------------------------------------------------------------ valutazione
def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    try:
        c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        c = "?"
    return f"{c} (REGOLE 64dc700; codice della prova non committato)"


def valuta(x: pd.Series, spy: pd.Series, c: pd.Series, tutti: list) -> dict:
    ex = E.esame(x, spy, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    pN = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_SCONTO.items()}
    eq = (1 + x).cumprod()
    dd_lordo = float((eq / eq.cummax() - 1).min())
    return {"giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_oltre": m["annuo_composto"], "annuo_somma_oltre": m["annuo_somma"],
            "discesa_max_oltre": m["discesa_max"], "discesa_max_conto": dd_lordo, "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_senza_sconto": iv["probabilita"], "prob_N": pN, "prob_battere_spy": ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "sharpe_spy": ex["confronto_spy"]["misure"]["sharpe"], "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"],
            "anni_non_positivi": ex["esame"]["anni_non_positivi"], "min_giorno": float(x.min()), "max_giorno": float(x.max()),
            "annuo_composto_conto": float((1 + x).prod() ** (GIORNI / len(x)) - 1)}


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    errori = {}
    dix = carica_dix()
    spy_b = carica_spy()
    scarico = (DATI / "scarico.txt").read_text().strip()
    cal_all = spy_b.index
    o, cl = spy_b["Open"].to_numpy(float), spy_b["Close"].to_numpy(float)
    rn_all = np.r_[0.0, o[1:] / cl[:-1] - 1]
    ri_all = cl / o - 1
    j0 = int(np.flatnonzero(cal_all >= INIZIO)[0])
    cal = cal_all[j0:]
    rn, ri = rn_all[j0:], ri_all[j0:]
    c = contanti_giornalieri(cal); vault.controlla_serie(c)
    cv = c.to_numpy(float)
    spy_r = pd.Series((1 + rn) * (1 + ri) - 1, index=cal)
    # controllo dei dati
    mancanti = sorted(set(cal) - set(dix.index))
    ctl = {"scarico": scarico, "righe_dix_2011_2024": len(dix), "giorni_borsa_2016_2024": len(cal), "giorni_borsa_senza_riga_dix": [str(d.date()) for d in mancanti][:20],
           "n_giorni_borsa_senza_riga_dix": len(mancanti), "righe_dix_non_in_borsa": int(len(set(dix.index[dix.index >= INIZIO]) - set(cal)))}
    try:
        import yfinance as yf
        g = None
        for _ in range(4):
            g = yf.download("^GSPC", start="2011-04-25", end="2025-01-01", progress=False, auto_adjust=False)
            if len(g):
                break
            import time; time.sleep(8)
        if isinstance(g.columns, pd.MultiIndex):
            g.columns = g.columns.get_level_values(0)
        g = vault.taglia(g)
        rg = g["Close"].pct_change(); rd = dix["price"].pct_change()
        dif = (rg.reindex(rd.index) - rd).abs().dropna()
        ctl["price_contro_GSPC"] = {"giorni": int(len(dif)), "quota_sotto_0.05%": float((dif < 0.0005).mean()), "massima": float(dif.max())}
    except Exception as e:
        ctl["price_contro_GSPC"] = f"non eseguito: {e!r}"[:200]
    s = segnali(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float))
    s.index = dix.index
    tg = bersagli(s)
    w = {v: sul_calendario(tg[v], cal).fillna(0.0).to_numpy(float) for v in tg}
    w["V8"] = sul_calendario(tg["V3"], cal, LAG + 20).fillna(0.0).to_numpy(float)
    ris_sim, x, costo = {}, {}, {}
    for v in ("V1", "V2", "V3", "V4", "V5", "V6", "V8"):
        r = simula(w[v], rn, ri, cv); ris_sim[v] = r
        x[v], costo[v] = pd.Series(r["x"], index=cal), pd.Series(r["costo"], index=cal)
    # V7: controllo a caso
    out3 = w["V3"] == 0.0
    rng = np.random.default_rng(SEME)
    shs = np.empty(N_CASO)
    for q in range(N_CASO):
        wq = np.where(caso_blocchi(out3, rng), 0.0, 1.0)
        shs[q] = E.sharpe(pd.Series(simula(wq, rn, ri, cv)["x"] - cv))
    sh3 = E.sharpe(x["V3"] - c)
    caso = {"mediana": float(np.median(shs)), "p5": float(np.percentile(shs, 5)), "p95": float(np.percentile(shs, 95)), "min": float(shs.min()),
            "max": float(shs.max()), "rango_v3": float((shs < sh3).mean()), "v3": sh3, "v8": E.sharpe(x["V8"] - c),
            "frazione_fuori_v3": float(out3.mean())}
    pd.DataFrame({"sharpe_oltre_contanti": shs}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    cand = ("V1", "V2", "V3", "V4", "V5", "V6")
    tutti = [{"sharpe": E.sharpe(x[v] - c), "giorni": len(x[v])} for v in cand]
    ris = {}
    for v in list(cand) + ["V8"]:
        try:
            ris[v] = valuta(x[v], spy_r, c, tutti)
            ris[v]["leva_max"] = ris_sim[v]["leva_max"]; ris[v]["chiusure_forzate"] = len(ris_sim[v]["forzate"]); ris[v]["conto_morto"] = ris_sim[v]["morto"]
            ris[v]["cambi_totali"] = int(ris_sim[v]["cambi"].sum())
            ris[v]["costo_medio_annuo"] = float(costo[v].sum() / (len(costo[v]) / GIORNI))
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
    # accanto, senza giudicare
    try:
        p96 = pd.read_csv(Path(__file__).resolve().parents[1] / "prova_096" / "risultati" / "posizioni.csv", index_col=0, parse_dates=True)["V4_SPY"] > 0
    except Exception:
        p96 = None
    try:
        p113 = pd.read_csv(Path(__file__).resolve().parents[1] / "prova_113" / "risultati" / "posizioni.csv", index_col=0, parse_dates=True)["V1_peso"] > 0
    except Exception:
        p113 = None
    accanto = {}
    sz = spy_r - c
    for v in ris:
        z = x[v] - c
        pos_in = pd.Series(w[v] > 0, index=cal)
        a = {"giorni_in_posizione": float((w[v] != 0).mean()), "giorni_corto": float((w[v] < 0).mean()),
             "cambi_per_anno": {int(y): int(g.sum()) for y, g in pd.Series(ris_sim[v]["cambi"], index=cal).groupby(cal.year)},
             "beta_spy": float(np.cov(z, sz)[0, 1] / sz.var()),
             "anno_2020": float((1 + z[z.index.year == 2020]).prod() - 1), "anno_2022": float((1 + z[z.index.year == 2022]).prod() - 1),
             "spy_2020": float((1 + sz[sz.index.year == 2020]).prod() - 1), "spy_2022": float((1 + sz[sz.index.year == 2022]).prod() - 1),
             "sharpe_2016_2019": E.sharpe(z[z.index.year <= 2019]), "sharpe_2020_2024": E.sharpe(z[z.index.year >= 2020]),
             "sharpe_spy_2016_2019": E.sharpe(sz[sz.index.year <= 2019]), "sharpe_spy_2020_2024": E.sharpe(sz[sz.index.year >= 2020])}
        for nome, p in (("96_V4", p96), ("113_V1", p113)):
            if p is None:
                a[f"luce_{nome}"] = "non riportato"; continue
            q = pd.concat([pos_in, p.reindex(cal)], axis=1).dropna()
            a[f"luce_{nome}"] = {"giorni": int(len(q)), "correlazione": float(np.corrcoef(q.iloc[:, 0].astype(float), q.iloc[:, 1].astype(float))[0, 1]) if q.iloc[:, 0].nunique() > 1 and q.iloc[:, 1].nunique() > 1 else None,
                                 "quota_giorni_uguali": float((q.iloc[:, 0] == q.iloc[:, 1]).mean())}
        # sensibilita'
        if v != "V8":
            w1 = sul_calendario(tg[v], cal, 1).fillna(0.0).to_numpy(float)
            a["sharpe_apertura_t+1"] = E.sharpe(pd.Series(simula(w1, rn, ri, cv)["x"] - cv))
            a["sharpe_meta_costi"] = E.sharpe(pd.Series(simula(w[v], rn, ri, cv, mezzi_costi=True)["x"] - cv))
        accanto[v] = a
    accanto["DIX_contro_GEX_per_anno"] = {v: {int(y): float(g.mean() * GIORNI) for y, g in (x[v] - c).groupby(cal.year)} for v in ("V1", "V2")}
    accanto["SPY_per_anno"] = {int(y): float(g.mean() * GIORNI) for y, g in sz.groupby(cal.year)}
    # salvataggi
    pd.DataFrame({v: x[v] for v in x}).assign(contanti=c, SPY=spy_r).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame({f"{v}_quota": w[v] for v in w}, index=cal).to_csv(RIS / "posizioni.csv", index_label="Date")
    json.dump({"risultati": ris, "accanto": accanto, "caso": caso, "controlli_dati": ctl, "errori": errori}, (RIS / "risultati.json").open("w", encoding="utf-8"),
              indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in VARIANTI:
            par = {"descrizione": VARIANTI[v], "lag": LAG + (20 if v == "V8" else 0), "finestra": FINESTRA, "scarto": SCARTO, "tassa_sec": TASSA_SEC,
                   "prestito": PRESTITO, "seme": SEME}
            riga = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 116, "variante": v, "parametri": json.dumps(par, ensure_ascii=False),
                    "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "seme": SEME}
            if v == "V7":
                riga.update({"giorni": len(cal), "sharpe_oltre_contanti": caso["mediana"], "esito": "controllo",
                             "note": f"mediana, p95 {caso['p95']:.2f}, V3 rango {caso['rango_v3']:.3f}, V8 {caso['v8']:.2f}"})
            elif v in ris:
                r = ris[v]
                riga.update({"giorni": r["giorni"], "operazioni": r["cambi_totali"], "sharpe_oltre_contanti": round(r["sharpe"], 4),
                             "annuo_composto_oltre_contanti": round(r["annuo_composto_oltre"], 4), "discesa_max": round(r["discesa_max_oltre"], 4),
                             "t_robusto": round(r["t_robusto"], 3), "prob_N6": round(r["prob_N"]["N=6"], 3), "prob_N12": round(r["prob_N"]["N=12"], 3),
                             "prob_Ntutte": round(r["prob_N"]["N=tutte(116)"], 3), "prob_battere_spy": round(r["prob_battere_spy"], 3),
                             "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
                             "esito": "controllo" if v == "V8" else ("passa l'esame" if not r["anni_non_positivi"] and r["t_robusto"] >= 3 and r["prob_N"]["N=6"] >= 0.8 else "non passa l'esame"),
                             "note": f"leva max {r['leva_max']:.2f}; chiusure forzate {r['chiusure_forzate']}"})
            else:
                riga.update({"esito": "errore", "note": errori.get(v, "non eseguita")[:300]})
            registra(riga)
    print(f"SPY tenuto 2016-2024: Sharpe oltre contanti {ris['V1']['sharpe_spy']:.2f}")
    for v, r in ris.items():
        print(f"{v}: Sh {r['sharpe']:.2f} t {r['t_robusto']:.2f} pN6 {r['prob_N']['N=6']:.2f} spy {r['prob_battere_spy']:.2f} dd {r['discesa_max_conto']*100:.0f}% neg {r['anni_non_positivi']} leva {r['leva_max']:.2f} min {r['min_giorno']*100:.1f}% max {r['max_giorno']*100:.1f}%")
    print(f"V7 caso: mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f}; V3 {caso['v3']:.2f} rango {caso['rango_v3']:.3f}; V8 {caso['v8']:.2f}")
    print("dati:", {k: ctl[k] for k in ("n_giorni_borsa_senza_riga_dix", "price_contro_GSPC")})
    if errori:
        print("ERRORI:", {k: v[:100] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
