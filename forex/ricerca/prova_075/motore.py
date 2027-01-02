"""Il conto giorno per giorno: posizioni fisse finché il lato non cambia, spese di forex/ricerca/spese.py, interessi alle 17:00 di New York."""
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.dati import calendario
from forex.ricerca.prova_075 import segnali as sg

BANCHE = Path("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
ZONE = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
LIRA = {"USDTRY", "EURTRY"}
CAL = calendario()
GIORNI = pd.bdate_range("2016-01-01", "2024-12-31")
CAPITALE = 10000.0


def _ore_fisse() -> np.ndarray:
    """Tutti gli istanti (Greenwich, nanosecondi) delle notizie forti: ore fisse del README e riunioni delle banche centrali."""
    g = pd.bdate_range("2016-01-01", "2024-12-31")
    out = []

    def metti(giorni, ore, minuti, zona):
        t = (giorni + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize(zona).tz_convert("UTC").tz_localize(None)
        out.append(t.as_unit("ns").asi8)

    for h, m in ((8, 30), (10, 0), (14, 0)):
        metti(g, h, m, "America/New_York")
    metti(g[g.year >= 2020], 7, 0, "Europe/London")
    metti(g[g.year < 2020], 9, 30, "Europe/London")
    metti(g, 12, 0, "Europe/London")
    metti(g[g < "2022-07-01"], 13, 45, "Europe/Berlin")
    metti(g[g >= "2022-07-01"], 14, 15, "Europe/Berlin")
    b = pd.read_csv(BANCHE)
    for banca, x in b.groupby("banca"):
        t = pd.DatetimeIndex(pd.to_datetime(x["data"] + " " + x["ora_locale"])).tz_localize(ZONE[banca]).tz_convert("UTC").tz_localize(None)
        out.append(t.as_unit("ns").asi8)
    return np.sort(np.concatenate(out))


FORTI = _ore_fisse()


def forte(ns: int) -> bool:
    i = np.searchsorted(FORTI, ns - 5 * 60 * 10**9, "left")
    return bool(i < len(FORTI) and FORTI[i] <= ns + 5 * 60 * 10**9)


class Dati:
    """Le serie preparate di tutte le coppie, sui giorni GIORNI."""

    def __init__(self):
        e = {c: sg.carica(c).reindex(GIORNI) for c in TUTTE}
        self.p = {c: e[c]["p"].to_numpy() for c in TUTTE}
        self.ora = {c: e[c]["ora"].to_numpy(np.int64) for c in TUTTE}
        self.c17 = {c: e[c]["c17"].ffill().to_numpy() for c in TUTTE}
        ultimo = {c: e[c]["ultimo"].ffill().to_numpy() for c in TUTTE}
        uno = np.ones(len(GIORNI))
        self.u805, self.u17 = {"USD": uno}, {"USD": uno}
        for q in {c[3:] for c in TUTTE} - {"USD"}:
            if q + "USD" in TUTTE:
                self.u805[q], self.u17[q] = ultimo[q + "USD"], self.c17[q + "USD"]
            else:
                self.u805[q], self.u17[q] = 1 / ultimo["USD" + q], 1 / self.c17["USD" + q]
        self.notte, self.margine, self.notti = {}, {}, {}
        for c in TUTTE:
            su, giu = spese.notte(c, GIORNI, 1), spese.notte(c, GIORNI, -1)
            self.notte[c] = {1: su, -1: giu}
            self.margine[c] = (su + giu) / 2
            self.notti[c] = np.where(GIORNI.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1)


def obiettivi_settimana(lati: pd.Series) -> np.ndarray:
    """lati: indice = venerdì del segnale. Per ogni giorno di GIORNI il lato voluto dalla decisione della settimana, e il numero della settimana."""
    ven = GIORNI - pd.to_timedelta(GIORNI.dayofweek + 3, unit="D")
    return lati.reindex(ven).fillna(0).to_numpy(int), ven.asi8


def obiettivi_giorno(e_lati: pd.Series):
    """Versione C: il segnale del giorno di scambio precedente."""
    tutti = pd.bdate_range("2015-01-01", "2024-12-31")
    v = e_lati.reindex(tutti).fillna(0).shift(1).reindex(GIORNI).fillna(0).to_numpy(int)
    return v, GIORNI.asi8


def simula(d: Dati, obiettivi: dict, peso: float, molt_diff: float = 1.0, lira_extra: float = 0.0, dettaglio: bool = False) -> dict:
    """obiettivi: coppia -> (lato voluto per giorno, chiave della decisione). La decisione si esegue una volta, al primo giorno con prezzo."""
    coppie = list(obiettivi)
    in_cal = GIORNI.isin(CAL)
    pos = {c: None for c in coppie}
    fatta = {c: None for c in coppie}
    E = CAPITALE
    voci = ("lordo", "differenza", "scarto", "tassi", "margine", "lira")
    giorno = dict.fromkeys(voci, 0.0)
    righe, ops, stati = [], [], []
    per_coppia = np.zeros((len(CAL), len(coppie)))
    netto_c = dict.fromkeys(coppie, 0.0)
    leva_apertura = leva_sera = 0.0
    n_forti = n_ordini = 0
    k = 0

    def chiudi(c, x, p, u, ns, fine=False):
        nonlocal n_forti, n_ordini
        s = pos[c]
        f = forte(ns)
        n_forti += f
        n_ordini += 1
        sc = spese.scarto(c) * (3 if f else 1)
        diff = molt_diff * spese.differenza(c, [pd.Timestamp(ns)], [f])[0] if s["lato"] < 0 else 0.0
        peff = p * (1 - sc) if s["lato"] > 0 else p * (1 + diff) * (1 + sc)
        q = s["n"] * u
        lordo = s["lato"] * q * (p - s["p"])
        netto = s["lato"] * q * (peff - s["peff"])
        costo_diff = s["diff_q"] * u + (q * p * diff if s["lato"] < 0 else 0.0)
        dl, dn = lordo - s["v_lordo"], netto - s["v_netto"]
        dd = (q * p * diff if s["lato"] < 0 else s["diff_q"] * u) - s["v_diff"]
        giorno["lordo"] += dl
        giorno["differenza"] -= dd
        giorno["scarto"] += dn - dl + dd
        netto_c[c] += dn
        V = s["valore"]
        ops.append({"coppia": c, "lato": s["lato"], "entrata_utc": pd.Timestamp(s["ns"]), "uscita_utc": pd.Timestamp(ns), "lordo": lordo / V,
                    "differenza": -costo_diff / V, "scarto": (netto - lordo + costo_diff) / V, "tassi": s["tassi"] / V, "margine": s["margine"] / V,
                    "lira": s["lira"] / V, "netto": (netto + s["tassi"] + s["margine"] + s["lira"]) / V, "chiusa_a_fine_2024": fine})
        pos[c] = None
        return netto

    def apri(c, lato, p, u, ns):
        nonlocal n_forti, n_ordini
        f = forte(ns)
        n_forti += f
        n_ordini += 1
        sc = spese.scarto(c) * (3 if f else 1)
        diff = molt_diff * spese.differenza(c, [pd.Timestamp(ns)], [f])[0] if lato > 0 else 0.0
        n = peso * E / (p * u)
        peff = p * (1 + diff) * (1 + sc) if lato > 0 else p * (1 - sc)
        pos[c] = {"lato": lato, "n": n, "p": p, "peff": peff, "ns": ns, "valore": peso * E, "diff_q": n * p * diff, "v_lordo": 0.0, "v_netto": 0.0,
                  "v_diff": 0.0, "tassi": 0.0, "margine": 0.0, "lira": 0.0}

    for i, g in enumerate(GIORNI):
        prima = {}
        if dettaglio:
            for c in coppie:
                s = pos[c]
                prima[c] = None if s is None else (s["lato"] * s["n"], s["peff"], s["v_netto"])
        eseguite = {}
        for c in coppie:
            lati, chiavi = obiettivi[c]
            if fatta[c] == chiavi[i] or np.isnan(d.p[c][i]):
                continue
            fatta[c] = chiavi[i]
            voluto = int(lati[i])
            attuale = 0 if pos[c] is None else pos[c]["lato"]
            if voluto == attuale:
                continue
            p, u, ns = d.p[c][i], d.u805[c[3:]][i], int(d.ora[c][i])
            realizzato = chiudi(c, i, p, u, ns) if attuale else 0.0
            if voluto:
                apri(c, voluto, p, u, ns)
            eseguite[c] = (ns, realizzato)
        if eseguite:
            lordo_v = sum(s["n"] * d.p[c][i] * d.u805[c[3:]][i] if not np.isnan(d.p[c][i]) else s["n"] * d.c17[c][i - 1] * d.u17[c[3:]][i - 1]
                          for c, s in pos.items() if s is not None)
            leva_apertura = max(leva_apertura, lordo_v / E)
        if dettaglio:
            for c in coppie:
                dopo = None if pos[c] is None else (pos[c]["lato"] * pos[c]["n"], pos[c]["peff"])
                if prima[c] is not None or c in eseguite:
                    stati.append((i, c, prima[c], eseguite.get(c), dopo, E))
        if not in_cal[i]:
            continue
        valore_tot = 0.0
        for c in coppie:
            s = pos[c]
            if s is None:
                continue
            p, u = d.c17[c][i], d.u17[c[3:]][i]
            q = s["n"] * u
            lordo = s["lato"] * q * (p - s["p"])
            netto = s["lato"] * q * (p - s["peff"])
            vdiff = s["diff_q"] * u
            dl, dn, dd = lordo - s["v_lordo"], netto - s["v_netto"], vdiff - s["v_diff"]
            s["v_lordo"], s["v_netto"], s["v_diff"] = lordo, netto, vdiff
            val = q * p
            valore_tot += val
            tot = d.notte[c][s["lato"]][i] * val
            marg = d.margine[c][i] * val
            extra = -lira_extra / 360 * d.notti[c][i] * val if c in LIRA and s["lato"] > 0 else 0.0
            s["tassi"] += tot - marg
            s["margine"] += marg
            s["lira"] += extra
            giorno["lordo"] += dl
            giorno["differenza"] -= dd
            giorno["scarto"] += dn - dl + dd
            giorno["tassi"] += tot - marg
            giorno["margine"] += marg
            giorno["lira"] += extra
            netto_c[c] += dn + tot + extra
        leva_sera = max(leva_sera, valore_tot / E)
        if k == len(CAL) - 1:
            for c in coppie:
                s = pos[c]
                if s is None:
                    continue
                p, u = d.c17[c][i], d.u17[c[3:]][i]
                ns = int((g + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").value) - 60 * 10**9
                vn = s["v_netto"]
                netto_c[c] += chiudi(c, i, p, u, ns, fine=True) - vn
        tot = sum(giorno.values())
        righe.append({v: giorno[v] / E for v in voci} | {"netto": tot / E})
        per_coppia[k] = [netto_c[c] / E for c in coppie]
        E += tot
        giorno = dict.fromkeys(voci, 0.0)
        netto_c = dict.fromkeys(coppie, 0.0)
        k += 1
    serie = pd.DataFrame(righe, index=CAL)
    return {"serie": serie, "coppie": pd.DataFrame(per_coppia, index=CAL, columns=coppie), "operazioni": pd.DataFrame(ops), "stati": stati,
            "leva_apertura": leva_apertura, "leva_sera": leva_sera, "forti": n_forti, "ordini": n_ordini, "finale": E}
