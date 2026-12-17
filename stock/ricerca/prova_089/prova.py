"""Prova 89: la rottura dell'area di rumore sullo SPY (momentum in giornata, lungo e corto, chiuso ogni sera). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_089.prova --controllo   # solo controllo dei dati (nessun rendimento), scrive risultati/controllo_dati.md
    python3 -m stock.ricerca.prova_089.prova               # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_089.prova --prova       # come sopra senza registrare
Dati fino al 31/12/2024 (vault). Seme del controllo a caso: 7.
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import traceback
from collections import namedtuple
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI, barre_alpaca
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "come indicato dalla sessione principale (git log bloccato)"
INIZIO, FINE = "2016-02-01", "2024-12-31"
LATO, LATO_ALTO, SEC = 0.0001, 0.0003, 0.0000206
FINESTRA = 14
APERTURA_MIN, N_MIN = 9 * 60 + 30, 390                    # minuto 570 = indice 0; 15:59 = indice 389
CTRL = list(range(10 * 60, 15 * 60 + 31, 30))             # 600, 630, ..., 930 (12 controlli)
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 11, {"N=6": 6, "N=88": 88}
GIORNI = 252
SCALA = "giorni di borsa interi; controllo ogni 30 minuti 10:00-15:30, ordine all'apertura della barra del controllo, uscita al massimo alla chiusura della barra delle 15:59; conto su 252 giorni"
Dati = namedtuple("Dati", "date o h l c v")
Param = namedtuple("Param", "stop lungo corto ritardo", defaults=(True, True, True, 0))
VARIANTI = {"V1": ("SPY", "SPY lungo e corto, stop su banda e VWAP"), "V2": ("QQQ", "QQQ come la 1"), "V3": ("SPY", "SPY senza stop"),
            "V4": ("SPY", "SPY solo lungo"), "V5": ("SPY", "SPY al contrario (segno opposto della 1)"),
            "V6": ("SPY", "controllo a caso: verso sorteggiato, 1000 serie, seme 7")}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "discesa_max", "t_robusto", "prob_sconto11", "prob_N6", "prob_N88", "prob_senza_sconto",
           "prob_battere_spy_senza_sconto", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ dati
def blocchi():
    for a in range(2016, 2025):
        for m in (1, 4, 7, 10):
            ini = pd.Timestamp(a, m, 1)
            fin = ini + pd.DateOffset(months=3)
            yield ini.strftime("%Y-%m-%d"), min(fin, pd.Timestamp(2025, 1, 1)).strftime("%Y-%m-%d")


def costruisci(m: pd.DataFrame) -> Dati:
    """Da barre al minuto (indice in ora di New York, seduta 09:30-15:59) a matrici giorni x 390 minuti (nan dove manca la barra)."""
    mi = m.index.hour * 60 + m.index.minute - APERTURA_MIN
    m = m[(mi >= 0) & (mi < N_MIN)]
    mi = mi[(mi >= 0) & (mi < N_MIN)]
    giorno = m.index.tz_localize(None).normalize()
    date = pd.DatetimeIndex(sorted(giorno.unique()))
    gi = date.get_indexer(giorno)
    out = {}
    for col in ("Open", "High", "Low", "Close", "Volume"):
        a = np.full((len(date), N_MIN), np.nan)
        a[gi, mi] = m[col].to_numpy(float)
        out[col] = a
    return Dati(date, out["Open"], out["High"], out["Low"], out["Close"], out["Volume"])


def carica_minuti(simbolo: str) -> Dati:
    pezzi = [barre_alpaca(simbolo, "1Min", ini, fin) for ini, fin in blocchi()]
    m = pd.concat([p for p in pezzi if len(p)])
    m = m[~m.index.duplicated()].sort_index()
    vault.controlla_serie(m, prova=89)
    return costruisci(m)


def validita(d: Dati) -> pd.DataFrame:
    """Un giorno e' valido se ha le barre 09:30 e 15:59, al massimo 10 minuti mancanti, e tutte le 12 barre di ordine e le 12 del prezzo di controllo."""
    pres = ~np.isnan(d.c) & ~np.isnan(d.o)
    manc = N_MIN - pres.sum(1)
    idx_ord = np.array([m - APERTURA_MIN for m in CTRL])
    idx_pr = idx_ord - 1
    t = pd.DataFrame(index=d.date)
    t["mancanti"] = manc
    t["no_apertura"] = ~pres[:, 0]
    t["no_chiusura"] = ~pres[:, N_MIN - 1]
    t["no_ordine"] = ~pres[:, idx_ord].all(1)
    t["no_prezzo"] = ~pres[:, idx_pr].all(1)
    t["valido"] = ~(t.no_apertura | t.no_chiusura | (manc > 10) | t.no_ordine | t.no_prezzo)
    c1559 = d.c[:, N_MIN - 1]
    prev = pd.Series(c1559, index=d.date).shift(1)
    gap = pd.Series(d.date, index=d.date).diff().dt.days
    t["c_prev"] = prev.to_numpy()
    t["gap"] = gap.to_numpy()
    t["c_prev_ok"] = prev.notna().to_numpy() & (gap.to_numpy() <= 4)
    return t


def matrice_sigma(d: Dati, valido: np.ndarray) -> np.ndarray:
    """sigma(m) per ogni giorno e ogni controllo: media, sui 14 giorni validi PRECEDENTI (oggi escluso), di |chiusura della barra m-1 / apertura delle 09:30 - 1|."""
    idx_pr = np.array([m - APERTURA_MIN - 1 for m in CTRL])
    A = d.o[:, 0]
    D = np.abs(d.c[:, idx_pr] / A[:, None] - 1.0)
    vi = np.flatnonzero(valido)
    sig = np.full((len(d.date), len(CTRL)), np.nan)
    for k in range(FINESTRA, len(vi)):
        sig[vi[k]] = D[vi[k - FINESTRA:k]].mean(0)
    return sig


# ------------------------------------------------------------------ il giorno
def vwap_cumulato(o, h, l, c, v):
    tp = (h + l + c) / 3.0
    w = np.where(np.isnan(tp) | np.isnan(v), 0.0, v)
    pv = np.cumsum(np.nan_to_num(tp) * w)
    cv = np.cumsum(w)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cv > 0, pv / cv, np.nan)


def _apri(o, i, ritardo):
    """Apertura della barra i (+ritardo minuti): la prima barra con prezzo nei 5 minuti dopo; se non c'e' nessuna, nan."""
    for k in range(i + ritardo, min(i + ritardo + 5, N_MIN)):
        if not np.isnan(o[k]):
            return float(o[k]), k
    return float("nan"), -1


def giorno(o, h, l, c, v, Cprev: float, sig: np.ndarray, p: Param):
    """Una giornata. Ritorna None o un dizionario: verso (+1 lungo, -1 corto), indice di barra di ingresso e di uscita, prezzi, motivo.
    Il controllo delle HH:MM usa solo la chiusura della barra m-1 e il VWAP fino alla barra m-1; l'ordine e' all'apertura della barra m (+ritardo)."""
    A = o[0]
    vw = vwap_cumulato(o, h, l, c, v) if p.stop else None
    base_alta, base_bassa = max(A, Cprev), min(A, Cprev)
    pos = None
    for j, m in enumerate(CTRL):
        i = m - APERTURA_MIN
        P = c[i - 1]
        U, L = base_alta * (1 + sig[j]), base_bassa * (1 - sig[j])
        if pos is None:
            verso = 0
            if P > U and p.lungo:
                verso = 1
            elif P < L and p.corto:
                verso = -1
            if verso:
                pr, k = _apri(o, i, p.ritardo)
                if k < 0:
                    return None
                pos = {"verso": verso, "k_in": k, "ingresso": pr, "ctrl_in": j, "ora_in": m + p.ritardo}
        else:
            if p.stop:
                if pos["verso"] == 1:
                    esci = P < max(U, vw[i - 1])
                else:
                    esci = P > min(L, vw[i - 1])
                if esci:
                    pr, k = _apri(o, i, p.ritardo)
                    if k < 0:
                        break
                    pos.update(k_out=k, uscita=pr, motivo="stop", ora_out=m + p.ritardo)
                    return pos
    if pos is None:
        return None
    pos.update(k_out=N_MIN - 1, uscita=float(c[N_MIN - 1]), motivo="chiusura", ora_out=15 * 60 + 59)
    return pos


def esegui(d: Dati, t: pd.DataFrame, sig: np.ndarray, p: Param, inizio=INIZIO, fine=FINE) -> tuple[pd.DatetimeIndex, pd.DataFrame]:
    """Ritorna (giorni della serie, operazioni). Giorni della serie = validi, con 14 giorni di partenza e chiusura di ieri, fra inizio e fine."""
    ok = t["valido"].to_numpy() & t["c_prev_ok"].to_numpy() & ~np.isnan(sig).any(1)
    ok &= (d.date >= pd.Timestamp(inizio)) & (d.date <= pd.Timestamp(fine))
    righe = []
    cprev = t["c_prev"].to_numpy()
    for k in np.flatnonzero(ok):
        r = giorno(d.o[k], d.h[k], d.l[k], d.c[k], d.v[k], cprev[k], sig[k], p)
        if r:
            r["data"] = d.date[k]; r["riga"] = int(k)
            r["raw"] = r["uscita"] / r["ingresso"] - 1.0
            righe.append(r)
    return d.date[ok], pd.DataFrame(righe)


def serie_netta(giorni: pd.DatetimeIndex, ops: pd.DataFrame, lato: float = LATO, segno: float = 1.0) -> pd.Series:
    """Netto del giorno (frazione del capitale, quota 100%): verso*segno*(uscita/ingresso-1) - (2*lato + SEC)."""
    s = pd.Series(0.0, index=giorni)
    if len(ops):
        s.loc[ops["data"].to_numpy()] = (segno * ops["verso"] * ops["raw"] - (2 * lato + SEC)).to_numpy()
    return s


# ------------------------------------------------------------------ esame
def sharpe_np(v: np.ndarray) -> float:
    return float(v.mean() / v.std(ddof=1) * np.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


def composto(x: pd.Series) -> float:
    return float((1 + x).prod() - 1) if len(x) else float("nan")


def valuta(nome, net, c, spy_r, tutti, caso=None) -> dict:
    x = net + c                                   # tipo E: serie netta + contanti; l'esame toglie i contanti
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p11 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
    altri = {k: C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, nn) for k, nn in N_ALTRI.items()}
    msp = ex["confronto_spy"]["misure"]
    p_spy = ex["confronto_spy"]["probabilita_di_battere_lo_spy"]
    soglia_sconto = C.soglia_sharpe(sr_prove, N_SCONTO)
    p_spy_sconto = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=msp["sharpe"] + soglia_sconto)
    neg = ex["esame"]["anni_non_positivi"]
    motivi = []
    if not m["annuo_somma"] > 0:
        motivi.append("oltre i contanti non positivo")
    if neg:
        motivi.append("anni non positivi " + ",".join(map(str, neg)))
    if iv["t_robusto"] < E.SOGLIA_T:
        motivi.append(f"t robusto {iv['t_robusto']:.2f} sotto 3")
    if not p11 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=11 {p11:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    if nome == "V1" and caso is not None and not m["sharpe"] > caso["p95"]:
        motivi.append(f"Sharpe sotto il 95 percentile del controllo ({m['sharpe']:.2f} contro {caso['p95']:.2f})")
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_oltre": m["annuo_composto"], "annuo_somma_oltre": m["annuo_somma"],
            "annuo_composto_conto": float((1 + x).prod() ** (GIORNI / len(x)) - 1), "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"],
            "giorni_efficaci": n_eff, "prob_sconto11": p11, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "soglia_sconto_N11": soglia_sconto,
            "prob_battere_spy": p_spy, "prob_battere_spy_con_sconto": p_spy_sconto, "sharpe_spy": msp["sharpe"], "annuo_composto_spy_oltre": msp["annuo_composto"],
            "discesa_spy": msp["discesa_max"], "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg,
            "motivi": motivi, "passa": not motivi, "t_robusto_65": ex["controllo_65_ritardi"]["t_robusto"]}


def periodo(net, c, spy_r, ini, fin) -> dict:
    s = lambda z: z[(z.index >= ini) & (z.index <= fin)]
    a, b = s(net), s(spy_r) - s(c).reindex(s(spy_r).index)
    ma, mb = E.misure(a), E.misure(b)
    return {"giorni": len(a), "sharpe_oltre": ma["sharpe"], "annuo_composto_oltre": ma["annuo_composto"], "discesa": ma["discesa_max"],
            "spy_sharpe_oltre": mb["sharpe"], "spy_annuo_composto_oltre": mb["annuo_composto"], "spy_discesa": mb["discesa_max"]}


def compagna(net, spy_r, c) -> dict:
    """Solo accanto: 80% SPY + 20% variante, quote fisse, oltre i contanti; contro SPY 100%."""
    x = net + c
    port = 0.8 * spy_r + 0.2 * x
    mp, ms = E.misure(port - c), E.misure(spy_r - c)
    return {"sharpe_80_20": mp["sharpe"], "sharpe_spy": ms["sharpe"], "annuo_80_20": mp["annuo_composto"], "annuo_spy": ms["annuo_composto"],
            "discesa_80_20": E.misure(port)["discesa_max"], "discesa_spy": E.misure(spy_r)["discesa_max"],
            "meglio_su_tutto": bool(mp["sharpe"] > ms["sharpe"] and mp["annuo_composto"] > ms["annuo_composto"]
                                    and E.misure(port)["discesa_max"] >= E.misure(spy_r)["discesa_max"])}


def esame_breve(net, c, spy_r) -> dict:
    ex = E.esame(net + c, spy_r, contanti=c)
    return {"sharpe": ex["misure"]["sharpe"], "annuo_composto": ex["misure"]["annuo_composto"], "discesa": ex["misure"]["discesa_max"],
            "t_robusto": ex["in_vigore"]["t_robusto"], "anni_non_positivi": ex["esame"]["anni_non_positivi"]}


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
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 89, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto11": _f(r["prob_sconto11"]), "prob_N6": _f(r["prob_altri_N"]["N=6"]),
            "prob_N88": _f(r["prob_altri_N"]["N=88"]), "prob_senza_sconto": _f(r["prob_senza_sconto"]), "prob_battere_spy_senza_sconto": _f(r["prob_battere_spy"]),
            "prob_battere_spy_con_sconto": _f(r["prob_battere_spy_con_sconto"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("promettente" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ controllo dati (nessun rendimento)
def controllo_dati(dati: dict, tab: dict) -> str:
    R = ["# Controllo dei dati (prova 89), scritto prima di ogni rendimento", "",
         "Barre al minuto Alpaca aggiustate, seduta 09:30-15:59 ora di New York, blocchi di 3 mesi 2016-2024 (`barre_alpaca`); nessun file dal 2025.", ""]
    for s, d in dati.items():
        t = tab[s]
        ok = t["valido"]
        R.append(f"## {s}")
        R.append(f"* giorni con barre: {len(d.date)}; prima barra: {d.date[0].date()} 09:30 (dato: {'si' if not np.isnan(d.o[0, 0]) else 'no'}); ultimo giorno: {d.date[-1].date()} ({'barra 15:59 presente' if not np.isnan(d.c[-1, N_MIN-1]) else 'barra 15:59 assente'})")
        R.append(f"* giorni validi (interi): {int(ok.sum())}; scartati: {int((~ok).sum())} (senza apertura {int(t.no_apertura.sum())}, senza barra 15:59 {int(t.no_chiusura.sum())}, "
                 f"oltre 10 minuti mancanti {int((t.mancanti > 10).sum())}, manca una barra di ordine {int(t.no_ordine.sum())}, manca una barra di prezzo {int(t.no_prezzo.sum())}; i motivi si sovrappongono)")
        R.append("* giorni validi per anno: " + json.dumps({str(a): int(n) for a, n in ok.groupby(ok.index.year).sum().items()}))
        R.append("* giorni scartati per anno: " + json.dumps({str(a): int(n) for a, n in (~ok).groupby(ok.index.year).sum().items()}))
        mv = t.loc[ok, "mancanti"]
        R.append(f"* minuti mancanti nei giorni validi (su 390): media {mv.mean():.2f}, massimo {int(mv.max())}, giorni con almeno 1 minuto mancante {int((mv > 0).sum())}")
        sig = matrice_sigma(d, ok.to_numpy())
        idonei = ok.to_numpy() & t["c_prev_ok"].to_numpy() & ~np.isnan(sig).any(1)
        dd = pd.Series(d.date[idonei])
        R.append(f"* giorni validi senza chiusura di ieri (ieri mezza seduta o senza barra 15:59, o buco oltre 4 giorni): {int((ok & ~t.c_prev_ok).sum())}")
        R.append(f"* giorni della serie (dal 1/2/2016, con 14 giorni di partenza e chiusura di ieri): {int((idonei & (d.date >= pd.Timestamp(INIZIO))).sum())}; primo {dd[dd >= INIZIO].iloc[0].date()}, ultimo {dd.iloc[-1].date()}")
        R.append("* giorni della serie per anno: " + json.dumps({str(a): int(n) for a, n in pd.Series(1, index=d.date[idonei & (d.date >= pd.Timestamp(INIZIO))]).groupby(lambda x: x.year).sum().items()}))
        R.append(f"* sigma al minuto (media dei 14 giorni, nei giorni della serie): 10:00 mediana {np.nanmedian(sig[idonei, 0])*1e4:.1f} punti base, 15:30 mediana {np.nanmedian(sig[idonei, -1])*1e4:.1f} punti base")
        R.append("")
    return "\n".join(R) + "\n"


# ------------------------------------------------------------------ principale
def prepara(simbolo):
    d = carica_minuti(simbolo)
    t = validita(d)
    sig = matrice_sigma(d, t["valido"].to_numpy())
    return d, t, sig


def principale(registrare: bool = True, solo_controllo: bool = False):
    RIS.mkdir(exist_ok=True)
    dati, tab, sigs = {}, {}, {}
    for s in ("SPY", "QQQ"):
        dati[s], tab[s], sigs[s] = prepara(s)
    (RIS / "controllo_dati.md").write_text(controllo_dati(dati, tab), encoding="utf-8")
    if solo_controllo:
        print("controllo dati scritto"); return
    spy = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(spy, prova=89)
    spy = vault.taglia(spy)
    spy_all = spy["Adj Close"].pct_change()
    conf = {"V1": (Param(), "SPY"), "V2": (Param(), "QQQ"), "V3": (Param(stop=False), "SPY"), "V4": (Param(corto=False), "SPY"), "V5": (Param(), "SPY")}
    serie, ops, giorni = {}, {}, {}
    for v, (p, s) in conf.items():
        g, o = esegui(dati[s], tab[s], sigs[s], p)
        giorni[v], ops[v] = g, o
        serie[v] = serie_netta(g, o, segno=-1.0 if v == "V5" else 1.0)
    # accanto: costo alto e ritardo, gamba lunga e corta (V1)
    g1, o1 = giorni["V1"], ops["V1"]
    g_rit, o_rit = esegui(dati["SPY"], tab["SPY"], sigs["SPY"], Param(ritardo=1))
    alto = serie_netta(g1, o1, lato=LATO_ALTO)
    alto_rit = serie_netta(g_rit, o_rit, lato=LATO_ALTO)
    lun = serie_netta(g1, o1[o1["verso"] == 1]); cor = serie_netta(g1, o1[o1["verso"] == -1])
    # controllo a caso
    rng = np.random.default_rng(SEME)
    pos_g = pd.Series(np.arange(len(g1)), index=g1)
    ig = pos_g.loc[o1["data"].to_numpy()].to_numpy()
    raw = o1["raw"].to_numpy(float)
    segni = rng.choice([-1.0, 1.0], size=(N_CASO, len(raw)))
    mat = np.zeros((N_CASO, len(g1)))
    mat[:, ig] = segni * raw[None, :] - (2 * LATO + SEC)
    sh_caso = np.array([sharpe_np(r) for r in mat])
    sh_v1 = E.sharpe(serie["V1"])
    caso = {"mediana": float(np.median(sh_caso)), "p5": float(np.percentile(sh_caso, 5)), "p95": float(np.percentile(sh_caso, 95)), "min": float(sh_caso.min()),
            "max": float(sh_caso.max()), "rango_v1": float((sh_caso < sh_v1).mean()), "v1": sh_v1}
    pd.DataFrame({"sharpe": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="serie")
    # esame
    ids = {v: g for v, g in giorni.items()}
    cc = {v: contanti_giornalieri(ids[v]) for v in ids}
    for v in cc:
        vault.controlla_serie(cc[v])
    spy_r = {v: spy_all.reindex(ids[v]) for v in ids}
    assert all(not spy_r[v].isna().any() for v in spy_r), "SPY ha giorni mancanti sul calendario della serie"
    tutti = [{"sharpe": E.sharpe(serie[v]), "giorni": len(serie[v])} for v in conf]
    ris, errori = {}, {}
    for v in conf:
        try:
            ris[v] = valuta(v, serie[v], cc[v], spy_r[v], tutti, caso)
            if v == "V5":
                ris[v]["motivi"] = ["contrario: confronto, non si giudica"]; ris[v]["passa"] = False
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # accanto, senza giudicare
    c1, spy1 = cc["V1"], spy_r["V1"]
    x1 = serie["V1"]
    per = {}
    for v in conf:
        o = ops[v]
        g = o["verso"] * o["raw"] if len(o) else pd.Series(dtype=float)
        per[v] = {"giorni_serie": len(giorni[v]), "operazioni": int(len(o)), "lunghe": int((o["verso"] == 1).sum()), "corte": int((o["verso"] == -1).sum()),
                  "uscite_con_stop": int((o["motivo"] == "stop").sum()), "giorni_con_posizione_per_anno": {int(a): int(n) for a, n in o.groupby(o["data"].dt.year).size().items()} if len(o) else {},
                  "lordo_medio_pb": float(g.mean() * 1e4) if len(o) else float("nan"), "costo_pb": float((2 * LATO + SEC) * 1e4),
                  "lordo_su_costo": float(g.mean() / (2 * LATO + SEC)) if len(o) else float("nan"),
                  "periodo_2016_2019": periodo(serie[v], cc[v], spy_r[v], "2016-02-01", "2019-12-31"), "periodo_2020_2024": periodo(serie[v], cc[v], spy_r[v], "2020-01-01", "2024-12-31"),
                  "compagna_80_20": compagna(serie[v], spy_r[v], cc[v])}
    s_oltre = spy1 - c1
    giu = (spy1 < -0.02).to_numpy()
    beta = float(np.cov(x1, spy1)[0, 1] / np.var(spy1, ddof=1))
    corr = {"corr_V1_spy": float(np.corrcoef(x1, spy1)[0, 1]), "beta_V1_spy": beta, "giorni_spy_sotto_2": int(giu.sum()),
            "corr_V1_spy_giorni_sotto_2": float(np.corrcoef(x1[giu], spy1[giu])[0, 1]) if giu.sum() > 2 else float("nan"),
            "V1_medio_pb_giorni_spy_sotto_2": float(x1[giu].mean() * 1e4), "V1_operazioni_in_giorni_spy_sotto_2": int((x1[giu] != 0).sum())}
    anni3 = {v: {int(y): composto(serie[v][serie[v].index.year == y]) for y in (2018, 2020, 2022)} for v in conf}
    anni3["SPY"] = {int(y): composto(s_oltre[s_oltre.index.year == y]) for y in (2018, 2020, 2022)}
    accanto = {"V1_costo_0_03": esame_breve(alto, c1, spy1), "V1_costo_0_03_ritardo_1_minuto": esame_breve(alto_rit, cc["V1"].reindex(g_rit) if len(g_rit) == len(g1) else contanti_giornalieri(g_rit),
               spy_all.reindex(g_rit)), "V1_solo_gamba_lunga": esame_breve(lun, c1, spy1), "V1_solo_gamba_corta": esame_breve(cor, c1, spy1),
               "gamba_lunga_operazioni": int((o1["verso"] == 1).sum()), "gamba_corta_operazioni": int((o1["verso"] == -1).sum()),
               "gamba_lunga_lordo_medio_pb": float((o1[o1.verso == 1]["raw"]).mean() * 1e4), "gamba_corta_lordo_medio_pb": float((-o1[o1.verso == -1]["raw"]).mean() * 1e4)}
    out = pd.DataFrame({f"{v}_netto_oltre_contanti": serie[v] for v in ("V1", "V3", "V4", "V5")})
    out["contanti"] = c1
    out["spy"] = spy1
    out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    ops["V1"].drop(columns=["riga"]).to_csv(RIS / "operazioni_V1.csv", index=False)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "per_variante": per, "correlazione": corr, "anni_2018_2020_2022": anni3,
                                                    "accanto": accanto, "errori": errori}, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v][1], "simbolo": VARIANTI[v][0], "costo_lato": LATO, "sec_vendite": SEC, "finestra_giorni": FINESTRA, "controllo_minuti": 30,
               "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            rg = {"giorni": len(g1), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "discesa_max": float("nan"), "t_robusto": float("nan"),
                  "prob_sconto11": float("nan"), "prob_altri_N": {"N=6": float("nan"), "N=88": float("nan")}, "prob_senza_sconto": float("nan"),
                  "prob_battere_spy": float("nan"), "prob_battere_spy_con_sconto": float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = f"Sharpe mediano; p5 {caso['p5']:.3f} p95 {caso['p95']:.3f}; V1 {caso['v1']:.3f} rango {caso['rango_v1']:.3f}"
            if registrare:
                registra(riga_da(v, par, rg, len(o1), seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                registra(riga_da(v, par, ris[v], int(len(ops[v])), controllo=(v == "V5")))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p11 {rs['prob_sconto11']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} {'promettente' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris["V1"]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    print(f"caso: mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} V1 {caso['v1']:.2f} rango {caso['rango_v1']:.3f}")
    print("errori", errori)


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv, solo_controllo="--controllo" in sys.argv)
