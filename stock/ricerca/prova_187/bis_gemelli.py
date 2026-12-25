"""Prova 187 bis: i 20 gemelli di testo di ogni fine mese (REGOLE_BIS.md, AMBIGUITA_BIS.md punti 1, 2). Nessun prezzo qui.
Uso: python3 -m stock.ricerca.prova_187.bis_gemelli"""
import glob
import numpy as np, pandas as pd
from stock.ricerca.prova_184 import prova as P184
from stock.ricerca.prova_187 import gemelli as G

RIS = G.QUI / "risultati_bis"; D = G.D; N_GEM = 20


def documenti(parole=True):
    col = ["cik", "acc", "utc", "parte", "n"] + (["parole"] if parole else [])
    d = pd.concat([pd.read_parquet(f, columns=col).query("parte == 'B'") for f in sorted(glob.glob(str(G.DATI / "bilanci2" / "pezzo_*.parquet")))], ignore_index=True)
    d["t"] = d.utc.dt.tz_localize("UTC").dt.tz_convert(G.NY).dt.tz_localize(None).astype("datetime64[ns]")
    return d[d.t < pd.Timestamp("2025-01-01")].sort_values(["t", "acc"]).reset_index(drop=True)


def scegli(C, ciks, k=N_GEM):
    """Per ogni riga i k indici col coseno più alto (se stessa esclusa), a pari merito il numero di società più basso."""
    out = []
    for i in range(len(ciks)):
        j = np.lexsort((ciks, -C[i])); j = j[j != i][:k]; out.append(j)
    return out


def main():
    D.mkdir(exist_ok=True); RIS.mkdir(exist_ok=True); cal = G.calendario(); fine = pd.Series(cal, index=cal.to_period("M")).groupby(level=0).max()
    TUTTI = documenti(); T = TUTTI[TUTTI.n > 0].reset_index(drop=True); X = G.matrice(T); t = T.t.to_numpy(); print("voci 1", len(T), "su", len(TUTTI), "vocabolario", X.shape[1], flush=True)
    for nome, U in G.universi().items():
        U = U[U.m.isin(fine.index)].copy(); U["g"] = fine.reindex(U.m).to_numpy(); U["cik"] = P184.legame(U.rename(columns={"simbolo": "sim"}))
        U[["m", "simbolo", "cik"]].assign(m=U.m.astype(str)).to_parquet(D / f"bis_universo_{nome}.parquet")
        soc, coppie, mesi = [], [], []
        for m, u in U.groupby("m"):
            taglio = fine[m] + pd.Timedelta(minutes=930); k = int(np.searchsorted(t, taglio.as_unit("ns").to_datetime64(), "right"))
            filtro = np.flatnonzero(t[:k] > (taglio - pd.Timedelta(days=365)).as_unit("ns").to_datetime64())
            ciks = np.unique(u.cik[u.cik >= 0])
            tutti = TUTTI[(TUTTI.t <= taglio) & TUTTI.cik.isin(ciks)].drop_duplicates("cik", keep="last"); tutti = tutti[(fine[m] - tutti.t.dt.normalize()).dt.days <= 455]     # l'ultimo 10-K, anche senza voce 1
            vecchi = T.iloc[:k]; ultimi = vecchi[vecchi.acc.isin(set(tutti.acc))].sort_values("cik"); righe = ultimi.index.to_numpy(); c = ultimi.cik.to_numpy()
            if len(c) < 100 or len(filtro) < 100: continue
            V, pieno = G.vettori(X, filtro, righe); c = c[pieno]; V = V[np.flatnonzero(pieno)]
            C = (V @ V.T).toarray(); gem = scegli(C, c)
            soc.append(pd.DataFrame({"mese": str(m), "cik": c, "somiglianza": [float(C[i, j].mean()) for i, j in enumerate(gem)]}))
            coppie.append(pd.DataFrame({"mese": str(m), "cik": np.repeat(c, [len(j) for j in gem]), "gemello": c[np.concatenate(gem)], "coseno": np.concatenate([C[i, j] for i, j in enumerate(gem)])}))
            mesi.append(dict(mese=str(m), societa_universo=len(ciks), con_testo=len(c), documenti_filtro=len(filtro), coseno_medio_gemelli=float(soc[-1].somiglianza.mean())))
            if m.month == 12: print(nome, mesi[-1], flush=True)
        pd.concat(soc, ignore_index=True).to_parquet(D / f"bis_societa_{nome}.parquet"); pd.concat(coppie, ignore_index=True).to_parquet(D / f"bis_gemelli_{nome}.parquet", compression="zstd")
        pd.DataFrame(mesi).to_csv(RIS / f"mesi_{nome}.csv", index=False)


if __name__ == "__main__":
    main()
