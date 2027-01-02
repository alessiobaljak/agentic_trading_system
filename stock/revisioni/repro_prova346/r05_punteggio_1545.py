"""r05 (da repro_prova197/r7b, del revisore). Il punteggio rifatto dai dati grezzi per alcune date, sapendo solo quello che c'era alle 15:45:
i giorni dopo sono cancellati; chiusura, asta di chiusura e volume di quel giorno sono sostituiti da numeri a caso. Poi il modello salvato di quell'anno e la scelta della 346: 25 comprati e 25 venduti, prezzo fino a 198 $."""
import glob, sys, joblib, warnings
sys.path.insert(0, '/home/user/agentic_trading_system/stock/revisioni/repro_prova197'); sys.dont_write_bytecode = True
from base import *
warnings.filterwarnings("ignore")
DATE = [pd.Timestamp(x) for x in (sys.argv[1].split(",") if len(sys.argv) > 1 else "2018-10-10,2019-07-03,2020-03-12,2020-11-06,2021-01-27,2022-10-03,2023-03-10,2024-05-31".split(","))]
F = ["notte5", "giorno5", "notte21", "giorno21", "notte63", "giorno63", "notte252", "giorno252", "ultima_notte", "oggi", "ieri", "r5", "r21", "r252", "osc", "scambi", "vol", "max", "scarto", "dow", "lungo", "giu_r", "q15", "q30", "prezzo"]
csv = dict(dtype={"simbolo": str}, keep_default_na=False)
# --- 2018-2024: elenco con le societa' uscite (simboli con «~»)
import os
u = pd.read_csv(D + "p176d/elenco.csv", **csv).rename(columns={"gruppo": "gr"}); u["mese"] = u.mese.str[:10]; MM = {x.strftime("%Y-%m-01") for g in DATE for x in (g, g - pd.Timedelta(days=5))}; U = u[u.mese.isin(MM)].drop_duplicates(["mese", "simbolo"]); S = set(u.simbolo)
T = pd.read_parquet(FILE["sviluppo"], filters=[("g", "in", DATE)])
v0 = pd.concat([x[x.simbolo.isin(S)] for x in (pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close", "Volume"], **csv) for f in sorted(glob.glob(D + "p167/all_*.csv.gz")))]); v0["ora"] = pd.to_datetime(v0.ora.astype(str).str[:10])
nb_ = pd.read_parquet(D + "p176d_barre.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "v_a"]); nb_ = nb_[nb_.col.isin(S)]
d = pd.concat([v0, nb_.rename(columns={"col": "simbolo", "data": "ora", "o_a": "Open", "c_a": "Close", "v_a": "Volume"})[["simbolo", "ora", "Open", "Close", "Volume"]]]).drop_duplicates(["ora", "simbolo"]); del v0
sp = pd.read_csv(D + "alpaca_SPY_1Day_2016-01-01_2024-12-31_all.csv.gz"); K = pd.DatetimeIndex(sorted({x[:10] for x in sp.iloc[:, 0].astype(str)}))
O, C, V = (d.pivot(index="ora", columns="simbolo", values=c).reindex(K).sort_index(axis=1).astype("float64") for c in ("Open", "Close", "Volume")); col = C.columns; del d
G = pd.concat([pd.read_parquet(x) for x in glob.glob(D + "grezze1500/*.parquet")]).drop_duplicates(["simbolo", "ora"], keep="last"); G["ora"] = pd.to_datetime(G.ora); G = G[G.simbolo.isin(S)].pivot(index="ora", columns="simbolo", values="Craw").reindex(index=K, columns=col).combine_first(nb_.pivot(index="data", columns="col", values="c_r").reindex(index=K, columns=col)); del nb_
Q_ = pd.concat([pd.read_parquet(x, columns=["sim", "g", "ap", "ch"]) for c in ("aste1500", "aste500") for x in glob.glob(D + c + "/*.parquet")]).drop_duplicates(["sim", "g"], keep="last"); na = pd.concat([pd.read_parquet(x) for x in glob.glob(D + "p176d/aste_*.parquet")]).drop_duplicates(["sim", "g"])
AP, CH = (Q_.pivot(index="g", columns="sim", values=k).reindex(index=K, columns=col).combine_first(na.pivot(index="g", columns="sim", values=k).reindex(index=K, columns=col)) for k in ("ap", "ch")); GIORNI = sorted({K[i] for g in DATE for i in range(max(0, K.get_loc(g) - 23), K.get_loc(g) + 1)})
def minuti(cart, x, y, n, aggiunta):
    R = []
    for g in GIORNI:
        L = []
        for p in [D + c + f"/{g:%Y-%m-%d}.parquet" for c in cart] + [D + f"p176d/{aggiunta}_{g:%Y-%m-%d}.parquet"]:
            if not os.path.exists(p): continue
            z = pd.read_parquet(p, columns=["sim", "min", "vw", "v"]); mm = z["min"] % 60; z = z[(mm >= x) & (mm <= y)]; s = z.assign(pv=z.vw.astype(float) * z.v).groupby("sim").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size")); s = s[s.n >= n]; L.append(s.pv / s.v)
        if L: s = pd.concat(L); R.append(s[~s.index.duplicated()].rename(g))
    return pd.DataFrame(R).reindex(index=K, columns=col)
v = pd.concat([pd.read_csv(x, **csv, na_values={"p1545": [""]}, parse_dates=["giorno"]) for x in glob.glob(D + "ore1545/p1545_*.csv.gz")]); P1 = v[v.barre >= 2].drop_duplicates(["giorno", "simbolo"]).pivot(index="giorno", columns="simbolo", values="p1545").reindex(index=K, columns=col).combine_first(minuti(("ore1545_1500",), 40, 44, 2, "p1"))
q15, q30 = minuti(("quarti", "quarti_1500"), 28, 29, 1, "q"), minuti(("quarti", "quarti_1500"), 13, 14, 1, "q")
rng = np.random.default_rng(346); viet = set(pd.read_csv(D + "alpaca_titoli_2026-12-24.csv", keep_default_na=False, dtype=str).query("easy_to_borrow != 'True'").symbol)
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
    def sc25(tab, col_):
        e = tab[(tab.P1 * 1.01 <= 200) & tab[col_].notna()]; lu = set(e[col_].nlargest(25).index); return lu, set(e[col_][~(e.giu < SSR)].nsmallest(25).index)
    A1, A2 = sc25(t, "V2"); B1, B2 = sc25(z, "mio"); ris = (len(A1 & B1), len(A2 & B2))
    d_ = (com.mio - com.V2).abs(); print(f"{g.date()} righe loro {len(t)}, mie {len(z)}, comuni {len(com)}; punteggio: uguali (1e-9) {100*(d_ < 1e-9).mean():.1f}%, scarto medio {1e4*d_.mean():.3f} pb su una dispersione di {1e4*com.V2.std():.1f}, legame {np.corrcoef(com.mio, com.V2)[0, 1]:.6f}; stessi titoli {ris} su (25, 25); prezzo 15:45 uguale {100*((com.P1 - com.P1_m).abs() < 1e-6).mean():.1f}%", flush=True)
