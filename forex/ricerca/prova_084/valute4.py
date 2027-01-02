"""Il salto del fine settimana, il giorno della settimana, le misure del prezzo da solo come voto di liquidità, sterlina e metalli quando ci sono, ribilanciare due volte al giorno."""
import sys, numpy as np, pandas as pd
from forex.ricerca.prova_084.valute1 import *
from forex.ricerca.prova_084.valute3 import memoria


def rango(x, lis=6, n=288 * 20): return pd.Series(np.asarray(x, float)).rolling(lis, min_periods=1).mean().rolling(n, min_periods=n // 4).rank(pct=True).to_numpy()


if __name__ == "__main__":
    nomi = sys.argv[1].split(","); VV = {n: voti(n) for n in nomi}; comp = {n: ((x.att + x.prof + x["diff"]) / 3).to_numpy() for n, x in VV.items()}; v = comp["EURUSD"]; b = Banco(); f = lambda n, z, t=1, bb=b, **k: scrivi(n, bb.conto(z, t, **k)); base = -b.zeta(b.mossa(v < .2, 72)); f("base", base)
    Cf = pd.DataFrame(C[:, b.J].astype(float)).ffill().to_numpy(); d2 = np.clip(np.nan_to_num(np.diff(Cf, axis=0, prepend=np.nan)), -.03, .03) * b.seg; old = b.DR; sal = np.diff(np.load(TMP / "g.npy"), prepend=0) > 3.6e12 * 24; sal = np.convolve(sal, np.ones(13))[:len(sal)] > 0      # primo passo dopo il fine settimana (fino a un'ora)
    b.DR = d2; f("con salto del fine settimana se illiquido", -b.zeta(b.mossa(v < .2, 72))); f("salto sempre dentro", -b.zeta(b.mossa((v < .2) | sal, 72))); f("solo il salto", -b.zeta(b.mossa(sal, 72))); f("senza salto", -b.zeta(b.mossa((v < .2) & ~sal, 72))); b.DR = old
    for g in range(5):
        m = (GG.dayofweek == g); x, gg, c, e = b.conto(base, 1); print("giorno", g, round(1e4 * gg[m].mean(), 1), round(1e4 * c[m].mean(), 1), end=" | ")
    print(); pv = np.abs(np.nan_to_num(C[:, JT(PRINCIPALI)] - np.roll(C[:, JT(PRINCIPALI)], 1, 0))).mean(1); mi = np.asarray(loc.hour * 60 + loc.minute); amp = rango(pv, 6)
    f("voto dal solo prezzo: ampiezza bassa <.2", -b.zeta(b.mossa(amp < .2, 72))); f("ampiezza bassa <.35", -b.zeta(b.mossa(amp < .35, 72))); f("orologio 16-19", -b.zeta(b.mossa((mi >= 960) & (mi < 1140), 72))); f("orologio 17-19", -b.zeta(b.mossa((mi >= 1020) & (mi < 1140), 72))); f("orologio 17-20", -b.zeta(b.mossa((mi >= 1020) & (mi < 1200), 72)))
    for n in nomi[1:]: f("voto da " + n, -b.zeta(b.mossa(comp[n] < .2, 72)))
    if len(nomi) > 1:
        m = np.nanmean(np.stack(list(comp.values())), 0); [f(f"media di tutti < {q}", -b.zeta(b.mossa(m < q, 72))) for q in (.15, .2, .25)]; n = sum((x < .2).astype(float) for x in comp.values()); f("somma dei voti", -b.zeta(b.mossa(n, 72)))
