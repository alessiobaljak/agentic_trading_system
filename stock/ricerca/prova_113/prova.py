"""Prova 113: MOVE, OVX, GVZ come luce di rischio per lo SPY. Regole: REGOLE.md (congelate); letture e scelte: in fondo a RISULTATI.md.

    python3 -m stock.ricerca.prova_113.prova            # 7 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_113.prova --prova    # come sopra senza registrare
"""
from __future__ import annotations

import csv, hashlib, json, subprocess, sys, traceback, warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_096 import prova as P96

warnings.filterwarnings("ignore")
QUI = Path(__file__).parent
DATI = QUI / "dati"
DATI_SPY = QUI.parent / "dati"
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
INIZIO, FINE = "2016-01-04", "2024-12-31"
COMM, SCARTO = 0.0005, 0.0001
GIORNI = 252
SEME = 113
FINESTRA, MIN_PERIODI, RIEMPI_MAX, BUCHI_MAX = 1000, 950, 3, 5
RITARDO = 2
N_CASO, SPOSTA_MIN = 1000, 63
N_SCONTO = {"N=7": 7, "N=12": 12, "N=119": 119}
SOGLIA_SPY_SHARPE = 0.73
SCALA = "giorni di borsa (righe di SPY.csv); valore al giorno t, ordine all'apertura di t+2; conto su 252 giorni"
VARIANTI = {
    "V1": "fuori se MOVE > P80 dei 1000 giorni prima",
    "V2": "fuori se MOVE > mediana dei 1000 giorni prima",
    "V3": "fuori se MOVE/VIX > P80 del rapporto",
    "V4": "fuori se MOVE > media 63 e media 21 > media 63",
    "V5": "fuori se almeno 2 su 4 fra VIX, MOVE, OVX, GVZ > P80",
    "V6": "tre luci: quota = segnali spenti/3 (MOVE alto, vol 21 giorni SPY > P80, SPY sotto media 200)",
    "V7": "controllo a caso: stato di V1 sfasato (1000 sfasamenti >= 63 giorni, seme 113)",
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni", "operazioni", "sharpe_oltre_contanti",
           "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_N7", "prob_N12", "prob_N119", "prob_battere_spy",
           "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def carica_spy():
    spy = pd.read_csv(DATI_SPY / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(spy, prova=113)
    return vault.taglia(spy)


def carica_indici() -> dict:
    out = {}
    for s in ("VIX", "MOVE", "OVX", "GVZ"):
        d = pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)
        vault.controlla_serie(d, prova=113)
        out[s] = vault.taglia(d)["Close"].astype(float)
    return out


def riempi(x: pd.Series, cal) -> pd.Series:
    """Sul calendario dello SPY, ultimo valore al massimo per RIEMPI_MAX giorni di borsa; oltre, resta vuoto."""
    return x.reindex(cal).ffill(limit=RIEMPI_MAX)


def buchi(x_grezzo: pd.Series, x_pieno: pd.Series, cal, inizio=INIZIO, fine=FINE) -> dict:
    """Nel periodo giudicato: giorni vuoti prima del riempimento, serie piu' lunga di vuoti di fila (dopo la regola dei 3 giorni gia' applicata sul grezzo) e quota di vuoti rimasti."""
    m = (cal >= inizio) & (cal <= fine)
    g = x_grezzo.reindex(cal)[m].isna().to_numpy()
    run = best = 0
    for v in g:
        run = run + 1 if v else 0
        best = max(best, run)
    resto = x_pieno[m].isna().to_numpy()
    return {"vuoti_grezzi": int(g.sum()), "max_di_fila": int(best), "vuoti_rimasti": int(resto.sum()), "quota_vuoti_rimasti": float(resto.mean()), "giorni": int(m.sum())}


# ------------------------------------------------------------------ segnali (stato: True = agitato)
def soglia(x: pd.Series, q: float = 0.8, n: int = FINESTRA) -> pd.Series:
    """Percentile q dei n valori da t-n a t-1 (t ESCLUSO)."""
    return x.shift(1).rolling(n, min_periods=MIN_PERIODI).quantile(q)


def alto(x: pd.Series, q: float = 0.8) -> pd.Series:
    return (x > soglia(x, q)).fillna(False).astype(bool)


def stati(spy: pd.DataFrame, ind: dict) -> dict:
    cal = spy.index
    f = {k: riempi(v, cal) for k, v in ind.items()}
    mv = f["MOVE"]
    r = spy["Adj Close"].pct_change()
    vol = r.rolling(21).std()
    s = {}
    s["V1"] = alto(mv)
    s["V2"] = alto(mv, 0.5)
    s["V3"] = alto(mv / f["VIX"])
    ma63, ma21 = mv.rolling(63).mean(), mv.rolling(21).mean()
    s["V4"] = ((mv > ma63) & (ma21 > ma63)).fillna(False).astype(bool)
    s["V5"] = (sum(alto(f[k]).astype(int) for k in ("VIX", "MOVE", "OVX", "GVZ")) >= 2)
    luce_vol = (vol > soglia(vol)).fillna(False).astype(bool)       # regola della 96-V4, giornaliera
    sma200 = spy["Adj Close"].rolling(200).mean()
    luce_trend = (spy["Adj Close"] < sma200).fillna(False).astype(bool)
    s["V6_quota"] = 1.0 - (s["V1"].astype(int) + luce_vol.astype(int) + luce_trend.astype(int)) / 3.0
    s["luce_vol"] = luce_vol
    return s


def pesi(stato, ritardo: int = RITARDO) -> pd.Series:
    """Peso SPY tenuto dall'apertura del giorno d alla chiusura di d = quota calcolata col valore del giorno d-ritardo (ordine all'apertura di t+ritardo)."""
    q = (1.0 - stato.astype(float)) if stato.dtype == bool else stato.astype(float)
    return q.shift(ritardo)


# ------------------------------------------------------------------ conto
def serie_conto(w: np.ndarray, rn: np.ndarray, ri: np.ndarray, c: np.ndarray, prima: float = 0.0):
    """Notte (chiusura t-1 -> apertura t) con il peso vecchio, giorno con il nuovo, interessi sulla quota non investita (media dei due pesi), costo su |variazione|."""
    pv = np.concatenate([[prima], w[:-1]])
    lordo = pv * rn + w * ri
    liquidi = 1.0 - (pv + w) / 2.0
    delta = np.abs(w - pv)
    costo = delta * (COMM + SCARTO)
    return lordo + liquidi * c - costo, costo, delta > 1e-12


def valuta(nome, x, c, spy_r, tutti, p95, extra_ok) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    pN = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr, n) for k, n in N_SCONTO.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    neg = ex["esame"]["anni_non_positivi"]
    mot = []
    if not m["annuo_somma"] > 0:
        mot.append("oltre i contanti non positivo")
    if neg:
        mot.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        mot.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if pN["N=7"] < E.SOGLIA_PROBABILITA:
        mot.append(f"probabilita' N=7 {pN['N=7']:.2f} sotto 0,80")
    if p_spy < E.SOGLIA_PROBABILITA:
        mot.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if m["sharpe"] < SOGLIA_SPY_SHARPE:
        mot.append(f"Sharpe oltre i contanti {m['sharpe']:.2f} sotto 0,73")
    if nome == "V1" and p95 is not None and not m["sharpe"] > p95:
        mot.append(f"sotto il 95 percentile del controllo ({m['sharpe']:.2f} contro {p95:.2f})")
    mot += extra_ok
    tot = (1 + x).prod() ** (GIORNI / len(x)) - 1
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_oltre": m["annuo_composto"], "annuo_composto_conto": float(tot),
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff, "prob_N": pN,
            "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"],
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "motivi": mot, "passa": not mot}


def impronta(v) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:10]


def commit() -> str:
    try:
        c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        c = "?"
    return f"{c} (REGOLE fbe0b9a; codice non committato)"


def _f(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)


def registra(riga: dict) -> None:
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(nome, r, ops, errore=None, controllo=False, note="") -> dict:
    par = {"descrizione": VARIANTI[nome], "comm": COMM, "scarto": SCARTO, "finestra": FINESTRA, "ritardo": RITARDO, "N": N_SCONTO, "seme": SEME}
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 113, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "seme": SEME}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    p = r["prob_N"]
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_N7": _f(p["N=7"]),
            "prob_N12": _f(p["N=12"]), "prob_N119": _f(p["N=119"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("promettente" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


def _rn_ri(spy):
    a = P96.apertura_corretta(spy, "Adj Close")
    adj = spy["Adj Close"]
    return (a / adj.shift(1) - 1), (adj / a - 1)


def serie_variante(w: pd.Series, rn, ri, c, j0, prima=0.0):
    x, co, op = serie_conto(w.to_numpy(float)[j0:], rn.to_numpy(float)[j0:], ri.to_numpy(float)[j0:], c.to_numpy(float)[j0:], prima)
    idx = w.index[j0:]
    return pd.Series(x, index=idx), pd.Series(co, index=idx), pd.Series(op, index=idx)


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    spy = carica_spy()
    ind = carica_indici()
    cal = spy.index
    j0 = int(np.flatnonzero(cal >= INIZIO)[0])
    # controllo dei buchi: se piu' di 5 di fila nel periodo giudicato, ci si ferma
    qual = {}
    for k, v in ind.items():
        qual[k] = buchi(v.reindex(cal).ffill(limit=RIEMPI_MAX), riempi(v, cal), cal)
        # vuoti di fila dopo il riempimento a 3 giorni: la serie piu' lunga di vuoti rimasti
        pieno = riempi(v, cal)[(cal >= INIZIO) & (cal <= FINE)].isna().to_numpy()
        run = best = 0
        for b in pieno:
            run = run + 1 if b else 0
            best = max(best, run)
        qual[k]["max_di_fila_dopo_riempimento"] = best
        # vuoti di fila nel grezzo (calendario SPY, senza riempire)
        g = v.reindex(cal)[(cal >= INIZIO) & (cal <= FINE)].isna().to_numpy()
        run = best = 0
        for b in g:
            run = run + 1 if b else 0
            best = max(best, run)
        qual[k]["max_di_fila_grezzo"] = best
    json.dump(qual, (RIS / "qualita_dati.json").open("w"), indent=1)
    if any(q["max_di_fila_grezzo"] > BUCHI_MAX for q in qual.values()):
        raise RuntimeError("piu' di 5 giorni vuoti di fila in un indicatore nel periodo giudicato: " + json.dumps(qual))
    st = stati(spy, ind)
    rn, ri = _rn_ri(spy)
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all, prova=113)
    c16 = c_all.iloc[j0:]
    spy16 = spy["Adj Close"].pct_change().iloc[j0:]
    sensi = {}
    W, X, CO, OP = {}, {}, {}, {}
    quote = {"V1": st["V1"], "V2": st["V2"], "V3": st["V3"], "V4": st["V4"], "V5": st["V5"], "V6": st["V6_quota"]}
    for v, s in quote.items():
        w = pesi(s)
        assert not w.iloc[j0:].isna().any(), f"peso mancante in {v}"
        W[v] = w
        X[v], CO[v], OP[v] = serie_variante(w, rn, ri, c_all, j0)
        sensi[v] = E.sharpe(serie_variante(pesi(s, 1), rn, ri, c_all, j0)[0] - c16)
    # 96-V4 (importata) con gli stessi giorni: segnale a fine mese, ordine all'apertura dopo
    per = cal.to_period("M")
    T0 = [int(np.flatnonzero(per == m)[-1]) for m in pd.unique(per) if pd.Period("2015-12", "M") <= m <= pd.Period("2024-11", "M")]
    r_arr = spy["Adj Close"].pct_change().to_numpy(float)
    seg = {t0: P96.segnale_soglia(r_arr, t0) for t0 in T0}
    p96 = P96.posizioni(cal, seg, P96.PESO["V4"])[:, 0]
    w96 = pd.Series(p96, index=cal)
    X["96V4"], CO["96V4"], OP["96V4"] = serie_variante(w96, rn, ri, c_all, j0)
    # unione: fuori se la V1 o la 96-V4 sono accese
    wu = pd.Series(np.minimum(W["V1"].to_numpy(), p96), index=cal)
    X["unione"], CO["unione"], OP["unione"] = serie_variante(wu, rn, ri, c_all, j0)
    # correlazione degli stati con la 96-V4 (stato = fuori)
    s1 = (1 - W["V1"].iloc[j0:]).to_numpy()
    corr = {"con_96V4_mensile": float(np.corrcoef(s1, 1 - p96[j0:])[0, 1]),
            "con_luce_vol_giornaliera": float(np.corrcoef(s1, (1 - pesi(st["luce_vol"]).iloc[j0:]).to_numpy())[0, 1])}
    for v in ("V2", "V3", "V4", "V5"):
        corr[f"{v}_con_96V4_mensile"] = float(np.corrcoef((1 - W[v].iloc[j0:]).to_numpy(), 1 - p96[j0:])[0, 1])
    # controllo a caso (V7)
    rng = np.random.default_rng(SEME)
    w1 = W["V1"].to_numpy(float)[j0:]
    rn_t, ri_t, c_t = rn.to_numpy(float)[j0:], ri.to_numpy(float)[j0:], c16.to_numpy(float)
    m_ = len(w1)
    shs = np.empty(N_CASO)
    for q in range(N_CASO):
        s = int(rng.integers(SPOSTA_MIN, m_ - SPOSTA_MIN + 1))
        wq = np.roll(w1, s)
        xq, _, _ = serie_conto(wq, rn_t, ri_t, c_t, wq[-1])
        shs[q] = E.sharpe(pd.Series(xq - c_t))
    sh_v1 = E.sharpe(X["V1"] - c16)
    caso = {"mediana": float(np.median(shs)), "p5": float(np.percentile(shs, 5)), "p95": float(np.percentile(shs, 95)), "rango_v1": float((shs < sh_v1).mean()), "v1": sh_v1}
    pd.DataFrame({"sharpe_oltre_contanti": shs}).to_csv(RIS / "controllo_a_caso.csv", index_label="sfasamento")
    # esame
    nomi = ["V1", "V2", "V3", "V4", "V5", "V6"]
    tutti = [{"sharpe": E.sharpe(X[v] - c16), "giorni": len(X[v])} for v in nomi]
    ris, accanto, errori = {}, {}, {}
    for v in nomi:
        extra = []
        anni_n = len(set(X[v].index.year))
        cambi = {int(a): int(g.sum()) for a, g in OP[v].groupby(OP[v].index.year)}
        medi = sum(cambi.values()) / anni_n
        if medi > 12:
            extra.append(f"cambi l'anno {medi:.1f} sopra 12")
        for k, q in qual.items():
            if v in ("V1", "V2", "V3", "V4") and k not in ("MOVE", "VIX"):
                continue
            if q["quota_vuoti_rimasti"] > 0.05:
                extra.append(f"{k}: {q['quota_vuoti_rimasti']:.1%} giorni vuoti")
        if v == "V1" and max(abs(corr["con_96V4_mensile"]), abs(corr["con_luce_vol_giornaliera"])) > 0.90:
            extra.append("stato V1 troppo simile alla 96-V4 (corr > 0,90)")
        try:
            ris[v] = valuta(v, X[v], c16, spy16, tutti, caso["p95"], extra)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=3)}".replace("\n", " | ")
            continue
        z = X[v] - c16
        sz = spy16 - c16
        accanto[v] = {"cambi_per_anno": cambi, "cambi_medi": medi, "costo_medio_annuo": float(CO[v].sum() / (len(CO[v]) / GIORNI)),
                      "anni_variante": {a: float((1 + z[z.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)},
                      "anni_spy": {a: float((1 + sz[sz.index.year == a]).prod() - 1) for a in (2018, 2020, 2022)},
                      "quota_investita_media": float(W[v].iloc[j0:].mean()), "sharpe_ritardo_t1": sensi[v]}
    # accanto: SPY tenuto, 96-V4, unione, V1 su 2008-2015
    def sh(x): return E.sharpe(x - c16)
    accanto_altri = {"SPY_tenuto_sharpe": E.sharpe(spy16 - c16), "96V4_sharpe": sh(X["96V4"]), "unione_sharpe": sh(X["unione"]),
                     "96V4_cambi_anno": float(OP["96V4"].sum() / (len(OP["96V4"]) / GIORNI)), "unione_cambi_anno": float(OP["unione"].sum() / (len(OP["unione"]) / GIORNI)),
                     "correlazioni": corr, "qualita_dati": qual}
    try:
        j8 = int(np.flatnonzero(cal >= "2008-01-02")[0]); j8f = int(np.flatnonzero(cal <= "2015-12-31")[-1])
        w8 = W["V1"]
        x8, _, _ = serie_conto(w8.to_numpy(float)[j8:j8f + 1], rn.to_numpy(float)[j8:j8f + 1], ri.to_numpy(float)[j8:j8f + 1], c_all.to_numpy(float)[j8:j8f + 1])
        c8 = c_all.to_numpy(float)[j8:j8f + 1]
        s8 = spy["Adj Close"].pct_change().to_numpy(float)[j8:j8f + 1]
        accanto_altri["V1_2008_2015"] = {"sharpe": E.sharpe(pd.Series(x8 - c8)), "sharpe_spy": E.sharpe(pd.Series(s8 - c8)), "peso_nan": int(np.isnan(w8.to_numpy()[j8:j8f + 1]).sum())}
    except Exception as e:
        accanto_altri["V1_2008_2015"] = f"errore {e!r}"
    # salvataggi
    dfx = pd.DataFrame({k: X[k] for k in X}).assign(contanti=c16, SPY=spy16)
    dfx.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="Date")
    pd.DataFrame({f"{k}_peso": W[k].iloc[j0:] for k in W}).to_csv(RIS / "posizioni.csv", index_label="Date")
    json.dump({"risultati": ris, "accanto": accanto, "accanto_altri": accanto_altri, "caso": caso, "errori": errori}, (RIS / "risultati.json").open("w", encoding="utf-8"),
              indent=1, default=str, ensure_ascii=False)
    if registrare:
        for v in VARIANTI:
            if v == "V7":
                registra(riga_da(v, {**ris["V1"], "motivi": [], "passa": True}, "", controllo=True, note=f"controllo: V1 rango {caso['rango_v1']:.3f}, p95 {caso['p95']:.2f}, mediana {caso['mediana']:.2f}"))
            elif v in ris:
                registra(riga_da(v, ris[v], int(OP[v].sum())))
            else:
                registra(riga_da(v, None, 0, errore=errori.get(v, "non eseguita")))
    print("SPY tenuto: Sharpe oltre contanti %.2f; 96-V4 %.2f; unione %.2f" % (accanto_altri["SPY_tenuto_sharpe"], accanto_altri["96V4_sharpe"], accanto_altri["unione_sharpe"]))
    for v, rr in ris.items():
        print(f"{v}: Sh {rr['sharpe']:.2f} annuo_oltre {rr['annuo_composto_oltre']*100:.2f}% disc {rr['discesa_max']*100:.1f}% t {rr['t_robusto']:.2f} pN7 {rr['prob_N']['N=7']:.2f} spy {rr['prob_battere_spy']:.2f} neg {rr['anni_non_positivi']} cambi/a {accanto[v]['cambi_medi']:.1f} t1 {accanto[v]['sharpe_ritardo_t1']:.2f} {'PASSA' if rr['passa'] else 'no'}")
    print("V7: V1 rango %.3f p95 %.2f mediana %.2f | corr stati V1-96V4 %.2f (giornaliera %.2f) | V1 2008-15 %s" % (
        caso["rango_v1"], caso["p95"], caso["mediana"], corr["con_96V4_mensile"], corr["con_luce_vol_giornaliera"], accanto_altri["V1_2008_2015"]))
    if errori:
        print("ERRORI:", {k: v[:120] for k, v in errori.items()})
    return ris, accanto, caso, errori


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
