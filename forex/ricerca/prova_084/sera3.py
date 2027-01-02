"""La sera 15-19: pesi, filtri dalle offerte dell'euro-dollaro, misure del prezzo per confronto, livello della valuta contro la media delle altre."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *

V8 = "USD EUR GBP JPY CHF AUD NZD CAD".split()


def forza(ia, i0):
    """movimento di ogni valuta contro la media delle 8 (dalle 7 principali)."""
    q = {"USD": 0}; 
    for c in PRINCIPALI: q[c[:3] if c[3:] == "USD" else c[3:]] = (1 if c[3:] == "USD" else -1) * (prendi(C, i0, JT([c])) - prendi(C, ia, JT([c])))[:, 0]
    m = np.stack([np.broadcast_to(q[v], len(GG)).astype(float) for v in V8], 1); return m - m.mean(1, keepdims=True)


def stampa(nome, x, g, c, e): m = misura(x, g, c, e); print(f"{nome:46s}", " ".join(f"{k}={v}" for k, v in m.items()), flush=True)


if __name__ == "__main__":
    ia, i0, i1 = idx(15, -1), idx(19), idx(15, 2); cc = H8; J = JT(cc); z, r = zeta(ia, i0, J); z = np.nan_to_num(z); a = np.abs(z); s = -np.sign(z); L = 1 / 3
    f = lambda nome, p, cc=cc: stampa(nome, *conto(p, i0, i1, cc, 3, 5 / 3))
    f("base z>1.5", s * (a > 1.5) * L); rv = prendi(C, idx(19), J) - prendi(C, idx(19, -1), J); vg = np.sqrt(pd.DataFrame(rv ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy()); iv = np.nan_to_num(.005 / vg)
    f("z>1.5 / vol", s * (a > 1.5) * L * iv); f("z>1 / vol", s * (a > 1) * L * iv); f("z lineare / vol", s * np.clip(a, 0, 4) * .1 * iv); f("(z-1)+ / vol", s * np.clip(a - 1, 0, 3) * L * .7 * iv)
    k = np.abs(r) / vg; f("mossa > 0.5 vol del giorno", s * (k > .5) * L); f("mossa > 0.35 vol", s * (k > .35) * L); f("mossa > 0.5 vol, /vol", s * (k > .5) * L * iv)
    att = rel(np.log(conta("EURUSD", "n", ia, i0))); sp = rel(np.log(conta("EURUSD", "dmn", ia, i0) / conta("EURUSD", "n", ia, i0))); pro = rel(np.log((conta("EURUSD", "qan", ia, i0) + conta("EURUSD", "qvn", ia, i0)) / conta("EURUSD", "n", ia, i0)))
    for q in (-.5, 0, .5, 1): f(f"z>1.5 con attivita euro > {q}", s * (a > 1.5) * L * (att > q)[:, None]); f(f"z>1 con attivita euro > {q}", s * (a > 1) * L * (att > q)[:, None])
    f("z>1 con differenza euro > 0", s * (a > 1) * L * (sp > 0)[:, None]); f("z>1 con profondita euro < 0", s * (a > 1) * L * (pro < 0)[:, None])
    am = np.nanmean(a, 1); f("z>1 con mossa media delle coppie > 1", s * (a > 1) * L * (am > 1)[:, None])
    F = forza(ia, i0); Z = np.nan_to_num(F / np.sqrt(pd.DataFrame(F ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy())); B = np.array([V8.index(c[:3]) for c in cc]); Q = np.array([V8.index(c[3:]) for c in cc]); dz = Z[:, B] - Z[:, Q]
    for so in (1.5, 2, 2.5, 3): f(f"forza base-quota > {so}", -np.sign(dz) * (np.abs(dz) > so) * L)
    f("z>1.5 e forza > 2", s * (a > 1.5) * (np.abs(dz) > 2) * (np.sign(dz) == -s) * L)
    for g in range(5): f("z>1.5 giorno " + "lun mar mer gio ven".split()[g], s * (a > 1.5) * L * (GG.dayofweek == g).to_numpy()[:, None])
