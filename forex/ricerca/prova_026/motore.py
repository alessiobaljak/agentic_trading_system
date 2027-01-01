"""Prova 026: candidati e operazioni di una coppia. I prezzi salvati sono di vendita; acquisto = vendita x (1 + differenza)."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_026 import segnale as s

ZERO = np.datetime64("2016-01-01T00:00", "m")
MIN = np.timedelta64(1, "m")


def finestre(coppia: str, indice: pd.DatetimeIndex, dec: dict) -> np.ndarray:
    """Vero entro 5 minuti da un'ora dei dati o da una riunione di banca centrale per una delle due valute."""
    i = indice.tz_localize("UTC")
    dentro = np.zeros(len(indice), bool)

    def vicino(loc, ora, minuto):
        return np.abs(np.asarray(loc.hour) * 60 + np.asarray(loc.minute) - (ora * 60 + minuto)) <= 5

    ny, lon, fra = i.tz_convert(s.NY), i.tz_convert("Europe/London"), i.tz_convert("Europe/Berlin")
    for ora, minuto in ((8, 30), (10, 0), (14, 0)):
        dentro |= vicino(ny, ora, minuto)
    dopo = np.asarray(lon.year >= 2020)
    dentro |= (vicino(lon, 7, 0) & dopo) | (vicino(lon, 9, 30) & ~dopo) | vicino(lon, 12, 0)
    luglio = np.asarray(indice >= pd.Timestamp("2022-07-01"))
    dentro |= (vicino(fra, 13, 45) & ~luglio) | (vicino(fra, 14, 15) & luglio)
    t = indice.to_numpy()
    for v in (coppia[:3], coppia[3:]):
        for e in (dec[v].to_numpy() if v in dec else []):
            a = np.searchsorted(t, e - np.timedelta64(5, "m"), side="left")
            b = np.searchsorted(t, e + np.timedelta64(5, "m"), side="right")
            dentro[a:b] = True
    return dentro


def prepara(coppia: str, dec: dict) -> dict:
    d = dati.minuti(coppia)
    idx = d.index
    ny = s.ora_ny(idx)
    sposta = ny + pd.Timedelta(hours=7)
    giorno = sposta.normalize().to_numpy().astype("datetime64[D]")
    molt = np.where(finestre(coppia, idx, dec), 3.0, 1.0)
    minuto_ny = np.asarray(ny.hour) * 60 + np.asarray(ny.minute)
    cambio = dati.in_dollari(coppia[3:])
    return dict(coppia=coppia, d=d, t=idx.to_numpy().astype("datetime64[ns]"), o=d["o"].to_numpy(), h=d["h"].to_numpy(), l=d["l"].to_numpy(), c=d["c"].to_numpy(),
                diff=spese.differenza(coppia, idx) * molt, scarto=spese.scarto(coppia) * molt, giorno=giorno,
                chiuso_acquisti=(minuto_ny >= 16 * 60 + 55) & (minuto_ny < 18 * 60),
                cambio_g=cambio.index.to_numpy().astype("datetime64[D]"), cambio_v=cambio.to_numpy(), limite={})


def candidati(m: dict, dec: dict, versioni=("A", "B", "C")) -> dict:
    cal = dati.calendario()
    out, candele = {}, {}
    for v in versioni:
        p = s.VERSIONI[v]
        if p["ore"] not in candele:
            c = s.candele_ore(m["d"], p["ore"])
            c["norma"] = s.misura(c, cal)
            c["ammessa"] = s.ora_ammessa(c, p["ore"]) & ~s.con_decisione(c, m["coppia"], p["ore"], dec)
            candele[p["ore"]] = c
        c = candele[p["ore"]]
        a = np.abs(c["corpo"].to_numpy())
        with np.errstate(invalid="ignore"):
            x = (a >= p["k"] * c["norma"].to_numpy()) & (a > 0) & c["ammessa"].to_numpy()
        q = c[x].copy()
        q["multiplo"] = np.abs(q["corpo"]) / q["norma"]
        out[v] = q
    return out


def cambio_prima(m: dict, giorno) -> float:
    i = np.searchsorted(m["cambio_g"], giorno) - 1
    return float(m["cambio_v"][max(i, 0)])


def limite_giorno(m: dict, giorno) -> np.datetime64:
    """Le 15:55 di New York del giorno di scambio, in ora di Greenwich."""
    if giorno not in m["limite"]:
        t = (pd.Timestamp(giorno) + pd.Timedelta(hours=15, minutes=55)).tz_localize(s.NY).tz_convert("UTC").tz_localize(None)
        m["limite"][giorno] = t.to_datetime64().astype("datetime64[ns]")
    return m["limite"][giorno]


def operazione(m: dict, fine, apertura: float, chiusura: float, tenuta: int, doppio: int = 1, percorso: bool = True):
    """Restituisce (scheda, valori per giorno, percorso al minuto) oppure il motivo per cui non si entra."""
    t, o, h, l, c = m["t"], m["o"], m["h"], m["l"], m["c"]
    fine = np.datetime64(fine, "ns")
    i = int(np.searchsorted(t, fine))
    if i >= len(t) or t[i] > fine + np.timedelta64(30, "m"):
        return "senza prezzo"
    lato = 1 if chiusura < apertura else -1
    obiettivo = (apertura + chiusura) / 2
    protezione = 2 * chiusura - apertura
    d_i = m["diff"][i] * doppio
    if (lato == 1 and o[i] >= obiettivo) or (lato == -1 and o[i] * (1 + d_i) <= obiettivo):
        return "oltre l'obiettivo"
    giorno = m["giorno"][i]
    limite = min(t[i] + np.timedelta64(tenuta, "h"), limite_giorno(m, giorno))
    it = min(int(np.searchsorted(t, limite)), len(t) - 1)
    it = max(it, i)
    sl = slice(i, it)
    sc = m["scarto"]
    if lato == 1:
        tocco_p = l[sl] <= protezione
        tocco_o = h[sl] >= obiettivo * (1 + sc[sl])
    else:
        ask = 1 + m["diff"][sl] * doppio
        tocco_p = h[sl] * ask >= protezione
        tocco_o = (l[sl] * ask <= obiettivo * (1 - sc[sl])) & ~m["chiuso_acquisti"][sl]
    if len(tocco_o):
        tocco_o[0] = False                                   # nel minuto dell'entrata vale solo la protezione
    jp = i + int(np.argmax(tocco_p)) if tocco_p.any() else None
    jo = i + int(np.argmax(tocco_o)) if tocco_o.any() else None
    aperto = False                                           # uscita all'apertura del minuto
    if jp is not None and (jo is None or jp <= jo):
        j, motivo = jp, "protezione"
        d_j = m["diff"][j] * doppio
        prezzo_ap = o[j] if lato == 1 else o[j] * (1 + d_j)
        aperto = bool(prezzo_ap <= protezione) if lato == 1 else bool(prezzo_ap >= protezione)
        eseguito = prezzo_ap if aperto else protezione       # prezzo del lato che chiude, senza scarto
    elif jo is not None:
        j, motivo = jo, "obiettivo"
        d_j = m["diff"][j] * doppio
        eseguito = obiettivo
    else:
        j, motivo, aperto = it, "tempo", True
        d_j = m["diff"][j] * doppio
        eseguito = o[j] if lato == 1 else o[j] * (1 + d_j)
        if (lato == 1 and eseguito <= protezione) or (lato == -1 and eseguito >= protezione):
            motivo = "protezione"
    s_i, s_j = sc[i], sc[j]
    if lato == 1:
        entrata = o[i] * (1 + d_i) * (1 + s_i)
        uscita = eseguito * (1 - s_j)
        senza_scarto = eseguito / (o[i] * (1 + d_i)) - 1
        lordo = eseguito / o[i] - 1
    else:
        entrata = o[i] * (1 - s_i)
        uscita = eseguito * (1 + s_j)
        senza_scarto = -(eseguito / o[i] - 1)
        lordo = -(eseguito / (1 + d_j) / o[i] - 1)
    netto_prezzo = lato * (uscita / entrata - 1)
    costo_scarto = senza_scarto - netto_prezzo
    costo_diff = lordo - senza_scarto
    cambio0 = cambio_prima(m, giorno)
    giorno_fine = m["giorno"][j]
    fatt = cambio_prima(m, giorno_fine) / cambio0

    notti = []
    if giorno_fine > giorno:
        g = pd.DatetimeIndex(np.arange(giorno, giorno_fine).astype("datetime64[ns]"))
        g = g[(g.dayofweek < 5) & ~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]
        if len(g):
            notti = list(zip(g.to_numpy().astype("datetime64[D]"), spese.notte(m["coppia"], g, lato)))
    interessi = float(sum(x for _, x in notti))
    netto = netto_prezzo * fatt + interessi
    scheda = dict(coppia=m["coppia"], lato=lato, fine=fine, entrata=t[i], uscita=t[j], motivo=motivo, aperto=aperto, giorno=giorno,
                  lordo=lordo * fatt, differenza=costo_diff * fatt, scarto=costo_scarto * fatt, interessi=interessi, netto=netto,
                  notti=len(notti), sc_obiettivo=(s_j if motivo == "obiettivo" else 0.0))

    # valori per giorno: posizione aperta valutata alle 17:00
    valori, prima, cumulo = [], 0.0, 0.0
    segni = []                                               # (giorno, base) per il percorso al minuto
    if giorno_fine > giorno:
        mio = dict(notti)
        for g in np.arange(giorno, giorno_fine):
            cumulo += mio.get(g, 0.0)
            if not np.is_busday(g):
                continue
            k = int(np.searchsorted(m["giorno"], g, side="right")) - 1
            prezzo = c[k] if lato == 1 else c[k] * (1 + d_i)
            segno = lato * (prezzo / entrata - 1) * cambio_prima(m, g) / cambio0 + cumulo
            valori.append((g, segno - prima))
            segni.append((g, prima))
            prima = segno
    valori.append((giorno_fine, netto - prima))
    segni.append((giorno_fine, prima))

    via = None
    if percorso:
        pos = ((t[i:j + 1].astype("datetime64[m]") - ZERO) // MIN).astype(np.int64)
        prezzo = c[i:j + 1] if lato == 1 else c[i:j + 1] * (1 + d_i)
        v = lato * (prezzo / entrata - 1)
        if giorno_fine > giorno:
            cambi = {g: cambio_prima(m, g) / cambio0 for g in np.unique(m["giorno"][i:j + 1])}
            v = v * np.array([cambi[g] for g in m["giorno"][i:j + 1]])
            cum = np.zeros(len(v))
            for g, x in notti:
                cum += np.where(m["giorno"][i:j + 1] > g, x, 0.0)
            v = v + cum
        else:
            v = v * fatt
        v[-1] = netto
        via = (pos, v.astype(np.float64), segni)
    return scheda, valori, via


def coppia_intera(coppia: str) -> dict:
    dec = s.decisioni()
    m = prepara(coppia, dec)
    cand = candidati(m, dec)
    out = {}
    for v, q in cand.items():
        tenuta = s.VERSIONI[v]["tenuta"]
        for doppio in (1, 2):
            schede, valori, vie, saltati = [], [], [], []
            for r in q.itertuples():
                x = operazione(m, r.fine, r.o, r.c, tenuta, doppio, percorso=(doppio == 1))
                if isinstance(x, str):
                    saltati.append((x, pd.Timestamp(r.fine).year))
                    continue
                scheda, val, via = x
                scheda["multiplo"] = r.multiplo
                schede.append(scheda)
                valori.append(val)
                vie.append(via)
            out[(v, doppio)] = (schede, valori, vie, saltati, len(q))
    return out
