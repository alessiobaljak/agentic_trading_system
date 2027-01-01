"""Prova 024: le operazioni di una coppia in un tratto, con le spese di forex/README.md."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

GRUPPO = ("EURAUD EURCAD EURJPY EURNZD EURUSD GBPAUD GBPCAD GBPJPY GBPNZD GBPUSD CADCHF AUDCHF CHFJPY NZDCHF USDCHF USDSEK USDNOK").split()
A_PARTE = "USDTRY USDPLN USDHUF USDCZK USDDKK USDZAR ZARJPY".split()
EUROPEE = set("EUR GBP CHF SEK NOK DKK PLN HUF CZK TRY ZAR".split())
AMERICA = {"USD", "CAD"}
TRATTI = {"europeo": ("Europe/London", "07:10", "11:50"), "americano": ("America/New_York", "11:10", "16:40"),
          "asiatico": ("Asia/Tokyo", "09:10", "15:00")}
VERSIONI = {"A": ("europeo",), "B": ("europeo", "altro"), "C": ("altro",)}
CAL = dati.calendario()


def altra(coppia):
    return coppia[3:] if coppia[:3] in EUROPEE else coppia[:3]


def tratto_vero(coppia, t):
    return t if t == "europeo" else ("americano" if altra(coppia) in AMERICA else "asiatico")


def lato(coppia, t):
    """+1 si compra la coppia, -1 si vende. Nel tratto europeo si vende la valuta europea, nell'altro si compra."""
    davanti = coppia[:3] in EUROPEE
    return (-1 if davanti else 1) if t == "europeo" else (1 if davanti else -1)


def per_tre(t: pd.DatetimeIndex) -> np.ndarray:
    """Vero nei 5 minuti dalle ore dei dati forti (forex/README.md, scelte fisse)."""
    u = t.tz_localize("UTC"); out = np.zeros(len(u), bool)
    ny, lo, fr = (u.tz_convert(z) for z in ("America/New_York", "Europe/London", "Europe/Berlin"))

    def dentro(x, ora, minuto):
        d = x.hour * 60 + x.minute - (ora * 60 + minuto)
        return np.asarray((d >= 0) & (d < 5))

    for ora, minuto in ((8, 30), (10, 0), (14, 0)):
        out |= dentro(ny, ora, minuto)
    out |= dentro(lo, 12, 0)
    out |= np.where(lo.year >= 2020, dentro(lo, 7, 0), dentro(lo, 9, 30))
    vecchia = np.asarray(fr.tz_localize(None) < pd.Timestamp("2022-07-01"))
    out |= np.where(vecchia, dentro(fr, 13, 45), dentro(fr, 14, 15))
    return out


def istanti(zona, ora):
    h, m = map(int, ora.split(":"))
    return (CAL + pd.Timedelta(hours=h, minutes=m)).tz_localize(zona).tz_convert("UTC").tz_localize(None)


def giorno_di_scambio(t: pd.DatetimeIndex):
    loc = t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)
    giorno = loc.normalize()
    return giorno, ((loc - giorno) / pd.Timedelta(minutes=1)).astype(int).to_numpy()


def operazioni(coppia, t, d, molt_diff=1.0):
    """d = minuti della coppia. Una riga per operazione; 'saltati' = giorni senza prezzo di entrata."""
    zona, dalle, alle = TRATTI[tratto_vero(coppia, t)]; verso = lato(coppia, t)
    idx = d.index; te, tx = istanti(zona, dalle), istanti(zona, alle)
    i = idx.searchsorted(te); j = idx.searchsorted(tx)
    ok = i < len(idx)
    ok[ok] = (idx[i[ok]] - te[ok]) <= pd.Timedelta(minutes=5)
    senza_uscita = int((ok & (j >= len(idx))).sum())
    ok &= j < len(idx)
    i, j, giorni = i[ok], j[ok], CAL[ok]
    ent, usc = idx[i], idx[j]
    pe, px = d["o"].to_numpy()[i], d["o"].to_numpy()[j]
    acquisto = ent if verso == 1 else usc
    diff = spese.differenza(coppia, acquisto) * np.where(per_tre(acquisto), 3, 1) * molt_diff
    se = spese.scarto(coppia) * np.where(per_tre(ent), 3, 1)
    sx = spese.scarto(coppia) * np.where(per_tre(usc), 3, 1)
    lordo = verso * (px / pe - 1)
    if verso == 1:
        solo_diff = px / (pe * (1 + diff)) - 1
        pieno = px * (1 - sx) / (pe * (1 + diff) * (1 + se)) - 1
    else:
        solo_diff = -(px * (1 + diff) / pe - 1)
        pieno = -(px * (1 + diff) * (1 + sx) / (pe * (1 - se)) - 1)
    op = pd.DataFrame({"giorno": giorni, "entrata": ent, "uscita": usc, "coppia": coppia, "lato": verso, "tratto": tratto_vero(coppia, t),
                       "lordo": lordo, "diff": lordo - solo_diff, "scarto": solo_diff - pieno, "prezzo": pieno, "i": i, "j": j, "dx": diff,
                       "per_tre": per_tre(ent) | per_tre(usc), "ritardo": (usc - tx[ok]) / pd.Timedelta(minutes=1)})
    op["giorno_uscita"] = CAL[np.minimum(CAL.searchsorted(giorno_di_scambio(usc)[0]), len(CAL) - 1)]
    # notti: solo per le uscite oltre le 17:00 di New York
    op["incassati"], op["pagati"], op["notti"] = 0.0, 0.0, 0
    op["rapporto"] = 1.0
    lunghe = np.flatnonzero((op["giorno_uscita"] > op["giorno"]).to_numpy())
    if len(lunghe):
        quota = coppia[3:]
        cambio = dati.in_dollari(quota).reindex(CAL).ffill().shift(1).bfill()
        for k in lunghe:
            notti = CAL[(CAL >= op.at[k, "giorno"]) & (CAL < op.at[k, "giorno_uscita"])]
            v = spese.notte(coppia, notti, verso)
            op.loc[k, ["incassati", "pagati", "notti"]] = [v[v > 0].sum(), -v[v < 0].sum(), len(notti)]
            op.loc[k, "rapporto"] = cambio[op.at[k, "giorno_uscita"]] / cambio[op.at[k, "giorno"]]
    op["netto"] = op["prezzo"] * op["rapporto"] + op["incassati"] - op["pagati"]
    return op, int(len(CAL) - ok.sum()), senza_uscita


def serie(op, d):
    """Netto per giorno di calendario (posizione 1 volta il conto), posizioni valutate alle 17:00 di New York."""
    x = pd.Series(0.0, index=CAL)
    lunga = op["giorno_uscita"] > op["giorno"]
    x = x.add(op[~lunga].groupby("giorno")["netto"].sum(), fill_value=0)
    for r in op[lunga].itertuples():
        segno = segna_alle_17(r, d)
        x[r.giorno] += segno
        x[r.giorno_uscita] += r.netto - segno
        # gli interessi restano nel giorno dell'uscita
    return x


def segna_alle_17(r, d):
    """Valore della posizione all'ultimo prezzo prima delle 17:00 di New York del giorno di entrata."""
    fine = (r.giorno + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    k = d.index.searchsorted(fine) - 1
    p, e = d["c"].iat[k], d["o"].iat[r.i]
    if r.lato == 1:
        return p / (e * (1 + r.dx)) - 1
    return -(p * (1 + r.dx) / e - 1)


def percorso(op, d, peso, griglia, aperte):
    """Aggiunge alla griglia (giorni x 1440 minuti del giorno di scambio) il valore minuto per minuto di ogni operazione."""
    chiusure, aperture = d["c"].to_numpy(), d["o"].to_numpy()
    _, minuto = giorno_di_scambio(d.index)
    giorno = giorno_di_scambio(d.index)[0].to_numpy()
    for r in op.itertuples():
        k = CAL.get_loc(r.giorno); a = minuto[r.i]
        stesso = r.giorno_uscita == r.giorno
        fine = r.j if stesso else r.i + int(np.searchsorted(giorno[r.i:r.j], r.giorno.to_datetime64(), side="right"))
        b = minuto[r.j] if stesso else 1440
        seg = np.full(max(b - a, 0), np.nan)
        e = aperture[r.i]
        p = chiusure[r.i:fine]
        v = p / (e * (1 + r.dx)) - 1 if r.lato == 1 else -(p * (1 + r.dx) / e - 1)
        seg[minuto[r.i:fine] - a] = v
        seg = pd.Series(seg).ffill().to_numpy()
        griglia[k, a:a + len(seg)] += peso * seg
        aperte[k, a:a + len(seg)] += 1
        if stesso:
            griglia[k, b:] += peso * r.netto
        else:
            u = CAL.get_loc(r.giorno_uscita)
            griglia[u, minuto[r.j]:] += peso * (r.netto - segna_alle_17(r, d))
