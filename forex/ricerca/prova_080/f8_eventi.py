"""Famiglia 8: prima e dopo le decisioni delle banche centrali. Direzione fissa (valuta su o giù prima) e seguito o ritorno dopo la prima reazione."""
from forex.ricerca.prova_080.f6_valute_fix import *
VB = {"BCE": "EUR", "BOE": "GBP", "BOJ": "JPY", "FED": "USD", "NORGES": "NOK", "RBA": "AUD", "RIKSBANK": "SEK", "SNB": "CHF"}
L = np.log(np.stack([S[:, j] ** s for j, s in KV], 1)); LP = np.log(np.stack([P[:, j] ** s for j, s in KV], 1)); bas = np.nanmean(L, 1); basp = np.nanmean(LP, 1)
if __name__ == "__main__":
    R = ar.riunioni(); righe = []
    for b, v in VB.items():
        r = R[R.banca == b]; t = [pd.Timestamp(f"{d} {o}").tz_localize(FUSO[b]).tz_convert("UTC").tz_localize(None).floor("5min") for d, o in zip(r.data, r.ora_locale)]
        p = g.get_indexer(t); p = p[p > 3000]; p = p[g[p] >= "2016-01-01"]
        x = lambda q: (L[q, VAL.index(v)] if v != "USD" else -bas[q]); xp = lambda q: (LP[q, VAL.index(v)] if v != "USD" else -basp[q])
        for a, c in ((-1440, -12), (-576, -12), (-288, -12), (-288, -3), (-96, -3), (-48, -3), (-24, -3)):
            q = p + a; d = (x(p + c) - xp(q)) * 1e4; righe.append((b, f"prima {a * 5}..{c * 5}", "fisso", np.isfinite(d).sum(), np.nanmean(d), np.nanmean(d) / np.nanstd(d) * np.isfinite(d).sum() ** .5, *[np.nanmean(d[g[p].year == y]) for y in range(2016, 2021)]))
        for rea in (3, 6, 12):
            re = x(p + rea) - x(p - 1)
            for h in (12, 48, 144, 288, 576, 1440):
                q = np.minimum(p + h, len(g) - 1); d = (x(q) - xp(p + rea)) * np.sign(re) * 1e4; righe.append((b, f"dopo {rea * 5}..{h * 5}", "segue", np.isfinite(d).sum(), np.nanmean(d), np.nanmean(d) / np.nanstd(d) * np.isfinite(d).sum() ** .5, *[np.nanmean(d[g[p].year == y]) for y in range(2016, 2021)]))
    t = pd.DataFrame(righe, columns="banca quando tipo n bp t a16 a17 a18 a19 a20".split()); t.to_csv(DOVE / "f8.csv", index=False); print(len(t)); print(t.reindex(t.t.abs().sort_values(ascending=False).index).head(32).round(1).to_string(index=False))
    tt = t.copy(); print(t.groupby("quando").apply(lambda x: pd.Series({"bp": (x.bp * x.n).sum() / x.n.sum(), "t": x.t.sum() / len(x) ** .5})).round(2).T.to_string())
