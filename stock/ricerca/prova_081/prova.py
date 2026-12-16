"""Prova 81: il carry delle valute con i fondi CurrencyShares (alti tassi lunghi, bassi tassi venduti). Regole: REGOLE.md; letture: VERIFICA.md.

    python3 -m stock.ricerca.prova_081.prova --controllo   # solo date e conti di righe, nessun rendimento (scrive risultati/controllo_dati.md)
    python3 -m stock.ricerca.prova_081.prova               # 6 varianti registrate in risultati/varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_081.prova --prova       # senza registrare
Seme 7 solo per il placebo. Dati fino al 31/12/2024 (vault).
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
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C
from stock.ricerca.prova_081 import scarica as S

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = RIS / "varianti.csv"
COMMIT_REGOLE = "0ec221d"
SIMBOLI = sorted(S.FONDI)                      # FXA FXB FXC FXE FXF FXY (ordine alfabetico = ordine delle colonne)
VALUTA = {s: S.FONDI[s] for s in SIMBOLI}
COMM, SEC = 0.0005, 0.0000206
SCARTO = np.array([0.0001 if s == "FXE" else 0.0002 for s in SIMBOLI])
PRESTITO, BASE_PRESTITO, BASE_TASSO = 0.01, 365.0, 360.0
SEME, N_PLACEBO = 7, 1000
SOGLIA_CARRY = 2.0
N_PROVE = 8
PERIODI = {"2009-2024": ("2009-01-01", "2024-12-31"), "2016-2024": ("2016-01-01", "2024-12-31"), "2008": ("2008-01-01", "2008-12-31"), "2007-2008": ("2007-01-01", "2008-12-31")}
SCALA = "mensile: classifica all'ultimo giorno di borsa del mese, ordine all'apertura del primo giorno di borsa dopo; conto sui giorni di borsa (252)"
VARIANTI = {
    1: {"nome": "V1_base_2_contro_2", "n": 2, "peso": 0.25, "corto": True, "filtro_vix": False, "soglia": None},
    2: {"nome": "V2_solo_lunghe", "n": 2, "peso": 0.25, "corto": False, "filtro_vix": False, "soglia": None},
    3: {"nome": "V3_tre_contro_tre", "n": 3, "peso": 0.167, "corto": True, "filtro_vix": False, "soglia": None},
    4: {"nome": "V4_filtro_VIX", "n": 2, "peso": 0.25, "corto": True, "filtro_vix": True, "soglia": None},
    5: {"nome": "V5_carry_grande", "n": 2, "peso": 0.25, "corto": True, "filtro_vix": False, "soglia": SOGLIA_CARRY},
    6: {"nome": "V6_placebo_1000", "n": 2, "peso": 0.25, "corto": True, "filtro_vix": False, "soglia": None},
}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "ordini",
           "sharpe_oltre_contanti", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto", "prob_sconto8", "prob_N6", "prob_N79", "prob_N_righe",
           "prob_battere_paniere", "prob_battere_spy", "prob_battere_controllo", "rango_placebo", "anni_non_positivi", "costo_medio_per_cambio",
           "lordo_medio_per_cambio", "sharpe_prestito0", "sharpe_prestito3", "esito", "note"]


# ------------------------------------------------------------------ dati e tempi (funzioni pure, provate nei test)
def tasso_usabile(tassi: pd.DataFrame, mese: pd.Period) -> pd.Series:
    """Tassi usabili nella classifica dell'ultimo giorno di borsa del mese `mese`: il valore del mese m si usa solo dal secondo mese dopo (m <= mese - 2)."""
    idx = tassi.index.to_period("M")
    ok = idx <= (mese - 2)
    if not ok.any():
        raise ValueError("nessun tasso usabile")
    riga = tassi[ok].iloc[-1]
    return riga


def classifica(tassi: dict | pd.Series, n: int) -> tuple[list, list]:
    """Lunghe: le n con tasso piu' alto; vendute: le n con tasso piu' basso. Pari merito: ordine alfabetico del simbolo."""
    t = dict(tassi)
    alte = sorted(t, key=lambda s: (-t[s], s))[:n]
    basse = sorted(t, key=lambda s: (t[s], s))[:n]
    return alte, basse


def giorni_ordine(cal: pd.DatetimeIndex) -> tuple[list, list]:
    """(giorni di classifica = ultimo giorno di borsa di ogni mese; giorni d'ordine = primo giorno di borsa del mese dopo). Gli ultimi non hanno ordine."""
    s = pd.Series(np.arange(len(cal)), index=cal)
    m = s.groupby(cal.to_period("M"))
    ultimo = m.max().to_numpy(); primo = m.min().to_numpy()
    return list(ultimo[:-1]), list(primo[1:])


def vix_alto(vix: pd.Series, giorno: pd.Timestamp) -> bool:
    """VIX di chiusura del giorno `giorno` (non dopo) sopra la media delle 252 chiusure che finiscono in `giorno` incluso."""
    v = vix.dropna()
    v = v[v.index <= giorno]
    if len(v) < 252:
        return False
    return bool(v.iloc[-1] > v.iloc[-252:].mean())


def pesi_placebo(n_corse: int, n_mesi: int, n: int = 2, peso: float = 0.25, seme: int = SEME) -> np.ndarray:
    """Una permutazione di 6 per ogni mese di ogni corsa, un solo generatore (seme 7): prime n lunghe, seconde n vendute."""
    rng = np.random.default_rng(seme)
    W = np.zeros((n_corse, n_mesi, 6))
    for r in range(n_corse):
        for m in range(n_mesi):
            p = rng.permutation(6)
            W[r, m, p[:n]] = peso
            W[r, m, p[n:2 * n]] = -peso
    return W


def pesi_variante(v: int, tassi: pd.DataFrame, vix: pd.Series, cal: pd.DatetimeIndex, giorni_cl: list) -> np.ndarray:
    """Pesi (1, mesi, 6) con segno: lunghi positivi, venduti negativi. Un mese per ogni giorno di classifica."""
    p = VARIANTI[v]
    W = np.zeros((1, len(giorni_cl), 6))
    for m, i in enumerate(giorni_cl):
        giorno = cal[i]
        if p["filtro_vix"] and vix_alto(vix, giorno):
            continue
        t = tasso_usabile(tassi, giorno.to_period("M"))
        t = {s: float(t[VALUTA[s]]) for s in SIMBOLI}
        alte, basse = classifica(t, p["n"])
        if p["soglia"] is not None and np.mean([t[s] for s in alte]) - np.mean([t[s] for s in basse]) < p["soglia"]:
            continue
        for s in alte:
            W[0, m, SIMBOLI.index(s)] = p["peso"]
        if p["corto"]:
            for s in basse:
                W[0, m, SIMBOLI.index(s)] = -p["peso"]
    return W


# ------------------------------------------------------------------ il conto giornaliero (tutte le corse insieme)
def simula(M: dict, W: np.ndarray, reb: list, prest: float = PRESTITO, dettaglio: bool = False):
    """M: O, C (aggiustati), Or, Cr (grezzi) (n,6), gc giorni di calendario dal giorno prima (n), dtb tasso dei contanti (n, in frazione annua).
    W (corse, mesi, 6) pesi con segno; reb i giorni d'ordine (apertura). Costi solo sulle gambe che cambiano; le altre restano ferme (quantita' fissa)."""
    O, Cc, Or, Cr, gc, dtb = M["O"], M["C"], M["Or"], M["Cr"], M["gc"], M["dtb"]
    n = len(Cc); R = W.shape[0]; t0 = reb[0]
    q = np.zeros((R, 6)); eq = np.ones(R)
    riga = {d: m for m, d in enumerate(reb)}
    xs = np.zeros((n - t0, R))
    if dettaglio:
        D = {k: np.zeros((n - t0, 6 if k in ("pnl", "prezzo") else 1)) for k in ("pnl", "prezzo", "costo", "prestito", "interessi", "aperte")}
    for t in range(t0, n):
        ep = eq
        prev = Cc[t - 1] if t > t0 else Cc[t]
        lunghe = (np.maximum(q, 0) * prev).sum(1)
        corte = (np.maximum(-q, 0) * prev).sum(1)
        inter = np.maximum(0.0, ep - lunghe) * dtb[t - 1] * gc[t] / BASE_TASSO if t > t0 else np.zeros(R)
        bor = corte * prest * gc[t] / BASE_PRESTITO if t > t0 else np.zeros(R)
        cost = np.zeros(R); aperte = np.zeros(R)
        rr = Cr[t] / Cr[t - 1] - 1 if t > t0 else np.zeros(6)
        if t in riga:
            w = W[:, riga[t], :]
            so, sn = np.sign(q), np.sign(w)
            ch = so != sn
            un = ~ch
            ex = ch & (so != 0)
            en = ch & (sn != 0)
            pnl = q * (Cc[t] - prev) * un + q * (O[t] - prev) * ex
            ppr = q * prev * rr * un + q * prev * (Or[t] / Cr[t - 1] - 1 if t > t0 else 0.0) * ex
            cost += (np.abs(q) * O[t] * (COMM + SCARTO) * ex).sum(1) + (np.abs(q) * O[t] * SEC * (ex & (q > 0))).sum(1)
            N = np.abs(w) * ep[:, None]
            qn = sn * N / O[t]
            pnl = pnl + qn * (Cc[t] - O[t]) * en
            ppr = ppr + qn * O[t] * (Cr[t] / Or[t] - 1) * en
            cost += (N * (COMM + SCARTO) * en).sum(1) + (N * SEC * (en & (sn < 0))).sum(1)
            aperte = en.sum(1).astype(float)
            q = np.where(ch, np.where(en, qn, 0.0), q)
        else:
            pnl = q * (Cc[t] - prev)
            ppr = q * prev * rr
        tot = pnl.sum(1)
        x = (tot - cost - bor + inter) / ep
        eq = ep * (1 + x)
        xs[t - t0] = x
        if dettaglio:
            D["pnl"][t - t0] = (pnl / ep[:, None])[0]; D["prezzo"][t - t0] = (ppr / ep[:, None])[0]
            D["costo"][t - t0] = (cost / ep)[0]; D["prestito"][t - t0] = (bor / ep)[0]; D["interessi"][t - t0] = (inter / ep)[0]; D["aperte"][t - t0] = aperte[0]
    return (xs, D) if dettaglio else xs


# ------------------------------------------------------------------ dati veri
def mercato() -> tuple[dict, pd.DatetimeIndex]:
    f = {s: S.fondo(s) for s in SIMBOLI}
    cal = f[SIMBOLI[0]].index
    for s in SIMBOLI[1:]:
        cal = cal.intersection(f[s].index)
    cal = cal[cal >= max(f[s].index[0] for s in SIMBOLI)]
    cal = cal[cal <= vault.FINE_SVILUPPO]
    arr = lambda col: np.column_stack([f[s][col].reindex(cal).ffill().to_numpy(float) for s in SIMBOLI])
    Oo = np.column_stack([f[s]["Open"].reindex(cal).to_numpy(float) for s in SIMBOLI])
    Cr = arr("Close"); Cc = arr("AdjClose")
    Oa = np.column_stack([f[s]["AdjOpen"].reindex(cal).to_numpy(float) for s in SIMBOLI])
    dtb_s = S_dtb(cal)
    gc = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    return {"O": Oa, "C": Cc, "Or": Oo, "Cr": Cr, "gc": gc, "dtb": dtb_s}, cal


def S_dtb(cal: pd.DatetimeIndex) -> np.ndarray:
    d = vault.taglia(pd.read_csv(DATI / "p61_fred_DTB3.csv", index_col=0, parse_dates=True)).sort_index()
    vault.controlla_serie(d)
    s = pd.to_numeric(d["DTB3"], errors="coerce")
    return (s.reindex(s.index.union(cal)).ffill().reindex(cal) / 100.0).to_numpy(float)


def tassi_mensili() -> pd.DataFrame:
    d = pd.concat({VALUTA_DI[s]: S.fred(S.TASSI[VALUTA_DI[s]]) for s in SIMBOLI}, axis=1)
    vault.controlla_serie(d)
    return d.sort_index()


VALUTA_DI = {s: S.FONDI[s] for s in SIMBOLI}


def vix_serie() -> pd.Series:
    v = S.fred("VIXCLS")
    vault.controlla_serie(v)
    return v


def spy_rendimenti(cal) -> pd.Series:
    d = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    return d["Adj Close"].reindex(cal).ffill().pct_change().dropna()


def paniere(M: dict, cal) -> pd.Series:
    r = pd.DataFrame(M["C"], index=cal).pct_change().dropna()
    return r.mean(axis=1)


# ------------------------------------------------------------------ esame
def fetta(x, periodo):
    a, b = PERIODI[periodo]
    return x[(x.index >= a) & (x.index <= b)]


def sharpe_colonne(X: np.ndarray, cont: np.ndarray) -> np.ndarray:
    e = X - cont[:, None]
    return e.mean(0) / e.std(0, ddof=1) * np.sqrt(252)


def conta_righe_prove() -> int:
    tot = 0
    for f in QUI.parent.glob("prova_*/**/varianti.csv"):
        try:
            if int(f.parts[len(QUI.parent.parts)].split("_")[1]) <= 79:
                tot += max(0, sum(1 for _ in f.open(encoding="utf-8")) - 1)
        except Exception:
            pass
    return tot


def esame_periodo(v, x, ecc_lista, pan, spy, plac_sh, periodo, n_righe):
    xs = fetta(x, periodo)
    c = contanti_giornalieri(xs.index)
    ex = E.esame(xs, fetta(pan, periodo), contanti=c)
    m, iv = ex["misure"], ex["in_vigore"]
    gr = C.gruppi({f"V{k}": fetta(s, periodo) for k, s in ecc_lista.items()}) if len(ecc_lista) > 1 else []
    vl = C.v_simmetrica(gr) if gr else []
    if len(vl) < 2:
        vl = [E.sharpe(fetta(s, periodo)) for s in ecc_lista.values()]
    sc = lambda N: C.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], vl, N)
    pr = lambda sh: E.prob_non_fortuna(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], soglia_annua=sh)
    esp = E.esame(xs, fetta(spy, periodo), contanti=c)
    sh_pan = E.misure(fetta(pan, periodo) - c.reindex(fetta(pan, periodo).index).fillna(0.0))["sharpe"]
    out = {"periodo": periodo, "giorni": m["giorni"], "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"], "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"],
           "volatilita": m["volatilita"], "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "prob_senza_sconto": iv["probabilita"],
           "prob_sconto8": sc(N_PROVE), "prob_N6": sc(6), "prob_N79": sc(79), "prob_N_righe": sc(n_righe), "n_in_v": len(vl),
           "sharpe_paniere": sh_pan, "prob_battere_paniere": ex["confronto_spy"]["probabilita_di_battere_lo_spy"],
           "sharpe_spy": esp["confronto_spy"]["misure"]["sharpe"], "prob_battere_spy": esp["confronto_spy"]["probabilita_di_battere_lo_spy"],
           "per_anno_somma": ex["per_anno"], "per_anno_composto": ex["per_anno_composto"], "anni_non_positivi": ex["esame"]["anni_non_positivi"]}
    if plac_sh is not None and periodo == "2009-2024":
        out["rango_placebo"] = float((plac_sh < m["sharpe"]).mean())
        out["sharpe_placebo_mediana"] = float(np.median(plac_sh)); out["sharpe_placebo_p90"] = float(np.quantile(plac_sh, 0.9))
        out["prob_battere_controllo"] = pr(float(np.median(plac_sh)))
    return out


def giudizio(r: dict, v: int) -> list:
    motivi = []
    if not r["annuo_somma"] > 0: motivi.append("oltre i contanti non positivo")
    if r["anni_non_positivi"]: motivi.append("anni non positivi " + ",".join(map(str, r["anni_non_positivi"])))
    if r["t_robusto"] < E.SOGLIA_T: motivi.append(f"t robusto {r['t_robusto']:.2f} sotto 3")
    if r["prob_sconto8"] < E.SOGLIA_PROBABILITA: motivi.append(f"probabilita' con N=8 {r['prob_sconto8']:.2f} sotto 0,80")
    if r["prob_battere_paniere"] < E.SOGLIA_PROBABILITA: motivi.append(f"non batte il paniere ({r['prob_battere_paniere']:.2f})")
    if v == 1 and r.get("rango_placebo", 0) < 0.9: motivi.append(f"sotto il 90° percentile del placebo (rango {r.get('rango_placebo', float('nan')):.2f})")
    return motivi


def impronta(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:10]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    nuovo = not REGISTRO.exists()
    with REGISTRO.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in COLONNE})


def riga_da(v: int, r: dict | None, errore: str | None = None) -> dict:
    par = VARIANTI[v]
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 81, "variante": par["nome"], "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": impronta(par), "scala_di_tempo": SCALA, "commit": commit(), "commit_regole": COMMIT_REGOLE, "seme": SEME if v == 6 else "nessuno"}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    f = lambda x: "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.4f}" if isinstance(x, float) else x)
    p = r["p"]["2009-2024"]
    vals = {"giorni": p["giorni"], "ordini": r["gambe_aperte"], "sharpe_oltre_contanti": f(p["sharpe"]), "annuo_somma": f(p["annuo_somma"]), "annuo_composto": f(p["annuo_composto"]),
            "discesa_max": f(p["discesa_max"]), "t_robusto": f(p["t_robusto"]), "prob_sconto8": f(p["prob_sconto8"]), "prob_N6": f(p["prob_N6"]), "prob_N79": f(p["prob_N79"]),
            "prob_N_righe": f(p["prob_N_righe"]), "prob_battere_paniere": f(p["prob_battere_paniere"]), "prob_battere_spy": f(p["prob_battere_spy"]),
            "prob_battere_controllo": f(p.get("prob_battere_controllo")), "rango_placebo": f(p.get("rango_placebo")), "anni_non_positivi": ",".join(map(str, p["anni_non_positivi"])),
            "costo_medio_per_cambio": f(r.get("costo_per_cambio")), "lordo_medio_per_cambio": f(r.get("lordo_per_cambio")),
            "sharpe_prestito0": f(r.get("sharpe_prestito0")), "sharpe_prestito3": f(r.get("sharpe_prestito3"))}
    return {**base, **vals, "esito": r["esito"], "note": "periodo giudicato 2009-2024 oltre i contanti, sconto N=8; ordini = gambe aperte nel 2007-2024; " + "; ".join(r["motivi"])}


# ------------------------------------------------------------------ corsa
def preparazione():
    M, cal = mercato()
    tassi = tassi_mensili(); vix = vix_serie()
    giorni_cl, reb = giorni_ordine(cal)
    # la prima classifica e' quella di fine marzo 2007 (primo mese con tutti i fondi): la serie comincia all'ordine di aprile 2007
    k0 = next(k for k, i in enumerate(giorni_cl) if cal[i] >= pd.Timestamp("2007-03-01") and cal[i].month == 3 and cal[i].year == 2007)
    return M, cal, tassi, vix, giorni_cl[k0:], reb[k0:]


def controllo() -> None:
    RIS.mkdir(exist_ok=True)
    M, cal, tassi, vix, gcl, reb = preparazione()
    righe = ["# Prova 81: controllo dei dati (solo date e conti di righe; nessun rendimento)", "",
             f"Calendario comune dei 6 fondi: {len(cal)} giorni, dal {cal[0].date()} al {cal[-1].date()}. Classifiche: {len(gcl)} (dal {cal[gcl[0]].date()} al {cal[gcl[-1]].date()}), ordini dal {cal[reb[0]].date()} al {cal[reb[-1]].date()}.", "",
             "## Tassi mensili (righe, prima e ultima data)"]
    for s in tassi.columns:
        x = tassi[s].dropna(); righe.append(f"* {s}: {len(x)} mesi, {x.index[0].date()} - {x.index[-1].date()}, minimo {x.min():.3f}, massimo {x.max():.3f}")
    v = vix.dropna(); righe.append(f"* VIXCLS: {len(v)} giorni, {v.index[0].date()} - {v.index[-1].date()} (vuoti {int(vix.isna().sum())})")
    righe += ["", "## Fondi: giorni con Open vuota o <= 0 nel calendario comune: " + str(int((np.isnan(M['Or']) | (M['Or'] <= 0)).sum())),
              "Pari merito nei tassi (stessa classifica con valori uguali) nei mesi di classifica: " + str(sum(1 for i in gcl if len(set(tasso_usabile(tassi, cal[i].to_period('M')).round(9))) < 6))]
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


def principale(registrare: bool = True):
    RIS.mkdir(exist_ok=True)
    M, cal, tassi, vix, gcl, reb = preparazione()
    pan, spy = paniere(M, cal), spy_rendimenti(cal)
    n_righe = conta_righe_prove()
    sim, W = {}, {}
    falliti = {}
    for v in (1, 2, 3, 4, 5):
        try:
            W[v] = pesi_variante(v, tassi, vix, cal, gcl)
            xs, det = simula(M, W[v], reb, dettaglio=True)
            idx = cal[reb[0]:]
            ser = pd.Series(xs[:, 0], index=idx)
            vault.controlla_serie(ser)
            sim[v] = {"x": ser, "det": det,
                      "p0": pd.Series(simula(M, W[v], reb, prest=0.0)[:, 0], index=idx), "p3": pd.Series(simula(M, W[v], reb, prest=0.03)[:, 0], index=idx)}
        except Exception as e:
            falliti[v] = f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")
    # placebo
    Wp = pesi_placebo(N_PLACEBO, len(gcl))
    Xp = simula(M, Wp, reb)
    idx = cal[reb[0]:]
    a, b = PERIODI["2009-2024"]
    msk = (idx >= a) & (idx <= b)
    cont = contanti_giornalieri(idx[msk]).to_numpy()
    plac_sh = sharpe_colonne(Xp[msk], cont)
    ecc = {v: sim[v]["x"] - contanti_giornalieri(sim[v]["x"].index) for v in sim}
    out = {}
    for v in VARIANTI:
        try:
            if v in falliti:
                raise RuntimeError(falliti[v])
            if v == 6:
                med = float(np.median(plac_sh)); xm = pd.Series(np.median(Xp, axis=1), index=idx)
                r = {"p": {}, "gambe_aperte": int((Wp[0] != 0).sum()), "esito": "controllo (non giudicata)", "motivi": []}
                r["p"]["2009-2024"] = {"giorni": int(msk.sum()), "sharpe": med, "annuo_somma": float(np.nan), "annuo_composto": float("nan"), "discesa_max": float("nan"), "t_robusto": float("nan"),
                                       "prob_sconto8": float("nan"), "prob_N6": float("nan"), "prob_N79": float("nan"), "prob_N_righe": float("nan"), "prob_battere_paniere": float("nan"),
                                       "prob_battere_spy": float("nan"), "anni_non_positivi": []}
                r["note_placebo"] = {"sharpe_mediana": med, "p10": float(np.quantile(plac_sh, .1)), "p90": float(np.quantile(plac_sh, .9)), "min": float(plac_sh.min()), "max": float(plac_sh.max()),
                                     "media": float(plac_sh.mean()), "quota_sharpe_positivo": float((plac_sh > 0).mean()),
                                     "rango_v1": out[1]["p"]["2009-2024"].get("rango_placebo") if 1 in out else None}
                out[v] = r
                if registrare:
                    riga = riga_da(v, r); riga["note"] = "placebo 1000 corse seme 7, sharpe oltre i contanti 2009-2024: " + json.dumps(r["note_placebo"]); registra(riga)
                continue
            x, det = sim[v]["x"], sim[v]["det"]
            ps = {p: esame_periodo(v, x, ecc, pan, spy, plac_sh, p, n_righe) for p in PERIODI}
            msk_d = (x.index >= a) & (x.index <= b)
            ap = det["aperte"][msk_d, 0].sum()
            lordo = det["pnl"][msk_d].sum(); costo = det["costo"][msk_d].sum()
            anni = msk_d.sum() / 252
            r = {"p": ps, "gambe_aperte": int(det["aperte"].sum()), "gambe_aperte_2009_2024": int(ap), "costo_per_cambio": float(costo / ap) if ap else float("nan"),
                 "lordo_per_cambio": float(lordo / ap) if ap else float("nan"), "lordo_su_costo": float(lordo / costo) if costo else float("nan"),
                 "sharpe_prestito0": E.sharpe(fetta(sim[v]["p0"], "2009-2024") - contanti_giornalieri(fetta(sim[v]["p0"], "2009-2024").index)),
                 "sharpe_prestito3": E.sharpe(fetta(sim[v]["p3"], "2009-2024") - contanti_giornalieri(fetta(sim[v]["p3"], "2009-2024").index)),
                 "annuo_prezzo": float(det["prezzo"][msk_d].sum() / anni), "annuo_dividendi": float((det["pnl"][msk_d].sum() - det["prezzo"][msk_d].sum()) / anni),
                 "annuo_lordo": float(lordo / anni), "annuo_costi": float(costo / anni), "annuo_prestito": float(det["prestito"][msk_d].sum() / anni),
                 "annuo_interessi_contanti": float(det["interessi"][msk_d].sum() / anni),
                 "per_valuta_annuo": {S.FONDI[s]: float(det["pnl"][msk_d][:, i].sum() / anni) for i, s in enumerate(SIMBOLI)},
                 "per_valuta_dividendi_annuo": {S.FONDI[s]: float((det["pnl"][msk_d][:, i] - det["prezzo"][msk_d][:, i]).sum() / anni) for i, s in enumerate(SIMBOLI)},
                 "cambi_per_anno": {int(y): int(g.sum()) for y, g in pd.Series(det["aperte"][:, 0], index=x.index).groupby(x.index.year)}}
            r["motivi"] = giudizio(ps["2009-2024"], v)
            r["esito"] = "passa esame" if not r["motivi"] else "non promettente"
            mesi = ecc[v][ecc[v].index.year.isin([2018, 2020, 2021, 2022])]
            r["mesi"] = {str(k): float(val) for k, val in ((1 + mesi).groupby(mesi.index.to_period("M")).prod() - 1).items()}
            out[v] = r
            if registrare:
                registra(riga_da(v, r))
        except Exception as e:
            out[v] = {"errore": f"{e!r}"}
            if registrare:
                registra(riga_da(v, None, f"{e!r} | {traceback.format_exc(limit=2)}".replace("\n", " | ")))
    # file
    (RIS / "varianti.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
    pd.DataFrame({f"V{v}": sim[v]["x"] for v in sim}).to_csv(RIS / "rendimenti_giornalieri.csv", float_format="%.8f")
    pd.Series(plac_sh, name="sharpe_placebo_2009_2024").to_csv(RIS / "placebo_sharpe.csv", index=False)
    for v, r in out.items():
        if "p" in r and v != 6:
            p = r["p"]["2009-2024"]
            print(f"V{v} sharpe {p['sharpe']:.2f} annuo {p['annuo_somma']*100:.1f}% t {p['t_robusto']:.2f} p8 {p['prob_sconto8']:.2f} paniere {p['prob_battere_paniere']:.2f} spy {p['prob_battere_spy']:.2f} "
                  f"neg {p['anni_non_positivi']} rango {p.get('rango_placebo')} -> {r['esito']}")
        elif v == 6 and "note_placebo" in r:
            print("placebo", {k: (round(x, 2) if isinstance(x, float) else x) for k, x in r["note_placebo"].items()})
        elif "errore" in r:
            print(f"V{v} ERRORE {r['errore'][:150]}")


if __name__ == "__main__":
    if "--controllo" in sys.argv:
        controllo()
    else:
        principale(registrare="--prova" not in sys.argv)
