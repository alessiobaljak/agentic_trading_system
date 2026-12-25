"""I tre controlli della prova 188, prima di ogni rendimento. Uso: python3 -m stock.ricerca.prova_188.controlli v2
disturbo() e identita() sono chiamati da prova.completo."""
import sys
import numpy as np, pandas as pd
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_188 import prova as P


def disturbo(X, Z):
    """Controllo 3: si cambiano a caso tutti i prezzi dopo le 15:45 del giorno g0 (asta di chiusura, barra, volume, chiusura grezza, con lo stesso fattore) e tutti quelli
    dei giorni dopo (anche 15:45, aperture, minuti): i 25 dati d'ingresso di g0 non devono cambiare."""
    rng = np.random.default_rng(188); K = X["K"]; R = []
    for giorno in ("2018-03-15", "2020-03-16", "2021-11-26", "2023-06-30", "2024-12-31"):
        i0 = int(K.searchsorted(pd.Timestamp(giorno))); da = max(i0 - 320, 0); cal = K[da:i0 + 2]; j0 = i0 - da
        def taglia(df): return df.reindex(index=cal, columns=X["col"]).copy()
        def rumore(df, dal):
            v = df.to_numpy(dtype="float64", copy=True); v[dal:] *= rng.uniform(.5, 1.5, v[dal:].shape); return pd.DataFrame(v, df.index, df.columns)
        C, V, O, G = (taglia(x) for x in (X["P"]["Close"], X["P"]["Volume"], X["P"]["Open"], X["G"]))
        f = rng.uniform(.5, 1.5, C.to_numpy()[j0:].shape)
        C2, G2 = C.to_numpy(dtype="float64", copy=True), G.to_numpy(dtype="float64", copy=True); C2[j0:] *= f; G2[j0:] *= f
        C2 = pd.DataFrame(C2, cal, X["col"]); G2 = pd.DataFrame(G2, cal, X["col"])
        A = {k: taglia(v) for k, v in X["A"].items() if k != "conteggi"}; A2 = dict(A); A2["ch"] = rumore(A["ch"], j0); A2["ap"] = rumore(A["ap"], j0 + 1)
        for k in ("notte", "notte_barre", "k"): A2[k] = rumore(A[k], j0 + 1)
        for k in ("giorno", "giorno_barre"): A2[k] = rumore(A[k], j0)
        spy = X["spy"].reindex(cal).copy(); spy2 = spy.copy(); spy2.iloc[j0:, spy.columns.get_loc("Close")] *= 1.3; spy2.iloc[j0 + 1:, spy.columns.get_loc("Open")] *= .7
        P1 = taglia(X["P1"]); P12 = rumore(P1, j0 + 1); q = {k: taglia(v) for k, v in X["q"].items()}; q2 = {k: rumore(v, j0 + 1) for k, v in q.items()}
        base = dict(u=X["u"], spy=spy, K=cal, P={"Close": C, "Volume": V, "Open": O}, col=X["col"], G=G, A=A, P1=P1, q=q)
        rotto = dict(base, spy=spy2, P={"Close": C2, "Volume": rumore(V, j0), "Open": rumore(O, j0 + 1)}, G=G2, A=A2, P1=P12, q=q2)
        for gr in (500, 1500):
            a, b = (P.righe(x, gr, giorno, giorno) for x in (base, rotto)); v = Z[(Z.g == giorno) & (Z.gr == gr)]
            stesse = list(a.sim) == list(b.sim) == list(v.sim)
            d1 = float(np.nanmax(np.abs(a[T.F].to_numpy() - b[T.F].to_numpy()))) if stesse else np.nan
            d2 = float(np.nanmax(np.abs(a[T.F].to_numpy() - v[T.F].to_numpy()))) if stesse else np.nan
            d3 = float(np.nanmax(np.abs(a.giu.to_numpy() - b.giu.to_numpy()))) if stesse else np.nan
            R.append(dict(giorno=giorno, gruppo=gr, righe=len(a), stesse_righe=stesse, diff_max_disturbando_il_futuro=d1, diff_max_contro_tavola=d2, diff_giu=d3))
    R = pd.DataFrame(R); R.to_csv(P.RIS / "controllo3_disturbo.csv", index=False); print(R.to_string(index=False))
    assert R.stesse_righe.all() and (R.diff_max_disturbando_il_futuro < 1e-6).all() and (R.diff_giu < 1e-9).all(), "controllo 3 FALLITO"


def identita(Z, X, Tc0, Tc):
    """Controllo 2: da chiusura a chiusura = (1 + notte) x (1 + giorno) - 1 con le aste ufficiali."""
    K, col = X["K"], X["col"]; A = X["A"]; ch, ap, k = (A[x].reindex(index=K, columns=col) for x in ("ch", "ap", "k"))
    cc = (ch.shift(-1) * k.shift(-1) / ch - 1).to_numpy(); gio = (ch / ap - 1).shift(-1).to_numpy(); doppie = (ch.notna() & ch.shift(-1).notna() & ap.shift(-1).notna()).to_numpy()
    liv = (Tc0.shift(-1) / Tc0 - 1).to_numpy(); i = K.get_indexer(Z.g); j = col.get_indexer(Z.sim); ok = (i + 1 < len(K)) & (j >= 0); i1, j1 = i[ok], j[ok]
    d = pd.DataFrame({"g": Z.g.to_numpy()[ok], "sim": Z.sim.to_numpy()[ok], "notte": Z.y.to_numpy()[ok], "giorno": gio[i1, j1], "cc": cc[i1, j1], "cc_livelli": liv[i1, j1], "aste": doppie[i1, j1]})
    d["diff"] = d.cc - ((1 + d.notte) * (1 + d.giorno) - 1); d["diff_livelli"] = d.cc_livelli - d.cc
    q = d[d.aste & d["diff"].notna()]; corr = (np.nan_to_num((Tc / Tc0).to_numpy()[i1, j1], nan=1) != 1)
    r = dict(righe=len(Z), con_aste=len(q), quota_entro_005=float((q["diff"].abs() <= 5e-4).mean()), quota_entro_005_tutte=float((d["diff"].abs() <= 5e-4).sum() / d["diff"].notna().sum()),
             righe_senza_confronto=int(d["diff"].isna().sum()), livelli_entro_005=float((q.diff_livelli.abs() <= 5e-4).mean()))
    print("controllo 2:", r)
    pd.DataFrame([r]).to_csv(P.RIS / "controllo2.csv", index=False)
    q.loc[q["diff"].abs().sort_values(ascending=False).index[:20]].to_csv(P.RIS / "controllo2_differenze.csv", index=False, float_format="%.6f")
    q.loc[q.diff_livelli.abs().sort_values(ascending=False).index[:20]].to_csv(P.RIS / "controllo2_differenze_livelli.csv", index=False, float_format="%.6f")
    assert r["quota_entro_005"] >= .99 and r["livelli_entro_005"] >= .99, "controllo 2 FALLITO"


def v2():
    """Controllo 1: la V2 della 176 rifatta (bersaglio notte) contro le previsioni salvate, sulle due tavole."""
    from stock.ricerca.prova_176 import insieme as I
    B = I.leggi("sviluppo"); n = P.previsioni("NOTTE", 0, len(B)); Z = pd.read_parquet(P.D / "righe_completo.parquet", columns=["g", "sim", "y", "giu", "ch", "P1"]); c = P.previsioni("NOTTE", 1, len(Z))
    s = pd.concat([pd.read_parquet(P.DATI / f"p176_v2b_{a}.parquet", columns=["g", "sim", "gr", "V2"]) for a in P.ANNI], ignore_index=True)
    m = B[["g", "sim", "gr"]].assign(p=n); m = m[m.g.dt.year >= 2018]; m = m.iloc[np.argsort(m.g.dt.year.to_numpy(), kind="stable")].reset_index(drop=True); stesse = len(m) == len(s) and bool((m.sim.to_numpy() == s.sim.to_numpy()).all() and (m.g.to_numpy() == s.g.to_numpy()).all())
    R = [dict(tavola="partenza", righe=len(s), stesse_righe=stesse, differenza_massima=float(np.abs(m.p.to_numpy() - s.V2.to_numpy()).max()) if stesse else np.nan)]
    V = pd.read_parquet(P.DATI / "p176d" / "tavola.parquet"); V = V[V.g <= "2024-12-31"]
    stesse = len(V) == len(Z) and bool((V.g.to_numpy() == Z.g.to_numpy()).all() and (V.sim.to_numpy() == Z.sim.to_numpy()).all())
    R.append(dict(tavola="completo", righe=len(V), stesse_righe=stesse, differenza_massima=float(np.abs(c - V.V2.to_numpy()).max()) if stesse else np.nan))
    R = pd.DataFrame(R)
    if stesse:
        giu = Z.giu.where(~Z.sim.isin(I.vietati()), -1.0)
        for k, x in (("y", Z.y), ("giu", giu), ("ch", Z.ch), ("P1", Z.P1)): R[f"diff_{k}"] = [np.nan, float(np.nanmax(np.abs(x.to_numpy() - V[k].to_numpy())))]; R[f"buchi_{k}"] = [np.nan, int((x.isna().to_numpy() != V[k].isna().to_numpy()).sum())]
    R.to_csv(P.RIS / "controllo1_v2.csv", index=False); print(R.to_string(index=False))
    assert R.stesse_righe.all() and (R.differenza_massima < 1e-6).all(), "controllo 1 FALLITO"


if __name__ == "__main__": {"v2": v2}[sys.argv[1]]()
