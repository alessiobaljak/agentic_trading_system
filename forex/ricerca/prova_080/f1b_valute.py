"""Famiglia 1b: quanto si muove ogni valuta contro la media delle altre, ora per ora di New York, e quanto è uguale da un anno all'altro."""
from forex.ricerca.prova_080.comune import *
S = carica("S", False); i0 = np.searchsorted(g, pd.Timestamp("2015-12-31 22:00"))
VAL = "USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split(); L = {"USD": np.zeros(len(g))}
for v in VAL[1:]:
    L[v] = np.log(S[:, ix[v + "USD"]]) if v + "USD" in ix else -np.log(S[:, ix["USD" + v]])
X = pd.DataFrame(L, index=g); X = X.sub(X.mean(axis=1, skipna=False), axis=0)
if __name__ == "__main__":
    X = X.iloc[i0:]; ny = NY[i0:]; h = X[ny.minute == 0]; r = h.diff().shift(-1); ok = np.diff(h.index.values, append=h.index.values[-1]) == np.timedelta64(1, "h"); r = r[ok] * 1e4
    o = r.index.tz_localize("UTC").tz_convert("America/New_York"); m = r.groupby(o.hour).mean(); t = m / (r.groupby(o.hour).std() / np.sqrt(r.groupby(o.hour).count()))
    print("media (punti base) per ora che comincia"); print(m.round(2).to_string()); print("t"); print(t.round(1).to_string())
    an = r.groupby([o.year, o.hour]).mean().unstack(0); print("segno uguale in 5 anni:"); print(pd.DataFrame({v: (np.sign(an[v]).sum(axis=1).abs() == 5).astype(int) * np.sign(m[v]) for v in VAL}).astype(int).T.to_string())
