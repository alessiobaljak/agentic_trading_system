"""Segnale e operazioni della prova 036 (REGOLE.md e AMBIGUITA.md). Solo 2016-2024."""
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from forex.ricerca import dati, spese
from forex.ricerca.coppie import INCROCI, PRINCIPALI
from forex.ricerca.prova_036 import volumi

NY = "America/New_York"
CAL = dati.calendario()
VENTOTTO = PRINCIPALI + INCROCI
VERSIONI = {"A": ((3, 10), (3, 10), 1), "B": ((3, 10), (15, 50), 0), "C": ((12, 10), (12, 10), 1)}   # ora di entrata, di uscita, giorni dopo
MIN = 60 * 10**9


def istante(giorno: pd.Timestamp, ora: int, minuto: int, zona: str = NY) -> int:
    """Nanosecondi di Greenwich di un'ora del posto."""
    return (giorno + pd.Timedelta(hours=ora, minutes=minuto)).tz_localize(zona).tz_convert("UTC").value


@lru_cache(None)
def serie(coppia: str):
    d = dati.minuti(coppia)
    return d.index.as_unit("ns").asi8, d["o"].to_numpy(), d["c"].to_numpy()


def diff(coppia: str, t: int) -> float:
    return float(spese.differenza(coppia, [pd.Timestamp(t)])[0])


def ultimo(coppia: str, t: int, minuti: int):
    """(istante, chiusura) dell'ultimo minuto che comincia in [t - minuti, t)."""
    i, _, c = serie(coppia)
    k = np.searchsorted(i, t) - 1
    return (int(i[k]), float(c[k])) if k >= 0 and i[k] >= t - minuti * MIN else None


def primo(coppia: str, t: int, entro: int | None = None):
    """(istante, apertura) del primo minuto da t in poi; con `entro` solo se comincia prima di t + entro minuti."""
    i, o, _ = serie(coppia)
    k = np.searchsorted(i, t)
    if k >= len(i) or (entro is not None and i[k] >= t + entro * MIN):
        return None
    return int(i[k]), float(o[k])


@lru_cache(None)
def mezzo(coppia: str, giorno: pd.Timestamp) -> float:
    p = ultimo(coppia, istante(giorno, 16, 0), 30)
    return np.nan if p is None else p[1] * (1 + diff(coppia, p[0]) / 2)


def movimento(coppia: str, n: int, valuta: bool) -> float:
    """Movimento del giorno CAL[n]; con valuta=True è quello della valuta contro dollaro."""
    prima, dopo = mezzo(coppia, CAL[n - 1]), mezzo(coppia, CAL[n])
    return prima / dopo - 1 if valuta and coppia.startswith("USD") else dopo / prima - 1


def coppia_di(valuta: str) -> str:
    return valuta + "USD" if valuta + "USD" in PRINCIPALI else "USD" + valuta


@lru_cache(None)
def volume_relativo() -> pd.DataFrame:
    return pd.DataFrame({v: volumi.relativo(v)["rel"] for v in volumi.VALUTE}).reindex(CAL)


def relativo_coppia(coppia: str, giorno: pd.Timestamp) -> float:
    riga = volume_relativo().loc[giorno]
    return float(np.mean([riga[v] for v in (coppia[:3], coppia[3:]) if v != "USD"]))      # NaN se una delle due non è valida


def pesi(mov: dict) -> dict:
    """Meno il resto dalla media del gruppo, somma dei valori assoluti 3."""
    if len(mov) < 2:
        return {}
    r = np.array(list(mov.values()))
    r = r - r.mean()
    s = np.abs(r).sum()
    return {k: float(-3 * x / s) for k, x in zip(mov, r) if x != 0} if s > 1e-12 else {}


def segnali_gruppo(n: int) -> dict:
    """Le sette principali: coppia -> peso con il verso della COPPIA."""
    riga = volume_relativo().loc[CAL[n]]
    mov = {v: movimento(coppia_di(v), n, True) for v in volumi.VALUTE if riga[v] < 1}
    w = pesi({v: m for v, m in mov.items() if np.isfinite(m)})
    return {coppia_di(v): (-x if coppia_di(v).startswith("USD") else x) for v, x in w.items()}


def segnali_ventotto(n: int) -> dict:
    mov = {c: movimento(c, n, False) for c in VENTOTTO if relativo_coppia(c, CAL[n]) < 1}
    return pesi({c: m for c, m in mov.items() if np.isfinite(m)})


def segnali_sole(n: int) -> dict:
    out = {}
    for c in VENTOTTO:
        if relativo_coppia(c, CAL[n]) < 1:
            m = movimento(c, n, False)
            if np.isfinite(m) and m != 0:
                out[c] = float(-np.sign(m))
    return out


@lru_cache(None)
def riunioni() -> np.ndarray:
    zone = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney", "SNB": "Europe/Zurich",
            "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo", "FED": NY}
    d = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    return np.sort([pd.Timestamp(f"{g} {o}").tz_localize(zone[b]).value for b, g, o in zip(d["banca"], d["data"], d["ora_locale"])])


@lru_cache(None)
def moltiplicatore(t: int) -> int:
    u = pd.Timestamp(t, tz="UTC")
    for zona, ore in ((NY, ((8, 30), (10, 0), (14, 0))), ("Europe/London", ((12, 0),) + (((7, 0),) if u.year >= 2020 else ((9, 30),))),
                      ("Europe/Berlin", ((13, 45),) if u < pd.Timestamp("2022-07-01", tz="UTC") else ((14, 15),))):
        loc = u.tz_convert(zona)
        m = loc.hour * 60 + loc.minute
        if any(0 <= m - (h * 60 + x) <= 5 for h, x in ore):
            return 3
    return 3 if (np.abs(riunioni() - t) <= 5 * MIN).any() else 1


@lru_cache(None)
def dollari(valuta: str) -> pd.Series:
    return dati.in_dollari(valuta)


def cambio(coppia: str, giorno: pd.Timestamp) -> float:
    """Dollari per unità della seconda valuta, il giorno prima."""
    v = coppia[3:]
    return 1.0 if v == "USD" else float(dollari(v).asof(giorno - pd.Timedelta(days=1)))


@lru_cache(None)
def operazione(coppia: str, lato: int, n: int, versione: str):
    """Segnale del giorno CAL[n]: entrata in CAL[n+1], uscita secondo la versione. None se non si fa."""
    (he, me), (hu, mu), dopo = VERSIONI[versione]
    if n + 1 + dopo >= len(CAL):
        return None
    d, e = CAL[n + 1], CAL[n + 1 + dopo]
    a = primo(coppia, istante(d, he, me), 5)
    if a is None:
        return None
    b = primo(coppia, istante(e, hu, mu))
    if b is None:                                                   # solo l'ultimo giorno dei dati
        i, _, c = serie(coppia)
        b = (int(i[-1]), float(c[-1]))
    (ta, pa), (tb, pb) = a, b
    fine = pd.Timestamp(tb, tz="UTC").tz_convert(NY).tz_localize(None)
    giorno_uscita = (fine + pd.Timedelta(hours=7)).normalize()
    notti = CAL[(CAL >= d) & (CAL < giorno_uscita)]
    ma, mb = moltiplicatore(ta), moltiplicatore(tb)
    compra, mc = (ta, ma) if lato > 0 else (tb, mb)
    dfz = diff(coppia, compra) * mc
    sa, sb = spese.scarto(coppia) * ma, spese.scarto(coppia) * mb
    ce, cu = cambio(coppia, d), cambio(coppia, giorno_uscita if giorno_uscita > d else e)

    def netto_prezzi(k: float):
        entrata = pa * (1 + k * dfz) * (1 + sa) if lato > 0 else pa * (1 - sa)
        uscita = pb * (1 - sb) if lato > 0 else pb * (1 + k * dfz) * (1 + sb)
        return float(dati.guadagno(coppia, entrata, uscita, lato, ce, cu)), entrata

    netto, entrata = netto_prezzi(1)
    doppia, _ = netto_prezzi(2)
    inter = spese.notte(coppia, notti, lato) if len(notti) else np.zeros(0)
    segni, fatto = [], 0.0                                          # valore alle 17:00 di ogni giorno passato
    somma = np.cumsum(inter)
    for j, g in enumerate(notti):
        p = ultimo(coppia, min(istante(g, 17, 0), tb), 24 * 60)
        prezzo = p[1] if p is not None and p[0] >= ta else None
        v = (float(dati.guadagno(coppia, entrata, prezzo, lato, ce, cu)) if prezzo is not None else fatto) + float(somma[j])
        segni.append((g, v - fatto))
        fatto = v
    totale = netto + float(inter.sum())
    segni.append((giorno_uscita if giorno_uscita in CAL else CAL[CAL.searchsorted(giorno_uscita)], totale - fatto))
    return {"coppia": coppia, "lato": lato, "segnale": CAL[n], "entrata": ta, "uscita": tb, "prezzo_entrata": pa, "prezzo_uscita": pb,
            "entrata_spese": entrata, "ce": ce, "cu": cu, "notti": len(notti), "interessi": float(inter.sum()),
            "lordo": float(dati.guadagno(coppia, pa, pb, lato, ce, cu)), "netto": totale, "netto_doppia": doppia + float(inter.sum()),
            "differenza": dfz, "scarto": sa + sb, "per_tre": int(ma == 3) + int(mb == 3), "segni": segni}
