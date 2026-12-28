"""Misura 208 (REGOLE.md): la notte con i soli 10 titoli comprati, su meta' o tutto il conto, senza vendite allo scoperto. Uso: python3 -m stock.ricerca.prova_208.misura"""
from pathlib import Path
import math
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, pulita
from stock.ricerca.prova_194.prova import ann, dis
from stock.ricerca.prova_197 import prova as P
RIS = Path(__file__).with_name("risultati"); K, ENTRA = 1e4, 2.9e-4                       # 10.000 $; scarto vero delle 15:58 misurato nella 198


def comprati(f, cal, c, quota=1.0, extra=0.0):
    """Solo i 10 comprati della 197 V0, ognuno 5% del conto x quota; `extra`: peggioramento del prezzo d'apertura; il resto del conto ai contanti."""
    l = f[f.lato > 0]; v = l.pl / K - l.q * l.ch / K * extra
    return quota * v.groupby(l.g).sum().reindex(cal).fillna(0) + (1 - quota / 2) * c


def a_caso(Z, cal, c, giri=200, seme=208):
    """10 titoli comprati a caso fra i 1.500 della sera, meta' del conto, stesse spese."""
    z = Z[(Z.P1 * 1.01 <= 500) & Z.V2.notna()].sort_values("g"); r = (z.y.fillna(0) - Q.SEC - ENTRA).to_numpy(); i = np.searchsorted(cal, z.g.to_numpy()); a = np.searchsorted(i, np.arange(len(cal))); b = np.searchsorted(i, np.arange(len(cal)), "right"); g = np.random.default_rng(seme)
    return pd.DataFrame(np.array([[r[g.integers(x, y, 10)].mean() / 2 if y > x else 0.0 for _ in range(giri)] for x, y in zip(a, b)]) + .5 * c.to_numpy()[:, None], index=cal)


def main():
    T, N = {}, {}; anni = lambda x: {str(y): 100 * ((1 + s).prod() - 1) for y, s in x.groupby(x.index.year)}
    for et, fi in TAV.items():
        Z = pulita(pd.read_parquet(fi)); g = np.sort(Z.g.unique()); d = pd.read_parquet(Q.DATI / f"p172_{et}.parquet", columns=["g", "spy_cc"]).drop_duplicates("g").set_index("g"); spy = d.spy_cc.reindex(g).dropna(); Z = Z[Z.g.isin(spy.index)]
        tutto, f = P.serie(Z, 10, K=K, entra=ENTRA, esce=0, per_azione=0); f["q"] = np.floor(500 / (f.P1 * 1.01)); cal = tutto.index; c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0)
        S = {"comprati e venduti (197, gratuito)": tutto, "solo comprati, meta' conto": comprati(f, cal, c), "solo comprati, conto intero": comprati(f, cal, c, 2.0), "SPY": spy}
        for e in (5e-4, 1e-3, 2e-3): S[f"meta' conto, apertura peggiore di {100*e:g}%"] = comprati(f, cal, c, extra=e)
        m = S["solo comprati, meta' conto"]; x = m.copy(); x[m.nlargest(10).index] = 0; S["meta' conto, senza le 10 notti migliori"] = x
        nn = ~cal.year.isin([2020, 2021])
        for k, s in S.items(): T[et, k] = {"annuo": ann(s), "discesa": dis(s), "senza 2020-21": ann(s[nn]), "notte peggiore": 100 * s.min(), "giorni su": 100 * (s > 0).mean(), "mesi su": 100 * ((1 + s).resample("ME").prod() > 1).mean(), **anni(s)}
        A = a_caso(Z, cal, c); q = np.array([ann(A[s]) for s in A]); diff = m - A.mean(axis=1); dd = m - spy; t = lambda u: u.mean() / u.std() * math.sqrt(len(u)); beta = np.cov(m, spy)[0, 1] / spy.var()
        N[et] = {"a caso: mediana": np.median(q), "a caso: 95 su 100": np.quantile(q, .95), "a caso: meglio della misura": int((q >= ann(m)).sum()), "t contro il caso": t(diff), "t contro SPY": t(dd), "beta con lo SPY": beta, "titolo che pesa di piu', quota del guadagno": f[f.lato > 0].groupby("sim").pl.sum().max() / f[f.lato > 0].pl.sum()}
    T = pd.DataFrame(T).T; T.to_csv(RIS / "tabella.csv"); N = pd.DataFrame(N); N.to_csv(RIS / "confronti.csv"); print(T.round(1).to_string()); print(N.round(3).to_string())


if __name__ == "__main__": main()
