"""Prova 076: il motore. Una coppia alla volta per leggere i minuti; il conto si fa poi sui soli istanti che servono."""
import gc
import sys
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_076.comune import QUI, segnali, istante

GRUPPO = ("EURCHF", "USDCHF")
SINGOLE = ("EURCHF", "USDCHF", "GBPCHF", "AUDCHF", "CADCHF", "NZDCHF", "CHFJPY")
LATO = {c: (1 if c == "CHFJPY" else -1) for c in SINGOLE}          # verso che compra il franco
CAL = dati.calendario()
TAGLI = (CAL + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
MARTEDI = pd.date_range("2016-01-05", "2024-12-31", freq="7D")

# ---------------- ore con la spesa per 3 ----------------
def _ore_forti() -> np.ndarray:
    g = pd.bdate_range("2016-01-01", "2024-12-31"); pezzi = []
    def ore(giorni, hh, mm, zona):
        return (giorni + pd.Timedelta(hours=hh, minutes=mm)).tz_localize(zona).tz_convert("UTC").tz_localize(None)
    for hh, mm in ((8, 30), (10, 0), (14, 0)): pezzi.append(ore(g, hh, mm, "America/New_York"))
    pezzi += [ore(g[g.year >= 2020], 7, 0, "Europe/London"), ore(g[g.year < 2020], 9, 30, "Europe/London"), ore(g, 12, 0, "Europe/London")]
    pezzi += [ore(g[g < "2022-07-01"], 13, 45, "Europe/Berlin"), ore(g[g >= "2022-07-01"], 14, 15, "Europe/Berlin")]
    z = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo",
         "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
    b = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    b = b[b["data"] <= "2024-12-31"]
    sconosciute = set(b["banca"]) - set(z)
    if sconosciute: raise ValueError(f"banche senza fuso: {sconosciute}")
    pezzi.append(pd.DatetimeIndex([pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(z[r.banca]).tz_convert("UTC").tz_localize(None) for r in b.itertuples()]))
    return np.sort(np.concatenate([p.as_unit("ns").asi8 for p in pezzi]))


FORTI = _ore_forti()


def forte(t: pd.Timestamp) -> bool:
    x = t.as_unit("ns").value; i = np.searchsorted(FORTI, x - 300 * 10**9)
    return bool(i < len(FORTI) and FORTI[i] <= x + 300 * 10**9)

# ---------------- prezzi ----------------
_memoria = {}


def prezzi(coppia: str) -> dict:
    """Minuti di una coppia in vettori compatti (ns, apertura, massimo, minimo, chiusura) e chiusura delle 17 di New York."""
    if coppia not in _memoria:
        d = dati.minuti(coppia)
        p = {"t": d.index.as_unit("ns").asi8.copy(), **{k: d[k].to_numpy(float).copy() for k in "ohlc"}}
        del d; gc.collect()
        i = np.searchsorted(p["t"], TAGLI.as_unit("ns").asi8, side="left") - 1
        p["sera"] = np.where(i >= 0, p["c"][np.maximum(i, 0)], p["o"][0])
        _memoria[coppia] = p
    return _memoria[coppia]


def a_istante(coppia: str, t: pd.Timestamp) -> float:
    """Il prezzo che si conosce all'istante t: l'apertura del minuto t se c'è, altrimenti l'ultima chiusura prima."""
    p = prezzi(coppia); x = t.as_unit("ns").value; i = np.searchsorted(p["t"], x, side="left")
    if i < len(p["t"]) and p["t"][i] == x: return float(p["o"][i])
    return float(p["c"][max(i - 1, 0)])


def dollari(coppia: str, t: pd.Timestamp) -> float:
    """Dollari per un'unità della seconda valuta della coppia all'istante t."""
    return 1 / a_istante("USD" + coppia[3:], t)


def dollari_sera(coppia: str) -> np.ndarray:
    return 1 / prezzi("USD" + coppia[3:])["sera"]

# ---------------- operazioni ----------------
def calendario_operazioni(coppia: str, accesi: set) -> list:
    """accesi = venerdì con segnale. Rende (istante d'entrata, prezzo, istante d'uscita, prezzo)."""
    p = prezzi(coppia); out = []; aperta = None
    for m in MARTEDI:
        t = istante(m); i = np.searchsorted(p["t"], t.as_unit("ns").value); acceso = (m - pd.Timedelta(days=4)) in accesi
        if acceso and aperta is None:
            if i < len(p["t"]) and p["t"][i] <= t.as_unit("ns").value + 300 * 10**9: aperta = (pd.Timestamp(p["t"][i]), float(p["o"][i]))
        elif not acceso and aperta is not None and i < len(p["t"]):
            out.append((*aperta, pd.Timestamp(p["t"][i]), float(p["o"][i]))); aperta = None
    if aperta is not None:      # ultimo prezzo prima delle 17 di New York del 31/12/2024
        k = np.searchsorted(p["t"], TAGLI[-1].as_unit("ns").value) - 1; out.append((*aperta, pd.Timestamp(p["t"][k]), float(p["c"][k])))
    return out


def giro(coppia: str, te, be, tu, bu, doppia: float = 1.0) -> dict:
    """Prezzi eseguiti e spese di un'operazione; tutto in frazione del valore in dollari all'entrata."""
    lato = LATO[coppia]; fe, fu = forte(te), forte(tu); s = spese.scarto(coppia)
    compra = te if lato > 0 else tu; fc = fe if lato > 0 else fu
    d = float(spese.differenza(coppia, [compra], [fc])[0]) * doppia
    se, su = s * (3 if fe else 1), s * (3 if fu else 1)
    if lato > 0: senza = (be * (1 + d), bu); pe, pu = be * (1 + d) * (1 + se), bu * (1 - su)
    else: senza = (be, bu * (1 + d)); pe, pu = be * (1 - se), bu * (1 + d) * (1 + su)
    ce, cu = dollari(coppia, te), dollari(coppia, tu); k = cu / ce
    lordo = lato * (bu / be - 1) * k; con_diff = lato * (senza[1] / senza[0] - 1) * k; prezzi_netti = lato * (pu / pe - 1) * k
    a, b = np.searchsorted(TAGLI.as_unit("ns").asi8, [te.as_unit("ns").value, tu.as_unit("ns").value], side="right")
    giorni = CAL[a:b]
    if len(giorni):
        tot = spese.notte(coppia, giorni, lato)
        quante = np.where(giorni.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
        margine = -max(spese.MARGINE.get(coppia[:3], spese.MARGINE_BASE), spese.MARGINE.get(coppia[3:], spese.MARGINE_BASE)) / 360 * quante
    else: tot = margine = np.zeros(0)
    return {"coppia": coppia, "lato": lato, "entrata": te, "uscita": tu, "pe": pe, "ce": ce, "lordo": lordo, "differenza": con_diff - lordo,
            "scarto": prezzi_netti - con_diff, "tassi": float((tot - margine).sum()), "margine": float(margine.sum()), "prezzi_netti": prezzi_netti,
            "netto": prezzi_netti + float(tot.sum()), "giorni": np.arange(a, b), "notti": tot, "forte_entrata": fe, "forte_uscita": fu}


def operazioni(coppie, accesi, doppia=1.0) -> list:
    out = []
    for c in coppie: out += [giro(c, *x, doppia=doppia) for x in calendario_operazioni(c, accesi)]
    return sorted(out, key=lambda o: (o["entrata"], o["coppia"]))

# ---------------- il conto ----------------
def conto(ops: list, quota: float) -> dict:
    """Conto composto che parte da 1. Quota decisa sul conto al momento dell'apertura; sera = 17:00 di New York."""
    coppie = sorted({o["coppia"] for o in ops}); n = len(CAL); valore = {c: np.zeros(n) for c in coppie}      # guadagno cumulato per coppia, alle sere
    for o in ops: o["N"] = None
    realizzato = 0.0; leva_max = 0.0
    def al_momento(t):
        """Conto all'istante t con le posizioni già dimensionate."""
        e = 1.0; somma_n = 0.0
        for o in ops:
            if o["N"] is None: continue
            notte_fatta = o["N"] * float(o["notti"][TAGLI[o["giorni"]] <= t].sum()) if len(o["giorni"]) else 0.0
            if o["uscita"] <= t: e += o["N"] * o["prezzi_netti"] + notte_fatta
            else:
                m = o["lato"] * (a_istante(o["coppia"], t) / o["pe"] - 1) * dollari(o["coppia"], t) / o["ce"]
                e += o["N"] * m + notte_fatta; somma_n += o["N"] * (1.0)
        return e, somma_n
    i = 0
    while i < len(ops):
        t = ops[i]["entrata"]; insieme = [o for o in ops[i:] if o["entrata"] == t]
        e, aperte = al_momento(t)
        for o in insieme: o["N"] = quota * e
        leva_max = max(leva_max, (aperte + sum(o["N"] for o in insieme)) / e)
        i += len(insieme)
    sere = TAGLI.as_unit("ns").asi8
    for o in ops:
        c, N = o["coppia"], o["N"]; sera = prezzi(c)["sera"]; cs = dollari_sera(c)
        a = np.searchsorted(sere, o["entrata"].as_unit("ns").value, side="right"); b = np.searchsorted(sere, o["uscita"].as_unit("ns").value, side="left")
        idx = np.arange(a, b); v = valore[c]
        notti = np.zeros(n)
        if len(o["giorni"]): notti[o["giorni"]] = o["notti"] * N
        v += np.cumsum(notti)
        v[idx] += N * o["lato"] * (sera[idx] / o["pe"] - 1) * cs[idx] / o["ce"]      # aperte alla sera
        v[b:] += N * o["prezzi_netti"]
    totale = 1.0 + sum(valore.values()) if ops else np.ones(n)
    prima = np.concatenate([[1.0], totale[:-1]])
    serie = pd.Series(totale / prima - 1, index=CAL)
    per_coppia = pd.DataFrame({c: np.diff(np.concatenate([[0.0], v])) / prima for c, v in valore.items()}, index=CAL)
    return {"serie": serie, "per_coppia": per_coppia, "valore": totale, "leva_max": leva_max}


def dentro_il_giorno(ops: list, valore: np.ndarray) -> tuple:
    """La perdita peggiore dentro il giorno, minuto per minuto, contro il conto della sera prima."""
    sere = TAGLI.as_unit("ns").asi8; giorni = sorted({j for o in ops for j in range(
        np.searchsorted(sere, o["entrata"].as_unit("ns").value, side="right"),
        min(np.searchsorted(sere, o["uscita"].as_unit("ns").value, side="left") + 1, len(CAL)))})
    peggio, quando = 0.0, None
    for j in giorni:
        da = sere[j - 1] if j else sere[0] - 86400 * 10**9; a = sere[j]; base = valore[j - 1] if j else 1.0
        vive = [o for o in ops if o["entrata"].as_unit("ns").value < a and o["uscita"].as_unit("ns").value > da]
        griglia = []
        for o in vive:
            t = prezzi(o["coppia"])["t"]; griglia.append(t[np.searchsorted(t, da):np.searchsorted(t, a)])
        g = np.unique(np.concatenate(griglia)) if griglia else np.zeros(0, int)
        if not len(g): continue
        eq = np.full(len(g), base)
        for o in vive:
            c = o["coppia"]; p = prezzi(c); conv = prezzi("USD" + c[3:]); N = o["N"]
            k = np.maximum(np.searchsorted(p["t"], g, side="right") - 1, 0)
            stesso = p["t"][k] == g
            cattivo = np.where(stesso, p["h" if o["lato"] < 0 else "l"][k], p["c"][k])
            cs = 1 / conv["c"][np.maximum(np.searchsorted(conv["t"], g, side="right") - 1, 0)]
            m = N * o["lato"] * (cattivo / o["pe"] - 1) * cs / o["ce"]
            # già contato la sera prima: si toglie il valore di allora
            prima = N * o["lato"] * (p["sera"][j - 1] / o["pe"] - 1) / conv["sera"][j - 1] / o["ce"] if j and o["entrata"].as_unit("ns").value <= da else 0.0
            dentro = (g >= o["entrata"].as_unit("ns").value) & (g < o["uscita"].as_unit("ns").value)
            chiusa = g >= o["uscita"].as_unit("ns").value
            eq += np.where(dentro, m - prima, 0.0) + np.where(chiusa, N * o["prezzi_netti"] - prima, 0.0)
        x = float(eq.min() / base - 1)
        if x < peggio: peggio, quando = x, str(CAL[j].date())
    return peggio, quando
