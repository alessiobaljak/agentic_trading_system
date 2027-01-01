"""Motore della prova 007. Uso: python3 -m forex.ricerca.prova_007.calcola  (salva in dati/p007 e qui; non stampa esiti)."""
import pickle
from pathlib import Path
import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from forex.ricerca import dati, spese

QUI = Path(__file__).parent
DOVE = QUI.parent / "dati" / "p007"
VALUTE = ["USD", "EUR", "GBP", "JPY", "AUD", "SEK"]
COPPIA = {"EUR": "EURUSD", "GBP": "GBPUSD", "JPY": "USDJPY", "AUD": "AUDUSD", "SEK": "USDSEK"}
VERSIONI = {"A": (21, 63, 252), "B": (63,), "C": (252,)}
LEVA, TETTO, CAPITALE = 4.0, 5.0, 10000.0
NY = "America/New_York"


def griglia():
    g = pd.bdate_range("2015-01-01", "2024-12-31")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def rendimenti():
    return {v: pd.read_csv(DOVE / f"rend_{v}.csv", index_col=0, parse_dates=True)["rendimento"] for v in VALUTE}


def valore(s, giorno):
    x = s[:giorno]
    return x.iloc[-1] if len(x) and (giorno - x.index[-1]).days <= 7 else np.nan


def pesi(rend, lunedi, finestre):
    """Peso di ogni valuta non dollaro (somma dei valori assoluti = LEVA); le valute fuori hanno 0."""
    g = griglia()
    giovedi = lunedi - pd.Timedelta(days=int(lunedi.dayofweek) + 4)
    k = g.searchsorted(giovedi, side="right") - 1
    var = {}
    for v in VALUTE:
        t = valore(rend[v], giovedi)
        var[v] = [t - (valore(rend[v], g[k - n]) if k - n >= 0 else np.nan) for n in finestre]
    m = pd.DataFrame(var).dropna(axis=1)
    out = pd.Series(0.0, index=list(COPPIA))
    if m.shape[1] < 2:
        return out
    m = m.sub(m.mean(axis=1), axis=0)
    somma = m.abs().sum(axis=1).replace(0, np.nan)
    w = m.div(somma, axis=0).fillna(0).mean(axis=0)
    w = w.reindex(list(COPPIA)).fillna(0)
    return w / w.abs().sum() * LEVA if w.abs().sum() > 1e-12 else out


def lunedi_di_scambio():
    c = dati.calendario()
    return pd.DatetimeIndex(pd.Series(c, index=c).groupby(c.to_period("W-SUN")).first().to_numpy())


def giorni_forti(giorni):
    """Primo e terzo giorno lavorativo del mese, con o senza feste americane."""
    tutti = pd.bdate_range("2016-01-01", "2024-12-31")
    feste = USFederalHolidayCalendar().holidays("2016-01-01", "2024-12-31")
    forti = set()
    for g in (tutti, tutti[~tutti.isin(feste)], griglia()[griglia().year >= 2016]):
        s = pd.Series(g, index=g)
        for _, x in s.groupby([g.year, g.month]):
            forti.update([x.iloc[0], x.iloc[2]])
    return {d for d in giorni if d in forti}


def prezzi():
    """Apertura del primo minuto fra 10:00 e 10:14 di New York nei giorni di scambio, e chiusure giornaliere."""
    f = DOVE / "prezzi.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    L = lunedi_di_scambio()
    out = {}
    for v, c in COPPIA.items():
        m = dati.minuti(c)
        entrate = {}
        for d in L:
            a = (d + pd.Timedelta(hours=10)).tz_localize(NY).tz_convert("UTC").tz_localize(None)
            x = m.loc[a:a + pd.Timedelta(minutes=14)]
            if len(x):
                entrate[d] = (x.index[0], float(x["o"].iloc[0]))
        out[v] = {"entrate": entrate, "chiusure": dati.giorni(c)["c"]}
    f.write_bytes(pickle.dumps(out))
    return out


def corri(finestre, doppia=1.0):
    P, R = prezzi(), rendimenti()
    L = set(lunedi_di_scambio())
    giorni = pd.bdate_range("2016-01-04", "2024-12-31")
    conta = set(dati.calendario())
    forti = giorni_forti(L)
    inv = {v: COPPIA[v].startswith("USD") for v in COPPIA}
    notti = {(v, s): pd.Series(spese.notte(COPPIA[v], giorni, s), index=giorni) for v in COPPIA for s in (1, -1)}
    q_di = lambda v, p: 1 / p if inv[v] else p
    N = {v: 0.0 for v in COPPIA}
    q = {v: np.nan for v in COPPIA}
    E, E_prima = CAPITALE, CAPITALE
    voci = ("cambio", "differenza", "scarto", "incassati", "pagati")
    acc = {v: dict.fromkeys(voci, 0.0) for v in COPPIA}
    righe, ops, aperte, ordini = [], [], {}, []
    info = {"leva_max_apertura": 0.0, "leva_max_chiusura": 0.0, "saltati_prezzo": [], "valute_fuori": 0, "settimane": 0, "forti": 0, "scambiato": []}

    def aggiungi(v, voce, x):
        nonlocal E
        E += x
        acc[v][voce] += x
        if v in aperte:
            aperte[v][voce] += x

    def muovi(v, p):
        nuovo = q_di(v, p)
        if N[v]:
            aggiungi(v, "cambio", N[v] * (nuovo - q[v]))
        q[v] = nuovo

    def chiudi(v, quando):
        o = aperte.pop(v)
        base = o.pop("conto")
        o.update({k: o[k] / base for k in voci})
        o["netto"] = sum(o[k] for k in voci)
        o["uscita_utc"] = quando
        ops.append(o)

    def ordine(v, nuovo, quando, mult):
        """Porta la posizione a 'nuovo' (unità); spese sulla parte chiusa e su quella aperta."""
        vecchio = N[v]
        d = float(spese.differenza(COPPIA[v], [quando])[0]) * doppia
        s = spese.scarto(COPPIA[v])

        def paga(unita):
            val = abs(unita) * q[v]
            aggiungi(v, "differenza", -val * d / 2 * mult)
            aggiungi(v, "scarto", -val * s * mult)

        gira = vecchio and (nuovo == 0 or np.sign(nuovo) != np.sign(vecchio))
        if gira:
            paga(vecchio)
            chiudi(v, quando)
        if nuovo and v not in aperte:
            aperte[v] = {"coppia": COPPIA[v], "lato": int(np.sign(nuovo) * (-1 if inv[v] else 1)), "entrata_utc": quando, "conto": E, **dict.fromkeys(voci, 0.0)}
        paga(nuovo if gira else nuovo - vecchio)
        ordini.append({"coppia": COPPIA[v], "quando_utc": quando, "prima": vecchio, "dopo": nuovo, "q": q[v], "differenza": d, "scarto": s, "mult": mult})
        N[v] = nuovo

    for d in giorni:
        if d in L:
            info["settimane"] += 1
            fill = {v: P[v]["entrate"].get(d) for v in COPPIA}
            for v in COPPIA:
                if fill[v]:
                    muovi(v, fill[v][1])
            w = pesi(R, d, finestre)
            info["valute_fuori"] += int((w == 0).sum())
            mult = 3.0 if d in forti else 1.0
            info["forti"] += int(d in forti)
            liberi = [v for v in COPPIA if fill[v]]
            info["saltati_prezzo"] += [(str(d.date()), COPPIA[v]) for v in COPPIA if not fill[v]]
            E_ordine = E
            obiettivo = {v: w[v] * E_ordine / q[v] for v in liberi}
            fermo = sum(abs(N[v] * q[v]) for v in COPPIA if v not in liberi)
            voluto = sum(abs(obiettivo[v] * q[v]) for v in liberi)
            if voluto and fermo + voluto > TETTO * E_ordine:
                k = max(0.0, TETTO * E_ordine - fermo) / voluto
                obiettivo = {v: x * k for v, x in obiettivo.items()}
            info["scambiato"].append(sum(abs(obiettivo[v] - N[v]) * q[v] for v in liberi) / E_ordine)
            for v in liberi:
                ordine(v, float(obiettivo[v]), fill[v][0], mult)
            info["leva_max_apertura"] = max(info["leva_max_apertura"], sum(abs(N[v] * q[v]) for v in COPPIA) / E_ordine)
        for v in COPPIA:
            c = P[v]["chiusure"]
            if d in c.index:
                muovi(v, float(c[d]))
        for v in COPPIA:
            if N[v]:
                lato = int(np.sign(N[v]) * (-1 if inv[v] else 1))
                x = abs(N[v] * q[v]) * float(notti[(v, lato)][d])
                aggiungi(v, "incassati" if x > 0 else "pagati", x)
        info["leva_max_chiusura"] = max(info["leva_max_chiusura"], sum(abs(N[v] * q[v]) for v in COPPIA if N[v]) / E)
        if d == giorni[-1]:
            fine = (d + pd.Timedelta(hours=16, minutes=59)).tz_localize(NY).tz_convert("UTC").tz_localize(None)
            for v in COPPIA:
                if N[v]:
                    ordine(v, 0.0, fine, 1.0)
        if d in conta:
            r = {"giorno": d, "netto": E / E_prima - 1}
            for v in COPPIA:
                for k in voci:
                    r[f"{v}_{k}"] = acc[v][k] / E_prima
                    acc[v][k] = 0.0
                r[f"{v}_peso"] = N[v] * q[v] / E if N[v] else 0.0
            righe.append(r)
            E_prima = E
    info["capitale_finale"] = E
    return pd.DataFrame(righe).set_index("giorno"), pd.DataFrame(ops), pd.DataFrame(ordini), info


def salva_versione(nome, doppia=1.0):
    r = corri(VERSIONI[nome], doppia)
    coda = "" if doppia == 1 else "_doppia"
    (DOVE / f"esito_{nome}{coda}.pkl").write_bytes(pickle.dumps(r))
    return r


if __name__ == "__main__":
    salva_versione("A")
    print("versione A calcolata e salvata, esiti non stampati")
