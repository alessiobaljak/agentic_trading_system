"""Motore della prova 013 (regole in REGOLE.md, letture in AMBIGUITA.md)."""
import numpy as np, pandas as pd
from forex.ricerca import dati, spese

K = {"A": 3.0, "B": 2.0, "C": 1.0}
NOTIZIE = [("America/New_York", 8, 30), ("America/New_York", 10, 0), ("America/New_York", 14, 0), ("Europe/Berlin", 13, 45), ("Europe/Berlin", 14, 15)]


def _utc(giorni, ore, minuti):
    return (giorni + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)


def segnali(m: pd.DataFrame) -> pd.DataFrame:
    g = dati.calendario(); t = m.index.values; o, c = m.o.values, m.c.values
    a, b = t.searchsorted(_utc(g, 15, 0).values), t.searchsorted(_utc(g, 16, 0).values)
    ok = (b - a) >= 40
    ap = np.where(ok, o[np.minimum(a, len(t) - 1)], np.nan); ch = np.where(ok, c[np.maximum(b - 1, 0)], np.nan)
    corpo = pd.Series(np.abs(ch - ap), index=g)
    med = corpo.shift(1).rolling(60, min_periods=40).median()
    ultimo = pd.Series(g, index=g).groupby([g.year, g.month]).transform("max") == g
    s = pd.DataFrame({"corpo": corpo, "lato": -np.sign(ch - ap)}, index=g)
    for v, k in K.items(): s[v] = (corpo > 0) & (corpo >= k * med - 1e-12)
    s["C"] &= ultimo.values
    i = t.searchsorted(_utc(g, 16, 5).values); lim = _utc(g, 16, 10).values
    ii = np.minimum(i, len(t) - 1); c_e = (i < len(t)) & (t[ii] <= lim)
    s["t_in"] = pd.Series(np.where(c_e, t[ii], np.datetime64("NaT")), index=g)
    s["i_in"] = ii
    return s


def per_tre(t: pd.Timestamp) -> bool:
    u = t.tz_localize("UTC")
    for zona, h, mi in NOTIZIE:
        l = u.tz_convert(zona)
        if abs((l.hour * 60 + l.minute) - (h * 60 + mi)) <= 5: return True
    return False


def giorno_scambio(t) -> pd.DatetimeIndex:
    x = pd.DatetimeIndex(t).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    return (x + pd.Timedelta(hours=7)).normalize()


def operazioni(coppia: str, m: pd.DataFrame, s: pd.DataFrame, versione: str, doppia: float = 1.0):
    """Una riga per operazione; 'giornaliero' = lista (giorno, netto in frazione della posizione)."""
    t = m.index; tv = t.values; o, h, low, c = m.o.values, m.h.values, m.l.values, m.c.values
    sc = spese.scarto(coppia); sel = s[s[versione] & s.t_in.notna()]
    if not len(sel): return pd.DataFrame(), []
    usc = tv.searchsorted(_utc(sel.index, 17, 0).values)
    righe, giornaliero = [], []
    for (g, r), j in zip(sel.iterrows(), usc):
        i, lato = int(r.i_in), int(r.lato)
        j = min(int(j), len(tv) - 1)
        d = spese.differenza(coppia, t[i:j + 1]) * doppia
        n_in = 3 if per_tre(t[i]) else 1
        d_in = d[0]
        extra_in = (n_in - 1) * d_in
        E = o[i] * (1 + d_in + extra_in + n_in * sc) if lato > 0 else o[i] * (1 - extra_in - n_in * sc)
        L = E - lato * r.corpo
        k, stop, salto = j, False, False
        if j > i:
            oo, dd = o[i:j], d[:j - i]
            tocca = (low[i:j] <= L) | (oo <= L) if lato > 0 else (h[i:j] * (1 + dd) >= L) | (oo * (1 + dd) >= L)
            if tocca.any():
                q = int(np.argmax(tocca)); k, stop = i + q, True
                salto = (oo[q] <= L) if lato > 0 else (oo[q] * (1 + dd[q]) >= L)
        dk = d[k - i]; n_out = 3 if per_tre(t[k]) else 1
        extra_out = (n_out - 1) * dk
        if lato > 0:
            grezzo = L if stop and not salto else o[k]
            X = grezzo * (1 - extra_out - n_out * sc)
        else:
            if stop and not salto: X, grezzo = L + L * (extra_out + n_out * sc), L / (1 + dk)
            else: X, grezzo = o[k] * (1 + dk + extra_out + n_out * sc), o[k]
        prezzi = lato * (X / E - 1); lordo = lato * (grezzo / o[i] - 1)
        g0, g1 = giorno_scambio([t[i], t[k]])
        interessi, interessi_lira, parti = 0.0, 0.0, []
        if g1 > g0:
            prec = 0.0
            for gg in pd.bdate_range(g0, g1 - pd.Timedelta(days=1)):
                n = float(spese.notte(coppia, [gg], lato)[0]); interessi += n
                if (lato > 0 and coppia[3:] == "TRY"):      # comprata la coppia = venduta la lira
                    interessi_lira -= 0.20 / 360 * (3 if gg.dayofweek == (3 if coppia in spese.GIOVEDI else 2) else 1)
                ult = c[max(i, int(tv.searchsorted(_utc_ny17(gg))) - 1)]
                val = lato * (ult / E - 1)
                parti.append((gg, val - prec + n)); prec = val
            parti.append((g1, prezzi - prec))
        else:
            parti.append((g1, prezzi))
        netto = prezzi + interessi
        scarti = sc * (n_in + n_out)
        righe.append(dict(giorno=g, coppia=coppia, lato=lato, entrata=t[i], uscita=t[k], protezione=stop, saltata=bool(stop and salto), per_tre=(n_in > 1) or (n_out > 1),
                          lordo=lordo, differenza=lordo - prezzi - scarti, scarto=scarti, interessi=interessi, interessi_lira_extra=interessi_lira, netto=netto))
        giornaliero += [(g, gg, v) for gg, v in parti]
    return pd.DataFrame(righe), giornaliero


def _utc_ny17(giorno) -> np.datetime64:
    return (pd.Timestamp(giorno) + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None).to_datetime64()
