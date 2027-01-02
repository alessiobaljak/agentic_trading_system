"""Prova 82: il banco della ricerca. Pannelli ora per ora (48 coppie) e conto di prova con spese, scarto e notti sempre accesi.
Il prezzo e' di vendita: chi compra paga la differenza intera all'ora in cui compra, chi vende niente; ogni ordine paga lo scarto."""
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import TUTTE, G10, EMERGENTI, LEGATE

D = Path(__file__).parents[1] / "dati" / "p082"
NY, LON = "America/New_York", "Europe/London"


def forti(t):
    """Vero se l'istante cade entro 5 minuti dalle ore in cui la spesa va per 3 (README)."""
    u = pd.DatetimeIndex(t).tz_localize("UTC"); ny, lo, fr = u.tz_convert(NY), u.tz_convert(LON), u.tz_convert("Europe/Berlin")
    f = np.zeros(len(u), bool)
    def segna(x, mm, quando=True):
        nonlocal f; d = x.hour * 60 + x.minute - mm; f |= (np.abs(d) <= 5) & quando
    for m in (510, 600, 840): segna(ny, m)
    dopo = np.asarray(u >= pd.Timestamp("2020-01-01", tz="UTC")); segna(lo, 420, dopo); segna(lo, 570, ~dopo); segna(lo, 720)
    d = np.asarray(u >= pd.Timestamp("2022-07-01", tz="UTC")); segna(fr, 825, ~d); segna(fr, 855, d)
    return f


@lru_cache(None)
def pannello():
    """Tutte le ore di mercato dal 2013; campi: o h l c n rv x x30 in matrici ore x coppie, piu' ny (ora di New York), giorno di scambio."""
    f = D / "pannello.npz"
    if not f.exists():
        d = {c: pd.read_parquet(D / "ore" / f"{c}.parquet") for c in TUTTE}
        idx = d["EURUSD"].index
        for c in ("GBPUSD", "USDJPY", "AUDUSD", "USDCHF"): idx = idx.union(d[c].index)
        idx = pd.DatetimeIndex(idx).as_unit("ns"); out = {}
        for k in ("o", "h", "l", "c", "n", "rv", "x", "x30"):
            out[k] = np.column_stack([d[c][k].reindex(idx).to_numpy(float) for c in TUTTE])
        np.savez_compressed(f, t=idx.asi8, **out)
    z = np.load(f); p = {k: z[k] for k in z.files}; t = pd.DatetimeIndex(p["t"]); p["t"] = t
    ny = t.tz_localize("UTC").tz_convert(NY); p["ora"] = ny.hour.to_numpy(); p["giorno"] = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    p["gs"] = p["giorno"].dayofweek.to_numpy(); p["anno"] = p["giorno"].year.to_numpy(); p["lon"] = t.tz_localize("UTC").tz_convert(LON).hour.to_numpy()
    p["tok"] = t.tz_localize("UTC").tz_convert("Asia/Tokyo").hour.to_numpy()
    return p


@lru_cache(None)
def costi():
    """Differenza intera (pagata da chi compra) al sesto minuto di ogni ora, e scarto per ordine."""
    f = D / "costi.npy"; p = pannello()
    if not f.exists():
        q = p["t"] + pd.Timedelta(minutes=6); fo = forti(q)
        np.save(f, np.column_stack([spese.differenza(c, q, fo) for c in TUTTE]))
    return np.load(f), np.array([spese.scarto(c) for c in TUTTE])


@lru_cache(None)
def notti():
    """Interesse della notte per lato, sulle ore che cominciano alle 17:00 di New York (posizione tenuta attraverso le 17)."""
    p = pannello(); g = p["giorno"]; nuovo = np.r_[False, g[1:] != g[:-1]]; prima = np.r_[g[:1], g[:-1]]
    su, giu = np.zeros(p["c"].shape), np.zeros(p["c"].shape); k = np.where(nuovo)[0]; giorni = pd.DatetimeIndex(prima[k])
    for j, c in enumerate(TUTTE):
        su[k, j] = spese.notte(c, giorni, 1); giu[k, j] = spese.notte(c, giorni, -1)
    prec = giorni.year < 2016; su[k[prec]] = np.nan_to_num(su[k[prec]]); giu[k[prec]] = np.nan_to_num(giu[k[prec]])
    return su, giu


def esecuzione():
    """Prezzo al quale si compra o si vende all'inizio dell'ora (sesto minuto); se manca, l'ultimo prezzo noto (nessun ordine: la posizione slitta)."""
    p = pannello(); x = pd.DataFrame(p["x"]); return x.ffill().to_numpy(), ~np.isnan(p["x"])


def conto(pos, mult=1.0, dettagli=False):
    """pos[t] = posizione voluta (in volte il conto) da tenere dall'esecuzione nell'ora t all'esecuzione nell'ora t+1; decisa con i dati fino alla fine dell'ora t-1.
    Dove manca il prezzo la posizione resta quella di prima. Ritorna i guadagni netti per giorno di scambio."""
    p = pannello(); xf, ok = esecuzione(); diff, sc = costi(); su, giu = notti()
    q = pd.DataFrame(np.where(ok, np.nan_to_num(pos), np.nan)).ffill().fillna(0).to_numpy()
    dq = np.diff(q, axis=0, prepend=np.zeros((1, q.shape[1])))
    r = np.zeros_like(xf); r[:-1] = np.nan_to_num(xf[1:] / xf[:-1] - 1)
    lordo = q * r; sp = np.clip(dq, 0, None) * diff * mult + np.abs(dq) * sc * mult
    qp = np.r_[np.zeros((1, q.shape[1])), q[:-1]]                       # posizione tenuta attraverso le 17: quella dell'ora prima
    nt = np.where(qp > 0, qp * su, np.where(qp < 0, -qp * giu, 0))
    netto = lordo - sp + nt
    if dettagli: return q, lordo, sp, nt
    g = pd.Series(netto.sum(1)).groupby(p["giorno"]).sum(); return g


def riassunto(g, da=2016):
    """Punti l'anno per anno, Sharpe, t, discesa."""
    g = g[g.index.year >= da]; g = g[g.index.dayofweek < 5]
    a = g.groupby(g.index.year).sum() * 100; eq = g.cumsum(); dd = (eq - eq.cummax()).min() * 100; sh = g.mean() / g.std() * np.sqrt(260) if g.std() > 0 else 0
    return dict(sh=round(sh, 2), anno=round(a.mean(), 2), dd=round(dd, 1), **{str(k): round(v, 1) for k, v in a.items()})
