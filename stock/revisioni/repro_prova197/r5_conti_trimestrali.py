"""5. Notti dei risultati trimestrali: moduli 8-K voce 2.02 con ora di deposito fra la chiusura di g (16:00 di New York) e l'apertura di g+1 (9:30). 2018-2024: elenco della SEC; 2025-2026: sole societa' coperte."""
import glob, gzip, json, os
from base import *
R = pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/r3.pkl")
def eventi(et, f):
    if et == "sviluppo":
        u = pd.read_parquet(D + "p195/universo.parquet", columns=["g", "sim", "cik"]); m = f[["g", "sim"]].merge(u.drop_duplicates(["g", "sim"]), on=["g", "sim"], how="left").cik
        d = pd.read_parquet(D + "p184/depositi.parquet", columns=["cik", "items", "utc"]); d = d[d["items"].fillna("").str.contains("2.02", regex=False)]; t = pd.to_datetime(d.utc).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None); return m, pd.DataFrame({"cik": d.cik.astype(int), "t": t})
    k = json.load(open(D + "chiuso_p22_sec/simboli_cik.json")); m = f.sim.map(k); L = []
    for c in sorted(set(m.dropna().astype(int))):
        p = D + f"chiuso_p22_sec/sub_{c:010d}.json.gz"
        if os.path.exists(p): L += [(c, x[3]) for x in json.load(gzip.open(p)) if "2.02" in (x[1] or "")]
        else: m[m == c] = np.nan
    d = pd.DataFrame(L, columns=["cik", "t"]); d["t"] = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); return m, d
for (et, v), f in R.items():
    f = f.reset_index(drop=True); cal = pd.DatetimeIndex(np.sort(pd.read_parquet(FILE[et], columns=["g"]).g.unique())); suc = dict(zip(cal[:-1], cal[1:])); m, d = eventi(et, f); an = f.g.nunique() / 252
    ora = d.t.dt.hour + d.t.dt.minute / 60; giorno = d.t.dt.normalize(); i = np.searchsorted(cal, giorno, side="left"); i2 = np.searchsorted(cal, giorno, side="right") - 1; borsa = (i == i2)
    # notte di competenza: dopo le 16 -> g stesso (o ultima seduta prima); prima delle 9:30 -> seduta prima
    n = np.where(borsa & (ora >= 16), i2, np.where(borsa & (ora < 9.5), i2 - 1, np.where(~borsa, i2, -1))); ok = (n >= 0) & (n < len(cal)); E_ = set(zip(d.cik[ok].astype(int), cal[n[ok]])); oggi = set(zip(d.cik[ok].astype(int), giorno[ok]))
    noto = m.notna(); e = pd.Series([bool(k) and (int(c), g) in E_ for k, c, g in zip(noto, m.fillna(0), f.g)], index=f.index)
    x0, _ = conto(f, f, 10); w = f[~e]; print(f"\n{et} {v}: societa' con data nota {100*noto.mean():.0f}% delle posizioni; notti dei conti {e.sum()} posizioni ({100*e.sum()/noto.sum():.1f}% di quelle note)")
    for l, nome in ((1, "comprati"), (-1, "venduti")): k = f[e & (f.lato == l)]; j = f[noto & ~e & (f.lato == l)]; print(f"   {nome}: conti n {len(k)}, {k.pl.sum()/300/an:+.1f} punti l'anno, lordo {1e4*(k.lato*k.y.fillna(0)).mean():.0f} pb a posizione (errore {1e4*k.y.std()/max(1,len(k))**.5:.0f}); altre notti n {len(j)}, {j.pl.sum()/300/an:+.1f} punti, {1e4*(j.lato*j.y.fillna(0)).mean():.1f} pb")
    cal2 = pd.DatetimeIndex(np.sort(f.g.unique())); s = pd.Series(w.groupby("g").pl.sum().reindex(cal2).fillna(0).to_numpy() / 3e4 + tasso(cal2) / 2, index=cal2); print("   intera", riga(x0), "| senza le notti dei conti (posto vuoto)", riga(s)); print("   le 5 notti piu' grandi in dollari:", [(str(a.g.date()), a.sim, int(a.lato), round(100 * a.y, 1), bool(b)) for (_, a), b in zip(f.loc[f.pl.abs().nlargest(8).index].iterrows(), e[f.pl.abs().nlargest(8).index])])
