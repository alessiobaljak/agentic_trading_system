"""Revisione 029: differenza vera fra acquisto e vendita, dagli archivi degli scambi 2000-2012 (tutti e due i prezzi), all'entrata e all'uscita di ogni operazione, contro quella messa in conto. Nessun prezzo stampato."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from forex.ricerca import dati
from forex.revisioni.repro.p028_conti import R, T, COPPIE, mio
from forex.revisioni.repro.p028_esami import media16, cal, serie_evento, t_nw
x = pd.read_parquet(T / "netti_2000.parquet"); D = T / "tick"; cache = {}
def tick(c, t):
    k = (c, t.year, t.month)
    if k not in cache:
        if len(cache) > 12: cache.clear()
        f = D / f"tick_{c}_{t.year}{t.month:02d}.parquet"; cache[k] = None
        if f.exists(): d = pd.read_parquet(f); d = d[d.utc.notna()].set_index("utc").sort_index(kind="stable"); cache[k] = d.assign(prima=d.bid, bid=np.minimum(d.bid, d.ask), ask=np.maximum(d.bid, d.ask))      # fino ad aprile 2009 le due colonne sono scambiate (p028_lato_prezzo.py)
    return cache[k]
out = []
for r in x.sort_values(["coppia", "t1"]).itertuples():
    a, b = tick(r.coppia, r.t1), tick(r.coppia, r.t2); q = dict(coppia=r.coppia, data=r.data, lato=r.lato, t1=r.t1, t2=r.t2)
    for n, d, t in (("1", a, r.t1), ("2", b, r.t2)):
        if d is None: continue
        w = d.loc[t:t + pd.Timedelta(seconds=59)]; z = d.loc[t - pd.Timedelta(minutes=10):t + pd.Timedelta(minutes=10)]
        if len(w): q |= {"prima" + n: w.prima.iloc[0], "bid" + n: w.bid.iloc[0], "ask" + n: w.ask.iloc[0], "min" + n: float(((w.ask - w.bid) / w.bid).median())}
        if len(z): q["venti" + n] = float(((z.ask - z.bid) / z.bid).median())
    out.append(q)
t = pd.DataFrame(out).merge(x[["coppia", "data", "rap", "conv", "notte", "lordo", "netto"]], on=["coppia", "data"]); t["anno"] = t.data.dt.year
print("operazioni", len(t), "con scambi all'entrata e all'uscita", int((t.bid1.notna() & t.bid2.notna()).sum()), "rovesciati o zero:", int((t.min1 <= 0).sum()))
t["vera"] = np.where(t.lato == 1, t.ask1 / t.bid1 - 1, t.ask2 / t.bid2 - 1); t["vera20"] = np.where(t.lato == 1, t.venti1, t.venti2); t["misura"] = t.coppia.map(media16); t["conto"] = 2 * t.misura
t["ok_bid"] = (t.prima2 / t.prima1 / t.rap - 1).abs(); print("rapporto fra i prezzi, scambi (prima colonna) contro candele: scarto massimo", t.ok_bid.max(), "oltre 1 punto base", int((t.ok_bid > 1e-4).sum()))
pb = 1e4
g = t.groupby("anno"); print("punti base; vera = differenza degli scambi al momento dell'acquisto, senza ricarico; conto = messa in conto (doppia della misura, ricarico compreso)")
print((pd.DataFrame({"vera": g.vera.mean(), "vera mediana": g.vera.median(), "venti minuti": g.vera20.mean(), "conto": g.conto.mean()}) * pb).round(2).assign(n=g.size()).T.to_string())
g = t.groupby("coppia"); print((pd.DataFrame({"vera": g.vera.mean(), "mediana": g.vera.median(), "massimo": g.vera.max(), "venti minuti": g.vera20.mean(), "conto": g.conto.mean(), "misura": g.misura.mean()}) * pb).round(2).T.to_string())
pv = t[t.anno.isin([2000, 2001, 2003, 2005, 2007, 2008, 2009, 2011, 2012])].pivot_table(index="coppia", columns="anno", values="vera", aggfunc="mean") * pb; print(pv.round(1).to_string())
# netto con i prezzi veri dei due lati, ricarico 0,01% e scarto doppio come nelle regole
def conto(ric, s):
    e = np.where(t.lato == 1, (t.bid2 * (1 - s)) / (t.ask1 * (1 + ric) * (1 + s)) - 1, -((t.ask2 * (1 + ric) * (1 + s)) / (t.bid1 * (1 - s)) - 1) * t.conv) + t.notte
    return pd.Series(np.where(np.isfinite(e), e, t.netto), index=t.index)
for nome, ric, s in (("ricarico 1 punto base, scarto doppio", 1e-4, 4e-5), ("ricarico 2 punti base, scarto doppio", 2e-4, 4e-5), ("ricarico 2, scarto 1 punto base a ordine", 2e-4, 1e-4), ("ricarico 5, scarto 2 punti base", 5e-4, 2e-4)):
    v = conto(ric, s); e = (v.groupby(t.data).sum() / 3); z = serie_evento(e, cal(2000, 2012)); a = (1 + z).groupby(z.index.year).prod() - 1
    print(f"{nome}: somma {z.sum()*100:.2f}%, anni in perdita {[int(y) for y in a.index if a[y] <= 0]}, 2003 {a[2003]*100:+.2f}% 2012 {a[2012]*100:+.2f}% 2004 {a[2004]*100:+.2f}%, t {t_nw(z)[0]:.2f}")
e = t.assign(v=t.vera * pb, c=t.conto * pb).groupby("data")[["v", "c"]].mean(); print("differenza vera media nei giorni che pesano di più:", {str(pd.Timestamp(d).date()): (round(e.v[pd.Timestamp(d)], 1), round(e.c[pd.Timestamp(d)], 1)) for d in ("2009-03-18", "2008-12-16", "2008-10-29", "2011-08-09", "2009-04-29", "2011-09-21", "2008-09-16")})
t.drop(columns=["bid1", "bid2", "ask1", "ask2"]).to_parquet(T / "differenze_vere.parquet")
