"""7. Il punteggio del 2025-2026 (elenco completo) rifatto dai dati grezzi per alcune date, sapendo solo quello che c'era alle 15:45:
i giorni dopo sono cancellati; chiusura, asta di chiusura e volume di quel giorno sono sostituiti da numeri a caso. Poi il modello salvato di quell'anno e la scelta dei 10+10."""
import glob, sys, joblib, warnings
from base import *
warnings.filterwarnings("ignore")
DATE = [pd.Timestamp(x) for x in (sys.argv[1].split(",") if len(sys.argv) > 1 else "2025-01-14,2025-04-04,2025-04-09,2025-07-03,2025-10-10,2025-11-28,2026-02-10,2026-04-24,2026-06-29,2026-08-04,2026-09-11,2026-10-23,2026-12-10".split(","))]
F = ["notte5", "giorno5", "notte21", "giorno21", "notte63", "giorno63", "notte252", "giorno252", "ultima_notte", "oggi", "ieri", "r5", "r21", "r252", "osc", "scambi", "vol", "max", "scarto", "dow", "lungo", "giu_r", "q15", "q30", "prezzo"]
csv = dict(dtype={"simbolo": str}, keep_default_na=False)
# universo del mese: 500 grandi, 501-1.500, societa' aggiunte
u5 = pd.read_csv(D + "univ_chiuso.csv", **csv); u5["gr"] = 500; m = pd.read_csv(D + "p176_mancanti.csv", **csv)[["mese", "simbolo", "gruppo"]].rename(columns={"gruppo": "gr"})
T = pd.read_parquet(FILE["chiuso"])                                         # tavola salvata: serve per il confronto e per sapere chi c'era fra i 501-1.500
P5 = pd.read_parquet(D + "p176_chiuso.parquet", columns=["g", "sim"]); P5["mese"] = P5.g.dt.strftime("%Y-%m-01")
u15 = P5.drop_duplicates(["mese", "sim"])[["mese", "sim"]].rename(columns={"sim": "simbolo"}).assign(gr=1500)
U = pd.concat([u5, u15, m]).drop_duplicates(["mese", "simbolo"]); S = set(U.simbolo)
a = pd.read_csv(D + "chiuso_giornalieri_universo_500.csv.gz", usecols=["simbolo", "ora", "Open", "Close", "Volume"], **csv); a = a[a.simbolo.isin(S) & (a.ora >= "2023-09-01")]
b = pd.concat([pd.read_parquet(x) for x in sorted(glob.glob(D + "p176/g_*.parquet"))] + [pd.read_parquet(D + "p176x/giorni.parquet")]); b["ora"] = b.ora.astype(str).str[:10]; a["ora"] = a.ora.astype(str).str[:10]
d = pd.concat([a, b[b.simbolo.isin(S)]]).drop_duplicates(["ora", "simbolo"], keep="last"); d["ora"] = pd.to_datetime(d.ora)
sp = pd.read_csv(sorted(glob.glob(D + "alpaca_SPY_1Day_2016-01-01_2026-12-12_all.csv.gz"))[0]); K = pd.DatetimeIndex(sorted({x[:10] for x in sp.iloc[:, 0].astype(str)})); K = K[K >= "2023-09-01"]
O, C, V = (d.pivot(index="ora", columns="simbolo", values=c).reindex(K).sort_index(axis=1).astype(float) for c in ("Open", "Close", "Volume")); col = C.columns
G = pd.concat([pd.read_parquet(x) for c in ("grezze1500", "grezze1500c", "grezze500c", "grezze1500x") for x in glob.glob(D + c + "/*.parquet")]).drop_duplicates(["simbolo", "ora"], keep="last"); G["ora"] = pd.to_datetime(G.ora); G = G.pivot(index="ora", columns="simbolo", values="Craw").reindex(index=K, columns=col)
Q_ = pd.concat([pd.read_parquet(x, columns=["sim", "g", "ap", "ch"]) for c in ("aste1500", "aste500", "aste500c", "aste1500c", "aste1500x") for x in glob.glob(D + c + "/*.parquet")]).drop_duplicates(["sim", "g"], keep="last"); AP, CH = (Q_.pivot(index="g", columns="sim", values=k).reindex(index=K, columns=col) for k in ("ap", "ch"))
def minuti(cart, x, y, n, aggiunta):
    R = []
    for g in K:
        L = []
        for p in [D + c + f"/{g:%Y-%m-%d}.parquet" for c in cart] + [D + f"p176x/{aggiunta}_{g:%Y-%m-%d}.parquet"]:
            try: z = pd.read_parquet(p, columns=["sim", "min", "vw", "v"])
            except FileNotFoundError: continue
            mm = z["min"] % 60; z = z[(mm >= x) & (mm <= y)]; s = z.assign(pv=z.vw.astype(float) * z.v).groupby("sim").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size")); s = s[s.n >= n]; L.append(s.pv / s.v)
        if L: s = pd.concat(L); R.append(s[~s.index.duplicated()].rename(g))
    return pd.DataFrame(R).reindex(index=K, columns=col)
P1 = minuti(("ore1545c", "ore1545_1500c"), 40, 44, 2, "p1")
# 15:45 di prima del 2025 (serve per lo scarto medio dei 21 giorni prima): dal file della 162
v = pd.concat([pd.read_csv(x, **csv, na_values={"p1545": [""]}, parse_dates=["giorno"]) for x in glob.glob(D + "ore1545/p1545_*.csv.gz")]); v = v[v.barre >= 2].drop_duplicates(["giorno", "simbolo"]).pivot(index="giorno", columns="simbolo", values="p1545").reindex(index=K, columns=col); P1 = P1.combine_first(v)
q15, q30 = minuti(("quartic", "quarti_1500c"), 28, 29, 1, "q"), minuti(("quartic", "quarti_1500c"), 13, 14, 1, "q")
rng = np.random.default_rng(11); viet = set(pd.read_csv(D + "alpaca_titoli_2026-12-24.csv", keep_default_na=False, dtype=str).query("easy_to_borrow != 'True'").symbol)
posto = lambda x: ((x.rank() - 1) / max(1, x.notna().sum() - 1) - .5).fillna(0.0)
med = lambda X, n: X.iloc[-n:].mean().where(X.iloc[-n:].notna().sum() >= int(np.ceil(.9 * n)))
tot = {}
for g in DATE:
    i = K.get_loc(g); r = K[max(0, i - 270):i + 1]; o, c, vv, gz, ap, ch, p1 = (X.loc[r].copy() for X in (O, C, V, G, AP, CH, P1))
    x = pd.Series(np.exp(rng.normal(0, .2, len(col))), index=col); c.loc[g] *= x; gz.loc[g] *= x; vv.loc[g] *= np.exp(rng.normal(0, 1, len(col))); ch.loc[g] *= np.exp(rng.normal(0, .2, len(col)))      # oggi: chiusura, volume e asta di chiusura a caso (il rapporto aggiustata/non aggiustata, noto dal mattino, resta)
    f = (c / gz).ffill(limit=5); k = f / f.shift(1); k = k.where((k - 1).abs() > 2e-5, 1.0).fillna(1.0); notte = (ap * k / ch.shift(1) - 1); nb = o.where(o > 0) / c.shift(1) - 1; notte = notte.fillna(nb); giorno = (ch / ap - 1).fillna(c / o.where(o > 0) - 1); ie = r[-2]
    me = g.strftime("%Y-%m-01"); uu = U[U.mese == me]; L = []
    for gr in (500, 1500):
        inn = pd.Series(False, index=col); prima = (K[i - 1]).strftime("%Y-%m-01"); inn[[s for s in U[(U.mese == prima) & (U.gr == gr)].simbolo if s in inn.index]] = True       # come nel codice: elenco e prezzo di IERI
        ok = inn & (gz.loc[ie] >= 5) & (C.loc[:ie].notna().sum() >= 60) & c.loc[ie].notna() & p1.loc[g].notna() & ap.loc[g].notna(); dd = (ch / p1 - 1); dd = dd.where(dd.abs() < .15).abs(); w = dd.loc[:ie].iloc[-21:]; sc = w.mean().where(w.notna().sum() >= 5); ok &= sc.notna(); s = col[ok]
        gi = giorno.loc[:ie]; c1 = c.loc[ie]; X = {}
        for n in (5, 21, 63, 252): X[f"notte{n}"] = med(notte, n); X[f"giorno{n}"] = med(gi, n)
        X["ultima_notte"] = notte.loc[g]; X["oggi"] = p1.loc[g] / ap.loc[g] - 1; X["ieri"] = gi.loc[ie]; X["r5"] = c1 / c.iloc[-7] - 1; X["r21"] = c1 / c.iloc[-23] - 1; X["r252"] = c.iloc[-23] / c.iloc[-254] - 1
        rr = c.loc[:ie].pct_change(fill_method=None).iloc[-21:]; X["osc"] = rr.std().where(rr.notna().sum() >= 15); dv = (c * vv).loc[:ie].iloc[-21:]; X["scambi"] = dv.mean().where(dv.notna().sum() >= 15); v21 = vv.loc[:ie].iloc[-21:]; X["vol"] = vv.loc[ie] / v21.mean().where(v21.notna().sum() >= 15); c252 = c.loc[:ie].iloc[-252:]; X["max"] = c1 / c252.max().where(c252.notna().sum() >= 120); X["scarto"] = sc
        z = pd.DataFrame({a_: posto(b_[s]) for a_, b_ in X.items()}); gg = (K[i + 1] - g).days if i + 1 < len(K) else np.nan; z["dow"] = g.dayofweek; z["lungo"] = int(gg > 3); giu = p1.loc[g] / (ch.loc[ie] / k.loc[g]) - 1; z["giu"] = giu[s]; z["P1"] = p1.loc[g][s]; z["giu_r"] = z.giu.rank(pct=True) - .5; z["prezzo"] = z.P1.rank(pct=True) - .5
        for nome, qq in (("q15", q15), ("q30", q30)): z[nome] = ((-(z.P1 / qq.loc[g][s] - 1)).rank(pct=True) - .5).fillna(0)
        L.append(z)
    z = pd.concat(L); z = z[~z.index.duplicated()]; M = joblib.load(D + f"p176/v2_{g.year}.joblib"); z["mio"] = sum(mm.predict(z[F].to_numpy("float32")) for mm in M) / 5; t = T[T.g == g].set_index("sim"); j = t.join(z[["mio", "giu", "P1"]], rsuffix="_m", how="outer"); com = j.dropna(subset=["mio", "V2"]); z["giu"] = np.where(z.index.isin(viet), -1.0, z.giu)
    ris = []
    for netto in (False, True):
        def sc10(tab, col_):
            e = tab[(tab.P1 * 1.01 <= 1500) & tab[col_].notna()]; cc = 2 * .0043 / e.P1 if netto else 0 * e.P1; lu = set((e[col_] - cc).nlargest(10).index); h = (e[col_] + cc)[~(e.giu < SSR)]; return lu, set(h.nsmallest(10).index)
        A1, A2 = sc10(t, "V2"); B1, B2 = sc10(z, "mio"); ris.append((len(A1 & B1), len(A2 & B2)))
    d_ = (com.mio - com.V2).abs(); print(f"{g.date()} righe loro {len(t)}, mie {len(z)}, comuni {len(com)}; punteggio: uguali (1e-9) {100*(d_ < 1e-9).mean():.1f}%, scarto medio {1e4*d_.mean():.3f} pb su una dispersione di {1e4*com.V2.std():.1f}, legame {np.corrcoef(com.mio, com.V2)[0, 1]:.6f}; stessi titoli V0 {ris[0]}, V1 {ris[1]} su (10, 10); prezzo 15:45 uguale {100*((com.P1 - com.P1_m).abs() < 1e-6).mean():.1f}%", flush=True)
