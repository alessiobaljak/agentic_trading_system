"""Il legame fra la serie di prezzi (simbolo di oggi, come lo da' Alpaca) e la societa' (numero SEC), riconosciuto dai prezzi.
Alpaca mette tutta la storia sotto il simbolo di oggi; i moduli 3/4/5 portano il simbolo di allora: chi ha cambiato nome si perde (META, GOOGL) e un simbolo riusato lega la societa' sbagliata (COR = Cencora, non CoreSite).
Qui si confrontano i prezzi scritti dagli amministratori nei moduli (acquisti e vendite in borsa) con le chiusure grezze di quel giorno di TUTTE le serie: l'impronta non dipende dal simbolo.
Il legame serve solo a sapere di chi e' una serie: non e' un dato per i modelli. Uso: python3 -m stock.ricerca.legame   ->  ricerca/dati/legame.parquet; nelle prove: legame()."""
import glob
from pathlib import Path
import numpy as np, pandas as pd
DATI = Path(__file__).with_name("dati"); FILE = DATI / "legame.parquet"; TOLL, QUOTA, MINIMO, VALE = .04, .70, 5, 540


def impronte(op, C):
    """op: cik, giorno, prezzo (una riga per societa', giorno e prezzo). C: chiusure grezze (giorni x serie). Rende cik, sim, n, quota, da, a per le serie che combaciano."""
    op = op[op.giorno.isin(C.index) & (op.prezzo > 0)].drop_duplicates(["cik", "giorno"]); M = C.to_numpy("float64"); pos = pd.Series(range(len(C)), index=C.index); R = []
    for cik, x in op.groupby("cik"):
        if len(x) < MINIMO: continue
        if len(x) > 150: x = x.iloc[np.linspace(0, len(x) - 1, 150).astype(int)]
        m = M[pos[x.giorno].to_numpy()]; c = np.isfinite(m); ok = np.abs(m / x.prezzo.to_numpy()[:, None] - 1) <= TOLL; n = c.sum(0); q = np.where(n >= MINIMO, ok.sum(0) / np.maximum(n, 1), 0)
        for j in np.flatnonzero(q >= QUOTA): g = x.giorno.to_numpy()[ok[:, j]]; R.append((cik, C.columns[j], int(n[j]), float(q[j]), g.min(), g.max()))
    return pd.DataFrame(R, columns=["cik", "sim", "n", "quota", "da", "a"])


def scegli(I, m):
    """Dalle impronte e dai moduli (data, cik, sim di allora) alla tabella sim, cik, da, a, tipo: in ogni giorno una serie ha al massimo una societa'.
    forte = impronta lunga e precisa, qualunque sia il simbolo; confermato = impronta corta ma il simbolo torna; simbolo = nessuna operazione con cui controllare, vale il simbolo di allora."""
    m = m.sort_values("data"); vale = pd.Timedelta(VALE, "D"); vita = m.groupby("cik").data.agg(["min", "max"]); detti = set(zip(m.cik, m.sim)); I = I[I.cik.isin(vita.index)].copy()
    I["detto"] = [k in detti for k in zip(I.cik, I.sim)]; I["forte"] = (I.n >= 15) & (I.quota >= .8) & ((I.a - I.da).dt.days >= 180)
    I = I[I.forte | I.detto].copy(); I["tipo"] = np.where(I.forte, "forte", "confermato"); I["peso"] = I.n * I.quota + 1000 * I.detto * I.forte + 500 * I.detto; I["da"], I["a"] = vita["min"].reindex(I.cik).to_numpy(), (vita["max"].reindex(I.cik) + vale).to_numpy()
    p = m.groupby(["cik", "sim"]).data.agg(["min", "max"]).reset_index(); sicure = set(I.cik[I.forte]); p = p[~p.cik.isin(sicure) & (p.sim.str.len() <= 6)]; p = p[~pd.MultiIndex.from_frame(p[["cik", "sim"]]).isin(pd.MultiIndex.from_frame(I[["cik", "sim"]]))]
    p = pd.DataFrame({"cik": p.cik, "sim": p.sim, "n": 0, "quota": 0.0, "da": p["min"], "a": p["max"] + vale, "tipo": "simbolo", "peso": 0.0}); T = pd.concat([I[p.columns], p], ignore_index=True).sort_values("peso", ascending=False); R = []
    for sim, x in T.groupby("sim", sort=False):
        presi = []
        for r in x.itertuples():                                   # la piu' forte prende i suoi giorni, le altre quello che resta
            pezzi = [(r.da, r.a)]
            for u, v in presi: pezzi = [q for a, b in pezzi for q in ((a, min(b, u - pd.Timedelta(1, "D"))), (max(a, v + pd.Timedelta(1, "D")), b)) if q[0] <= q[1]]
            for a, b in pezzi: R.append((sim, r.cik, a, b, r.tipo, r.n, r.quota)); presi.append((a, b))
    return pd.DataFrame(R, columns=["sim", "cik", "da", "a", "tipo", "n", "quota"]).sort_values(["sim", "da"]).reset_index(drop=True)


def legame(): return pd.read_parquet(FILE)


def attacca(d, L=None, g="g", sim="sim"):
    """Aggiunge la colonna cik (Int64, vuota se non si sa) a una tabella con giorno e serie."""
    L = legame() if L is None else L; x = d[[g, sim]].assign(_r=np.arange(len(d))).sort_values(g); y = L.rename(columns={"sim": sim, "da": g})[[g, sim, "cik", "a"]].sort_values(g); x[g] = x[g].astype("datetime64[ns]"); y[g] = y[g].astype("datetime64[ns]")
    z = pd.merge_asof(x, y, on=g, by=sim); z["cik"] = z.cik.where(z[g] <= z.a).astype("Int64"); return d.assign(cik=z.sort_values("_r").cik.to_numpy())


def costruisci():
    from stock.ricerca.prova_184.scarica import moduli
    op = pd.concat([pd.read_parquet(f, columns=["cik", "giorno", "prezzo"]) for f in sorted(glob.glob(str(DATI / "p196" / "ins" / "*.parquet")))]); op = op.groupby(["cik", "giorno"], as_index=False).prezzo.median()
    C = pd.read_parquet(DATI / "p196" / "barre_CR.parquet"); C.index = pd.to_datetime(C.index); m = moduli(); return scegli(impronte(op, C), m), m, C


if __name__ == "__main__":
    L, m, C = costruisci(); L.to_parquet(FILE); print(len(L), "righe;", L.tipo.value_counts().to_dict())
    for c in (1326801, 1652044, 1490892, 1140859, 105319, 320193, 1512673, 4977): print(c, L[L.cik == c].drop(columns="cik").round(2).to_string(header=False, index=False))
    U = pd.concat([pd.read_parquet(DATI / f"{f}.parquet", columns=["g", "sim"]) for f in ("p176_500_sviluppo", "p176_sviluppo")]).drop_duplicates(); U = U[U.g >= "2017-01-01"]; U = attacca(U, L)
    x = m.rename(columns={"data": "g", "cik": "vecchio"}).drop_duplicates(["g", "sim"], keep="last").sort_values("g"); x["d0"] = x.g; V = pd.merge_asof(U.sort_values("g"), x, on="g", by="sim", allow_exact_matches=False); V["vecchio"] = V.vecchio.where((V.g - V.d0).dt.days <= VALE)
    a = V.assign(nuovo_c=V.cik.notna(), vecchio_c=V.vecchio.notna(), diverso=(V.cik.notna() & V.vecchio.notna() & (V.cik != V.vecchio)).fillna(False)); print(a.groupby(a.g.dt.year)[["nuovo_c", "vecchio_c", "diverso"]].mean().round(3).to_string()); print("in tutto", a[["nuovo_c", "vecchio_c", "diverso"]].mean().round(3).to_dict())
    print("righe con impronta controllata:", round(float(U.merge(L[["sim", "cik", "tipo"]].drop_duplicates(["sim", "cik"]).astype({"cik": "Int64"}), on=["sim", "cik"], how="left").tipo.isin(["forte", "confermato"]).mean()), 3)); print("diversi, i piu' frequenti:", a[a.diverso].groupby("sim").size().sort_values(ascending=False).head(25).to_dict()); print("senza societa', i piu' frequenti:", a[~a.nuovo_c].groupby("sim").size().sort_values(ascending=False).head(40).index.tolist())
