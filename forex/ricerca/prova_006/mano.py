"""Rifà a mano tre operazioni di A scelte a caso (una per tipo di uscita), senza usare motore.py per i conti.
I prezzi vanno in dati/p006/mano.txt (fuori dal repository); in CONTROLLO.txt solo ore, spese e frazioni."""
import glob, numpy as np, pandas as pd
from forex.ricerca.prova_006 import motore as m

ops = m.valuta_ops(m.operazioni("A")[0])
scelte = [ops[ops.uscita == x].sample(1, random_state=6).iloc[0] for x in ("obiettivo", "stop", "ora")]
T = pd.read_csv("forex/ricerca/differenze.csv")
TS = pd.read_csv("forex/ricerca/tassi.csv", index_col=0, parse_dates=True)

def grezzi(c, anno):
    d = pd.concat([pd.read_parquet(f) for a in (anno - 1, anno, anno + 1) if 2016 <= a <= 2024 for f in sorted(glob.glob(f"forex/ricerca/dati/minuti/{c}_{a}*.parquet"))])
    return d[~d.index.duplicated()].sort_index()

def diff(c, t):
    ny = t.tz_localize("UTC").tz_convert("America/New_York")
    x = T[(T.coppia == c) & (T.giorno == ny.dayofweek) & (T.ora == ny.hour)].set_index("anno").media
    med = x.median()
    return max(x.get(ny.year, med), med) + 0.0001

pub, priv = [], []
for r in scelte:
    c = r.coppia; d = grezzi(c, r.entrata_utc.year)
    sera = (r.entrata_utc.tz_localize("UTC").tz_convert("America/New_York") - pd.Timedelta(hours=12)).tz_localize(None).normalize()
    def notte_di(g):
        t0 = (g + pd.Timedelta(hours=19)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
        tx = (g + pd.Timedelta(days=1, hours=7)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
        prima = d[(d.index >= t0 - pd.Timedelta(minutes=15)) & (d.index < t0)]
        dentro = d[(d.index >= t0) & (d.index < tx)]
        return (prima.c.iloc[-1] if len(prima) else None), dentro, t0, tx
    indietro, g = [], sera
    while len(indietro) < 20 and g >= pd.Timestamp("2016-01-01"):
        g -= pd.Timedelta(days=1)
        if g.dayofweek in (6, 0, 1, 2, 3): indietro.append(g)
    e = []
    for g in indietro:
        p, dentro, _, _ = notte_di(g)
        if p is not None and len(dentro) >= 210: e.append(max(dentro.h.max() - p, p - dentro.l.min()) / p)
    s = float(np.median(e))
    p0, dentro, t0, tx = notte_di(sera)
    La, Lv = p0 * (1 - s), p0 * (1 + s)
    fine = (sera + pd.Timedelta(days=1)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    lato = None
    for t, x in dentro[dentro.index < fine].iterrows():
        dd = diff(c, t)
        ha, hv = x.l * (1 + dd) <= La * (1 - dd), x.h >= Lv * (1 + dd)
        if ha or hv: lato = 1 if ha else -1; te = t; de = dd; break
    ent = La if lato > 0 else Lv; S = p0 * (1 - 3 * s) if lato > 0 else p0 * (1 + 3 * s)
    sc = 0.00002; esito = None
    for t, x in dentro[dentro.index >= te].iterrows():
        dd = diff(c, t)
        if (lato > 0 and x.l <= S) or (lato < 0 and x.h * (1 + dd) >= S):
            usc = min(x.o, S) * (1 - sc) if lato > 0 else max(x.o * (1 + dd), S) * (1 + sc)
            esito, tu, dif, sl = "stop", t, de if lato > 0 else dd, sc; break
        if t > te and ((lato > 0 and x.h >= p0 * (1 + dd)) or (lato < 0 and x.l * (1 + dd) <= p0 * (1 - dd))):
            esito, tu, usc, dif, sl = "obiettivo", t, p0, de if lato > 0 else dd, 0.0; break
    if esito is None:
        x = d[d.index >= tx].iloc[0]; tu = d[d.index >= tx].index[0]; dd = diff(c, tu); esito = "ora"
        k = 3 if "GBP" in c and tu.year >= 2020 else 1; sl = sc * k
        if lato > 0: usc = x.o * (1 - sl) * (1 - (dd if k == 3 else 0)); dif = de + (dd if k == 3 else 0)
        else: usc = x.o * (1 + dd * k) * (1 + sl); dif = dd * k
    q = c[3:]
    def fx(t):
        if q == "USD": return 1.0
        k = "GBPUSD" if q == "GBP" else "USD" + q
        v = grezzi(k, t.year); v = v[v.index <= t].c.iloc[-1]
        return v if q == "GBP" else 1 / v
    netto = lato * (usc / ent - 1) * fx(tu) / fx(te)
    notti = int((te.tz_localize("UTC").tz_convert("America/New_York") + pd.Timedelta(hours=7)).date() != (tu.tz_localize("UTC").tz_convert("America/New_York") + pd.Timedelta(hours=7)).date())
    assert notti == 0 and r.interessi == 0
    uguale = te == r.entrata_utc and tu == r.uscita_utc and lato == r.lato and esito == r.uscita and abs(netto - r.netto) < 1e-7 and abs(dif - r.differenza) < 1e-9
    lon = lambda t: t.tz_localize("UTC").tz_convert("Europe/London").strftime("%H:%M")
    ny = lambda t: t.tz_localize("UTC").tz_convert("America/New_York").strftime("%a %d/%m/%Y %H:%M")
    pub.append(f"| {c} | {'compra' if lato > 0 else 'vende'} | {ny(te)} | {tu:%H:%M} / {lon(tu)} | {esito} | {s*100:.4f}% ({len(e)} notti) | {dif*1e4:.3f} | {sl*1e4:.2f} | 0 | {netto*1e4:+.3f} | {r.netto*1e4:+.3f} | {'sì' if uguale else 'NO'} |")
    priv.append(f"{c} sera {sera.date()} P0 {p0} La {La:.6f} Lv {Lv:.6f} stop {S:.6f} entrata {te} {ent:.6f} uscita {tu} {usc:.6f} cambio {fx(te):.5f}->{fx(tu):.5f} netto {netto:.9f}")
testa = "| coppia | lato | riempimento (New York) | uscita (Greenwich / Londra) | tipo | s | differenza, punti base | scarto, punti base | interessi | netto a mano, punti base | netto motore | uguali |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n"
open("forex/ricerca/prova_006/CONTROLLO.txt", "w").write(testa + "\n".join(pub) + "\n")
open("forex/ricerca/dati/p006/mano.txt", "w").write("\n".join(priv) + "\n")
print(testa + "\n".join(pub)); print("\n".join(priv))
