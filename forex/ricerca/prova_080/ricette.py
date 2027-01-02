"""Prova 080, ricette congelate. Uso: PYTHONPATH=. python3 -m forex.ricerca.prova_080.ricette N   (N = 1, 2, 3)
Legge i dati solo con anni_di_ricerca (dal 2013 a anni_di_ricerca.FINE), calcola dal 2016 e salva serie_ricetta_N.csv (giorno, netto), dettaglio_ricetta_N.csv.gz e operazioni_ricetta_N.csv.gz.

TRE MOTIVI PER CUI IL PREZZO SI SPOSTA, E CHI LO SPOSTA
A. Il cambio di Londra. Alle 16:00 di Londra si fissa il cambio di riferimento piu usato dai fondi, sulla finestra 15:57:30-16:02:30 (larga cinque minuti dal 15 febbraio 2015). Chi deve scambiare a
   quel prezzo spinge il mercato da una parte; finita la finestra la spinta manca. Si scambia contro il movimento della mezz'ora prima e si tiene fino alla mattina dopo.
B. La fine del mese. Chi ha azioni americane coperte dal cambio deve vendere dollari se la borsa è salita nel mese (comprarne se è scesa), fino al cambio di Londra dell'ultimo giorno; poi la spinta finisce.
   Si va con loro negli ultimi due giorni e contro dopo l'ultimo cambio.
C. La vigilia della banca centrale americana: si vende il dollaro dal pomeriggio prima a un quarto d'ora prima dell'annuncio.
Ricetta 1 = A + B + C nello stesso conto; ricetta 2 = solo A; ricetta 3 = solo B.

LE DECISIONI, ora di Londra, giorni di calendario()
  16:01  A: attesa = pendenza x movimento dalle 15:30 alle 16:00 (apertura del minuto, al massimo vecchia di 3 minuti). La pendenza si aggiorna il 1° gennaio di ogni anno con tutti i giorni dal
         16 febbraio 2015 al 31 dicembre prima, su 32 coppie, in unita di ampiezza, insieme a una pendenza di partenza (PARTENZA) che pesa come 250 giorni; se non è negativa non si scambia.
         B: negli ultimi tre giorni di scambio del mese si aggiunge l'attesa di MESE, uguale per tutte le valute contro dollaro, per la borsa americana del mese divisa per `soglia` (fra -massimo e +massimo).
            La borsa è la chiusura del giorno prima contro la chiusura dell'ultimo giorno del mese prima.
         C: il giorno prima della riunione americana, e il giorno stesso, si aggiunge l'attesa di EVENTI.
  9:00   si chiude tutto quello che viene da A; nei giorni di B e C restano solo le posizioni del dollaro, con l'attesa che manca (`resto`, `mattina`).
  14:50  solo il primo giorno di scambio del mese: si chiude B.          18:45  solo nei giorni della banca centrale americana: si chiude C, di A resta meta dell'attesa.
LE QUOTE: quelle che rendono massimo (attesa - spese di un giro x prudenza - avversione/2 x varianza), con la somma delle posizioni entro `tetto` e nessuna valuta oltre `per_valuta` (dollaro escluso).
         La covarianza è quella delle ultime 120 notti (16:01 - 9:00), fuori diagonale ristretta di un decimo. Una posizione gia aperta si tiene o si riduce senza contare un giro nuovo.
LE SPESE: spese.differenza a chi compra nell'istante in cui compra (per 3 nei minuti delle notizie e delle banche centrali, per tutte le coppie), spese.scarto a ogni ordine (idem), spese.notte a ogni notte.
PREZZO MANCANTE: non si apre se il primo prezzo arriva dopo piu di 5 minuti; si chiude al primo prezzo dopo, contato nella colonna `slittate`."""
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
SEGNALE, DECISIONE, MATTINA, MERIGGIO = (930, 960), 961, 540, 890                            # minuti di Londra: 15:30 e 16:00, 16:01, 9:00, 14:50 (solo il primo giorno del mese)
PRIMA_BCE, PRIMA_FED = 710, 1125                                                              # 11:50 nei giorni della banca centrale europea, 18:45 in quelli della banca centrale americana
ORE = [MATTINA, PRIMA_BCE, MERIGGIO, DECISIONE, PRIMA_FED]
PARTENZA, PESO_PARTENZA = -0.20, 250                                                          # pendenza di partenza e giorni che vale
BASE = dict(avversione=10.0, tetto=5.0, notti=120, stringi=0.1, mese=None, eventi=None, cambio=True, per_valuta=3.0, prudenza=1.25)
MESE = dict(soglia=0.02, massimo=1.5, attesa={2: 0.0009, 1: 0.0009, 0: -0.0012}, resto={1: 0.0004, 0: 0.0004, -1: -0.0005})
EVENTI = {"FED": dict(vigilia=0.0010, mattina=0.0006, pomeriggio=0.0004, resto_cambio=0.5)}
RICETTE = {1: {**BASE, "mese": MESE, "eventi": EVENTI},                                       # cambio di Londra, fine mese, vigilia della banca centrale americana
           2: {**BASE},                                                                       # solo cambio di Londra
           3: {**BASE, "mese": MESE, "cambio": False}}                                        # solo fine mese
FUSO_BANCA = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo", "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


VALUTE = sorted(({c[:3] for c in COPPIE} | {c[3:] for c in COPPIE}) - {"USD"})
GAMBE = np.ascontiguousarray([[(c[:3] == v) * 1.0 - (c[3:] == v) for v in VALUTE] for c in COPPIE], dtype=float)       # coppie x valute: +1 se la valuta sta davanti, -1 se sta dietro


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
    xy, xx = np.where(ok, a * b, 0).sum(), np.where(ok, a * a, 0).sum(); peso = xx / max(1, q.sum()) * PESO_PARTENZA; return float(min(0.0, (peso * PARTENZA + xy) / (peso + xx)))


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
    w = _cerca(a, cl, cv, C, av, hi, w, w0, libera, giri); tot = np.abs(w).sum(); return w * (tetto / tot) if tot > tetto else w


def rientra(w: np.ndarray, per_valuta: float) -> np.ndarray:
    """Nessuna valuta (dollaro escluso) oltre per_valuta volte il conto: se una sola passa il limite si riducono tutte le posizioni nella stessa misura."""
    m = np.abs(w @ GAMBE).max(); return w * (per_valuta / m) if per_valuta and m > per_valuta else w


# ---------------------------------------------------------------- fine del mese
def borsa_del_mese(g: pd.DatetimeIndex):
    """Borsa americana dalla fine del mese prima alla chiusura del giorno prima (nota alle 16:01 di Londra), e giorni di scambio che mancano alla fine del mese (-1 = primo giorno del mese nuovo)."""
    s = ar.indici()["USD"].dropna(); s = np.log(s[~s.index.duplicated()].sort_index()).reindex(g, method="ffill", limit=6); mese = g.to_period("M"); ult = s.groupby(mese).last().shift(1)
    tutti = pd.bdate_range(g[0], g[-1] + pd.offsets.MonthEnd(1)); tutti = tutti[~(((tutti.month == 12) & (tutti.day == 25)) | ((tutti.month == 1) & (tutti.day == 1)))]      # il calendario dei mesi si conosce prima
    manca = pd.Series(range(len(tutti)), index=tutti); fm = (manca.groupby(tutti.to_period("M")).transform("max") - manca).reindex(g).to_numpy()
    return s.shift(1).to_numpy() - ult.reindex(mese).to_numpy(), fm


def verso_dollaro() -> np.ndarray:
    """+1 se comprare la coppia vende dollari, -1 se li compra, 0 per gli incroci."""
    return np.array([1.0 if c.endswith("USD") else -1.0 if c.startswith("USD") else 0.0 for c in COPPIE])


# ---------------------------------------------------------------- conto
def calcola(r: dict, dati=None, mult: float = 1.0, mescola=None):
    ore = ORE; g, E, T, Z, CH = dati or leggi(ore, [SEGNALE[0], SEGNALE[1]]); n, k = len(g), len(COPPIE); cols = [COPPIE.index(c) for c in IMPARA]; anno = np.asarray(g.year)
    F = np.log(Z[SEGNALE[1]] / Z[SEGNALE[0]]); dopo = lambda x: np.vstack([x[1:], np.full((1, k), np.nan)]); v = ampiezza(np.log(Z[SEGNALE[1]])); y = np.log(dopo(E[MATTINA]) / E[DECISIONE]); y = np.where(np.abs(y) < .15, y, np.nan)
    if mescola is not None: F = (F / v)[mescola] * v
    pend = {a: pendenza(F, y, v, g, a, cols) for a in range(2016, ar.FINE.year + 1)}; C = covarianze(np.exp(y) - 1, r["notti"], r["stringi"]); alfa = {DECISIONE: F * np.array([pend.get(a, 0.0) for a in anno])[:, None], MATTINA: np.zeros((n, k)), MERIGGIO: np.zeros((n, k))}
    alfa = {m: np.nan_to_num(alfa[m]) if r["cambio"] and m in alfa else np.zeros((n, k)) for m in ore}; alfa_cambio = alfa[DECISIONE].copy()
    if r["mese"]:
        M, (borsa, fm) = r["mese"], borsa_del_mese(g); forza = np.nan_to_num(np.clip(borsa / M["soglia"], -M["massimo"], M["massimo"])); ieri = np.r_[0.0, forza[:-1]]; primo = np.r_[False, fm[:-1] == 0]; vd = verso_dollaro()
        for q, a_ in M["attesa"].items(): alfa[DECISIONE] += np.outer(np.where(fm == q, a_ * forza, 0), vd)
        fase = np.where(primo, -1, fm)
        for q, a_ in M["resto"].items(): alfa[MATTINA] += np.outer(np.where(fase == q, a_ * ieri, 0), vd)
    attiva = {m: np.ones(n, bool) for m in ore}; attiva[MERIGGIO] = np.r_[False, borsa_del_mese(g)[1][:-1] == 0] & bool(r["mese"]); riun = ar.riunioni(); attiva[PRIMA_BCE], attiva[PRIMA_FED] = np.zeros(n, bool), np.zeros(n, bool)
    for banca, ev in (r["eventi"] or {}).items():                                                 # prima di una riunione programmata: attesa la sera prima, al mattino e alle 16:01 del giorno stesso
        oggi = np.asarray(g.isin(pd.to_datetime(riun[riun.banca == banca].data))); vigilia = np.r_[oggi[1:], False]; verso = verso_dollaro() if banca == "FED" else GAMBE[:, VALUTE.index("EUR")]; fine = PRIMA_FED if banca == "FED" else PRIMA_BCE; attiva[fine] |= oggi
        alfa[DECISIONE] += np.outer(vigilia * ev["vigilia"] + oggi * ev["pomeriggio"], verso); alfa[MATTINA] += np.outer(oggi * ev["mattina"], verso)
        if banca == "FED": alfa[fine] += np.where(oggi[:, None], ev["resto_cambio"] * alfa_cambio, 0)
    sc0 = np.array([spese.scarto(c) for c in COPPIE]); D, SC = {}, {}
    for m in ore: t = istanti(g, m); f = forti(t); D[m] = mult * np.stack([spese.differenza(c, t, f) for c in COPPIE], 1); SC[m] = mult * sc0[None] * np.where(f, 3.0, 1.0)[:, None]
    g0 = g.where(g >= "2016-01-01", pd.Timestamp("2016-01-04")); NC, NV = (np.stack([spese.notte(c, g0, s) for c in COPPIE], 1) for s in (1, -1)); qd = {m: in_dollari(E[m]) for m in ore}; qs = in_dollari(CH)
    sera = istanti(g, 17 * 60, "America/New_York"); fino_sera = {m: np.asarray((sera - istanti(g, m)) / pd.Timedelta("1ns"), float) for m in ore}
    w = np.zeros(k); lordo, costi, notti, leva = (np.zeros(n) for _ in range(4)); slitta = np.zeros(n); op = []; prezzo = np.full(k, np.nan); unita = np.zeros(k); cinque = 5 * 60 * 10 ** 9; giro = np.zeros(n); W = np.zeros((n, k)); perc = np.zeros((n, k))
    for i in np.where(anno >= 2016)[0]:
        for m in ore:
            p, q_ = E[m][i], qd[m][i]; a = alfa[m][i]; fermo = not w.any()
            if not attiva[m][i] or (fermo and not a.any()): continue
            tardi = T[m][i] > cinque
            if not fermo:                                                                         # guadagno dall'ultimo prezzo contato a questo
                u = np.nan_to_num(np.where(w != 0, unita * (p - prezzo) * q_, 0)); lordo[i] += u.sum(); perc[i] += u
            prezzo = np.where(np.isfinite(p), p, prezzo); K = np.where(np.isfinite(p) & np.isfinite(q_) & (np.diag(C[i]) > 0))[0]; w1 = np.where(np.isfinite(p), 0.0, w)
            uscita = MATTINA; i1 = min(i + 1, n - 1); cl, cv = D[m][i] + SC[m][i] + SC[uscita][i1], D[uscita][i1] + SC[m][i] + SC[uscita][i1]
            cl, cv = cl * r["prudenza"], cv * r["prudenza"]
            if m == DECISIONE: cl, cv = cl - NC[i], cv - NV[i]
            if a.any(): w1[K] = quote(a[K], cl[K], cv[K], C[i][np.ix_(K, K)], r["avversione"], r["tetto"], w[K], ~tardi[K]); w1 = rientra(w1, r["per_valuta"])
            d = w1 - w; mossa = np.abs(d) > 1e-9; c_ = np.where(mossa, np.abs(d) * SC[m][i] + np.maximum(d, 0) * D[m][i], 0); costi[i] += c_.sum(); perc[i] -= c_; giro[i] += np.abs(d).sum(); chiude = mossa & (np.abs(w1) < np.abs(w)) & tardi; slitta[i] += chiude.sum()
            if chiude.any():                                                                      # chiusura arrivata dopo le 17:00 di New York: si pagano anche le notti in mezzo
                n_ = np.where(chiude, np.maximum(0, np.floor((T[m][i] - fino_sera[m][i]) / 86400e9) + 1), 0); x = np.where(w > 0, n_ * w * np.minimum(NC[i], 0), n_ * -w * np.minimum(NV[i], 0)); notti[i] += x.sum(); perc[i] += x
            for j in np.where(mossa)[0]: op.append((g[i].date(), f"{m // 60:02d}:{m % 60:02d}", COPPIE[j], round(d[j], 5), round(w1[j], 5), round(c_[j] * 1e4, 4), int(chiude[j])))
            riduce, cresce = (w1 * w > 0) & (np.abs(w1) <= np.abs(w)), (w1 * w > 0) & (np.abs(w1) > np.abs(w))     # unita della prima valuta per ogni dollaro del conto: il guadagno nasce nella seconda valuta
            with np.errstate(divide="ignore", invalid="ignore"): unita = np.where(np.abs(w1) <= 1e-9, 0.0, np.where(riduce, unita * w1 / w, np.where(cresce, unita + d / (p * q_), w1 / (p * q_))))
            w = np.where(np.abs(w1) > 1e-9, w1, 0.0); leva[i] = max(leva[i], np.abs(w).sum())
        if w.any():                                                                               # la sera: valore alle 16:55 di New York e interessi della notte
            u = np.nan_to_num(np.where(w != 0, unita * (CH[i] - prezzo) * qs[i], 0)); lordo[i] += u.sum(); ok = np.isfinite(CH[i]) & np.isfinite(qs[i]); prezzo = np.where(ok, CH[i], prezzo)
            x = np.where(w > 0, w * NC[i], -w * NV[i]); notti[i] += x.sum(); perc[i] += u + x
        W[i] = w
    s = pd.DataFrame({"netto": lordo - costi + notti, "lordo": lordo, "costi": costi, "notti": notti, "leva": leva, "mosso": giro, "slittate": slitta}, index=g); s = s[s.index >= "2016-01-01"]
    return s.reindex(ar.calendario()).fillna(0.0), op, pend, W[anno >= 2016], perc[anno >= 2016]


if __name__ == "__main__":
    N = int(sys.argv[1]); s, op, pend, W, perc = calcola(RICETTE[N]); s[["netto"]].rename_axis("giorno").to_csv(QUI / f"serie_ricetta_{N}.csv"); s.rename_axis("giorno").round(8).to_csv(QUI / f"dettaglio_ricetta_{N}.csv.gz")
    pd.DataFrame(op, columns="giorno ora_londra coppia variazione posizione costo_punti_base slittata".split()).to_csv(QUI / f"operazioni_ricetta_{N}.csv.gz", index=False)
    print(N, "pendenze", {a: round(b, 3) for a, b in pend.items()}, "giorni", len(s), "per anno %", {int(a): round(float(x) * 100, 1) for a, x in ((1 + s.netto).groupby(s.index.year).prod() - 1).items()})
