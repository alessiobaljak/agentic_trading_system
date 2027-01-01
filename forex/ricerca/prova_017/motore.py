"""Prova 017: segnali e operazioni di una coppia (forex/ricerca/prova_017/REGOLE.md, letture in AMBIGUITA.md)."""
from __future__ import annotations
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

USCITA = dati.DATI / "p017"
PASSI = {"A": 1, "B": 2, "C": 4}
MIN = np.timedelta64(1, "m")


@lru_cache(None)
def serie_dollari(valuta: str):
    """Ore e valore in dollari di un'unità della valuta, minuto per minuto (chiusure)."""
    diretta = valuta + "USD" in TUTTE
    d = dati.minuti(valuta + "USD" if diretta else "USD" + valuta)
    return d.index.values, (d["c"].values if diretta else 1 / d["c"].values)


def in_dollari(valuta: str, t) -> float:
    """Ultimo minuto chiuso prima di t."""
    if valuta == "USD": return 1.0
    ore, v = serie_dollari(valuta)
    return float(v[max(0, np.searchsorted(ore, t) - 1)])


def finestre(indice: pd.DatetimeIndex) -> np.ndarray:
    u = indice.tz_localize("UTC"); out = np.zeros(len(indice), bool)
    for zona, ore in (("America/New_York", (510, 600, 840)), ("Europe/London", (420, 720)), ("Europe/Berlin", (855,))):
        x = u.tz_convert(zona); m = np.asarray(x.hour * 60 + x.minute); feriale = np.asarray(x.dayofweek < 5)
        for q in ore: out |= feriale & (np.abs(m - q) <= 5)
    return out


def prepara(coppia: str, per: float = 1.0) -> dict:
    d = dati.minuti(coppia)
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    ts = ny + pd.Timedelta(hours=7)                       # ora di scambio: il giorno comincia alle 17:00 di New York
    notizia = finestre(d.index); k = np.where(notizia, 3.0, 1.0)
    return {"d": d, "t": d.index.values, "ts": ts, "tsv": ts.values, "o": d["o"].values, "h": d["h"].values, "l": d["l"].values, "c": d["c"].values,
            "diff": spese.differenza(coppia, d.index) * per * k, "scarto": spese.scarto(coppia) * k}


def candele(p: dict, n: int) -> pd.DataFrame:
    chiave = p["ts"].floor(f"{n}h")
    g = p["d"].groupby(chiave).agg({"o": "first", "h": "max", "l": "min", "c": "last"})
    g["n"] = p["d"].groupby(chiave).size()
    return g[g["n"] >= 15 * n]


def segnali(p: dict, n: int) -> pd.DataFrame:
    g = candele(p, n)
    giorno = g.index.normalize(); sett = giorno - pd.to_timedelta(giorno.dayofweek, unit="D")
    hl = g.groupby(sett).agg({"h": "max", "l": "min"})
    prima = hl.reindex(sett - pd.Timedelta(days=7))
    H, L = prima["h"].values, prima["l"].values
    pc = g["c"].shift(1)
    tr = np.fmax(g["h"] - g["l"], np.fmax((g["h"] - pc).abs(), (g["l"] - pc).abs())).values
    atr = np.full(len(g), np.nan)
    if len(g) >= 20:
        atr[19] = tr[:20].mean()
        for i in range(20, len(g)): atr[i] = (atr[i - 1] * 19 + tr[i]) / 20
    A = np.r_[np.nan, atr[:-1]]
    o, h, l, c = (g[x].values for x in "ohlc"); amp = h - l
    fine = g.index + pd.Timedelta(hours=n)
    ok = (amp > 0) & (amp >= A) & ((fine - giorno) <= pd.Timedelta(hours=20))
    su = ok & (h > H) & (c < H) & (h - np.maximum(o, c) >= 2 / 3 * amp)
    giu = ok & (l < L) & (c > L) & (np.minimum(o, c) - l >= 2 / 3 * amp)
    righe, visti = [], set()
    for i in np.flatnonzero(su | giu):
        nuovi = [s for s, si in ((-1, su[i]), (1, giu[i])) if si and (sett[i], s) not in visti]
        for s, si in ((-1, su[i]), (1, giu[i])):
            if si: visti.add((sett[i], s))
        if su[i] and giu[i]: continue
        for s in nuovi:
            righe.append({"inizio": g.index[i], "fine": fine[i], "giorno": giorno[i], "lato": s, "estremo": l[i] if s == 1 else h[i],
                          "H": H[i], "L": L[i], "A": A[i]})
    return pd.DataFrame(righe)


def operazione(coppia: str, p: dict, s) -> dict | str:
    t, o, h, l, c, dif, sc = p["t"], p["o"], p["h"], p["l"], p["c"], p["diff"], p["scarto"]
    fine_utc = (s.fine - pd.Timedelta(hours=7)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None).to_datetime64()
    i = int(np.searchsorted(t, fine_utc))
    if i >= len(t) or t[i] - fine_utc > 30 * MIN: return "ritardo"
    lato = int(s.lato); base = spese.scarto(coppia)
    S = s.estremo * (1 - lato * base)
    E = o[i] * (1 + dif[i]) if lato == 1 else o[i]         # prezzo pagato o incassato
    if lato * (E - S) <= 0: return "protezione gia oltre"
    T = E + 2 * (E - S)
    x = int(np.searchsorted(p["tsv"], (s.giorno + pd.Timedelta(hours=23)).to_datetime64()))
    a = slice(i, x)
    if lato == 1:
        toc_s = l[a] <= S; toc_t = h[a] >= T * (1 + sc[a])
    else:
        toc_s = h[a] * (1 + dif[a]) >= S; toc_t = l[a] * (1 + dif[a]) <= T * (1 - sc[a])
    qualche = np.flatnonzero(toc_s | toc_t)
    extra, s_uscita = 0.0, 0.0
    if len(qualche):
        j = i + int(qualche[0])
        if toc_s[qualche[0]]:
            tipo = "stop"; s_uscita = sc[j]
            saltato = o[j] <= S if lato == 1 else o[j] * (1 + dif[j]) >= S
            if saltato: u = o[j]
            else: u = S if lato == 1 else S / (1 + dif[j]); extra = sc[j]
        else:
            tipo = "obiettivo"; u = T if lato == 1 else T / (1 + dif[j])
    else:
        tipo = "ora"
        if x < len(t): j, u = x, o[x]
        else: j, u = len(t) - 1, c[-1]
        s_uscita = sc[j]
    mezzi = (dif[i] + dif[j]) / 2
    c_diff = max(mezzi, dif[i] if lato == 1 else dif[j])
    g0, g1 = p["ts"][i].normalize(), p["ts"][j].normalize()
    notte, segni = 0.0, ""
    if g1 > g0:
        notti = pd.bdate_range(g0, g1 - pd.Timedelta(days=1))
        notte = float(spese.notte(coppia, notti, lato).sum())
    valuta = coppia[3:]; cambio0 = in_dollari(valuta, t[i])
    lordo = float(dati.guadagno(coppia, o[i], u, lato, cambio0, in_dollari(valuta, t[j])))
    netto = lordo - c_diff - sc[i] - s_uscita - extra + notte
    if g1 > g0:                                            # posizione tenuta oltre le 17:00: valore alla chiusura di ogni giorno
        parti, fatto = [], 0.0
        for g in pd.bdate_range(g0, g1 - pd.Timedelta(days=1)):
            k = int(np.searchsorted(p["tsv"], (g + pd.Timedelta(days=1)).to_datetime64())) - 1
            val = float(dati.guadagno(coppia, o[i], c[k], lato, cambio0, in_dollari(valuta, t[k]))) - dif[i] / 2 - sc[i]
            val += float(spese.notte(coppia, pd.bdate_range(g0, g), lato).sum())
            parti.append(f"{g.date()}:{val - fatto:.10f}"); fatto = val
        parti.append(f"{g1.date()}:{netto - fatto:.10f}"); segni = ";".join(parti)
    dist = abs(E - S) / E
    return {"coppia": coppia, "entrata": t[i], "uscita": t[j], "giorno": g0, "giorno_uscita": g1, "lato": lato, "tipo": tipo,
            "quota": min(1.0, 0.005 / dist), "distanza": dist, "lordo": lordo, "netto": netto, "diff": c_diff, "diff_mezzi": mezzi,
            "scarto": sc[i] + s_uscita, "scarto_extra": extra, "notte": notte, "notizia": bool(sc[i] > base), "parti": segni}


def coppia_intera(coppia: str, per: float = 1.0) -> dict:
    """Tutte le operazioni di una coppia nelle tre versioni; salva su file e torna il conto dei segnali non entrati."""
    p = prepara(coppia, per); tutte, saltati = [], []
    for v, n in PASSI.items():
        for s in segnali(p, n).itertuples():
            r = operazione(coppia, p, s)
            if isinstance(r, str): saltati.append({"coppia": coppia, "versione": v, "motivo": r})
            else: tutte.append({"versione": v, "segnale_fine": s.fine, **r})
    suff = "" if per == 1 else "_doppia"
    pd.DataFrame(tutte).to_parquet(USCITA / f"op_{coppia}{suff}.parquet")
    pd.DataFrame(saltati, columns=["coppia", "versione", "motivo"]).to_csv(USCITA / f"saltati_{coppia}{suff}.csv", index=False)
    return {"coppia": coppia, "operazioni": len(tutte)}
