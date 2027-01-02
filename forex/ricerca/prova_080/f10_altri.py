"""Famiglia 10: borsa americana, oro e petrolio al minuto come segnale per le valute (dopo k minuti di movimento, per h minuti)."""
from forex.ricerca.prova_080.f6_valute_fix import *
NA = ["SPXUSD", "XAUUSD", "BCOUSD", "WTIUSD"]; SA = np.load(DOVE / "S_altri.npy"); SA = pd.DataFrame(SA).ffill(limit=12).to_numpy()
def pr(M, p):
    x = np.full((len(GG), M.shape[1]), np.nan); ok = ~np.isnan(p); x[ok] = M[p[ok].astype(int)]; return x
if __name__ == "__main__":
    righe = []; extra = [(ix[c], 1) for c in ("USDMXN", "USDZAR", "AUDJPY", "NZDJPY", "CADJPY", "GBPJPY", "EURJPY", "EURCHF", "EURAUD")]; nomi = VAL + ["USDMXN", "USDZAR", "AUDJPY", "NZDJPY", "CADJPY", "GBPJPY", "EURJPY", "EURCHF", "EURAUD"]; jj = [j for j, _ in KV] + [j for j, _ in extra]; ss = np.array([s for _, s in KV] + [1] * 9)
    def q(z, m): return posto(z, m % 1440, m // 1440)
    for m in range(0, 1290, 30):
        p0 = q("LO", m); A0 = pr(SA, p0)
        for k in (10, 30, 120, 390):
            pk = posto("LO", m - k) if m >= k else posto("LO", m - k + 1440, -1); ra = np.log(A0 / pr(SA, pk)); ra[ra == 0] = np.nan; za = ra / pd.DataFrame(ra).rolling(60, min_periods=40).std().shift(1).to_numpy()
            for h in (30, 120, 480, 960):
                u = m + h; 
                if 1270 <= u % 1440 < 1410 or 1270 <= m: continue
                f = np.log(prendi(P, q("LO", u)) / prendi(P, p0))[:, jj] * ss; 
                for i, n in enumerate(NA):
                    for c in range(len(jj)):
                        x = za[:, i]; ok = IN & np.isfinite(x) & np.isfinite(f[:, c]) & (np.abs(f[:, c]) < .1); 
                        if ok.sum() < 300: continue
                        xx, y = np.clip(x[ok], -4, 4), f[ok, c]; w = xx * y; an = [np.mean(w[GA[ok] == yy]) * 1e4 if (GA[ok] == yy).sum() > 30 else np.nan for yy in range(2016, 2021)]; g2 = np.abs(xx) > 1
                        righe.append((n, nomi[c], m / 60, k, h, ok.sum(), w.mean() * 1e4, w.mean() / w.std() * ok.sum() ** .5, (np.sign(xx) * y)[g2].mean() * 1e4, *an))
    t = pd.DataFrame(righe, columns="motore valuta ora k h n bp t bp_forti a16 a17 a18 a19 a20".split()); t.to_csv(DOVE / "f10.csv", index=False); print(len(t), (t.t.abs() > 3).mean(), (t.t.abs() > 4).sum())
    t["ug"] = np.abs(np.sign(t[["a16", "a17", "a18", "a19", "a20"]]).sum(axis=1)); tt = t[t.ug == 5]; print(tt.reindex(tt.t.abs().sort_values(ascending=False).index).head(40).round(1).to_string(index=False))
    print(t.assign(f=t.t.abs() > 3).groupby(["motore", "k", "h"]).f.mean().unstack().round(3))
