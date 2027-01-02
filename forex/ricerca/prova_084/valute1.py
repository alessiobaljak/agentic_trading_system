"""Livello delle valute: alle 19 di New York un peso per ogni valuta contro il dollaro (7 principali, poi corone), dal movimento della sera, del giorno e dal voto di liquidità; posizioni che si compensano fra un giorno e l'altro."""
import itertools, sys, numpy as np, pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_084.serate import *
from forex.ricerca.prova_084.attivita2 import voti

VAL = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "JPY": ("USDJPY", -1), "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1), "SEK": ("USDSEK", -1), "NOK": ("USDNOK", -1)}


class Banco:
    def __init__(s, val=("EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD"), en=19):
        s.val = list(val); cc = [VAL[v][0] for v in s.val]; s.seg = np.array([VAL[v][1] for v in s.val]); s.J = JT(cc); s.i0 = idx(en); s.ok = np.isfinite(s.i0); s.k = np.where(s.ok, s.i0, 600).astype(int)
        e = pd.DataFrame(prendi(E, s.i0, s.J)).ffill().to_numpy(); s.R = np.vstack([np.diff(e, axis=0), np.zeros((1, len(s.J)))]) * s.seg; s.R = np.nan_to_num(s.R)      # rendimento da oggi alle 19 a domani alle 19
        s.meta = np.nan_to_num(prendi(D, s.i0, s.J) / 2 + prendi(S, s.i0, s.J), nan=5e-4); s.nc = np.stack([spese.notte(c, GG, int(x)) for c, x in zip(cc, s.seg)], 1); s.nv = np.stack([spese.notte(c, GG, -int(x)) for c, x in zip(cc, s.seg)], 1)
        s.DR = np.clip(np.nan_to_num(np.diff(C[:, s.J].astype(float), axis=0, prepend=np.nan)), -.03, .03) * s.seg; s.vol = np.sqrt(pd.DataFrame(s.R ** 2).rolling(60, min_periods=20).mean().shift(2).to_numpy())

    def mossa(s, peso, ore=24, contro_media=True):
        cs = np.cumsum(s.DR * np.nan_to_num(np.asarray(peso, float))[:, None], 0); k = np.maximum(s.k, 12 * ore); m = cs[k] - cs[k - 12 * ore]; m[~s.ok] = 0
        if contro_media: m = m - m.sum(1, keepdims=True) / (m.shape[1] + 1)          # contro la media di tutte, dollaro compreso
        return m

    def zeta(s, m, taglio=4): return np.clip(np.nan_to_num(m / np.sqrt(pd.DataFrame(m ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy())), -taglio, taglio)

    def conto(s, seg, tenuta=3, rischio=.01, leva=4.5, banda=0.0, neutro=False, mult=1.0):
        """seg = voto per valuta; media mobile di `tenuta` giorni; pesi per rischio uguale."""
        a = pd.DataFrame(seg).rolling(tenuta, min_periods=1).mean().to_numpy(); w = np.nan_to_num(a * rischio / s.vol / np.sqrt(len(s.val)));
        if neutro: w = w - w.mean(1, keepdims=True)
        w *= np.minimum(1, leva / np.maximum(np.abs(w).sum(1), 1e-9))[:, None]
        if banda:
            q = np.zeros_like(w); q[0] = w[0]
            for t in range(1, len(w)): d = w[t] - q[t - 1]; q[t] = np.where(np.abs(d) > banda, w[t] - np.sign(d) * banda * 0, q[t - 1])
            w = q
        dw = np.diff(w, axis=0, prepend=0); g = (w * s.R).sum(1); c = (np.abs(dw) * s.meta * mult).sum(1) - (np.where(w > 0, s.nc, s.nv) * np.abs(w)).sum(1); return g - c, g, c, np.abs(w).sum(1)


def scrivi(nome, r): 
    x, g, c, e = r; m = misura(x); lg = g.mean() / g.std() * np.sqrt(len(g)); print(f"{nome:44s} t={m['t']:5.2f} t-5={m['t-5']:5.2f} lordo t={lg:5.2f} anno={m['anno%']:6.1f} disc={m['disc%']:6.1f} lev={e.mean():.2f} spese={100 * c.sum() / 5:.1f} {[float(a) for a in m['anni']]}", flush=True)


if __name__ == "__main__":
    V = voti("EURUSD"); v = ((V.att + V.prof + V["diff"]) / 3).to_numpy(); sera = np.asarray((loc.hour >= 15) & (loc.hour < 19)); b = Banco(); pesi = {"sera": sera, "liq<.2": v < .2, "liq<.15 o sera": (v < .15) | sera, "giorno": ~sera, "sera liq<.5": sera & (v < .3)}
    for nome, pe in pesi.items():
        for cm in (True, False):
            z = b.zeta(b.mossa(pe, 24, cm)); s = 1 if nome == "giorno" else -1
            for f, zz in (("lin", z), ("|z|>1", np.where(np.abs(z) > 1, z, 0))):
                for te in (1, 3, 5): scrivi(f"{nome} {'contro media' if cm else 'contro dollaro'} {f} {te}g", b.conto(s * zz, te))
