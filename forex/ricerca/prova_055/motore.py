"""Prova 055, motore: segnale dai mesi e dalle parti del mese, ore con notizie forti, conto giorno per giorno."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_055")
FUORI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p055")
DIECI = "USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
CAL = dati.calendario()
CONTO = 10_000.0
COPPIE = sorted(TUTTE)
LIRA = {"USDTRY", "EURTRY"}


def valori():
    """v di ogni valuta per ogni giorno della banca centrale."""
    d = pd.read_csv(FUORI / "bce_fino_2024.csv", index_col=0, parse_dates=True)
    assert d.index[-1] <= pd.Timestamp("2024-12-31")
    d["EUR"] = 1.0
    v = -np.log(d)
    return v.sub(v[DIECI].mean(axis=1), axis=0)


def giorni_di_scambio():
    g = pd.bdate_range("1999-01-01", "2024-12-31")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def parti_del_mese():
    """Una riga per parte: mese assoluto (anno*12+mese-1), parte 1-4, ultimo giorno di scambio."""
    g = giorni_di_scambio(); righe = []
    for (a, m), x in pd.Series(g, index=g).groupby([g.year, g.month]):
        n = len(x)
        for p, (da, fin) in enumerate([(0, 5), (5, 10), (10, n - 5), (n - 5, n)], 1):
            righe.append((a * 12 + m - 1, p, x.iloc[fin - 1]))
    return pd.DataFrame(righe, columns=["mese", "parte", "fine"])


def _alle(v, date):
    """v all'ultimo cambio disponibile entro ogni data (NaN se la valuta non c'è ancora)."""
    return v.reindex(v.index.union(date)).sort_index().ffill().reindex(date)


def punteggi_mese():
    """{mese assoluto: punteggio per valuta}, versione A."""
    v = valori(); g = giorni_di_scambio()
    fine = pd.Series(g, index=g).groupby([g.year, g.month]).last()
    mesi = np.array([a * 12 + m - 1 for a, m in fine.index])
    x = _alle(v, pd.DatetimeIndex(fine.values)); x.index = mesi
    var = x.diff(); out = {}
    for M in range(2016 * 12, 2025 * 12):
        f = var.loc[(var.index >= M - 240) & (var.index <= M - 1)]
        stesso = f[f.index % 12 == M % 12]
        out[M] = (stesso.mean() - f.mean()).where(stesso.count() >= 5)
    return out


def punteggi_parte():
    """{(mese assoluto, parte): punteggio per valuta}, versione B."""
    v = valori(); t = parti_del_mese()
    x = _alle(v, pd.DatetimeIndex(t.fine)); x.index = pd.MultiIndex.from_frame(t[["mese", "parte"]])
    var = x.diff(); mese = var.index.get_level_values(0); parte = var.index.get_level_values(1); out = {}
    for M in range(2016 * 12, 2025 * 12):
        sel = (mese >= M - 120) & (mese <= M - 1); f = var[sel]
        for p in range(1, 5):
            stesso = f[f.index.get_level_values(1) == p]
            out[(M, p)] = (stesso.mean() - f.mean()).where(stesso.count() >= 60)
    return out


def differenza_coppie(s):
    return pd.Series({c: s.get(c[:3], np.nan) - s.get(c[3:], np.nan) for c in COPPIE})


def scelta(s, quante=16):
    """+1/-1 per le coppie con |D| più grande (a parità, ordine alfabetico: COPPIE è già ordinato), 0 le altre."""
    D = differenza_coppie(s)
    ordine = D.abs().dropna().sort_values(ascending=False, kind="stable").index[:quante]
    out = pd.Series(0.0, index=COPPIE); out[ordine] = np.sign(D[ordine])
    return out


def bersagli():
    """Per A, B, C: {indice del giorno di decisione: frazione del conto per coppia}. E i versi di ogni coppia da sola (A)."""
    pm, pp = punteggi_mese(), punteggi_parte(); parti = parti_del_mese()
    parti = parti[parti.mese >= 2016 * 12].reset_index(drop=True)
    decisioni = []                              # (indice del giorno, mese, parte)
    for i, r in parti.iterrows():
        k = 0 if i == 0 else CAL.get_loc(parti.fine[i - 1])
        decisioni.append((k, int(r.mese), int(r.parte)))
    A = {k: 0.2 * scelta(pm[M]) for k, M, p in decisioni if p == 1}
    B = {k: 0.2 * scelta(pp[(M, p)]) for k, M, p in decisioni}
    C = {k: 0.1 * scelta(pm[M]) + 0.1 * scelta(pp[(M, p)]) for k, M, p in decisioni}
    sole = {k: np.sign(differenza_coppie(pm[M])).fillna(0.0) for k, M, p in decisioni if p == 1}
    for T in (A, B, C, sole):
        T[len(CAL) - 1] = pd.Series(0.0, index=COPPIE)
    return {"A": A, "B": B, "C": C}, sole


def _banche():
    b = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    zona = {"BCE": "Europe/Berlin", "FED": "America/New_York", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
            "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
    assert set(b.banca) <= set(zona)
    return [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(zona[r.banca]).tz_convert("UTC").tz_localize(None) for r in b.itertuples()]


def _orari():
    g = pd.date_range("2016-01-01", "2024-12-31"); ev = []
    def a(date, ora, zona):
        t = (date + pd.Timedelta(ora)).tz_localize(zona).tz_convert("UTC").tz_localize(None); ev.extend(t)
    for ora in ("8h30min", "10h", "14h"):
        a(g, ora, "America/New_York")
    a(g[g >= "2020-01-01"], "7h", "Europe/London"); a(g[g < "2020-01-01"], "9h30min", "Europe/London"); a(g, "12h", "Europe/London")
    a(g[g < "2022-07-01"], "13h45min", "Europe/Berlin"); a(g[g >= "2022-07-01"], "14h15min", "Europe/Berlin")
    return ev


_EV = None


def forti(istanti):
    """Vero entro 5 minuti da un orario forte del README o da una decisione di banca centrale (istanti in ora di Greenwich)."""
    global _EV
    if _EV is None:
        _EV = np.sort(np.array(_orari() + _banche(), dtype="datetime64[ns]"))
    t = np.asarray(istanti, dtype="datetime64[ns]"); i = np.searchsorted(_EV, t)
    passo = np.timedelta64(5, "m")
    prima = np.abs(t - _EV[np.clip(i - 1, 0, len(_EV) - 1)]) <= passo
    dopo = np.abs(_EV[np.clip(i, 0, len(_EV) - 1)] - t) <= passo
    return prima | dopo


def carica():
    """Tabelle giorni × coppie: chiusure, prezzo ed esecuzione di ogni possibile decisione, cambio in dollari, spese e interessi."""
    n, P = len(CAL), len(COPPIE)
    d = {k: np.zeros((n, P)) for k in ("chiusura", "prezzo", "fx", "diff", "scarto", "nl", "ns", "ritardo")}
    d["ora"] = np.empty((n, P), "datetime64[ns]"); d["esec"] = np.zeros((n, P), int); d["forte"] = np.zeros((n, P), bool)
    usd = {q: dati.in_dollari(q).reindex(CAL).ffill().bfill() for q in sorted({c[3:] for c in COPPIE})}
    for j, c in enumerate(COPPIE):
        z = np.load(FUORI / f"giorni_{c}.npz")
        d["chiusura"][:, j] = pd.Series(z["chiusura"]).ffill().bfill().to_numpy()
        d["prezzo"][:, j] = z["prezzo"]; d["ora"][:, j] = z["ora"]; d["esec"][:, j] = z["esec"]; d["ritardo"][:, j] = z["ritardo"]
        u = usd[c[3:]].to_numpy(); d["fx"][:, j] = np.concatenate([u[:1], u[:-1]])
        f = forti(d["ora"][:, j]); d["forte"][:, j] = f
        d["diff"][:, j] = spese.differenza(c, pd.DatetimeIndex(d["ora"][:, j]), f)
        d["scarto"][:, j] = spese.scarto(c) * np.where(f, 3.0, 1.0)
        d["nl"][:, j] = spese.notte(c, CAL, 1); d["ns"][:, j] = spese.notte(c, CAL, -1)
    notti = np.where(CAL.dayofweek.to_numpy()[:, None] == np.array([3 if c in spese.GIOVEDI else 2 for c in COPPIE])[None, :], 3, 1)
    d["margine"] = np.array([max(spese.MARGINE.get(c[:3], spese.MARGINE_BASE), spese.MARGINE.get(c[3:], spese.MARGINE_BASE)) for c in COPPIE]) / 360 * notti
    d["lira"] = np.where(np.array([c in LIRA for c in COPPIE])[None, :], 0.20 / 360 * notti, 0.0)
    return d


def conto(T, d, colonne=None, doppia=1.0, lira=False, senza_spese=False):
    """Conto giorno per giorno. T: {giorno di decisione: frazioni}. Tutto in frazione del conto alla chiusura del giorno prima."""
    col = np.arange(len(COPPIE)) if colonne is None else np.asarray(colonne)
    n, P = len(CAL), len(col)
    ordini = [dict() for _ in range(P)]          # giorno di esecuzione -> (giorno di decisione, frazione)
    for k in sorted(T):
        val = T[k].to_numpy()[col]
        for p in range(P):
            ordini[p][int(d["esec"][k, col[p]])] = (k, val[p])
    per_giorno = {}
    for p in range(P):
        for e, x in ordini[p].items():
            per_giorno.setdefault(e, []).append((p, *x))
    C, Px, fx, nl, ns, marg, lr = (d[k][:, col] for k in ("chiusura", "prezzo", "fx", "nl", "ns", "margine", "lira"))
    voci = ("prezzo", "differenza", "scarto", "incassati", "pagati", "margine", "netto")
    out = {k: np.zeros((n, P)) for k in voci}
    q = np.zeros(P); E = CONTO; leva = np.zeros(n); netta = np.zeros((n, P)); posto = np.zeros((n, P)); qg = np.zeros((n, P)); qv = np.zeros((n, P))
    Eprima = np.zeros(n); log = []
    for e in range(n):
        Cp = C[e - 1] if e else C[0]
        guad = q * (C[e] - Cp) * fx[e]; dif = np.zeros(P); sca = np.zeros(P); qv[e] = q
        for p, k, frazione in per_giorno.get(e, []):
            j = col[p]; prezzo = Px[k, p]
            nuovo = frazione * E / (prezzo * fx[e, p])
            guad[p] = (q[p] * (prezzo - Cp[p]) + nuovo * (C[e, p] - prezzo)) * fx[e, p]
            delta = nuovo - q[p]; valore = abs(delta) * prezzo * fx[e, p]
            if delta > 0:
                dif[p] = doppia * d["diff"][k, j] * valore
            sca[p] = d["scarto"][k, j] * valore
            if valore > 0:
                log.append((e, k, p, delta * prezzo * fx[e, p] / E, frazione, (dif[p] + sca[p]) / E))
            q[p] = nuovo
        if e in per_giorno:
            leva[e] = sum(abs(q[p]) * Px[per_giorno[e][0][1], p] * fx[e, p] for p in range(P)) / E
        val = q * C[e] * fx[e]
        inte = np.where(q > 0, nl[e], np.where(q < 0, ns[e], 0.0)) * np.abs(val)
        if lira:
            inte = inte - np.where(q > 0, lr[e], 0.0) * np.abs(val)
        if senza_spese:
            dif = dif * 0; sca = sca * 0; inte = inte * 0
        netto = guad - dif - sca + inte
        for nome, x in (("prezzo", guad), ("differenza", -dif), ("scarto", -sca), ("incassati", np.maximum(inte, 0)), ("pagati", np.minimum(inte, 0)),
                        ("margine", -marg[e] * np.abs(val)), ("netto", netto)):
            out[nome][e] = x / E
        Eprima[e] = E; E = E + netto.sum(); netta[e] = val / E; qg[e] = q
        if E <= 0:
            raise RuntimeError(f"conto azzerato il {CAL[e].date()}")
    out.update(leva=leva, esposizione=netta, q=qg, q_prima=qv, E_prima=Eprima, log=log, ordini=per_giorno, col=col, doppia=doppia)
    return out
