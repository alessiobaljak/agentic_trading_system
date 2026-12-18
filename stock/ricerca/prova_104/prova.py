"""Prova 104: l'effetto Luna su SPY e IWM. Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_104.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_104.prova --prova    # come sopra senza registrare
Seme 7. Dati fino al 31/12/2024 (vault). Nessun dato scaricato.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import subprocess
import sys
import traceback
from datetime import datetime, timezone, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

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
COMMIT_REGOLE = "cb1f38f (HEAD, REGOLE.md tracciato e senza modifiche)"
INIZIO, FINE = "2016-01-04", "2024-12-31"
COMM, SCARTO = 0.0005, {"SPY": 0.0001, "IWM": 0.0002}
SEC = 0.0000206
PRESTITO = 0.01
GIORNI = 252
CICLO = 29.530588861
SEME, N_CASO = 7, 1000
N_SCONTO, N_ALTRI = 6, {"N=24": 24, "N=104": 104}
DELTA_T = 69.0                       # secondi, tempo dinamico -> universale (2016-2024)
NY = ZoneInfo("America/New_York")
SCALA = "giorni di borsa (righe di SPY.csv); ordini all'apertura del giorno dopo la chiusura indicata; conto su 252 giorni"
VARIANTI = {"V1": "SPY nella finestra A (3 giorni prima della luna nuova -> 3 prima della piena), contanti nella B",
            "V2": "contrario della V1: SPY nella B, contanti nella A", "V3": "SPY nei 7 giorni di borsa centrati sulla luna nuova",
            "V4": "come la V1 con IWM", "V5": "lungo-corto: lungo SPY nella A, corto SPY nella B (prestito 1%)",
            "V6": "controllo a caso: V1 con la fase spostata (1000 sfasamenti, seme 7)"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto6", "prob_N24", "prob_N104",
           "prob_battere_spy", "percentile_controllo", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ le lune (Meeus, Astronomical Algorithms, cap. 49)
def _sin(x):
    return math.sin(math.radians(x))


def fase_jde(k: float) -> float:
    """Giorno giuliano (tempo dinamico) della luna nuova (k intero) o piena (k = intero + 0,5). Senza i 14 termini planetari (< 30 s)."""
    T = k / 1236.85
    jde = 2451550.09766 + CICLO * k + 0.00015437 * T**2 - 0.000000150 * T**3 + 0.00000000073 * T**4
    e = 1 - 0.002516 * T - 0.0000074 * T**2
    m = 2.5534 + 29.10535670 * k - 0.0000014 * T**2 - 0.00000011 * T**3
    mp = 201.5643 + 385.81693528 * k + 0.0107582 * T**2 + 0.00001238 * T**3 - 0.000000058 * T**4
    f = 160.7108 + 390.67050284 * k - 0.0016118 * T**2 - 0.00000227 * T**3 + 0.000000011 * T**4
    om = 124.7746 - 1.56375588 * k + 0.0020672 * T**2 + 0.00000215 * T**3
    piena = abs(k - round(k)) > 0.25
    a = (-0.40614, 0.17302, 0.01614, 0.01043, 0.00734, -0.00515, 0.00209) if piena else (-0.40720, 0.17241, 0.01608, 0.01039, 0.00739, -0.00514, 0.00208)
    s = (a[0] * _sin(mp) + a[1] * e * _sin(m) + a[2] * _sin(2 * mp) + a[3] * _sin(2 * f) + a[4] * e * _sin(mp - m) + a[5] * e * _sin(mp + m)
         + a[6] * e * e * _sin(2 * m)
         - 0.00111 * _sin(mp - 2 * f) - 0.00057 * _sin(mp + 2 * f) + 0.00056 * e * _sin(2 * mp + m) - 0.00042 * _sin(3 * mp)
         + 0.00042 * e * _sin(m + 2 * f) + 0.00038 * e * _sin(m - 2 * f) - 0.00024 * e * _sin(2 * mp - m) - 0.00017 * _sin(om)
         - 0.00007 * _sin(mp + 2 * m) + 0.00004 * _sin(2 * mp - 2 * f) + 0.00004 * _sin(3 * m) + 0.00003 * _sin(mp + m - 2 * f)
         + 0.00003 * _sin(2 * mp + 2 * f) - 0.00003 * _sin(mp + m + 2 * f) + 0.00003 * _sin(mp - m + 2 * f) - 0.00002 * _sin(mp - m - 2 * f)
         - 0.00002 * _sin(3 * mp + m) + (0.00002 if piena else 0.00002) * _sin(4 * mp))
    return jde + s


def jd_a_utc(jd: float) -> datetime:
    """Giorno giuliano (tempo dinamico) -> istante UTC (sottrae DELTA_T)."""
    return datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jd - 2451545.0) - timedelta(seconds=DELTA_T)


def lune(inizio: datetime, fine: datetime) -> list:
    """Elenco di (istante UTC, 'N' o 'P') fra inizio e fine, ordinato."""
    k0 = int(math.floor((inizio - datetime(2000, 1, 6, tzinfo=timezone.utc)).total_seconds() / 86400 / CICLO)) - 1
    k1 = int(math.ceil((fine - datetime(2000, 1, 6, tzinfo=timezone.utc)).total_seconds() / 86400 / CICLO)) + 1
    out = []
    for k in range(k0, k1 + 1):
        for kk, t in ((k, "N"), (k + 0.5, "P")):
            d = jd_a_utc(fase_jde(kk))
            if inizio <= d <= fine:
                out.append((d, t))
    return sorted(out)


# ------------------------------------------------------------------ dati
def carica():
    """Calendario esteso (solo date da settembre 2015, per lo stato iniziale) e prezzi 2016-2024 di SPY e IWM (solo AdjClose, apertura corretta)."""
    s = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(s, prova=104)
    s = vault.taglia(s)
    cal_ext = s.index[s.index >= "2015-09-01"]
    s = s[s.index >= INIZIO]
    iw = pd.read_csv(DATI / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz")
    iw.index = pd.to_datetime(iw["ora"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    iw = vault.taglia(iw)
    vault.controlla_serie(iw, prova=104)
    iw = iw[iw.index >= INIZIO].reindex(s.index)
    assert not iw["Close"].isna().any(), "IWM ha giorni mancanti sul calendario dello SPY"
    cal = s.index
    adj = s["Adj Close"] / s["Close"]
    sp = {"close": s["Adj Close"], "open": s["Open"] * adj}
    ip = {"close": iw["Close"], "open": iw["Open"]}
    return cal_ext, cal, {"SPY": sp, "IWM": ip}


def rendimenti(p: dict) -> tuple:
    """(r_cc, r_notte, r_giorno): chiusura->chiusura, chiusura precedente->apertura, apertura->chiusura."""
    c, o = p["close"], p["open"]
    return (c.pct_change().to_numpy(float), (o / c.shift(1) - 1).to_numpy(float), (c / o - 1).to_numpy(float))


# ------------------------------------------------------------------ pesi
def righe_giorno(istanti, cal_ext) -> np.ndarray:
    """Per ogni istante UTC la riga (di cal_ext) del giorno di New York, o della prima riga di borsa dopo se non e' di borsa."""
    giorni = pd.DatetimeIndex([pd.Timestamp(i.astimezone(NY).date()) for i in istanti])
    return cal_ext.searchsorted(giorni, side="left")


def pesi_apertura(tipo: str, ev_righe: np.ndarray, ev_tipo: list, n_ext: int) -> np.ndarray:
    """p[i] = posizione tenuta dall'apertura della riga i all'apertura della riga i+1 (dopo l'ordine all'apertura di i). Valori 0/1."""
    p = np.zeros(n_ext)
    nuove = [r for r, t in zip(ev_righe, ev_tipo) if t == "N"]
    if tipo == "A":
        for i, (r, t) in enumerate(zip(ev_righe, ev_tipo)):
            if t != "N":
                continue
            piene = [q for q, tq in zip(ev_righe[i + 1:], ev_tipo[i + 1:]) if tq == "P"]
            if not piene:
                continue
            a, b = r - 2, piene[0] - 3                     # dentro da apertura(N-2) fino ad apertura(F-2) esclusa
            p[max(a, 0):max(b + 1, 0)] = 1.0
    elif tipo == "7":
        for r in nuove:
            p[max(r - 3, 0):max(r + 3 + 1, 0)] = 1.0
    return np.minimum(p, 1.0)


def serie(q: np.ndarray, prima_riga: int, ret: tuple, c: np.ndarray, scarto: float, prestito: float = PRESTITO) -> dict:
    """Serie giornaliera SUL CONTO. q = posizione (-1/0/1) dall'apertura della riga i; q[prima_riga-1] e' lo stato prima del campione.
    Si lavora sulle righe prima_riga.. (la prima riga con rendimento e' la seconda del campione)."""
    rcc, rn, rg = ret
    n = len(rcc)
    qp = q[:-1] if False else np.concatenate([[0.0], q[:-1]])    # posizione tenuta prima dell'ordine dell'apertura di i
    qn = q
    ordine = qn - qp
    costo = np.abs(ordine) * (COMM + scarto) + np.maximum(-ordine, 0.0) * SEC
    costo[1] += costo[0]                                          # l'ordine iniziale della riga 0 si paga nella prima riga con rendimento
    uguale = qp == qn
    lordo = np.where(uguale, qn * rcc, qp * rn + qn * rg)
    liquidi_c = c * (1.0 - (qp + qn) / 2.0)
    corto = np.where(qn < 0, -qn, 0.0)
    x = lordo + liquidi_c - costo - prestito / GIORNI * corto
    return {"x": x, "costo": costo, "ordini": (ordine != 0)}


# ------------------------------------------------------------------ misure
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


def sharpe_np(v: np.ndarray) -> float:
    return float(v.mean() / v.std(ddof=1) * math.sqrt(GIORNI)) if len(v) > 2 and v.std(ddof=1) > 0 else 0.0


def valuta(nome, x, c, spy_r, tutti, caso) -> dict:
    ex = E.esame(x, spy_r, contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    n_eff = min(iv["giorni_efficaci"], m["giorni"])
    vl = C.v_simmetrica(tutti)
    sr_prove = vl if len(vl) >= 2 else [t["sharpe"] for t in tutti]
    p6 = C.sharpe_corretto(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], sr_prove, N_SCONTO)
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
    if not p6 >= E.SOGLIA_PROBABILITA:
        motivi.append(f"probabilita' con sconto N=6 {p6:.2f} sotto 0,80")
    if not p_spy >= E.SOGLIA_PROBABILITA:
        motivi.append(f"non batte lo SPY (probabilita' {p_spy:.2f})")
    perc = float((caso["sharpe"] < m["sharpe"]).mean()) if nome == "V1" else float("nan")
    if nome == "V1" and not perc >= 0.95:
        motivi.append(f"sotto il 95 percentile del controllo (rango {perc:.2f})")
    tot = float((1 + x).prod() ** (GIORNI / len(x)) - 1)
    return {"variante": nome, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_composto_conto": tot, "annuo_composto_oltre": m["annuo_composto"],
            "annuo_somma_oltre": m["annuo_somma"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "giorni_efficaci": n_eff,
            "prob_sconto6": p6, "prob_altri_N": altri, "prob_senza_sconto": iv["probabilita"], "prob_battere_spy": p_spy, "sharpe_spy": msp["sharpe"],
            "annuo_composto_spy_oltre": msp["annuo_composto"], "discesa_spy": msp["discesa_max"], "percentile_controllo": perc,
            "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": neg, "motivi": motivi, "passa": not motivi}


def riga_da(nome, par, r, ops, seme="nessuno", errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 104, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": _f(r["sharpe"]), "annuo_composto_oltre_contanti": _f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": _f(r["annuo_composto_conto"]), "discesa_max": _f(r["discesa_max"]), "t_robusto": _f(r["t_robusto"]), "prob_sconto6": _f(r["prob_sconto6"]),
            "prob_N24": _f(r["prob_altri_N"]["N=24"]), "prob_N104": _f(r["prob_altri_N"]["N=104"]), "prob_battere_spy": _f(r["prob_battere_spy"]),
            "percentile_controllo": _f(r["percentile_controllo"]), "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


# ------------------------------------------------------------------ principale
def costruisci(cal_ext, istanti_lune, tipi):
    righe = righe_giorno(istanti_lune, cal_ext)
    return righe, tipi


def principale(registrare: bool = True):
    global COMM
    RIS.mkdir(exist_ok=True)
    cal_ext, cal, px = carica()
    n_ext, n = len(cal_ext), len(cal)
    off = n_ext - n                                              # riga di cal_ext del 4/1/2016
    assert cal_ext[off] == cal[0] and cal_ext[-1] == cal[-1]
    c = contanti_giornalieri(cal).to_numpy(float)
    vault.controlla_serie(pd.Series(c, index=cal))
    lune_v = lune(datetime(2015, 8, 1, tzinfo=timezone.utc), datetime(2025, 3, 1, tzinfo=timezone.utc))
    ist = [d for d, _ in lune_v]; tipi = [t for _, t in lune_v]
    rig = righe_giorno(ist, cal_ext)
    rig_valide = [(r, t) for r, t in zip(rig, tipi) if r < n_ext]    # lune oltre il 31/12/2024: nessun ordine
    rg = np.array([r for r, _ in rig_valide]); tg = [t for _, t in rig_valide]
    pA = pesi_apertura("A", rg, tg, n_ext)[off:]
    p7 = pesi_apertura("7", rg, tg, n_ext)[off:]
    ret = {s: rendimenti(px[s]) for s in px}
    cs = c                                                        # c[i]: giorno i; si usano le righe 1..
    def esegui(q, s, prestito=PRESTITO, comm_scala=1.0):
        o = serie(q, 1, ret[s], cs, SCARTO[s], prestito)
        return {"x": pd.Series(o["x"][1:], index=cal[1:]), "costo": o["costo"][1:], "ordini": o["ordini"][1:], "o": o}
    S = {"V1": esegui(pA, "SPY"), "V2": esegui(1 - pA, "SPY"), "V3": esegui(p7, "SPY"), "V4": esegui(pA, "IWM"), "V5": esegui(2 * pA - 1, "SPY")}
    cc = pd.Series(c[1:], index=cal[1:])
    spy_r = pd.Series(ret["SPY"][0][1:], index=cal[1:])
    # controllo a caso (seme 7)
    rng = np.random.default_rng(SEME)
    sh_caso = np.empty(N_CASO)
    base_t = ist
    for k in range(N_CASO):
        d = float(rng.uniform(0, CICLO))
        sp = [t + timedelta(days=d) for t in base_t]
        rr = righe_giorno(sp, cal_ext)
        vv = [(r, t) for r, t in zip(rr, tipi) if r < n_ext]
        pq = pesi_apertura("A", np.array([r for r, _ in vv]), [t for _, t in vv], n_ext)[off:]
        xq = serie(pq, 1, ret["SPY"], cs, SCARTO["SPY"])["x"][1:] - c[1:]
        sh_caso[k] = sharpe_np(xq)
    pd.DataFrame({"sfasamento_sharpe": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="n")
    caso = {"sharpe": sh_caso, "mediana": float(np.median(sh_caso)), "p95": float(np.percentile(sh_caso, 95)), "p90": float(np.percentile(sh_caso, 90))}
    tutti = [{"sharpe": E.sharpe(S[v]["x"] - cc), "giorni": len(cc)} for v in S]
    ris, errori = {}, {}
    for v in S:
        try:
            ris[v] = valuta(v, S[v]["x"], cc, spy_r, tutti, caso)
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    # ------------------------------------------------ accanto, senza giudicare
    acc = {}
    ex1 = S["V1"]["x"] - cc
    acc["V1_sharpe_caso"] = {"mediana": caso["mediana"], "p90": caso["p90"], "p95": caso["p95"], "rango_V1": ris["V1"]["percentile_controllo"] if "V1" in ris else None}
    acc["spy_tenuto"] = {"sharpe": E.misure(spy_r - cc)["sharpe"], "annuo_composto_oltre": E.misure(spy_r - cc)["annuo_composto"], "discesa": E.misure(spy_r - cc)["discesa_max"]}
    acc["quota_a_mercato"] = {v: float(np.mean(np.abs([p for p in {"V1": pA, "V2": 1 - pA, "V3": p7, "V4": pA, "V5": 2 * pA - 1}[v]]))) for v in S}
    acc["anni_2018_2020_2022"] = {v: {y: float((1 + (S[v]["x"] - cc)[(S[v]["x"].index.year == y)]).prod() - 1) for y in (2018, 2020, 2022)} for v in S}
    acc["anni_2018_2020_2022"]["SPY"] = {y: float((1 + (spy_r - cc)[spy_r.index.year == y]).prod() - 1) for y in (2018, 2020, 2022)}
    in_a = (pA[1:] == 1)
    r_spy = spy_r.to_numpy()
    acc["media_pb_giorno_spy"] = {"dentro_A": float(r_spy[in_a].mean() * 1e4), "dentro_B": float(r_spy[~in_a].mean() * 1e4), "giorni_A": int(in_a.sum()), "giorni_B": int((~in_a).sum()),
                                  "oltre_contanti_A": float((r_spy - c[1:])[in_a].mean() * 1e4), "oltre_contanti_B": float((r_spy - c[1:])[~in_a].mean() * 1e4)}
    acc["correlazione_V1"] = {"con_SPY": float(np.corrcoef(ex1, spy_r - cc)[0, 1])}
    for nome, f in (("88", QUI.parent / "prova_088" / "risultati" / "rendimenti_giornalieri.csv"), ("102", QUI.parent / "prova_102" / "risultati" / "rendimenti_giornalieri.csv")):
        try:
            d = pd.read_csv(f, index_col=0, parse_dates=True)
            col = "V1_sul_conto" if nome == "88" else "V1"
            z = d[col].reindex(cal[1:]); cz = cc
            if nome == "88":
                z = z - d["contanti"].reindex(cal[1:])
            else:
                z = z - cz
            ok = z.notna() & ex1.notna()
            acc["correlazione_V1"]["con_" + nome] = float(np.corrcoef(ex1[ok], z[ok])[0, 1])
        except Exception as e:
            acc["correlazione_V1"]["con_" + nome] = f"errore: {e!r}"[:80]
    # V1 con costi 0,01% per lato (lettura delle prove 83-84), solo accanto
    COMM0 = COMM
    COMM = 0.0001 - SCARTO["SPY"]                                # 0,01% totale per lato
    x_basso = esegui(pA, "SPY")["x"]
    COMM = COMM0
    mb = E.misure(x_basso - cc)
    acc["V1_costi_0_01"] = {"sharpe": mb["sharpe"], "annuo_composto_oltre": mb["annuo_composto"], "t_robusto": E.esame(x_basso, spy_r, contanti=cc)["in_vigore"]["t_robusto"]}
    for pr in (0.0, 0.03):
        xp = esegui(2 * pA - 1, "SPY", prestito=pr)["x"] - cc
        acc[f"V5_prestito_{int(pr*100)}pct"] = {"sharpe": E.misure(xp)["sharpe"], "annuo_composto_oltre": E.misure(xp)["annuo_composto"]}
    ordini = {v: int(S[v]["ordini"].sum()) for v in S}
    costo_ord = {v: float(S[v]["costo"].sum() / max(S[v]["ordini"].sum(), 1)) for v in S}
    # controllo dati
    dd = lambda i: str(cal_ext[i].date())
    nuove = [(r, d) for (r, t), d in zip(rig_valide, [d for d, _ in lune_v]) if t == "N" and r >= off]
    ctrl = ["# Controllo dei dati e del calendario (prova 104)", "",
            f"* SPY: {n} righe {cal[0].date()} - {cal[-1].date()}; IWM sullo stesso calendario; ultimo giorno <= 31/12/2024: {bool(cal[-1] <= vault.FINE_SVILUPPO)}",
            f"* lune nuove 2016-2024 usate: {len(nuove)}; lune piene: {sum(1 for (r, t) in rig_valide if t == 'P' and r >= off)}",
            f"* prime lune: " + ", ".join(f"{t}:{d.strftime('%Y-%m-%d %H:%M')}" for d, t in lune_v if d.year == 2016 and d.month == 1),
            f"* giorni a mercato: " + ", ".join(f"{v} {acc['quota_a_mercato'][v]*100:.1f}%" for v in S),
            f"* V2 = 1 - V1 su ogni apertura: {bool(np.allclose(pA + (1 - pA), 1))}; ordini: {ordini}"]
    (RIS / "controllo_dati.md").write_text("\n".join(ctrl) + "\n", encoding="utf-8")
    out = pd.DataFrame({f"{v}_sul_conto": S[v]["x"] for v in S}); out["contanti"] = cc; out["SPY"] = spy_r
    out.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    vault.controlla_serie(pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True))
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "accanto": acc, "ordini": ordini, "costo_per_ordine": costo_ord, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "comm": COMM, "scarto": SCARTO, "sec": SEC, "prestito": PRESTITO, "N_sconto": N_SCONTO, "seme": SEME, "delta_t_s": DELTA_T}
        if v == "V6":
            rg_ = {"giorni": len(cc), "sharpe": caso["mediana"], "annuo_composto_oltre": float("nan"), "annuo_composto_conto": float("nan"), "discesa_max": float("nan"),
                   "t_robusto": float("nan"), "prob_sconto6": float("nan"), "prob_altri_N": {"N=24": float("nan"), "N=104": float("nan")}, "prob_battere_spy": float("nan"),
                   "percentile_controllo": ris["V1"]["percentile_controllo"] if "V1" in ris else float("nan"), "anni_non_positivi": [], "motivi": [], "passa": False}
            if registrare:
                registra(riga_da(v, par, rg_, N_CASO, seme=str(SEME), controllo=True, note=f"Sharpe mediano; p90 {caso['p90']:.3f}; p95 {caso['p95']:.3f}"))
        elif v in ris:
            if registrare:
                registra(riga_da(v, par, ris[v], ordini[v]))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p6 {rs['prob_sconto6']:.2f} spy {rs['prob_battere_spy']:.2f} neg {rs['anni_non_positivi']} ord {ordini[v]} {'passa' if rs['passa'] else 'no'}")
    s0 = acc["spy_tenuto"]
    print(f"SPY: sharpe {s0['sharpe']:.2f} annuo oltre {s0['annuo_composto_oltre']*100:.1f}% dd {s0['discesa']*100:.0f}%")
    print(f"caso: mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} rango V1 {acc['V1_sharpe_caso']['rango_V1']}")
    print("errori", errori)


if __name__ == "__main__":
    principale(registrare="--prova" not in sys.argv)
