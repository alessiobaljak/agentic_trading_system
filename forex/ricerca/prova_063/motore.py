"""Prova 63: prezzi nei soli momenti che servono, schema mensile delle posizioni e conto in dollari.

Il prezzo di HistData è di vendita: chi compra paga p*(1+differenza+scarto), chi vende riceve p*(1-scarto)."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p063"
NY = "America/New_York"
E0 = 10_000.0
MINUTO = 60_000_000          # microsecondi
A = "EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD USDSEK USDNOK".split()
B = A + "USDSGD USDZAR USDMXN USDPLN USDHUF USDCZK USDTRY".split()
C = spese.PRINCIPALI + spese.INCROCI
LIRA = ("USDTRY", "EURTRY")


def us(indice) -> np.ndarray:
    """Istanti di Greenwich senza fuso -> microsecondi interi."""
    return pd.DatetimeIndex(indice).as_unit("us").asi8


def ora_locale(giorni, ora: str, fuso: str) -> pd.DatetimeIndex:
    t = pd.DatetimeIndex([f"{g.date()} {ora}" for g in giorni])
    return t.tz_localize(fuso).tz_convert("UTC").tz_localize(None).as_unit("us")


def punti(coppia: str, cal: pd.DatetimeIndex) -> dict:
    d = dati.minuti(coppia, sorted(set(cal.year)))
    t, o, c = us(d.index), d["o"].to_numpy(), d["c"].to_numpy()
    inizio, sera = us(ora_locale(cal, "10:30", NY)), us(ora_locale(cal, "17:00", NY))
    i = np.searchsorted(t, inizio)
    c_e = i < len(t)
    trovato = c_e & (t[np.minimum(i, len(t) - 1)] < sera)
    prima = np.maximum(i - 1, 0)
    return {"trovato": trovato, "quando": np.where(trovato, t[np.minimum(i, len(t) - 1)], inizio),
            "p": np.where(trovato, o[np.minimum(i, len(t) - 1)], c[prima]),
            "sera": c[np.maximum(np.searchsorted(t, sera) - 1, 0)], "t_sera": sera}


def tutti_i_punti(cal: pd.DatetimeIndex, nome: str) -> dict:
    f = DATI / f"punti_{nome}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    r = {c: punti(c, cal) for c in TUTTE}
    DATI.mkdir(parents=True, exist_ok=True)
    pd.to_pickle(r, f)
    return r


def coppia_in_dollari(valuta: str):
    """(coppia che dà il cambio, se va rovesciata)."""
    if valuta == "USD":
        return None, False
    return (valuta + "USD", False) if valuta + "USD" in TUTTE else ("USD" + valuta, True)


def cambio(P: dict, valuta: str, chiave: str, k: int) -> float:
    c, rovescio = coppia_in_dollari(valuta)
    if c is None:
        return 1.0
    v = float(P[c][chiave][k])
    return 1 / v if rovescio else v


_decisioni = None


def forte(quando_us: int) -> bool:
    """Entro 5 minuti da un'ora fissa della scheda o da una decisione di banca centrale."""
    global _decisioni
    t = pd.Timestamp(quando_us, unit="us", tz="UTC")
    if _decisioni is None:
        b = pd.read_csv(QUI.parent / "banche_centrali.csv")
        fusi = {"BCE": "Europe/Berlin", "FED": NY, "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
                "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
        _decisioni = us(pd.DatetimeIndex([pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(fusi[r.banca]).tz_convert("UTC").tz_localize(None)
                                          for r in b.itertuples()]))
    if np.any(np.abs(_decisioni - quando_us) <= 5 * MINUTO):
        return True
    ore = [(NY, 8, 30), (NY, 10, 0), (NY, 14, 0), ("Europe/London", 12, 0),
           ("Europe/London", 7, 0) if t.year >= 2020 else ("Europe/London", 9, 30),
           ("Europe/Berlin", 13, 45) if t < pd.Timestamp("2022-07-01", tz="UTC") else ("Europe/Berlin", 14, 15)]
    for fuso, h, m in ore:
        x = t.tz_convert(fuso)
        if abs((x.hour - h) * 60 + x.minute - m) <= 5:
            return True
    return False


def parti_notte(coppia: str, cal: pd.DatetimeIndex, lato: int) -> tuple:
    """Differenza fra i tassi e margine, separati; la loro somma deve essere spese.notte."""
    tot = spese.notte(coppia, cal, lato)
    t = spese.tassi().reindex(cal, method="ffill")
    m = max(spese.MARGINE.get(coppia[:3], spese.MARGINE_BASE), spese.MARGINE.get(coppia[3:], spese.MARGINE_BASE))
    notti = np.where(cal.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
    diff = lato * (t[coppia[:3]] - t[coppia[3:]]).to_numpy() / 360 * notti
    marg = -m / 360 * notti
    assert np.allclose(diff + marg, tot)
    return diff, marg, notti


def conto(schema: dict, universo: list, P: dict, cal: pd.DatetimeIndex, interessi=True, doppia=1.0, lira=0.0, chiusura=True) -> dict:
    """schema[mese di scambio] = {coppia: (lato, quota del conto)}; quello che non c'è va a zero."""
    nc, ng = len(universo), len(cal)
    mesi = cal.to_period("M")
    primo = np.r_[True, mesi[1:] != mesi[:-1]]
    n, medio, fatto, inter = np.zeros(nc), np.zeros(nc), np.zeros(nc), np.zeros(nc)
    voci = "netto lordo differenza scarto incassati pagati tassi_inc tassi_pag margine lira".split()
    V = {v: np.zeros((ng, nc)) for v in voci}
    E = np.zeros(ng)
    prec_prezzo, prec = np.zeros(nc), E0
    attesa, ordini, eventi = {}, [], [[] for _ in range(nc)]
    leva_apertura, leva_sera = 0.0, 0.0
    notti = {(j, s): parti_notte(c, cal, s) for j, c in enumerate(universo) for s in (1, -1)} if interessi else {}

    def valore(j, p, fx):
        return fatto[j] + n[j] * (p - medio[j]) * fx

    for k, g in enumerate(cal):
        ultimo = chiusura and k == ng - 1
        if primo[k]:
            piano = {} if ultimo else schema.get(mesi[k], {})
            attesa = {c: piano.get(c, (0, 0.0)) for c in universo}
        if ultimo:
            attesa = {c: (0, 0.0) for c in universo}
        if attesa:
            e1030 = E0 + sum(valore(j, P[c]["p"][k], cambio(P, c[3:], "p", k)) + inter[j] for j, c in enumerate(universo))
            for j, c in enumerate(universo):
                if c not in attesa or not P[c]["trovato"][k]:
                    continue
                lato, quota = attesa.pop(c)
                p, fx, quando = float(P[c]["p"][k]), cambio(P, c[3:], "p", k), int(P[c]["quando"][k])
                nuovo = lato * quota * e1030 / (p * fx)
                delta = nuovo - n[j]
                if delta == 0:
                    continue
                f = forte(quando)
                istante = pd.Timestamp(quando, unit="us")
                s = spese.scarto(c) * (3 if f else 1)
                d = float(spese.differenza(c, [istante], [f])[0]) * doppia if delta > 0 else 0.0
                px = p * (1 + d + s) if delta > 0 else p * (1 - s)
                realizzato = 0.0
                if n[j] == 0 or np.sign(delta) == np.sign(n[j]):
                    medio[j] = (abs(n[j]) * medio[j] + abs(delta) * px) / (abs(n[j]) + abs(delta))
                else:
                    chiuso = min(abs(delta), abs(n[j]))
                    realizzato = chiuso * np.sign(n[j]) * (px - medio[j]) * fx
                    fatto[j] += realizzato
                    if abs(delta) > abs(n[j]):
                        medio[j] = px
                n[j] = nuovo
                base = abs(delta) * p * fx
                V["differenza"][k, j] -= base * d
                V["scarto"][k, j] -= base * s
                ordini.append((g, istante, c, delta * p * fx / e1030, realizzato / e1030, base * d / e1030, base * s / e1030, int(f)))
                eventi[j].append((quando, n[j], medio[j], fatto[j]))
            if all(P[c]["trovato"][k] for c in universo):
                leva_apertura = max(leva_apertura, sum(abs(n[j]) * P[c]["p"][k] * cambio(P, c[3:], "p", k) for j, c in enumerate(universo)) / e1030)
        esposto = 0.0
        tot = 0.0
        for j, c in enumerate(universo):
            fx = cambio(P, c[3:], "sera", k)
            p = float(P[c]["sera"][k])
            oggi = 0.0
            if n[j] != 0 and interessi:
                lato = int(np.sign(n[j]))
                v = abs(n[j]) * p * fx
                diff, marg, _ = notti[(j, lato)]
                V["tassi_inc"][k, j] = max(diff[k] * v, 0)
                V["tassi_pag"][k, j] = min(diff[k] * v, 0)
                V["margine"][k, j] = marg[k] * v
                extra = -lira / 360 * notti[(j, lato)][2][k] * v if lira and c in LIRA and lato == 1 else 0.0
                V["lira"][k, j] = extra
                netto_notte = (diff[k] + marg[k]) * v
                V["incassati"][k, j] = max(netto_notte, 0)
                V["pagati"][k, j] = min(netto_notte, 0)
                oggi = netto_notte + extra
                inter[j] += oggi
            prezzo = valore(j, p, fx)
            dp = prezzo - prec_prezzo[j]
            prec_prezzo[j] = prezzo
            V["netto"][k, j] = dp + oggi
            V["lordo"][k, j] = dp - V["differenza"][k, j] - V["scarto"][k, j]
            tot += prezzo + inter[j]
            esposto += abs(n[j]) * p * fx
        E[k] = E0 + tot
        leva_sera = max(leva_sera, esposto / E[k])
        for v in voci:
            V[v][k] /= prec
        prec = E[k]
    serie = pd.Series(E, index=cal)
    netto = serie / serie.shift(1, fill_value=E0) - 1
    assert np.allclose(V["netto"].sum(axis=1), netto.to_numpy(), atol=1e-10)
    return {"netto": netto, "voci": {v: pd.DataFrame(V[v], index=cal, columns=universo) for v in voci}, "ordini": ordini, "eventi": eventi,
            "leva_apertura": float(leva_apertura), "leva_sera": float(leva_sera), "saltate": len(attesa), "universo": universo,
            "interessi_cumulati": (V, E), "E": serie}


def dentro_il_giorno(r: dict, P: dict, cal: pd.DatetimeIndex) -> pd.Series:
    """Perdita peggiore di ogni giorno, minuto per minuto sui prezzi di chiusura, contro il conto della sera prima."""
    universo = r["universo"]
    inizio = us([cal[0] - pd.Timedelta(days=1)])[0]
    fine = us([cal[-1] + pd.Timedelta(days=1)])[0]
    griglia = np.arange(inizio, fine, MINUTO)
    totale = np.full(len(griglia), E0, dtype=float)
    anni = sorted(set(cal.year))
    prezzi = {}

    def serie(c):
        d = dati.minuti(c, anni)
        t, v = us(d.index), d["c"].to_numpy()
        i = np.maximum(np.searchsorted(t, griglia, side="right") - 1, 0)
        return v[i]

    E = r["E"]
    V, _ = r["interessi_cumulati"]
    prec = E.shift(1, fill_value=E0).to_numpy()
    sera = us(ora_locale(cal, "17:00", NY))
    # interessi già maturati (in dollari): noti dalla sera in cui maturano
    notte_usd = ((V["tassi_inc"] + V["tassi_pag"] + V["margine"] + V["lira"]) * prec[:, None]).sum(axis=1)
    cumulati = np.r_[0.0, np.cumsum(notte_usd)]
    totale += cumulati[np.searchsorted(sera, griglia, side="right")]
    for j, c in enumerate(universo):
        ev = r["eventi"][j]
        if not ev:
            continue
        te = np.array([e[0] for e in ev])
        stato = np.array([[0.0, 0.0, 0.0]] + [list(e[1:]) for e in ev])
        i = np.searchsorted(te, griglia, side="right")
        n, medio, fatto = stato[i, 0], stato[i, 1], stato[i, 2]
        q, rovescio = coppia_in_dollari(c[3:])
        if q is None:
            fx = 1.0
        else:
            if q not in prezzi:
                prezzi[q] = serie(q)
            fx = 1 / prezzi[q] if rovescio else prezzi[q]
        p = prezzi[c] if c in prezzi else serie(c)
        totale += fatto + n * (p - medio) * fx
        del p, fx, n, medio, fatto, i
    # giorno di scambio di ogni minuto: dalle 17:00 alle 17:00 di New York
    giorno = np.searchsorted(sera, griglia, side="right")
    r_min = np.full(len(cal), 0.0)
    limiti = np.searchsorted(giorno, np.arange(len(cal) + 1))
    for k in range(len(cal)):
        a, b = limiti[k], limiti[k + 1]
        if b > a:
            r_min[k] = min(0.0, totale[a:b].min() / prec[k] - 1)
    return pd.Series(r_min, index=cal)
