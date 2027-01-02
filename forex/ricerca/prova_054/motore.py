"""Prova 054: segnale, operazioni e spese. Le letture delle regole sono in forex/ricerca/prova_054/AMBIGUITA.md."""
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

QUI = Path(__file__).parent
NY = "America/New_York"
SEME = 54
VERSIONI = {"A": (1.0, 1, 9), "B": (2.0, 1, 9), "C": (1.0, 2, 16)}       # soglia, giorni di calendario dopo, ora di New York
GRUPPI = {"48": list(TUTTE), "28": PRINCIPALI + INCROCI, "20": [c for c in TUTTE if c not in PRINCIPALI + INCROCI]}
MIN = np.timedelta64(1, "m")
CAL = dati.calendario()
GIORNI_TUTTI = pd.bdate_range("2015-01-01", "2024-12-31")
GIORNI_TUTTI = GIORNI_TUTTI[~(((GIORNI_TUTTI.month == 12) & (GIORNI_TUTTI.day == 25)) | ((GIORNI_TUTTI.month == 1) & (GIORNI_TUTTI.day == 1)))]
FUSI = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


def utc(giorni, ore, minuti=0) -> np.ndarray:
    """Istanti in UTC (senza fuso) per l'ora di New York data."""
    t = pd.DatetimeIndex(giorni) + pd.Timedelta(hours=ore, minutes=minuti)
    return t.tz_localize(NY).tz_convert("UTC").tz_localize(None).as_unit("ns").values


@lru_cache(None)
def riunioni() -> np.ndarray:
    d = pd.read_csv(QUI.parent / "banche_centrali.csv")
    v = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(FUSI[r.banca]).tz_convert("UTC").tz_localize(None) for r in d.itertuples()]
    return np.sort(pd.DatetimeIndex(v).as_unit("ns").values)


def forti(istanti) -> np.ndarray:
    t = pd.DatetimeIndex(istanti); u = t.tz_localize("UTC"); v = np.zeros(len(t), bool)
    def vicino(fuso, h, m, quando=None):
        loc = u.tz_convert(fuso); d = np.abs(loc.hour * 60 + loc.minute + loc.second / 60 - (h * 60 + m)) <= 5
        d = np.asarray(d)
        return d if quando is None else d & np.asarray(quando(loc.tz_localize(None)))
    for h, m in ((8, 30), (10, 0), (14, 0)): v |= vicino(NY, h, m)
    v |= vicino("Europe/London", 7, 0, lambda x: x >= pd.Timestamp("2020-01-01"))
    v |= vicino("Europe/London", 9, 30, lambda x: x < pd.Timestamp("2020-01-01"))
    v |= vicino("Europe/London", 12, 0)
    v |= vicino("Europe/Berlin", 13, 45, lambda x: x < pd.Timestamp("2022-07-01"))
    v |= vicino("Europe/Berlin", 14, 15, lambda x: x >= pd.Timestamp("2022-07-01"))
    r = riunioni(); x = t.as_unit("ns").values; i = np.searchsorted(r, x - 5 * MIN)
    v |= (i < len(r)) & (r[np.minimum(i, len(r) - 1)] <= x + 5 * MIN)
    return v


def carica(coppia: str) -> dict:
    d = dati.minuti(coppia, range(2015, 2025))
    return {"t": d.index.as_unit("ns").values, "o": d["o"].to_numpy(), "c": d["c"].to_numpy()}


def ultimo_prima(m: dict, istanti: np.ndarray, eta: int = 30) -> np.ndarray:
    """Chiusura dell'ultimo minuto che comincia prima dell'istante, non più vecchio di `eta` minuti; NaN se manca."""
    i = np.searchsorted(m["t"], istanti) - 1; k = np.maximum(i, 0)
    ok = (i >= 0) & (m["t"][k] >= istanti - eta * MIN)
    return np.where(ok, m["c"][k], np.nan)


def segnali(m: dict) -> pd.DataFrame:
    """Una riga per venerdì di calendario(): P_ven, P_prima, sigma, z, minuto di entrata (-1 se manca)."""
    ven = CAL[CAL.dayofweek == 4]
    chiusure = pd.Series(ultimo_prima(m, utc(GIORNI_TUTTI, 16)), index=GIORNI_TUTTI)
    var = np.log(chiusure.dropna()).diff().reindex(GIORNI_TUTTI)
    sigma = var.rolling(60, min_periods=40).std() * np.sqrt(5)
    gio = GIORNI_TUTTI[np.searchsorted(GIORNI_TUTTI, ven) - 1]            # ultimo giorno di calendario prima del venerdì
    p_ven = ultimo_prima(m, utc(ven, 15))
    p_prima = ultimo_prima(m, utc(ven - pd.Timedelta(days=7), 16))
    p_prima = np.where(np.isnan(p_prima), ultimo_prima(m, utc(ven - pd.Timedelta(days=8), 16)), p_prima)
    s = sigma.reindex(gio).to_numpy()
    da = utc(ven, 15, 1); i = np.searchsorted(m["t"], da); k = np.minimum(i, len(m["t"]) - 1)
    ie = np.where((i < len(m["t"])) & (m["t"][k] <= da + 4 * MIN), k, -1)
    return pd.DataFrame({"p_ven": p_ven, "p_prima": p_prima, "sigma": s, "z": np.log(p_ven / p_prima) / s, "ie": ie}, index=ven)


def notti(entrata: pd.Timestamp, uscita: pd.Timestamp) -> pd.DatetimeIndex:
    """Giorni di calendario() le cui 17:00 di New York cadono fra entrata e uscita (ore di New York senza fuso)."""
    chiusure = CAL + pd.Timedelta(hours=17)
    return CAL[(chiusure > entrata) & (chiusure <= uscita)]


def operazioni(coppia: str, m: dict, versione: str, s: pd.DataFrame, cambio: pd.Series) -> pd.DataFrame:
    soglia, dopo, ora = VERSIONI[versione]
    s = s[(s["ie"] >= 0) & (s["z"].abs() >= soglia)]
    if s.empty: return pd.DataFrame()
    ven = s.index; giorno_u = CAL[np.searchsorted(CAL, ven) + dopo]
    ie = s["ie"].to_numpy(int); iu = np.searchsorted(m["t"], utc(giorno_u, ora))
    if iu.max() >= len(m["t"]): raise ValueError(f"{coppia}: manca il prezzo di uscita")
    lato = np.where(s["z"] >= soglia, -1, 1)
    te, tu = m["t"][ie], m["t"][iu]; pe, pu = m["o"][ie], m["o"][iu]
    comprato = lato > 0
    t_compra = np.where(comprato, te, tu); fc = forti(t_compra)
    d = spese.differenza(coppia, t_compra, fc)
    se = spese.scarto(coppia) * np.where(forti(te), 3.0, 1.0); su = spese.scarto(coppia) * np.where(forti(tu), 3.0, 1.0)

    def prezzi(kd, ks):
        """Prezzi effettivi di entrata e uscita con differenza moltiplicata kd e scarto moltiplicato ks."""
        ein = np.where(comprato, pe * (1 + kd * d) * (1 + ks * se), pe * (1 - ks * se))
        eout = np.where(comprato, pu * (1 - ks * su), pu * (1 + kd * d) * (1 + ks * su))
        return ein, eout

    def cambio_prima(t_ny):
        i = np.searchsorted(cambio.index.values, t_ny.normalize().values) - 1
        if i.min() < 0: raise ValueError(f"{coppia}: manca il cambio del giorno prima")
        return cambio.to_numpy()[i]

    ne = pd.DatetimeIndex(te).tz_localize("UTC").tz_convert(NY).tz_localize(None)
    nu = pd.DatetimeIndex(tu).tz_localize("UTC").tz_convert(NY).tz_localize(None)
    fxe, fxu = cambio_prima(ne), cambio_prima(nu)
    calcola = lambda ein, eout: np.array([float(dati.guadagno(coppia, a, b, l, x, y)) for a, b, l, x, y in zip(ein, eout, lato, fxe, fxu)])
    ein, eout = prezzi(1, 1)
    lordo = calcola(pe, pu); solo_diff = calcola(*prezzi(1, 0)); netto_prezzo = calcola(ein, eout); doppia = calcola(*prezzi(2, 1))
    ii, lira = [], []
    for a, b, l in zip(ne, nu, lato):
        g = notti(a, b); v = spese.notte(coppia, g, int(l)) if len(g) else np.array([])
        ii.append((g, v))
        extra = 0.20 / 360 if coppia in ("USDTRY", "EURTRY") and l > 0 else 0.0
        lira.append(extra)
    # venerdì sera, salto, resto (senza spese)
    v17 = utc(ven, 17); iv = np.searchsorted(m["t"], v17) - 1; dopo_v = np.minimum(iv + 1, len(m["t"]) - 1)
    pv = m["c"][iv]; prima_riapertura = np.where(m["t"][dopo_v] <= tu, m["o"][dopo_v], pu)
    sera = lato * (pv / pe - 1); salto = lato * (prima_riapertura / pv - 1); resto = lato * (pu / prima_riapertura - 1)
    return pd.DataFrame({
        "coppia": coppia, "venerdi": ven, "entrata": te, "uscita": tu, "lato": lato, "lordo": lordo,
        "differenza": lordo - solo_diff, "scarto": solo_diff - netto_prezzo, "netto_prezzo": netto_prezzo,
        "interessi": [float(v.sum()) for _, v in ii], "lira": [e * len(g) for (g, _), e in zip(ii, lira)],
        "prezzo_doppia": doppia, "sera": sera, "salto": salto, "resto": resto, "forte": forti(te) | forti(tu),
        "n_notti": [len(g) for g, _ in ii],
        # campi di lavoro, mai salvati (prezzi)
        "ein": ein, "fxe": fxe,
        "lista_notti": [(g.values, v) for g, v in ii],
    })
