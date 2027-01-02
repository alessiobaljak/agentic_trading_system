"""Prova 83: banco di prova veloce. Matrici giorno x coppia, conto approssimato (pesi rimessi a posto ogni giorno), spese e interessi accesi.
Un segnale del giorno g usa solo prezzi fino alla chiusura del giorno prima (17:00 di New York); si esegue alle 11:00 di New York di g."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese, dati
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_083.base import pannello
ORA = 11


def _usd(px: pd.DataFrame) -> pd.DataFrame:
    """Dollari per unita' di ogni valuta."""
    u = {"USD": pd.Series(1.0, index=px.index)}
    for v in "EUR GBP AUD NZD".split(): u[v] = px[v + "USD"]
    for v in "JPY CHF CAD SEK NOK DKK CZK HUF PLN TRY ZAR MXN SGD HKD".split(): u[v] = 1 / px["USD" + v]
    return pd.DataFrame(u)


class Lab:
    def __init__(s, ora=ORA):
        g = pd.bdate_range("2013-01-02", ar.FINE); s.g = g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]
        e, c, n, hi, lo = {}, {}, {}, {}, {}
        for p in TUTTE:
            d = pannello(p); x = d.xs(ora, level="h"); e[p] = x.o.where(x.m <= 5); q = d.reset_index().sort_values(["g", "h"])
            q["ord"] = (q.h - 17) % 24; q = q.sort_values(["g", "ord"]); gg = q.groupby("g"); c[p] = gg.c.last(); n[p] = gg.n.sum(); hi[p] = gg.hi.max(); lo[p] = gg.lo.min()
        s.P = pd.DataFrame(e).reindex(s.g); s.C = pd.DataFrame(c).reindex(s.g); s.n = pd.DataFrame(n).reindex(s.g).fillna(0)
        s.Hi, s.Lo = pd.DataFrame(hi).reindex(s.g), pd.DataFrame(lo).reindex(s.g); s.ok = s.P.notna()
        s.C = s.C.where(s.n >= 60).ffill(); s.P = s.P.fillna(s.C.shift(1)).ffill()
        s.uC, s.uP = _usd(s.C), _usd(s.P); Y = [p[3:] for p in TUTTE]; uy = s.uP[Y].to_numpy()
        pv = s.P.to_numpy(); f = np.full(pv.shape, np.nan); f[:-1] = (pv[1:] / pv[:-1] - 1) * uy[1:] / uy[:-1]; s.F = pd.DataFrame(f, s.g, TUTTE)      # da ora di g a ora di g+1
        i = (s.g + pd.Timedelta(hours=ora, minutes=1)).tz_localize("America/New_York")
        s.cost = pd.DataFrame({p: (spese.differenza(p, i) / 2 + spese.scarto(p)) for p in TUTTE}, index=s.g)
        gn = s.g[s.g >= "2016-01-01"]; a = pd.DataFrame({p: spese.notte(p, gn, 1) for p in TUTTE}, index=gn); b = pd.DataFrame({p: spese.notte(p, gn, -1) for p in TUTTE}, index=gn)
        s.NL, s.NS = a.reindex(s.g).fillna(0), b.reindex(s.g).fillna(0)
        s.T = spese.tassi(); s.T = s.T[s.T.index <= ar.FINE].reindex(s.g, method="ffill")
        s.cal = ar.calendario()

    def conto(s, W: pd.DataFrame, costo=1.0, pezzi=False):
        """W = pesi (frazione del conto, coppia per coppia) da tenere dalle ORA di g alle ORA di g+1."""
        W = W.reindex(index=s.g, columns=TUTTE).fillna(0.0); W = W[W.index >= "2016-01-01"]; w = W.to_numpy(); F = s.F.loc[W.index].fillna(0).to_numpy()
        lor = w * F; nt = np.where(w > 0, w * s.NL.loc[W.index].to_numpy(), -w * s.NS.loc[W.index].to_numpy()); dw = np.abs(np.diff(np.vstack([np.zeros(w.shape[1]), w]), axis=0))
        sp = dw * s.cost.loc[W.index].to_numpy() * costo; net = lor + nt - sp; r = pd.Series(net.sum(1), index=W.index).shift(1).fillna(0)
        return (r, pd.DataFrame(lor, W.index, TUTTE), pd.DataFrame(nt, W.index, TUTTE), pd.DataFrame(sp, W.index, TUTTE)) if pezzi else r


def stat(r: pd.Series) -> dict:
    v = r.to_numpy(); sh = v.mean() / (v.std() + 1e-12) * np.sqrt(260); k = np.cumprod(1 + v); dd = (k / np.maximum.accumulate(np.maximum(k, 1)) - 1).min()
    y = ((1 + r).groupby(r.index.year).prod() - 1) * 100; m = (1 + r).groupby([r.index.year, r.index.month]).prod() - 1
    return {"sh": round(sh, 2), "ann": round((k[-1] ** (260 / len(v)) - 1) * 100, 1), "vol": round(v.std() * 1612, 1), "dd": round(dd * 100, 1), "mesi": round((m > 0).mean() * 100), **{int(a): round(b, 1) for a, b in y.items()}}


def tab(righe: dict) -> str: return pd.DataFrame({k: stat(v) for k, v in righe.items()}).T.to_string()
