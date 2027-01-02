"""La forma a sette valute: quanto è delicata la parte del pomeriggio (ore, peso, memoria) e quella delle due valute oceaniche."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.rischio1 import tre_voti

if __name__ == "__main__":
    b7 = Banco(P7); w = np.nan_to_num(tre_voti()); h = np.asarray(loc.hour + loc.minute / 60); z3 = (segnale(b7, w, 48) + segnale(b7, w, 72)) / 2; OC = [2, 3]; t = lambda z: (lambda m: f"{m['t']:.2f}/{min(m['anni']):.0f}")(misura(b7.conto(z, 1)[0]))
    def sette(a, c, o, k=.5, kk=1.0, oc="solo"): p = segnale(b7, (h >= a) & (h < c), o); u = z3 + k * p; u[:, OC] = kk * p[:, OC] if oc == "solo" else u[:, OC]; return u
    print("ore x memoria (t/anno peggiore)", pd.DataFrame({o: {f"{a}-{c}": t(sette(a, c, o)) for a, c in ((13, 16), (13, 17), (14, 16), (14, 17), (14.5, 17), (15, 16), (15, 16.5), (15, 17), (15.5, 17), (16, 17), (15, 18), (15, 19))} for o in (24, 48, 72, 96)}).to_string(), sep="\n")
    print("peso per tutte x peso oceaniche", pd.DataFrame({kk: {k: t(sette(15, 17, 48, k, kk)) for k in (0, .25, .5, .75, 1)} for kk in (0, .5, 1, 1.5)}).to_string(), sep="\n")
    scrivi("sette 15-17 48 ore", b7.conto(sette(15, 17, 48), 1)); scrivi("  solo le oceaniche", b7.conto(sette(15, 17, 48) * np.isin(range(7), OC), 1)); scrivi("  solo le altre cinque", b7.conto(sette(15, 17, 48) * ~np.isin(range(7), OC), 1))
    rng = np.random.default_rng(3); q = []
    for _ in range(40): g = int(rng.integers(30, 1200)); p = np.roll(segnale(b7, (h >= 15) & (h < 17), 48), g, 0); u = z3 + .5 * p; u[:, OC] = p[:, OC]; q.append(misura(b7.conto(u, 1)[0])["t"])
    print("parte del pomeriggio spostata di giorni a caso: t medio", np.mean(q).round(2), "massimo", np.max(q))
    R = np.nan_to_num(np.clip(b7.R / b7.vol, -5, 5)); p = segnale(b7, (h >= 15) & (h < 17), 48); tt = lambda x: round(float(x.mean() / x.std() * np.sqrt(len(x))), 1); print("pomeriggio per valuta e anno", {v: [tt((p * R)[ANNI == a][:, i]) for a in range(2016, 2021)] + [tt((p * R)[60:, i])] for i, v in enumerate(P7)})
