"""Titoli per il controllo col segnale rimescolato: le barre giornaliere gia' in casa (grezze e corrette), sul calendario di borsa, con settore SIC quando si sa."""
import glob, re
from multiprocessing import Pool
import numpy as np, pandas as pd
from stock.ricerca.prova_247.dati247 import CAL, G, N, DATI, D, QUI
ELENCO = QUI.parent / "rettifiche_sbagliate.csv"


def uno(f):
    s = re.search(r"alpaca_(.+?)_1Day", f).group(1)
    try:
        r = pd.read_csv(f, usecols=["ora", "Close", "Volume"]); a = pd.read_csv(f.replace("_raw.csv", "_all.csv"), usecols=["ora", "Open", "Close"])
    except Exception: return None
    r = r[(r.Volume > 0) & (r.Close > 0)]; j = r.merge(a.rename(columns={"Open": "Open_a", "Close": "Close_a"}), on="ora"); g = j.ora.astype(str).str[:10]; m = g.isin(G.keys())
    if m.sum() < 80: return None
    k = np.array([G[x] for x in g[m]]); X = np.full((4, N), np.nan, dtype="float32")
    X[0, k], X[1, k], X[2, k], X[3, k] = j.Close[m], j.Close[m] * j.Volume[m], j.Open_a[m], j.Close_a[m]
    return s, X


def main():
    F = glob.glob(str(DATI / "alpaca_*_1Day_2015-01-01_2024-12-31_raw.csv.gz"))
    with Pool(3) as p: R = [x for x in p.imap_unordered(uno, F, chunksize=40) if x]
    R.sort(key=lambda x: x[0]); S = [s for s, _ in R]; X = np.stack([x for _, x in R])
    for s, g in pd.read_csv(ELENCO, keep_default_na=False)[["simbolo", "giorno"]].itertuples(index=False):        # giorni corretti nel verso sbagliato: resi neutri
        if s not in S or g not in G: continue
        i, k = S.index(s), G[g]; prima = np.flatnonzero(np.isfinite(X[i, 3, :k]))
        if not len(prima) or not np.isfinite(X[i, 2, k]): continue
        f = X[i, 2, k] / X[i, 3, prima[-1]]; X[i, 2:4, :k] *= f
    L = pd.read_parquet(DATI / "legame.parquet"); Sx = pd.read_parquet(DATI / "depositi_sec" / "societa.parquet")
    sic = {int(c): str(s) for c, s in zip(Sx.cik, Sx.settore) if str(s).isdigit()}
    t = pd.read_csv(DATI / "sec_sic.csv"); sic.update({int(c): str(int(s)) for c, s in zip(t.cik, t.sic) if pd.notna(s)})
    L = L[L.sim.isin(S)]; righe = [(S.index(r.sim), int(CAL.searchsorted(r.da)), int(CAL.searchsorted(r.a, side="right")), sic.get(int(r.cik), "")) for r in L.itertuples()]
    settore = np.full((len(S), N), "", dtype="U4")
    for i, a, b, s in righe:
        if s: settore[i, a:b] = s.zfill(4)
    np.savez(D / "pool.npz", S=np.array(S), X=X, settore=settore); print("titoli", len(S), "con settore", int((settore != "").any(axis=1).sum()))


if __name__ == "__main__": main()
