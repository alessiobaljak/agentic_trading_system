"""Punto 2: prezzo d'acquisto ricostruito (vendita x (1+tabella)) contro quello vero degli scambi, quando conta: dopo una punta in giù, per gli ordini in attesa, alle 17:00. python3 -m forex.revisioni.repro.strumenti_esecuzione"""
import numpy as np, pandas as pd
from pathlib import Path
from forex.ricerca import spese, dati
T = Path("forex/ricerca/dati/revisione"); pd.set_option("display.width", 250); A, B = [], []
for f in sorted(T.glob("tick_*.parquet")):
    _, c, am = f.stem.split("_"); t = pd.read_parquet(f); t = t[t.utc.notna()]; k = t.utc.dt.floor("min").to_numpy()
    b = t.bid.groupby(k).agg(["first", "max", "min", "last"]).set_axis(list("ohlc"), axis=1); a = t.ask.groupby(k).agg(["first", "max", "min", "last"]).set_axis(["ao", "ah", "al", "ac"], axis=1)
    m = b.join(a); g = pd.DatetimeIndex(m.index); d = spese.differenza(c, g); ric = spese.RICARICO; s = spese.scarto(c); ny = g.tz_localize("UTC").tz_convert("America/New_York"); cal = ~((ny.hour == 17) | (ny.hour == 16) & (ny.minute >= 55))
    vero = m.ao / m.o - 1 + ric; r5 = m.c / m.c.shift(5) - 1; z = r5 / r5.rolling(1440, min_periods=300).std(); giu, su = (z.shift(1) < -3).to_numpy() & cal, (z.shift(1) > 3).to_numpy() & cal
    A.append(dict(coppia=c, mese=am, tutti=f"{vero[cal].mean() * 1e4:.2f}/{d[cal].mean() * 1e4:.2f}", n_giu=int(giu.sum()), dopo_giu=f"{vero[giu].mean() * 1e4:.2f}/{d[giu].mean() * 1e4:.2f}", dopo_su=f"{vero[su].mean() * 1e4:.2f}/{d[su].mean() * 1e4:.2f}", errore_a_favore_pb=round(float((vero[giu] - d[giu]).mean() * 1e4), 2)))
    # ordine d'acquisto a limite, livello = prezzo d'acquisto di adesso meno L, vale 60 minuti; eseguito nel modello se l x (1+d) <= livello x (1-scarto); nel vero se l'acquisto minimo (più ricarico) <= livello
    i = np.arange(0, len(m) - 61, 7); al, lo = m.al.to_numpy() * (1 + ric), m.l.to_numpy() * (1 + d); va = np.lib.stride_tricks.sliding_window_view(al, 60).min(1); ml = np.lib.stride_tricks.sliding_window_view(lo, 60).min(1); notte = ~cal; nn = np.lib.stride_tricks.sliding_window_view(notte, 60).any(1)
    for L in (10e-4, 20e-4):
        lv = m.ac.to_numpy()[i] * (1 + ric) * (1 - L); mod, ver = ml[i + 1] <= lv * (1 - s), va[i + 1] <= lv; q = ~nn[i + 1]
        # protezione di chi ha venduto: acquisto sopra il livello di L
        ah, hm = m.ah.to_numpy() * (1 + ric), m.h.to_numpy() * (1 + d); vh = np.lib.stride_tricks.sliding_window_view(ah, 60).max(1); mh = np.lib.stride_tricks.sliding_window_view(hm, 60).max(1); ls = m.ac.to_numpy()[i] * (1 + ric) * (1 + L)
        B.append(dict(coppia=c, mese=am, livello_pb=L * 1e4, ore="normali", n=int(q.sum()), eseguiti_modello=mod[q].mean(), eseguiti_veri=ver[q].mean(), falsi=(mod & ~ver)[q].sum() / max(1, mod[q].sum()), persi=(ver & ~mod)[q].sum() / max(1, ver[q].sum()), stop_modello=(mh[i + 1] >= ls)[q].mean(), stop_veri=(vh[i + 1] >= ls)[q].mean(), ore17_mod=mod[~q].mean(), ore17_veri=ver[~q].mean(), ore17_stop_mod=(mh[i + 1] >= ls)[~q].mean(), ore17_stop_veri=(vh[i + 1] >= ls)[~q].mean()))
print("differenza vera (ricarico compreso) / tabella, punti base, fuori dalle 16:55-17:59"); print(pd.DataFrame(A).to_string(index=False)); print("ordini in attesa per 60 minuti"); print(pd.DataFrame(B).round(3).to_string(index=False))
