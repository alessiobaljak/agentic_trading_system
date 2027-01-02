"""Ricerca 55: la stessa ricerca su segnali mescolati. (a) ricette congelate con le date della Fed spostate a caso e le serie delle sorprese e dei fondi fatte scorrere a caso, conto esatto;
(b) una ricerca uguale (finestre della Fed, memorie, tipi di sorpresa, settimane dei fondi) che sceglie il meglio sul 2016-2020, rifatta su segnali mescolati, conto veloce."""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import ricette as rc, sorprese as so
from forex.ricerca.prova_083.comune import *
from forex.ricerca.prova_083.ricerca_49_vicine import dati
rng = np.random.default_rng(83); g = rc.lavorativi(); fed0, sor0, fon0, bor0 = rc.dopo_fed, rc.sorprese, rc.fondi, rc.borsa_del_mese; u = ar.riunioni(); FED = np.sort(g.searchsorted(pd.DatetimeIndex(u[u.banca == "FED"].data)))
def sh(x): return float(x.mean() / (x.std() + 1e-12) * 16.12)
def mischia(seme):
    """La borsa di un mese attribuita a un altro mese, lo stesso scambio per i due motivi."""
    def f(g_, da_, a_, unita):
        s = bor0(g_, da_, a_, unita).to_numpy(); ini = [i for i in range(1, len(s)) if s[i] and not s[i - 1]]; val = s[ini]; p = np.random.default_rng(seme).permutation(len(ini)); x = np.zeros(len(s))
        for q, i in enumerate(ini):
            j = i
            while j < len(s) and s[j]: x[j] = val[p[q]]; j += 1
        return pd.Series(x, g_)
    return f
def mese(n=1000):
    """La ricerca delle finestre attorno alla fine del mese rifatta con i mesi scambiati: si sceglie la migliore che segue la borsa e la migliore che va contro."""
    L = lab(9); v = volat(L); b = (-L.F[rc.EUROPA] / v[rc.EUROPA]).clip(-6, 6).mean(axis=1).reindex(g).fillna(0).to_numpy(); lu = np.log(ar.indici().USD.dropna()).reindex(g, method="ffill").to_numpy(); da, fi = rc.dal_fondo(g); ult = [i for i in np.flatnonzero(fi == -1) if g[i] >= pd.Timestamp("2015-12-15") and i + 16 < g.searchsorted(ar.FINE)]; cs = np.concatenate([[0], np.cumsum(b)]); fin = [(a, l) for a in range(-6, 7) for l in (3, 4, 5, 6, 7)]
    Z = {a: np.array([np.clip((lu[i + a - 1] if a <= 0 else lu[i]) - lu[i - int(da[i])], -.07, .07) / .035 for i in ult]) for a, _ in fin}; Y = {(a, l): np.array([cs[i + a + l] - cs[i + a] for i in ult]) for a, l in fin}
    def cerca(p):
        s = np.array([(lambda r: r.mean() / r.std() * np.sqrt(12))(Z[a][p] * Y[a, l]) for a, l in fin]); return s.max(), -s.min()
    vero = cerca(np.arange(len(ult))); o = np.array([cerca(rng.permutation(len(ult))) for _ in range(n)]); w = o.sum(1)
    print(f"(c) finestre di fine mese, meglio di 65 per verso: con la borsa vero {vero[0]:.2f}, mescolati media {o[:, 0].mean():.2f}, 95 su cento sotto {np.quantile(o[:, 0], .95):.2f}, sopra il vero {(o[:, 0] >= vero[0]).mean():.3f}; contro la borsa vero {vero[1]:.2f}, mescolati media {o[:, 1].mean():.2f}, 95 su cento sotto {np.quantile(o[:, 1], .95):.2f}, sopra il vero {(o[:, 1] >= vero[1]).mean():.3f}; somma vera {sum(vero):.2f}, mescolati 95 su cento sotto {np.quantile(w, .95):.2f}, sopra {(w >= sum(vero)).mean():.3f}")
def esatto(n=60):
    o = {k: [] for k in rc.RICETTE}; S0, F0 = sor0(g, rc.BASE["memorie"]), fon0(g, rc.BASE["settimane"]); i1 = g.searchsorted(pd.Timestamp("2016-01-04")); i2 = g.searchsorted(ar.FINE) + 1
    def gira(s, a): x = s.to_numpy().copy(); x[a:i2] = np.roll(x[a:i2], rng.integers(60, i2 - a - 60)); return pd.Series(x, s.index)
    for _ in range(n):
        k = FED + rng.integers(9, 30); a = pd.Series(0.0, g); S, F = gira(S0, g.searchsorted(pd.Timestamp("2010-01-04"))), gira(F0, g.searchsorted(pd.Timestamp("2015-07-01")))
        for i in k: a.iloc[i + 1:i + 8] = -1.0
        rc.dopo_fed, rc.sorprese, rc.fondi, rc.borsa_del_mese = (lambda *z: a), (lambda *z: S), (lambda *z: F), mischia(rng.integers(10 ** 9))
        for r, C in rc.RICETTE.items(): s = rc.conto(C, dati(C["ora"], C["coppie"])); o[r].append((sh(s), ((1 + s).groupby(s.index.year).prod() > 1).all(), (1 + s).prod() ** (260 / len(s)) - 1))
    rc.dopo_fed, rc.sorprese, rc.fondi, rc.borsa_del_mese = fed0, sor0, fon0, bor0
    for r, C in rc.RICETTE.items():
        v = sh(rc.conto(C, dati(C["ora"], C["coppie"]))); x = np.array([a for a, _, _ in o[r]]); print(f"(a) ricetta {r}: Sharpe vero {v:.2f}; mescolati media {x.mean():.2f}, deviazione {x.std():.2f}, 95 su cento sotto {np.quantile(x, .95):.2f}, massimo {x.max():.2f}, sopra il vero {(x >= v).mean():.3f}; cinque anni su cinque in guadagno {np.mean([b for _, b, _ in o[r]]):.2f}; guadagno medio l'anno {np.mean([c for _, _, c in o[r]]) * 100:.1f}%")
def veloce(n=1000):
    L = lab(9); v = volat(L); b = (-L.F[rc.PAESI] / v[rc.PAESI]).clip(-6, 6).mean(axis=1).reindex(g).fillna(0).to_numpy(); c = so.eventi(); gg = g[(g >= "2007-01-01") & (g <= ar.FINE)]; i1, i2 = g.searchsorted(pd.Timestamp("2016-01-04")), g.searchsorted(ar.FINE); y = b[i1:i2]; costo = .06
    est = c.Currency != "USD"; tipi = {"cresc": est & (c.tipo == "cresc"), "prez": est & (c.tipo == "prez"), "tutto": est, "eur": c.Currency.isin(["EUR", "GBP"]) & (c.tipo == "cresc"), "usa": (c.Currency == "USD") & (c.tipo == "cresc")}; SS = []
    for m in tipi.values():
        d = so.per_giorno(c, gg, m)
        for h in (5, 10, 20, 40, 80, 160): s = d.ewm(halflife=h).sum(); SS.append((s / s.rolling(750, min_periods=200).std()).clip(-2.5, 2.5).shift(1).reindex(g).fillna(0).to_numpy())
    FF = [fon0(g, k).to_numpy() for k in ((1,), (2,), (4,), (8,), (13,), (26,), (1, 2, 4), (2, 4, 8, 13))]; SS, FF = np.array(SS), np.array(FF); fin = [(a, l) for a in range(-8, 16) for l in (3, 5, 7, 10)]
    def meglio(M):                                       # per ogni riga di segnale: Sharpe netto, meglio fra i due versi
        p = M[:, i1:i2] * y; t = np.abs(np.diff(M[:, i1 - 1:i2], axis=1)) * costo; best = None
        for seg in (1, -1): q = seg * p - t; s = q.mean(1) / (q.std(1) + 1e-9) * 16.12; k = int(np.argmax(s)); best = (s[k], q[k]) if best is None or s[k] > best[0] else best
        return best
    def giro(fed, S, F):
        A = np.zeros((len(fin), len(g)))
        for j, (a, l) in enumerate(fin):
            for i in fed: A[j, max(0, i + a):max(0, i + a + l)] = 1.0
        r = [meglio(A), meglio(S), meglio(F)]; w = sum(q / q.std() for _, q in r); return [x for x, _ in r] + [w.mean() / w.std() * 16.12]
    vero = giro(FED, SS, FF); out = []; a0, f0 = g.searchsorted(pd.Timestamp("2010-01-04")), g.searchsorted(pd.Timestamp("2015-07-01"))
    for _ in range(n): S, F = SS.copy(), FF.copy(); S[:, a0:i2] = np.roll(SS[:, a0:i2], rng.integers(60, i2 - a0 - 60), 1); F[:, f0:i2] = np.roll(FF[:, f0:i2], rng.integers(60, i2 - f0 - 60), 1); out.append(giro(FED + rng.integers(9, 30), S, F))
    out = np.array(out)
    for k, nome in enumerate(("Fed: meglio di 192", "sorprese: meglio di 60", "fondi: meglio di 16", "i tre insieme")): x = out[:, k]; print(f"(b) {nome}: vero {vero[k]:.2f}; mescolati media {x.mean():.2f}, 95 su cento sotto {np.quantile(x, .95):.2f}, massimo {x.max():.2f}; sopra il vero {(x >= vero[k]).mean():.3f}")
if __name__ == "__main__": mese(); veloce(); esatto(int(sys.argv[1]) if len(sys.argv) > 1 else 60)
