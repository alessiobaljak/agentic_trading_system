"""Tre operazioni a caso (seme 13), di coppie diverse, rifatte dai file grezzi senza il motore."""
import numpy as np, pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
from forex.ricerca import dati
from forex.ricerca.coppie import PRINCIPALI, INCROCI, G10
from forex.ricerca.prova_013.motore import segnali, operazioni

rng = np.random.default_rng(13)
tab = pd.read_csv("forex/ricerca/differenze.csv")
LON, NY, UTC = ZoneInfo("Europe/London"), ZoneInfo("America/New_York"), ZoneInfo("UTC")
for c in rng.choice(PRINCIPALI + INCROCI, 3, replace=False):
    m = dati.minuti(c); ops, _ = operazioni(c, m, segnali(m), "A")
    op = ops.iloc[int(rng.integers(len(ops)))]
    g = op.giorno
    u = lambda h, mi: datetime(g.year, g.month, g.day, h, mi, tzinfo=LON).astimezone(UTC).replace(tzinfo=None)
    raw = pd.concat([pd.read_parquet(f) for f in sorted(Path("forex/ricerca/dati/minuti").glob(f"{c}_{g.year}*.parquet"))]).sort_index()
    ora = raw[(raw.index >= u(15, 0)) & (raw.index < u(16, 0))]
    ap, ch = float(ora.o.iloc[0]), float(ora.c.iloc[-1]); corpo = abs(ch - ap); lato = -1 if ch > ap else 1
    prec = []
    cal = dati.calendario(); pos = cal.get_loc(g)
    allr = pd.concat([pd.read_parquet(f) for a in {g.year, g.year - 1} if a >= 2016 for f in sorted(Path("forex/ricerca/dati/minuti").glob(f"{c}_{a}*.parquet"))]).sort_index()
    for x in cal[max(0, pos - 60):pos]:
        a = datetime(x.year, x.month, x.day, 15, tzinfo=LON).astimezone(UTC).replace(tzinfo=None)
        w = allr.loc[a:a + timedelta(minutes=59)]
        if len(w) >= 40: prec.append(abs(float(w.c.iloc[-1]) - float(w.o.iloc[0])))
    def diff(t):
        n = t.replace(tzinfo=UTC).astimezone(NY)
        q = tab[(tab.coppia == c) & (tab.giorno == n.weekday()) & (tab.ora == n.hour)].set_index("anno").media
        return max(q.get(n.year, q.median()), q.median()) + 0.0001
    sc = 0.00002 if {c[:3], c[3:]} <= G10 else 0.0001
    dopo = raw[raw.index >= u(16, 5)]; te = dopo.index[0].to_pydatetime(); o = float(dopo.o.iloc[0])
    E = o * (1 + diff(te) + sc) if lato > 0 else o * (1 - sc)
    L = E - lato * corpo; X = None
    for t, r in dopo.iterrows():
        t = t.to_pydatetime(); d = diff(t)
        if t >= u(17, 0):
            X = float(r.o) * (1 - sc) if lato > 0 else float(r.o) * (1 + d + sc); tipo = "ore 17"; break
        q = float(r.o) if lato > 0 else float(r.o) * (1 + d)
        if (q <= L if lato > 0 else q >= L):
            X = q * (1 - sc) if lato > 0 else q * (1 + sc); tipo = "protezione saltata"; break
        if (float(r.l) <= L if lato > 0 else float(r.h) * (1 + d) >= L):
            X = L * (1 - sc) if lato > 0 else L * (1 + sc); tipo = "protezione"; break
    netto = lato * (X / E - 1)
    print(f"{c} {g.date()} lato {lato:+d} candela {ap:.5f}->{ch:.5f} corpo {corpo:.5f} mediana {np.median(prec):.5f} ({len(prec)}) rapporto {corpo/np.median(prec):.2f}")
    print(f"  entrata {te:%H:%M} GMT vendita {o:.5f} diff {diff(te)*100:.4f}% scarto {sc*100:.3f}% prezzo {E:.5f} protezione {L:.5f}")
    print(f"  uscita {t:%H:%M} GMT ({tipo}) prezzo {X:.5f} diff {diff(t)*100:.4f}% netto mano {netto*100:.5f}% motore {op.netto*100:.5f}% interessi {op.interessi}")
