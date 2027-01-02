"""Casa e fuori casa, le forme: ore, memoria, voto delle offerte dentro le ore fuori casa, e quanto cambiano le ore di casa."""
import numpy as np, pandas as pd
import forex.ricerca.prova_084.casa1 as c1
from forex.ricerca.prova_084.casa1 import *

if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = np.nan_to_num(tre_voti()); e = np.nan_to_num(morb(comp("EURUSD"))); h = np.asarray(loc.hour + loc.minute / 60); H = dentro_casa(h); f = lambda a, c: (h >= a) & (h < c)
    S = lambda W, oo=(48, 72): -sum(b7.zeta(mossa2(b7, W, o), 3) for o in oo) / len(oo); t = lambda z: (lambda m: f"{m['t']:.2f}/{m['t-5']:.2f}/{min(m['anni']):.0f}")(misura(b7.conto(z, 1)[0]))
    print("fuori casa, ore x memoria (t / t senza 5 giorni / anno peggiore)"); print(pd.DataFrame({str(oo): {f"{a}-{c}": t(S(~H * f(a, c)[:, None], oo)) for a, c in ((12, 20), (14, 20), (15, 18), (15, 19), (15, 20), (15, 21), (16, 20), (16.5, 20), (17, 20))} for oo in ((48,), (72,), (48, 72), (24, 48, 72))}).to_string())
    liq = {"voto": w, "voto o 15-17": np.maximum(w, f(15, 17)), "voto + mezzo 15-17": w + .5 * f(15, 17), "voto x 15-20": w * f(15, 20), "15-20 x (1 + voto)": f(15, 20) * (1 + w), "15-20 x (.5 + voto euro)": f(15, 20) * (.5 + e), "voto o 15-20": np.maximum(w, f(15, 20)), "15-20 + voto": f(15, 20) + w}
    for n, p in liq.items(): z = S(~H * p[:, None]); scrivi("fuori casa, " + n, b7.conto(z, 1))
    z0 = S(~H * f(15, 20)[:, None]); scrivi("fuori casa 15-20, 5 valute", b5.conto(z0[:, COL], 1)); ca = -b7.zeta(mossa2(b7, H, 48), 3); [scrivi(f"fuori casa 15-20 + {k} x in casa seguito", b7.conto(z0 - k * ca, 1)) for k in (.2, .4, .6)]; no = np.ones_like(H); scrivi("15-20 senza distinguere la casa", b7.conto(S(no * f(15, 20)[:, None]), 1))
    base = dict(c1.CASA); q = {}
    for v, al in (("AUD", [(16, 1), (18, 2), (19, 3)]), ("NZD", [(15, 23), (17, 1), (18, 1)]), ("JPY", [(18, 2), (20, 3)]), ("CAD", [(8, 16), (7, 18), (8, 20)])):
        for x in al: c1.CASA.clear(); c1.CASA.update({**base, v: x}); q[f"{v} {x}"] = t(S(~dentro_casa(h) * f(15, 20)[:, None]))
    c1.CASA.clear(); c1.CASA.update(base); print("altre ore di casa", q)
