"""Passo 12: lo stesso segnale sul 2007-2015 (informazione del revisore, NON una versione della prova). Contratti Cboe, VIXY vero dal 2011, prima un VIXY finto fatto con i primi due contratti
(metodo dell'indice S&P a breve, meno 0,85% l'anno). Quote frazionarie, 0,05% per lato su VIXY. Uso: python3 12_prima_del_2016.py <yahoo> <vecchi> <metodo: ml|css>"""
import sys, warnings; sys.dont_write_bytecode = True; warnings.simplefilter("ignore")
from concurrent.futures import ProcessPoolExecutor
import importlib.util
import numpy as np, pandas as pd, motore as m
Y, VE, MET = sys.argv[1:4]
sp = importlib.util.spec_from_file_location("st", str(m.Path(__file__).parent / "09_stime.py")); st = importlib.util.module_from_spec(sp); sys.modules["st"] = st; sp.loader.exec_module(st)
ys = m.yahoo(Y, "SPY"); ses = ys.index; vx = pd.read_csv(VE + "/vx_vecchi.csv", parse_dates=["Trade Date", "teorica"])
z = vx["Trade Date"] < "2007-03-26"; vx.loc[z, ["Open", "High", "Low", "Close", "Settle"]] /= 10        # prima il contratto era quotato dieci volte tanto
vx = vx[vx.Settle > 0]; S = vx.pivot_table(index="Trade Date", columns="contratto", values="Settle"); O = vx.pivot_table(index="Trade Date", columns="contratto", values="Open")
sc = vx.groupby("contratto").teorica.first().sort_index()          # scadenza teorica; se festa, la seduta prima
sc = sc.map(lambda d: d if d in ses else ses[ses.searchsorted(d) - 1]); gg = ses[(ses >= "2006-12-29") & (ses <= "2015-12-31")]
F, H = {}, {}
for t in gg:
    for k, s in sc.items():
        h = int(ses.searchsorted(s) - ses.searchsorted(t))
        if s > t and h >= 10 and k in S.columns and pd.notna(S[k].get(t)): F[t], H[t] = S.at[t, k], h; break
seg = pd.DataFrame({"F": F, "h": H}).sort_index(); saltate = len(gg) - len(seg)


def mese(a):
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    p, tt = a; n = int((st.v.index < ses[ses.to_period("M") == p][0]).sum()); w = st.y[:n]
    par = list(SARIMAX(w, order=(2, 0, 2), trend="c").fit(disp=False, maxiter=500).params) if MET == "ml" else st.css(w, st.GRIGLIA)[0]
    o = []
    for t in tt: h = int(seg.h[t]); x = st.arma(par, st.pos[t], [h])[h]; o.append((t, np.exp(x[0] + x[1] / 2)))
    return o


def finto():
    """indice a breve sui primi due contratti: rendimenti regolamento-regolamento e regolamento-apertura."""
    sca = sorted(set(sc)); R, N = {}, {}; g2 = ses[(ses >= "2006-12-29") & (ses <= "2015-12-31")]
    for i in range(1, len(g2)):
        p, t = g2[i-1], g2[i]; nx = [k for k, s in sc.items() if s > p and k in S.columns]; k1, k2 = nx[0], nx[1]; s1 = sc[k1]; pr = max([s for s in sca if s <= p], default=p)
        dt = ses.searchsorted(s1) - ses.searchsorted(pr); dr = max(0, ses.searchsorted(s1) - 1 - ses.searchsorted(p)); w1 = dr / dt; w2 = 1 - w1
        a = [S[k].get(p, np.nan) for k in (k1, k2)]; b = [S[k].get(t, np.nan) for k in (k1, k2)]; o = [O[k].get(t, np.nan) for k in (k1, k2)]
        if t == s1 and not b[0] > 0: b[0] = a[0]
        if w1 == 0: a[0] = b[0] = o[0] = 0.0
        den = w1 * a[0] + w2 * a[1]; R[t] = (w1 * b[0] + w2 * b[1]) / den - 1 - .0085 / 252; op = (w1 * o[0] + w2 * o[1]) / den - 1; N[t] = op if min(o[0] if w1 else 1, o[1]) > 0 and abs(op) < .5 else np.nan
    return pd.Series(R), pd.Series(N)


if __name__ == "__main__":
    f = m.Path(__file__).parent / f"segnale_2007_2015_{MET}.csv"
    if f.exists(): pr = pd.read_csv(f, index_col=0, parse_dates=True).prev.to_dict()
    else:
        M = [(p, list(x.index)) for p, x in seg.groupby(seg.index.to_period("M"))]
        with ProcessPoolExecutor(3) as ex: pr = dict(q for r in ex.map(mese, M) for q in r)
    seg["prev"] = pd.Series(pr); seg["p"] = seg.F - seg.prev; seg.to_csv(f)
    R, N = finto(); yv = m.yahoo(Y, "VIXY"); rv = yv.close.pct_change(); j = pd.concat([R, rv], axis=1).dropna().loc["2011-01-06":]
    print("sedute senza contratto", saltate, "| VIXY finto contro vero 2011-2015: correlazione", round(j.corr().iloc[0, 1], 4), "somma log", round(np.log1p(j.iloc[:, 0]).sum(), 3), round(np.log1p(j.iloc[:, 1]).sum(), 3), "| aperture mancanti", int(N.loc["2007":"2010"].isna().sum()))
    g = ses[(ses >= "2007-01-03") & (ses <= "2015-12-31")]; ch = pd.Series(1.0, index=g); ap = ch.copy(); u = 1e6     # livello alto: le spese in dollari per azione restano trascurabili
    for t in g:
        if t >= pd.Timestamp("2011-01-05"): no, r = yv.open[t] / yv.close[ses[ses.searchsorted(t) - 1]] - 1, rv[t]
        else: r = R[t]; no = N[t] if pd.notna(N[t]) else 0.0
        ap[t] = u * (1 + no); u *= 1 + r; ch[t] = u
    fa = ys.adj / ys.close; A = pd.DataFrame({"SPY": (ys.open * fa).reindex(g), "VIXY": ap, "SVXY": 1.0}); C = pd.DataFrame({"SPY": ys.adj.reindex(g), "VIXY": ch, "SVXY": 1.0}); K = A * 0 + 1; dv = pd.Series(0.0, index=g)
    su = (seg.p < 0).reindex(gg).astype(bool).shift(1, fill_value=False).reindex(g).to_numpy(bool)
    spy = ys.adj.pct_change().reindex(g); spy.iloc[0] = C.SPY.iloc[0] / A.SPY.iloc[0] - 1; c = m.contanti(g)
    print("giorni p<0", su.sum(), "su", len(g), "episodi", (su & ~np.r_[False, su[:-1]]).sum(), pd.Series(su, index=g).groupby(g.year).sum().to_dict())
    CO = dict(intere=False, commissione=0.0, scarto=np.array([0.0, 0.0005, 0.0]))
    for nome, X in (("apertura di t+1", A), ("chiusura di t+1", C)):
        for per, k in (("2007-2015", g >= "2007"), ("2007-2010", g < "2011"), ("2011-2015", g >= "2011")):
            S_ = {v: m.conto(g, X, C, K, dv, su, (1 - w, w, 0), (1, 0, 0), **CO)[0][k] for v, w in (("V1", .1), ("V2", .2))}
            print(f"{nome} {per}:", " | ".join(f"{v} tot {m.mis(x)['tot']:.1f} disc {m.mis(x)['disc']:.1f} sh {m.mis(x)['sh']:.2f} 2a {(m.prob({v: x}, spy[k], c[k], v)[0] if v != 'SPY' else .5):.3f}" for v, x in (("SPY", spy[k]), *S_.items())))
        x = m.conto(g, X, C, K, dv, su, (.9, .1, 0), (1, 0, 0), **CO)[0]; print("  V1-SPY per anno", (m.anni(x) - m.anni(spy)).round(1).to_dict())
        dl = np.log1p(x) - np.log1p(spy); a = np.flatnonzero(su & ~np.r_[False, su[:-1]]); b = np.flatnonzero(su & ~np.r_[su[1:], False])
        E = sorted([(float(round(dl.iloc[i:min(q + 2, len(g))].sum(), 3)), str(g[i].date()), str(g[q].date())) for i, q in zip(a, b)], reverse=True); print("  episodi migliori", E[:4], "peggiori", E[-3:], "vantaggio log", round(dl.sum(), 3))
    vv = C.VIXY.pct_change(); print("VIXY al giorno (chiusura-chiusura) p<0", round(1e4 * vv[su].mean(), 1), "pb, p>=0", round(1e4 * vv[~su].mean(), 1), "pb; solo dal 2011:", round(1e4 * vv[su & (g >= "2011")].mean(), 1), round(1e4 * vv[~su & (g >= "2011")].mean(), 1))
