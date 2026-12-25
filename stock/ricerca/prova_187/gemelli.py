"""Prova 187: gemelli di testo di ogni fine mese (REGOLE.md, AMBIGUITA.md punti 1-9). Nessun prezzo qui.
Uso: python3 -m stock.ricerca.prova_187.gemelli"""
import glob
from pathlib import Path
import numpy as np, pandas as pd
from scipy import sparse
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_184 import prova as P184

QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"; D = DATI / "p187"; NY = "America/New_York"
SOGLIA_PAROLE, QUOTA_COPPIE, MIN_G, MAX_G = 0.25, 0.02, 5, 50


def documenti(parole=True):
    """Tutte le voci 1 (anche non trovate, n = 0) accettate fino al 31/12/2024, in ordine di accettazione (ora di New York)."""
    col = ["cik", "acc", "utc", "parte", "n"] + (["parole"] if parole else [])
    d = pd.concat([pd.read_parquet(f, columns=col).query("parte == 'B'") for f in sorted(glob.glob(str(DATI / "bilanci" / "pezzo_*.parquet")))], ignore_index=True)
    d["t"] = d.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None).astype("datetime64[ns]")
    return d[d.t < pd.Timestamp("2025-01-01")].sort_values(["t", "acc"]).reset_index(drop=True)


def settori():
    s = pd.read_csv(DATI / "p184" / "settori.csv", dtype=str, keep_default_na=False); return {int(c): v.zfill(4)[:2] for c, v in zip(s.cik, s.sic) if v}


def matrice(d):
    a = [np.frombuffer(p, "uint32") for p in d.parole]; lung = np.array([len(x) for x in a]); tutte = np.concatenate(a); voc, col = np.unique(tutte, return_inverse=True)
    ind = np.concatenate([[0], np.cumsum(lung)])
    return sparse.csr_matrix((np.ones(len(col), "float32"), col.astype("int32"), ind), shape=(len(d), len(voc)))


def vettori(X, righe_filtro, righe):
    """Vettori 0/1 di lunghezza 1 per `righe`, senza le parole presenti in oltre il 25% dei documenti di `righe_filtro`."""
    df = np.asarray(X[righe_filtro].sum(0)).ravel(); tieni = (df <= SOGLIA_PAROLE * len(righe_filtro)).astype("float32")
    V = X[righe].multiply(tieni).tocsr(); V.eliminate_zeros(); nor = np.sqrt(np.asarray(V.sum(1)).ravel())
    return sparse.diags(np.where(nor > 0, 1 / np.maximum(nor, 1), 0).astype("float32")) @ V, nor > 0


def scegli(C, ciks, sett):
    """C: coseni fra società (ordinate per cik). Ritorna soglia e, per ogni società con codice, i gemelli [(j, coseno)] (vuoto se meno di 5)."""
    n = len(ciks); iu = np.triu_indices(n, 1); soglia = float(np.quantile(C[iu], 1 - QUOTA_COPPIE)); s = np.array([sett.get(int(c), "") for c in ciks]); out = []
    for i in range(n):
        if not s[i]: out.append([]); continue
        j = np.flatnonzero((C[i] > soglia) & (s != s[i]) & (s != "") & (np.arange(n) != i)); j = j[np.lexsort((ciks[j], -C[i, j]))][:MAX_G]
        out.append([(int(k), float(C[i, k])) for k in j] if len(j) >= MIN_G else [])
    return soglia, s, out


def calendario():
    return P184.spy_barre().index


def universi():
    a = dc.universo_mensile(1500); a = a.assign(m=pd.to_datetime(a.mese).dt.to_period("M"))[["m", "simbolo"]]
    b = pd.read_csv(DATI / "p176d" / "elenco.csv", parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False); b = b.assign(m=b.mese.dt.to_period("M"))[["m", "simbolo"]]
    return {"partenza": a, "completo": b[b.m <= pd.Period("2024-12")]}


def main():
    D.mkdir(exist_ok=True); RIS.mkdir(exist_ok=True); cal = calendario(); fine = pd.Series(cal, index=cal.to_period("M")).groupby(level=0).max()
    TUTTI = documenti(); T = TUTTI[TUTTI.n > 0].reset_index(drop=True); X = matrice(T); sett = settori(); t = T.t.to_numpy(); print("voci 1", len(T), "vocabolario", X.shape[1], flush=True)
    for nome, U in universi().items():
        U = U[U.m.isin(fine.index)].copy(); U["g"] = fine.reindex(U.m).to_numpy(); U["cik"] = P184.legame(U.rename(columns={"simbolo": "sim"}))
        print(nome, "righe", len(U), "legate", round(float((U.cik >= 0).mean()), 3), flush=True)
        soc, coppie, mesi = [], [], []
        for m, u in U.groupby("m"):
            taglio = fine[m] + pd.Timedelta(minutes=930); k = int(np.searchsorted(t, taglio.as_unit("ns").to_datetime64(), "right"))
            filtro = np.flatnonzero(t[:k] > (taglio - pd.Timedelta(days=365)).as_unit("ns").to_datetime64())
            ciks = np.unique(u.cik[u.cik >= 0])
            vecchi = T.iloc[:k]
            # l'ultimo 10-K fra quelli accettati (anche senza voce 1): se è senza voce 1, niente testo (punto 3)
            tutti = TUTTI[(TUTTI.t <= taglio) & TUTTI.cik.isin(ciks)].drop_duplicates("cik", keep="last")
            tutti = tutti[(fine[m] - tutti.t.dt.normalize()).dt.days <= 455]
            ultimi = vecchi[vecchi.acc.isin(set(tutti.acc))]; ultimi = ultimi.sort_values("cik")
            righe = ultimi.index.to_numpy(); c = ultimi.cik.to_numpy()
            if len(c) < 100 or len(filtro) < 100: continue
            V, pieno = vettori(X, filtro, righe); c = c[pieno]; V = V[np.flatnonzero(pieno)]
            C = (V @ V.T).toarray(); soglia, s, gem = scegli(C, c, sett)
            n = len(c); iu = np.triu_indices(n, 1); con = (s[iu[0]] != "") & (s[iu[1]] != ""); ug = s[iu[0]] == s[iu[1]]; su = C[iu] > soglia
            mesi.append(dict(mese=str(m), societa_universo=len(ciks), con_testo=n, documenti_filtro=len(filtro), soglia=soglia, coppie_sopra=int((su & con).sum()), sopra_stesso_settore=int((su & con & ug).sum()),
                             coppie_tutte=int(con.sum()), tutte_stesso_settore=int((con & ug).sum()), con_segnale=sum(bool(x) for x in gem), gemelli_medi=float(np.mean([len(x) for x in gem if x] or [0]))))
            soc.append(pd.DataFrame({"mese": str(m), "cik": c, "n_gemelli": [len(x) for x in gem]}))
            coppie.append(pd.DataFrame([(str(m), int(c[i]), int(c[j]), v) for i, L in enumerate(gem) for j, v in L], columns=["mese", "cik", "gemello", "coseno"]))
            if m.month == 12: print(nome, m, mesi[-1], flush=True)
        pd.concat(soc, ignore_index=True).to_parquet(D / f"societa_{nome}.parquet"); pd.concat(coppie, ignore_index=True).to_parquet(D / f"gemelli_{nome}.parquet")
        pd.DataFrame(mesi).to_csv(RIS / f"mesi_{nome}.csv", index=False)


if __name__ == "__main__":
    main()
