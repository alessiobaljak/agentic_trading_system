"""Prova 275: il segnale di ogni fine mese (media dei rendimenti del mese delle altre società, pesata col coseno delle classi dei brevetti).
Uso: python3 -m stock.ricerca.prova_275.segnale   ->  dati/p275/segnale.parquet (data, cik, col, posto, seg, seg_senza_settore)"""
import glob
from pathlib import Path
import numpy as np, pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
G = D / "p275"


def segnali(W, r, ha_r, sic2, quali):
    """W: società x classi (quote); r: rendimento del mese; ha_r: chi ha il rendimento; quali: righe da calcolare. Rende segnale e segnale senza lo stesso settore."""
    V = W / np.linalg.norm(W, axis=1, keepdims=True)
    S = V[quali] @ V.T
    S[np.arange(len(quali)), quali] = 0.0
    S *= ha_r
    r = np.nan_to_num(r)
    out = []
    for P in (S, np.where((sic2[quali][:, None] == sic2[None, :]) & (sic2[quali][:, None] >= 0), 0.0, S)):
        peso = P.sum(1)
        out.append(np.divide(P @ r, peso, out=np.full(len(quali), np.nan), where=peso > 1e-12))
    return out


def main():
    z = np.load(G / "tavole.npz")
    K = pd.DatetimeIndex(z["giorni"]); col = pd.Index(z["col"].astype(object))
    C, O = z["c"], z["o"]
    U = pd.read_parquet(G / "universo.parquet")
    U = U[U.brevetti].copy()
    B = pd.read_parquet(G / "brevetti.parquet", columns=["cik", "classe", "data"])
    B["classe"] = B.classe.astype("category")
    classi = B.classe.cat.categories
    sic = pd.read_csv(D / "sec_sic.csv").drop_duplicates("cik").set_index("cik").sic
    # sec_sic.csv è parziale: il codice mancante si prende dai bilanci in conti/ (ultimo depositato)
    F = pd.concat([pd.read_parquet(f, columns=["cik", "sic", "filed"]).drop_duplicates() for f in sorted(glob.glob(str(D / "conti" / "*.parquet")))], ignore_index=True)
    F["sic"] = pd.to_numeric(F.sic, errors="coerce")
    F = F[F.sic > 0].sort_values("filed", kind="stable").drop_duplicates("cik", keep="last").set_index("cik").sic
    sic = sic.combine_first(F)
    del F
    R = []
    for g, x in U.groupby("data"):
        i = K.get_loc(g); j = col.get_indexer(x.col)
        inizio_mese = K.searchsorted(g.to_period("M").start_time)
        if inizio_mese == 0:
            base = O[0, j]
        else:
            base = pd.DataFrame(C[inizio_mese - 5:inizio_mese][:, j]).ffill().to_numpy()[-1]
        r = C[i, j] / base - 1
        ha_r = np.isfinite(r)
        w = B[(B.data > g - pd.DateOffset(months=60)) & (B.data <= g) & B.cik.isin(set(x.cik))]
        ciks = pd.Index(x.cik)
        W = np.zeros((len(ciks), len(classi)))
        np.add.at(W, (ciks.get_indexer(w.cik), w.classe.cat.codes.to_numpy()), 1.0)
        assert (W.sum(1) > 0).all()
        W /= W.sum(1, keepdims=True)
        s2 = (sic.reindex(ciks).fillna(-100).to_numpy() // 100).astype(int)
        quali = np.flatnonzero(x.ammessa.to_numpy())
        a, b = segnali(W, r, ha_r, s2, quali)
        y = x.iloc[quali]
        R.append(pd.DataFrame(dict(data=g, cik=y.cik.to_numpy(), col=y.col.to_numpy(), simbolo=y.simbolo.to_numpy(), posto=y.posto.to_numpy(), seg=a, seg_senza_settore=b,
                                   n_j=int(ha_r.sum()), senza_sic=(s2[quali] < 0))))
    T = pd.concat(R, ignore_index=True)
    T.to_parquet(G / "segnale.parquet", index=False)
    n = T.groupby("data").seg.count()
    print("mesi", T.data.nunique(), "| ammesse con segnale", int(n.min()), "-", int(n.max()), "| j per mese", int(T.n_j.min()), "-", int(T.n_j.max()), "| senza SIC", round(float(T.senza_sic.mean()), 3))


if __name__ == "__main__":
    main()
