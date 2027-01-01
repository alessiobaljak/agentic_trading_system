"""Controllo a mano: tre operazioni scelte con seme fisso, rifatte dai minuti grezzi senza usare il motore per i conti."""
import numpy as np, pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_041 import motore as mo

COPPIE = ["EURUSD", "USDJPY"]
cal = dati.calendario()
M = mo.Mercato(COPPIE, range(2015, 2025), cal, "2016-01-01", "2024-12-31")
r = mo.conto(M, 4, COPPIE)
rng = np.random.default_rng(41)
op = r["op"]


def notturne(o): return o["cx"] > o["ci"]


scelte = []
for filtro in (lambda o: o["lato"] == 1 and o["c"] == "EURUSD" and notturne(o) and o["motivo"] != "protezione",
               lambda o: o["lato"] == -1 and o["c"] == "USDJPY" and notturne(o) and o["motivo"] != "protezione",
               lambda o: o["motivo"] == "protezione"):
    f = [o for o in op if filtro(o)]
    scelte.append(f[rng.integers(len(f))])

for o in scelte:
    c = o["c"]
    p = M.coppie[c]
    m = dati.minuti(c, range(2015, 2025))
    ny = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    loc = ny + pd.Timedelta(hours=7)
    w = m.set_axis(loc)
    k = w.resample("4h").agg(dati.AGG).dropna()
    ore = w.o.resample("1h").count()
    k = k[(ore >= 15).resample("4h").sum().reindex(k.index) >= 4]
    K = (100 * (k.c - k.l.rolling(5).min()) / (k.h.rolling(5).max() - k.l.rolling(5).min())).rolling(3).mean()
    gg = w.groupby(loc.normalize()).agg(dati.AGG)
    gg["n"] = w.groupby(loc.normalize()).size()
    gg = gg[(gg.n >= 60) & (gg.index.dayofweek < 5)]
    macd = gg.c.ewm(span=12, adjust=False).mean() - gg.c.ewm(span=26, adjust=False).mean()
    ist = macd - macd.ewm(span=9, adjust=False).mean()
    te, tx = pd.Timestamp(o["ti"], unit="m"), pd.Timestamp(o["tx"], unit="m")
    le, lx = loc[m.index.get_loc(te)], loc[m.index.get_loc(tx)]
    prima = ist[ist.index < le.normalize()].iloc[-2:]
    s = spese.scarto(c)
    i_k = k.index.searchsorted(le.floor("4h"))
    print(f"=== {c} lato {o['lato']:+d} uscita per {o['motivo']} | entrata {te} UTC ({le - pd.Timedelta(hours=7)} NY) | uscita {tx} UTC ({lx - pd.Timedelta(hours=7)} NY)")
    print(" istogramma altro ieri, ieri:", [round(float(x), 6) for x in prima])
    for j in range(i_k - 5, i_k):
        print(f"  candela {k.index[j] - pd.Timedelta(hours=7)} NY  h {k.h.iloc[j]:.5f} l {k.l.iloc[j]:.5f} c {k.c.iloc[j]:.5f} K {K.iloc[j]:.1f}")
    me = m.loc[te]
    dif = lambda t: float(spese.differenza(c, [t])[0])
    print(f" minuto d'entrata o {me.o:.5f} h {me.h:.5f} l {me.l:.5f} | E motore {o['E']:.6f} | differenza {dif(te):.6f} scarto {s} notizia {o['notizia']}")
    mx = m.loc[tx]
    print(f" minuto d'uscita  o {mx.o:.5f} h {mx.h:.5f} l {mx.l:.5f} | differenza {dif(tx):.6f} | netto motore {o['netto']:.6f} lordo {o['lordo']:.6f}")
    giorni = cal[o["ci"]:o["cx"]]
    t = spese.tassi().reindex(giorni)
    for g in giorni:
        a, b = t.loc[g, c[:3]], t.loc[g, c[3:]]
        tripla = 3 if g.dayofweek == 2 else 1
        print(f"   notte {g.date()} {g.day_name()[:3]}: tasso {c[:3]} {a:.4%} {c[3:]} {b:.4%} -> {(o['lato'] * (a - b) - 0.0075) / 360 * tripla:.7%}")
        if g - giorni[0] > pd.Timedelta(days=4): break
    print(f" somma interessi motore {o['interessi']:.7%} su {len(giorni)} passaggi; ricalcolo {sum((o['lato'] * (t.loc[g, c[:3]] - t.loc[g, c[3:]]) - 0.0075) / 360 * (3 if g.dayofweek == 2 else 1) for g in giorni):.7%}")
    lato = o["lato"]
    inizio = le.floor("4h")
    prima2 = k.iloc[i_k - 2:i_k]
    dentro = w[(loc >= inizio) & (loc < le)]
    if lato == 1:
        S = min(prima2.l.min(), dentro.l.min() if len(dentro) else np.inf) * (1 - s)
        R = o["E"] - S
        tocca, meta = m.l.astype(float), m.h.astype(float)
    else:
        S = max(prima2.h.max(), dentro.h.max() if len(dentro) else -np.inf) * (1 + s) * (1 + dif(te))
        R = S - o["E"]
        dopo = m.loc[te:tx]
        fattore = 1 + spese.differenza(c, dopo.index)
        tocca, meta = dopo.h * fattore, dopo.l * fattore
    seg = m.loc[te:tx].index
    oltre = meta.loc[seg[1:]] >= o["E"] + R if lato == 1 else meta.loc[seg[1:]] <= o["E"] - R
    t_meta = oltre.idxmax() if oltre.any() else None
    prima_s = tocca.loc[seg] <= S if lato == 1 else tocca.loc[seg] >= S
    if t_meta is not None:
        prima_s = prima_s & (seg <= t_meta)
        poi = (tocca.loc[seg] <= o["E"] if lato == 1 else tocca.loc[seg] >= o["E"]) & (seg > t_meta)
    else:
        poi = prima_s & False
    uscita_p = prima_s.idxmax() if prima_s.any() else (poi.idxmax() if poi.any() else None)
    print(f" protezione S {S:.6f} (notizie non triplicate nel ricalcolo) | pareggio raggiunto {t_meta} | prima toccata {uscita_p}")
    print(" istogramma giorno d'entrata e precedente:", [round(float(x), 6) for x in ist[ist.index <= le.normalize()].iloc[-2:]])
    for j in range(i_k, min(k.index.searchsorted(lx.floor("4h")) + 1, i_k + 6)):
        if j < len(k):
            print(f"   durante: candela {k.index[j] - pd.Timedelta(hours=7)} NY h {k.h.iloc[j]:.5f} l {k.l.iloc[j]:.5f} K {K.iloc[j]:.1f}")
