"""Revisione 028/029: condizione 2 della 029 rifatta (giorni di decisione contro tutti gli altri), ore di entrata e uscita spostate, pesi di eventi, anni e coppie."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import math, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from forex.revisioni.repro.p028_conti import R, T, COPPIE, mio, grezzi, esegui, utc
from forex.revisioni.repro.p028_esami import cal, netti, t_nw
P = {c: grezzi(c) for c in COPPIE}
def welch(a, b): return (a.mean() - b.mean()) / math.sqrt(a.var() / len(a) + b.var() / len(b))
PER = {"2000-2012": (2000, 2012), "2013-2015": (2013, 2015), "2016-2024": (2016, 2024)}
alt = cal(2000, 2024)[1:].difference(mio)
o = pd.concat([esegui(c, P[c], alt) for c in COPPIE]); o.to_parquet(T / "altri_giorni.parquet")
x = pd.read_parquet(T / "mie_operazioni.parquet")
for n, (a, b) in PER.items():
    ev = x[x.data.dt.year.between(a, b)].groupby("data").lordo.mean().reindex(mio[(mio.year >= a) & (mio.year <= b)], fill_value=0.0)
    g = alt[(alt.year >= a) & (alt.year <= b)]; al = o[o.data.dt.year.between(a, b)].groupby("data").lordo.mean().reindex(g, fill_value=0.0)
    sole = x[x.data.dt.year.between(a, b)].groupby("data").lordo.mean(); stessi = al[al.index.dayofweek.isin([1, 2, 3])]
    print(f"{n}: per unità investita, decisioni {ev.mean()*100:.4f}% ({len(ev)}), altri {al.mean()*100:.4f}% ({len(al)}), t {welch(ev, al):.2f}; contro i soli martedì, mercoledì e giovedì t {welch(ev, stessi):.2f} (media {stessi.mean()*100:.4f}%); mediana decisioni {sole.median()*100:.3f}%, in guadagno {100*(sole > 0).mean():.0f} su 100; senza i 5 migliori media {ev.sort_values().iloc[:-5].mean()*100:.4f}%, t {welch(ev.sort_values().iloc[:-5], al):.2f}; senza 5 migliori e 5 peggiori {ev.sort_values().iloc[5:-5].mean()*100:.4f}%")
    # scelta a caso di altrettanti giorni: quante volte si arriva alla stessa media
    rng = np.random.default_rng(7); k = np.array([rng.choice(al.to_numpy(), len(ev), replace=False).mean() for _ in range(20000)]); print(f"     giorni a caso con media uguale o più alta: {100*(k >= ev.mean()).mean():.2f} su 100")
    # con la volatilità della settimana intorno: media divisa per la dispersione dei 20 giorni prima
    tutti = pd.concat([sole, o[o.data.dt.year.between(a, b)].groupby("data").lordo.mean()]).sort_index(); sd = tutti.rolling(40, min_periods=20).std().shift(1); z = (tutti / sd).dropna(); ze, za = z[z.index.isin(mio)], z[~z.index.isin(mio)]
    print(f"     in unità di dispersione dei 40 giorni prima: decisioni {ze.mean():.3f}, altri {za.mean():.3f}, t {welch(ze, za):.2f}; dispersione nei giorni di decisione {ze.std():.2f} contro {za.std():.2f}")
# ore spostate
print("lordo e netto per evento sull'unità investita (punti base), entrata -> uscita; netto con la differenza media delle 16 x1 (2016-24) e x2 (2000-12)")
for hi, ho in (((16, 0), (16, 0)), ((15, 0), (16, 0)), ((13, 36), (16, 0)), ((11, 12), (16, 0)), ((18, 24), (16, 0)), ((20, 48), (16, 0)), ((16, 0), (15, 0)), ((16, 0), (15, 30)), ((16, 0), (16, 30)), ((16, 0), (13, 36)), ((16, 0), (18, 24)), ((16, 0), (20, 48)), ((15, 30), (15, 30)), ((15, 0), (15, 0)), ((16, 30), (16, 30)), ((14, 30), (14, 0))):
    r = []
    for a, b, v in ((2000, 2012, 2), (2013, 2015, 1), (2016, 2024, 1)):
        q = pd.concat([esegui(c, P[c], mio[(mio.year >= a) & (mio.year <= b)], hi, ho) for c in COPPIE]); q["netto"] = netti(q, "029", v); e = q.groupby("data")[["lordo", "netto"]].mean(); an = e.netto.groupby(e.index.year).sum(); r.append(f"{a}-{b}: {e.lordo.mean()*1e4:5.1f} / {e.netto.mean()*1e4:5.1f} t {e.netto.mean()/e.netto.std()*math.sqrt(len(e)):4.1f} perdita {(an <= 0).sum()}")
    print(f"  {hi[0]:02d}:{hi[1]:02d} -> {ho[0]:02d}:{ho[1]:02d} | " + " | ".join(r), flush=True)
