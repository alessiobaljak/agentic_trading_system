"""Le derive d'orario: comprare o vendere ogni giorno una coppia a un'ora e uscire a un'altra, spese vere. Anche con il segno imparato solo sul passato."""
import itertools, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *

if __name__ == "__main__":
    out = []; ore = [17.5] + list(range(18, 24)) + list(range(0, 17)); cc = TUTTI; J = JT(cc); dati = {}
    for a, b in itertools.combinations(ore, 2):
        i0, i1 = idx(a), idx(b); y = np.exp(prendi(E, i1, J) - prendi(E, i0, J)) - 1; y = np.clip(y, -.03, .03); cb = prendi(D, i0, J) + prendi(S, i0, J) + prendi(S, i1, J); cv = prendi(D, i1, J) + prendi(S, i0, J) + prendi(S, i1, J)
        for s, c in ((1, cb), (-1, cv)):
            x = np.nan_to_num(s * y - c); m, sd = x.mean(0), x.std(0); an = np.stack([x[ANNI == q].sum(0) for q in range(2016, 2021)])
            for j in range(len(J)): out.append((cc[j], a, b, s, m[j] / sd[j] * np.sqrt(len(x)), 1e4 * np.nanmean(s * y[:, j]), 1e4 * np.nanmean(c[:, j]), (an[:, j] > 0).sum(), *np.round(100 * an[:, j], 1)))
    d = pd.DataFrame(out, columns=["coppia", "da", "a", "verso", "t", "lordo", "spesa", "anni", *map(str, range(2016, 2021))]); d.to_csv(TMP / "ore1.csv", index=False); print(len(d), "t>2:", int((d.t > 2).sum()), "t>3:", int((d.t > 3).sum()), "cinque anni:", int((d.anni == 5).sum()))
    print(d.sort_values("t", ascending=False).groupby("coppia").head(2).head(22).round(2).to_string(index=False)); d["lt"] = d.lordo
