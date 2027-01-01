"""Punto 9: segnale a caso e segnale che conosce il futuro, in giornata (9:00-15:00 di Londra) e tre notti (16:00 di New York). python3 -m forex.revisioni.repro.strumenti_caso"""
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from forex.ricerca import dati, spese, esame
pd.set_option("display.width", 250); CAL = dati.calendario()
COPPIE = "EURUSD GBPUSD USDJPY USDCHF AUDUSD USDCAD GBPJPY EURGBP AUDNZD EURNOK USDMXN USDZAR USDTRY EURHUF ZARJPY SGDJPY".split()
def prezzo(m, giorni, hm, fuso, tol=5):
    t = pd.DatetimeIndex([pd.Timestamp(f"{g.date()} {hm}") for g in giorni]).tz_localize(fuso).tz_convert("UTC").tz_localize(None)
    j = m.index.searchsorted(t); ok = j < len(m); j = np.minimum(j, len(m) - 1); ok &= (m.index[j] - t) <= pd.Timedelta(minutes=tol); return np.where(ok, m["o"].to_numpy()[j], np.nan), t
def conto(c, p0, t0, p1, t1, lato, notti=None):
    """netto e lordo in frazione del valore in dollari, con README: chi compra paga prezzo x (1+differenza), chi vende riceve il prezzo; scarto a ogni ordine"""
    d0, d1, s = spese.differenza(c, t0), spese.differenza(c, t1), spese.scarto(c); n = {}
    e = np.where(lato > 0, p0 * (1 + d0) * (1 + s), p0 * (1 - s)); u = np.where(lato > 0, p1 * (1 - s), p1 * (1 + d1) * (1 + s))
    q = dati.in_dollari(c[3:]); g0, g1 = (q.shift(1).reindex(pd.DatetimeIndex(x).normalize(), method="ffill").to_numpy() for x in (t0, t1))
    lordo = dati.guadagno(c, p0, p1, 1, g0, g1) * lato; netto = dati.guadagno(c, e, u, 1, g0, g1) * lato; return lordo, netto, np.where(lato > 0, d0, d1) + 2 * s
def una(a):
    i, c = a; m = dati.minuti(c); g = np.random.default_rng(1000 + i); out = []
    p0, t0 = prezzo(m, CAL, "09:00", "Europe/London"); p1, t1 = prezzo(m, CAL, "15:00", "Europe/London"); caso = g.choice([-1, 1], len(CAL)); futuro = np.where(p1 > p0, 1, -1)
    for nome, lato in (("caso", caso), ("compra sempre", np.ones(len(CAL))), ("vende sempre", -np.ones(len(CAL))), ("futuro", futuro)):
        l, n, k = conto(c, p0, t0, p1, t1, lato); ok = np.isfinite(n); out.append(dict(tipo="in giornata", segnale=nome, coppia=c, n=ok.sum(), lordo=l[ok].mean() * 1e4, errore=l[ok].std() / ok.sum() ** .5 * 1e4, netto=n[ok].mean() * 1e4, costo_atteso=k[ok].mean() * 1e4, interessi=0., serie=pd.Series(np.nan_to_num(n), index=CAL)))
    gg = CAL[:-3][::3]; us = CAL[3:][::3]; p0, t0 = prezzo(m, gg, "16:00", "America/New_York", 30); p1, t1 = prezzo(m, us, "16:00", "America/New_York", 30); caso = g.choice([-1, 1], len(gg)); futuro = np.where(p1 > p0, 1, -1)
    for nome, lato in (("caso", caso), ("compra sempre", np.ones(len(gg))), ("vende sempre", -np.ones(len(gg))), ("futuro", futuro)):
        l, n, k = conto(c, p0, t0, p1, t1, lato); nt = np.zeros(len(gg))
        for h in range(3): nt += np.where(lato > 0, spese.notte(c, CAL[h:][::3][:len(gg)], 1), spese.notte(c, CAL[h:][::3][:len(gg)], -1))
        ok = np.isfinite(n); m_ = max(spese.MARGINE.get(c[:3], spese.MARGINE_BASE), spese.MARGINE.get(c[3:], spese.MARGINE_BASE)) * 365 / 360 * 3 / 260
        out.append(dict(tipo="tre notti", segnale=nome, coppia=c, n=ok.sum(), lordo=l[ok].mean() * 1e4, errore=l[ok].std() / ok.sum() ** .5 * 1e4, netto=(n + nt)[ok].mean() * 1e4, costo_atteso=(k[ok].mean() + m_) * 1e4, interessi=nt[ok].mean() * 1e4, serie=pd.Series(np.nan_to_num(n + nt), index=us).reindex(CAL).fillna(0)))
    return out
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: r = [y for x in ex.map(una, list(enumerate(COPPIE))) for y in x]
    t = pd.DataFrame(r); pd.set_option("display.max_rows", 200)
    print("punti base per operazione"); print(t[t.segnale == "caso"].drop(columns=["serie", "segnale"]).round(2).to_string(index=False))
    for (ti, s), k in t.groupby(["tipo", "segnale"]):
        x = pd.concat(list(k.serie), axis=1).mean(axis=1); e = esame.esame(x, [esame.sharpe(x)]); se = np.sqrt((k.errore ** 2).sum()) / len(k)
        print(f"{ti:12s} {s:14s} lordo {k.lordo.mean():+7.2f} (errore {se:.2f})  netto {k.netto.mean():+7.2f}  differenza {k.netto.mean() - k.lordo.mean():+.2f}  costo atteso {k.costo_atteso.mean():.2f}  interessi {k.interessi.mean():+.2f} | gruppo: {e['scritta'][:90]} sharpe {e['sharpe']:.2f} t {e['t_robusto']:.1f}")
    for ti in ("in giornata", "tre notti"):
        a, b = (t[(t.tipo == ti) & (t.segnale == s)].set_index("coppia").netto for s in ("compra sempre", "vende sempre")); k = t[(t.tipo == ti) & (t.segnale == "caso")].set_index("coppia").costo_atteso; print(ti, "compra + vende, metà (punti base) contro il costo atteso:", {c: f"{(a + b)[c] / 2:.1f}/{-k[c]:.1f}" for c in COPPIE})
