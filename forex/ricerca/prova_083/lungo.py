"""Ricerca: conto lungo sui cambi BCE 2008-2020 (spese medie del 2016-2020 alle 11:00, margine dell'intermediario pagato, differenza dei tassi NON contata perche' prima del 2016 non c'e')."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.comune import lab
from forex.ricerca.prova_083.lab import stat


class Lungo:
    def __init__(s, cop, inizio="2007-01-01"):
        s.cop = list(cop); s.G = mo.lavorativi(); g = s.G[(s.G >= inizio) & (s.G <= ar.FINE)]; s.g = g; z, v = mo.unita(s.cop); s.z, s.v = z.reindex(g), v.reindex(g); l = mo.cambi(s.G)
        r = pd.DataFrame({p: np.exp((l[p[:3]] - l[p[3:]]).diff()) - 1 for p in s.cop}).clip(-.06, .06).reindex(g); uy = pd.DataFrame({p: np.exp((l[p[3:]] - l["USD"]).diff()) for p in s.cop}).reindex(g); s.R = (r * uy).fillna(0)
        L = lab(); s.c = L.cost.loc["2016":, s.cop].mean(); s.m = pd.Series({p: max(spese.MARGINE.get(p[:3], .0075), spese.MARGINE.get(p[3:], .0075)) for p in s.cop}) / 260; s.cas = mo.casella(s.G); s.pos = s.G.get_indexer(g)

    def conto(s, W, spesa=1.0):
        """W[d] deciso con dati fino al giorno prima, tenuto dal cambio di d a quello di d+1."""
        w = W.reindex(index=s.g, columns=s.cop).fillna(0).to_numpy(); f = np.vstack([s.R.to_numpy()[1:], np.zeros(len(s.cop))]); dw = np.abs(np.diff(np.vstack([np.zeros(w.shape[1]), w]), axis=0))
        lor = (w * f).sum(1); net = lor - spesa * (dw * s.c.to_numpy()).sum(1) - (np.abs(w) * s.m.to_numpy()).sum(1)
        return pd.Series(net, s.g).shift(1).fillna(0), pd.Series(lor, s.g).shift(1).fillna(0), pd.Series(np.abs(w).sum(1), s.g)

    def rischio(s, S, meta=.10, n=90, tetto=5.0, fascia=0.0):
        """Come comune.rischio ma sui cambi BCE; fascia = non si tocca una coppia se la differenza di peso e' sotto fascia volte il peso medio."""
        v = s.v[S.columns]; w = (S.reindex(s.g) / v / 161.2).fillna(0).to_numpy(); r = s.R[S.columns].to_numpy(); cov = np.eye(w.shape[1]) * 2.5e-5; a = 2 / (n + 1); out = np.zeros_like(w); pr = np.zeros(w.shape[1])
        for i in range(1, len(w)):
            cov = (1 - a) * cov + a * np.outer(r[i - 1], r[i - 1]); x = w[i]
            if not x.any(): t = x
            else: t = x * meta / max(np.sqrt(x @ cov @ x) * 16.12, 1e-4); q = np.abs(t).sum(); t = t * min(1, tetto / q)
            if fascia: t = np.where(np.abs(t - pr) > fascia * max(np.abs(t).mean(), 1e-9), t, pr)
            out[i] = pr = t
        return pd.DataFrame(out, s.g, S.columns)


def sh(x): return round(float(x.mean() / (x.std() + 1e-12) * 16.12), 2)
def righe(Q, dizio):
    o = {}
    for k, W in dizio.items():
        n, l, lev = Q.conto(W); n = n["2008":]; l = l["2008":]; y = (n.groupby(n.index.year).sum() * 100).round(0).astype(int); o[k] = {"lordo": sh(l), "netto": sh(n), "08-11": sh(n["2008":"2011"]), "12-15": sh(n["2012":"2015"]), "16-20": sh(n["2016":"2020"]), "leva": round(lev["2008":].mean(), 1), "dd": round(((1 + n).cumprod() / (1 + n).cumprod().cummax() - 1).min() * 100), **{str(a)[2:]: b for a, b in y.items()}}
    return pd.DataFrame(o).T.to_string()
