"""Prova 009: tre operazioni a caso (seme fisso) rifatte dai file grezzi, senza usare il motore per i conti."""
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_009.motore import Coppia

rng = np.random.default_rng(20270101)
for c in rng.choice(TUTTE, 3, replace=False):
    ops = Coppia(c).operazioni("A")
    t = ops.iloc[int(rng.integers(len(ops)))]
    d = pd.concat([pd.read_parquet(f"forex/ricerca/dati/minuti/{c}_{a}.parquet") for a in range(2016, 2025) if a >= t.giorno.year - 1 and a <= t.giorno.year])
    d = d[~d.index.duplicated()].sort_index().astype(float)
    ny = d.tz_localize("UTC").tz_convert("America/New_York")
    amp = []
    for g in pd.bdate_range(end=t.giorno - pd.Timedelta(days=1), periods=40)[::-1]:
        f = ny.loc[f"{g.date()} 01:00":f"{g.date()} 11:59"]
        if len(f) >= 300: amp.append(f.h.max() - f.l.min())
        if len(amp) == 14: break
    A = float(np.mean(amp)); g = str(t.giorno.date())
    fa = ny.loc[f"{g} 01:00":f"{g} 01:59"]; H, L = fa.h.max(), fa.l.min()
    dopo = ny.loc[f"{g} 02:00":f"{g} 10:59"]
    finte = dopo[(dopo.h > H + .35 * A) | (dopo.l < L - .35 * A)]
    ent = t.entrata_utc.tz_localize("UTC").tz_convert("America/New_York"); usc = t.uscita_utc.tz_localize("UTC").tz_convert("America/New_York")
    print(f"--- {c} {g} lato {t.lato:+d} | ampiezza {A:.6f} fascia {L:.5f}-{H:.5f} ({len(fa)} minuti) | prima finta NY {finte.index[0]:%H:%M}")
    print("ordine", f"{(H + .14 * A) if t.lato > 0 else (L - .14 * A):.5f}", "protezione", f"{.28 * A:.6f}", "leva", f"{t.leva:.3f}")
    print("entrata NY", f"{ent:%H:%M}", ny.loc[ent, ["o", "h", "l", "c"]].round(5).tolist(), "differenza", f"{spese.differenza(c, [t.entrata_utc])[0]:.6f}", "scarto", spese.scarto(c))
    if pd.notna(t.prima_uscita_utc):
        u1 = t.prima_uscita_utc.tz_localize("UTC").tz_convert("America/New_York")
        print("meta' chiusa NY", f"{u1:%H:%M}", ny.loc[u1, ["o", "h", "l", "c"]].round(5).tolist())
    print("ultima uscita NY", f"{usc:%H:%M}", t.ultima_uscita, ny.loc[usc, ["o", "h", "l", "c"]].round(5).tolist(), "differenza", f"{spese.differenza(c, [t.uscita_utc])[0]:.6f}")
    seg = ny.loc[ent:usc]; print("tra entrata e uscita: massimo", round(seg.h.max(), 5), "minimo", round(seg.l.min(), 5), "notte", bool(t.notte))
    print("motore: lordo", f"{t.lordo:.6f}", "differenza", f"{t.differenza:.6f}", "scarto", f"{t.scarto:.6f}", "interessi", t.interessi, "netto", f"{t.netto:.6f}")
