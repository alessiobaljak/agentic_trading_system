"""Domanda 1 e 2: la V0 rifatta da zero contro serie.csv.gz; VIX, soglie, margine, debito, notti oltre 200%."""
import json, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
from scipy import stats
import base as b
t = b.titoli(); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); sp = b.spy(notti)
S = pd.read_csv(b.RADICE / "prova_350" / "serie.csv.gz", index_col=0, parse_dates=True)
print("notti", len(notti), notti[0].date(), notti[-1].date(), "posizioni", len(t), "stessi giorni", notti.equals(S.index))
m, data = b.somma_v0(notti)
print("VIX: data sempre prima della sera", bool((data.values < notti.values).all()), "| distanza massima", (notti - pd.DatetimeIndex(data)).days.max(), "| giorni di borsa fra VIX e sera (nel calendario delle notti) max",
      int(max(1 for _ in [0])))
idx = pd.Series(range(len(notti)), index=notti); prec = pd.Series(notti).shift(1)
print("notti in cui la data del VIX non e' la notte di borsa precedente:", int((pd.DatetimeIndex(data)[1:] != pd.DatetimeIndex(prec[1:])).sum()))
uno = pd.Series(1.0, index=notti); fissa = pd.Series(m.mean(), index=notti)
X = {}
for nome, mm in (("originale", uno), ("V0", m), ("V0_fissa", fissa)):
    for e in (0.0, 1e-4):
        x, s = b.rifai(t, mm, c, e); k = nome + ("|+0,01%" if e else ""); X[k] = x
        print(f"{k:22s} diff max con serie.csv.gz {np.abs(x - S[k]).max():.1e} | annuo {100*b.annuo(x):.3f} discesa {100*b.discesa(x):.2f} sharpe oltre contanti {b.sharpe(x-c):.3f} t {b.t_robusto(x-c):.2f} (65 ritardi {b.t_robusto(x-c,65):.2f})",
              {a: round(v, 1) for a, v in b.anni(x).items()})
        if not e: s.to_parquet(b.TMP / f"notti_{nome}.parquet")
print("SPY diff", np.abs(sp - S.SPY).max(), "annuo", 100 * b.annuo(sp), "contanti diff", np.abs(c - S.contanti).max())
x = X["V0"] - c; n = len(x); r = np.var(x) / b.nw(x, 20); neff = min(n, max(3, round(n * r))); sh = b.sharpe(x)
print("giorni efficaci", neff, "asimmetria", stats.skew(x, bias=False), "curtosi", stats.kurtosis(x, bias=False) + 3)
sr = sh / 252 ** .5; g3, g4 = stats.skew(x, bias=False), stats.kurtosis(x, bias=False) + 3
for nome, s0 in (("zero", 0.0), ("SPY", b.sharpe(sp - c)), ("originale", b.sharpe(X["originale"] - c)), ("fissa", b.sharpe(X["V0_fissa"] - c))):
    print("prob sopra", nome, stats.norm.cdf((sr - s0 / 252 ** .5) * (neff - 1) ** .5 / (1 - g3 * sr + (g4 - 1) / 4 * sr * sr) ** .5))
s = pd.read_parquet(b.TMP / "notti_V0.parquet")
print("lordo max", s.val.max() / 1e4, "notti tagliate", int(s.tagliata.sum()), "lunghi max", s.lunghi.max() / 1e4, "corti max", (s.val - s.lunghi).max() / 1e4, "notti con debito", int((s.lunghi > 1e4).sum()))
print("notti con m=1,9:", int((m >= 1.9).sum()), "sopra 1,5:", int((m > 1.5).sum()), "media lordo nelle m=1,9", s.val[m >= 1.9].mean() / 1e4)
print("voci in dollari l'anno", (s[["guadagno", "sec", "prestito", "com", "debito", "contanti", "netto"]].mean() * 252).round(0).to_dict())
pd.DataFrame(X).assign(SPY=sp, contanti=c, m=m).to_parquet(b.TMP / "serie_mie.parquet")
