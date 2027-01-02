"""Prova 080: copia di lavoro del motore di ricette.py per provare aggiunte (non è una ricetta). Uso: PYTHONPATH=. python3 -m forex.ricerca.prova_080.ricette N   (N = 1, 2, 3)
Legge i dati solo con anni_di_ricerca (dal 2013 a anni_di_ricerca.FINE), calcola dal 2016 e salva serie_ricetta_N.csv (giorno, netto), dettaglio_ricetta_N.csv.gz e operazioni_ricetta_N.csv.gz.

Il meccanismo. Alle 16:00 di Londra si fissa il cambio di riferimento piu usato dai fondi: la finestra va dalle 15:57:30 alle 16:02:30 (larga cinque minuti dal 15 febbraio 2015).
Chi deve scambiare a quel prezzo spinge il mercato da una parte; quando la finestra finisce la spinta manca e il prezzo torna indietro, fino alla mattina dopo.
In piu, a fine mese, chi ha azioni americane coperte dal cambio deve vendere dollari se la borsa è salita nel mese (comprarne se è scesa): lo fa fino al cambio dell'ultimo giorno, poi il dollaro torna indietro.

Le decisioni, ora di Londra, giorni di calendario():
  16:02  movimento F di ogni coppia dalle 15:30 alle 16:01 (apertura del minuto, al massimo vecchia di 3 minuti). Guadagno atteso = pendenza x F; la pendenza si impara il 1° gennaio
         di ogni anno con tutti i giorni dal 16 febbraio 2015 al 31 dicembre prima, su 32 coppie, in unita di ampiezza, stretta verso zero quanto è incerta; se non è negativa non si scambia.
  9:00   del giorno dopo si chiude tutto (negli ultimi giorni del mese restano le sole posizioni del dollaro, vedi MESE).
Le quote: quelle che rendono massimo (guadagno atteso - spese di un giro - avversione/2 x varianza), con la somma delle posizioni entro il tetto; la covarianza è quella delle ultime 120 notti.
Spese: spese.differenza a chi compra all'ora in cui compra (per 3 nei minuti delle notizie e delle banche centrali), spese.scarto a ogni ordine (idem), spese.notte a ogni notte."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from numba import njit
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import INCROCI, LEGATE, PRINCIPALI, TUTTE

QUI = Path(__file__).parent
COPPIE = [c for c in TUTTE if c not in LEGATE + ["USDTRY", "EURTRY"]]                       # fuori i cambi legati e la lira turca (interesse vero molto piu alto di quello ufficiale)
IMPARA = [c for c in COPPIE if c in PRINCIPALI + INCROCI + ["USDSEK", "USDNOK", "EURSEK", "EURNOK"]]
INIZIO_FINESTRA = pd.Timestamp("2015-02-16")                                                  # primo giorno di scambio con la finestra di cinque minuti
SEGNALE, DECISIONE, MATTINA, MERIGGIO = (930, 961), 962, 540, 890                            # minuti di Londra: 15:30 e 16:01, 16:02, 9:00, 14:50
BASE = dict(avversione=10.0, tetto=5.0, notti=120, stringi=0.1, mese=None, secondo=None)
MESE = dict(soglia=0.02, massimo=1.5, attesa={2: 0.0009, 1: 0.0009, 0: -0.0012}, resto={1: 0.0004, 0: 0.0004, -1: -0.0005})
RICETTE = {1: {**BASE, "mese": MESE}, 2: {**BASE}, 3: {**BASE}}
FUSO_BANCA = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo", "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


# ---------------------------------------------------------------- dati
def giorni_di_scambio() -> pd.DatetimeIndex:
    g = pd.bdate_range("2013-01-02", ar.FINE); return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def istanti(g: pd.DatetimeIndex, minuto: int, fuso: str = "Europe/London") -> pd.DatetimeIndex:
    return (g + pd.Timedelta(minutes=minuto)).tz_localize(fuso).tz_convert("UTC").tz_localize(None)


def forti(t: pd.DatetimeIndex) -> np.ndarray:
    """I minuti in cui differenza e scarto vanno per 3 (README): ore fisse dei dati per 5 minuti, banche centrali entro 5 minuti."""
    z = {f: t.tz_localize("UTC").tz_convert(f) for f in ("America/New_York", "Europe/London", "Europe/Berlin")}; m = {f: np.asarray(x.hour * 60 + x.minute) for f, x in z.items()}; ny, lo, fr = m.values()
    dentro = lambda x, o: (x >= o) & (x < o + 5); anno = np.asarray(t.year)
    f = dentro(ny, 510) | dentro(ny, 600) | dentro(ny, 840) | dentro(lo, 720) | np.where(anno >= 2020, dentro(lo, 420), dentro(lo, 570)) | np.where(t < pd.Timestamp("2022-07-01"), dentro(fr, 825), dentro(fr, 855))
    r = ar.riunioni(); q = pd.DatetimeIndex([pd.Timestamp(f"{d} {o}").tz_localize(FUSO_BANCA[b]).tz_convert("UTC").tz_localize(None) for b, d, o in zip(r.banca, r.data, r.ora_locale)]).sort_values()
    i = q.searchsorted(t); cinque = pd.Timedelta(minutes=5); vicino = np.zeros(len(t), bool)
    for k in (i - 1, i): k_ = np.clip(k, 0, len(q) - 1); vicino |= np.abs(t - q[k_]) <= cinque
    return f | vicino


def leggi(ore_decisione, ore_segnale):
    """Per ogni coppia e giorno: primo prezzo (apertura) dall'ora della decisione in poi e quanto è arrivato tardi; prezzo del segnale; ultimo prezzo prima delle 16:55 di New York."""
    g = giorni_di_scambio(); E = {m: np.full((len(g), len(COPPIE)), np.nan) for m in ore_decisione}; T = {m: np.zeros((len(g), len(COPPIE)), "int64") for m in ore_decisione}
    Z = {m: np.full((len(g), len(COPPIE)), np.nan) for m in ore_segnale}; C = np.full((len(g), len(COPPIE)), np.nan); ns = lambda x: x.as_unit("ns").asi8; tre = 3 * 60 * 10 ** 9
    sera = ns(istanti(g, 16 * 60 + 55, "America/New_York"))
    for j, c in enumerate(COPPIE):
        d = ar.minuti(c, ar.STORIA); t, o, cl = ns(d.index), d["o"].to_numpy(), d["c"].to_numpy()
        for m in ore_decisione: q = ns(istanti(g, m)); i = np.minimum(t.searchsorted(q), len(t) - 1); ok = t[i] >= q; E[m][ok, j] = o[i][ok]; T[m][:, j] = np.where(ok, t[i] - q, 10 ** 18)
        for m in ore_segnale: q = ns(istanti(g, m)); i = t.searchsorted(q, side="right") - 1; ok = (i >= 0) & (q - t[np.maximum(i, 0)] <= tre); Z[m][ok, j] = o[i][ok]
        i = t.searchsorted(sera) - 1; ok = i >= 0; C[ok, j] = cl[i][ok]
    return g, E, T, Z, C


def in_dollari(P: np.ndarray) -> np.ndarray:
    """Dollari per un'unita della seconda valuta di ogni coppia, dai prezzi dello stesso istante."""
    ix = {c: j for j, c in enumerate(COPPIE)}; out = np.ones_like(P)
    for j, c in enumerate(COPPIE):
        q = c[3:]; out[:, j] = 1.0 if q == "USD" else P[:, ix[q + "USD"]] if q + "USD" in ix else 1 / P[:, ix["USD" + q]]
    return out


# ---------------------------------------------------------------- pendenza, covarianza, quote
def ampiezza(x: np.ndarray) -> np.ndarray:
    """Ampiezza normale di un giorno: scarto tipo dei 60 giorni prima."""
    return pd.DataFrame(x).diff().rolling(60, min_periods=40).std().shift(1).to_numpy()


def pendenza(F, y, v, g, anno: int, cols) -> float:
    q = np.asarray((g >= INIZIO_FINESTRA) & (g.year < anno)); a, b = np.clip(F[q][:, cols] / v[q][:, cols], -3, 3), np.clip(y[q][:, cols] / v[q][:, cols], -5, 5); ok = np.isfinite(a) & np.isfinite(b)
    num, xx = np.where(ok, a * b, 0).sum(1), np.where(ok, a * a, 0).sum(1); b0 = num.sum() / xx.sum(); t = b0 / (np.sqrt(((num - b0 * xx) ** 2).sum()) / xx.sum()); return float(min(0.0, b0 * max(0.0, 1 - 1 / t ** 2)))


def covarianze(Y, n: int, stringi: float) -> np.ndarray:
    """Covarianza delle n notti gia finite quando si decide (media zero)."""
    Y = np.clip(np.nan_to_num(Y), -.05, .05); T, k = Y.shape; out = np.zeros((T, k, k)); S = np.zeros((k, k))
    for t in range(T):
        if t >= 1: S += np.outer(Y[t - 1], Y[t - 1])
        if t - 1 - n >= 0: S -= np.outer(Y[t - 1 - n], Y[t - 1 - n])
        m = min(t, n)
        if m >= 60: C = S / m; out[t] = C * (1 - stringi) + np.diag(np.diag(C)) * stringi
    return out


@njit(cache=True)
def _cerca(a, cl, cv, C, av, pen, w, w0, libera, giri):
    n = len(a); g = a - av * (C @ w)
    for _ in range(giri):
        mx = 0.0
        for j in range(n):
            d = av * C[j, j]
            if not (d > 0): continue
            h = g[j] + d * w[j]; lo, hi = min(0.0, w0[j]), max(0.0, w0[j])                      # fra zero e la posizione gia aperta muoversi non costa un giro nuovo
            x = (h - pen) / d if h > pen else (h + pen) / d if h < -pen else 0.0
            if x > hi: x = max(hi, (h - cl[j] - pen) / d) if libera[j] else hi
            elif x < lo: x = min(lo, (h + cv[j] + pen) / d) if libera[j] else lo
            dx = x - w[j]
            if dx != 0.0: g -= av * C[:, j] * dx; w[j] = x; mx = max(mx, abs(dx))
        if mx < 1e-5: break
    return w


@njit(cache=True)
def quote(a, cl, cv, C, av, tetto, w0, libera, giri=300):
    w = _cerca(a, cl, cv, C, av, 0.0, w0.copy(), w0, libera, giri)
    if np.abs(w).sum() <= tetto: return w
    lo, hi = 0.0, np.abs(a).max() * 2 + 0.01
    for _ in range(25):
        m = (lo + hi) / 2; w = _cerca(a, cl, cv, C, av, m, w, w0, libera, giri)
        if np.abs(w).sum() > tetto: lo = m
        else: hi = m
    return _cerca(a, cl, cv, C, av, hi, w, w0, libera, giri)


# ---------------------------------------------------------------- fine del mese
def borsa_del_mese(g: pd.DatetimeIndex):
    """Borsa americana dalla fine del mese prima alla chiusura del giorno prima (nota alle 16:02 di Londra), e giorni di scambio che mancano alla fine del mese (-1 = primo giorno del mese nuovo)."""
    s = ar.indici()["USD"].dropna(); s = np.log(s[~s.index.duplicated()].sort_index()).reindex(g, method="ffill", limit=6); mese = g.to_period("M"); ult = s.groupby(mese).last().shift(1)
    tutti = pd.bdate_range(g[0], g[-1] + pd.offsets.MonthEnd(1)); tutti = tutti[~(((tutti.month == 12) & (tutti.day == 25)) | ((tutti.month == 1) & (tutti.day == 1)))]      # il calendario dei mesi si conosce prima
    manca = pd.Series(range(len(tutti)), index=tutti); fm = (manca.groupby(tutti.to_period("M")).transform("max") - manca).reindex(g).to_numpy()
    return s.shift(1).to_numpy() - ult.reindex(mese).to_numpy(), fm


def verso_dollaro() -> np.ndarray:
    """+1 se comprare la coppia vende dollari, -1 se li compra, 0 per gli incroci."""
    return np.array([1.0 if c.endswith("USD") else -1.0 if c.startswith("USD") else 0.0 for c in COPPIE])


# ---------------------------------------------------------------- conto
def calcola(r: dict, dati=None, mult: float = 1.0, mescola=None, pesi=None, piu=None, secondo=None, avv=None, pend_fisse=None, tetti=None):
    ore = [MATTINA, MERIGGIO, DECISIONE]; g, E, T, Z, CH = dati or leggi(ore, [SEGNALE[0], 960, SEGNALE[1]]); n, k = len(g), len(COPPIE); cols = [COPPIE.index(c) for c in IMPARA]; anno = np.asarray(g.year)
    F = np.log(Z[SEGNALE[1]] / Z[SEGNALE[0]]); dopo = lambda x: np.vstack([x[1:], np.full((1, k), np.nan)]); v = ampiezza(np.log(Z[960])); y = np.log(dopo(E[MATTINA]) / E[DECISIONE]); y = np.where(np.abs(y) < .15, y, np.nan)
    if mescola is not None: F = (F / v)[mescola] * v
    pend = {a: pendenza(F, y, v, g, a, cols) for a in range(2016, ar.FINE.year + 1)}; C = covarianze(np.exp(y) - 1, r["notti"], r["stringi"]); alfa = {DECISIONE: F * np.array([pend.get(a, 0.0) for a in anno])[:, None], MATTINA: np.zeros((n, k)), MERIGGIO: np.zeros((n, k))}
    if pend_fisse is not None: alfa[DECISIONE] = F * np.array([pend_fisse.get(a, 0.0) for a in anno])[:, None]
    if pesi is not None: alfa[DECISIONE] = F * pesi
    if piu is not None: alfa[DECISIONE] = np.nan_to_num(alfa[DECISIONE]) + piu
    alfa = {m: np.nan_to_num(x) for m, x in alfa.items()}
    if r["mese"]:
        M, (borsa, fm) = r["mese"], borsa_del_mese(g); forza = np.nan_to_num(np.clip(borsa / M["soglia"], -M["massimo"], M["massimo"])); ieri = np.r_[0.0, forza[:-1]]; primo = np.r_[False, fm[:-1] == 0]; vd = verso_dollaro()
        for q, a_ in M["attesa"].items(): alfa[DECISIONE] += np.outer(np.where(fm == q, a_ * forza, 0), vd)
        fase = np.where(primo, -1, fm)
        for q, a_ in M["resto"].items(): alfa[MATTINA] += np.outer(np.where(fase == q, a_ * ieri, 0), vd)
    sc0 = np.array([spese.scarto(c) for c in COPPIE]); D, SC = {}, {}
    for m in ore: t = istanti(g, m); f = forti(t); D[m] = mult * np.stack([spese.differenza(c, t, f) for c in COPPIE], 1); SC[m] = mult * sc0[None] * np.where(f, 3.0, 1.0)[:, None]
    g0 = g.where(g >= "2016-01-01", pd.Timestamp("2016-01-04")); NC, NV = (np.stack([spese.notte(c, g0, s) for c in COPPIE], 1) for s in (1, -1)); qd = {m: in_dollari(E[m]) for m in ore}; qs = in_dollari(CH)
    w = np.zeros(k); lordo, costi, notti, leva = (np.zeros(n) for _ in range(4)); slitta = np.zeros(n); op = []; prezzo = np.full(k, np.nan); cambio = np.full(k, np.nan); cinque = 5 * 60 * 10 ** 9; giro = np.zeros(n); W = np.zeros((n, k)); perc = np.zeros((n, k))
    for i in np.where(anno >= 2016)[0]:
        for m in ore:
            p, q_ = E[m][i], qd[m][i]; a = alfa[m][i]; fermo = not w.any()
            if fermo and not a.any(): continue
            tardi = T[m][i] > cinque
            if not fermo:                                                                         # guadagno dall'ultimo prezzo contato a questo
                u = np.where(w != 0, w * (p / prezzo - 1) * q_ / cambio, 0); u = np.nan_to_num(u); lordo[i] += u.sum(); perc[i] += u
            prezzo, cambio = np.where(np.isfinite(p), p, prezzo), np.where(np.isfinite(q_), q_, cambio); K = np.where(np.isfinite(p) & np.isfinite(q_) & (np.diag(C[i]) > 0))[0]; w1 = np.where(np.isfinite(p), 0.0, w)
            uscita = MATTINA; i1 = min(i + 1, n - 1); cl, cv = D[m][i] + SC[m][i] + SC[uscita][i1], D[uscita][i1] + SC[m][i] + SC[uscita][i1]
            if m == DECISIONE: cl, cv = cl - NC[i], cv - NV[i]
            if a.any(): w1[K] = quote(a[K], cl[K], cv[K], C[i][np.ix_(K, K)], r["avversione"] if avv is None else avv[i], r["tetto"] if tetti is None else tetti[i], w[K], ~tardi[K])
            d = w1 - w; mossa = np.abs(d) > 1e-9; c_ = np.where(mossa, np.abs(d) * SC[m][i] + np.maximum(d, 0) * D[m][i], 0); costi[i] += c_.sum(); perc[i] -= c_; giro[i] += np.abs(d).sum(); chiude = mossa & (np.abs(w1) < np.abs(w)) & tardi; slitta[i] += chiude.sum()
            for j in np.where(mossa)[0]: op.append((g[i].date(), f"{m // 60:02d}:{m % 60:02d}", COPPIE[j], round(d[j], 5), round(w1[j], 5), round(c_[j] * 1e4, 4), int(chiude[j])))
            w = np.where(np.abs(w1) > 1e-9, w1, 0.0); leva[i] = max(leva[i], np.abs(w).sum())
        if w.any():                                                                               # la sera: valore alle 16:55 di New York e interessi della notte
            u = np.nan_to_num(np.where(w != 0, w * (CH[i] / prezzo - 1) * qs[i] / cambio, 0)); lordo[i] += u.sum(); ok = np.isfinite(CH[i]) & np.isfinite(qs[i]); prezzo, cambio = np.where(ok, CH[i], prezzo), np.where(ok, qs[i], cambio)
            x = np.where(w > 0, w * NC[i], -w * NV[i]); notti[i] += x.sum(); perc[i] += u + x
        W[i] = w
    s = pd.DataFrame({"netto": lordo - costi + notti, "lordo": lordo, "costi": costi, "notti": notti, "leva": leva, "mosso": giro, "slittate": slitta}, index=g); s = s[s.index >= "2016-01-01"]
    return s.reindex(ar.calendario()).fillna(0.0), op, pend, W[anno >= 2016], perc[anno >= 2016]


