"""La parte del movimento poco liquido che si spiega con borsa e oro negli stessi passi è notizia? Il resto torna indietro di più? E quanto conta la quantità del flusso."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.rischio1 import tre_voti


def somma(b, serie, w, ore): x = np.clip(np.nan_to_num(np.diff(serie, prepend=np.nan)), -.03, .03) * w; cs = np.cumsum(x); k = np.maximum(b.k, 12 * ore); return np.where(b.ok, cs[k] - cs[k - 12 * ore], 0)


def resto(m, X, n=250):
    """m meno la parte spiegata da X, con pesi imparati sui giorni già finiti."""
    out = m.copy(); sp = np.zeros_like(m)
    for t in range(60, len(m)):
        a = slice(max(0, t - n), t); A = X[a]; be = np.linalg.solve(A.T @ A + 1e-9 * np.eye(X.shape[1]), A.T @ m[a]); sp[t] = X[t] @ be
    return out - sp, sp


if __name__ == "__main__":
    b7, b5 = Banco(P7), Banco(P5); w = np.nan_to_num(tre_voti()); sp = ar.altri_minuti("SPXUSD")["c"]; s5 = np.log(sp).reindex(G - pd.Timedelta(minutes=1), method="ffill", tolerance=pd.Timedelta("60min")).to_numpy(); au = np.log(off("XAUUSD")["mid"]).to_numpy(); f = lambda n, m: scrivi(n, b5.conto(sum(-b7.zeta(x, 3) for x in m)[:, COL] / len(m), 1)); M = {}
    for nome, serie in (("borsa", [s5]), ("oro", [au]), ("borsa e oro", [s5, au])):
        r, s = [], []
        for o in (48, 72): m = b7.mossa(w, o, False); m = m - m.sum(1, keepdims=True) / 8; X = np.stack([somma(b7, q, w, o) for q in serie], 1); a, c = resto(m, X); r.append(a); s.append(c)
        f(f"resto dopo {nome}", r); f(f"parte spiegata da {nome}", s)
    fl = np.abs(off("EURUSD")["fl"].fillna(0).rolling(6, min_periods=1).sum().to_numpy()); q = pd.Series(fl).rolling(288 * 20, min_periods=1440).rank(pct=True).to_numpy(); md = [np.nanmedian(q[w > .5])]
    for n, c in (("flusso piccolo", q < md[0]), ("flusso grande", q >= md[0])): f("base con " + n, [b7.mossa(w * c, o) for o in (48, 72)])
    am = np.abs(b7.DR).mean(1); q = pd.Series(am).rolling(6).mean().rolling(288 * 20, min_periods=1440).rank(pct=True).to_numpy(); md = np.nanmedian(q[w > .5]); [f("base con passi " + n, [b7.mossa(w * c, o) for o in (48, 72)]) for n, c in (("calmi", q < md), ("mossi", q >= md))]
    for cl in (.0005, .001, .002, .005): old = b7.DR; b7.DR = np.clip(old, -cl, cl); f(f"passi tagliati a {1e4 * cl:.0f} pb", [b7.mossa(w, o) for o in (48, 72)]); b7.DR = old
