"""Prova 275: prezzi, società, universo di ogni mese e brevetti per società. Nessun rendimento. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_275.dati   ->  dati/p275/{tavole.npz, universo.parquet, brevetti.parquet}, universo_per_anno.csv"""
import contextlib, glob, io, re, resource, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
from stock.ricerca import serie_complete as S
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_275")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
G = D / "p275"
FINE = pd.Timestamp("2024-12-31")
FONDO = re.compile(r"\bETF|\bETN|\bFund\b|iShares|ProShares|Direxion|SPDR|Vanguard|Invesco(?! Ltd| Mortgage)|WisdomTree|VanEck|Global X|First Trust|Grayscale|Bitwise|\bShares\b.*\bTrust\b|\bTrust Shares|T-Rex|GraniteShares|Defiance|YieldMax|Roundhill|Tradr|Leverage Shares|2X |3X |Bitcoin Trust|Ether\b|Preferred|Depositary Shares|Notes|Warrant|Rights?\b|Units?\b|When.?Issued|Schwab .* (Bond|Equity)", re.I)
RICEVUTA = re.compile(r"American Depositary|\bADRs?\b|\bADSs?\b", re.I)


def spy():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2016-01-01") & (s.index <= FINE)]


def tavole():
    K = spy().index
    p = pq.read_table(S.BARRE, columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"], read_dictionary=["col", "simbolo"]).to_pandas(self_destruct=True, split_blocks=True)
    assert p.data.max() <= FINE                       # stesso file di serie_complete.barre(), letto con poca memoria
    ic = K.get_indexer(p.data)
    cat = p.col.cat.categories.astype(str)
    ordine = np.argsort(cat.to_numpy())
    posto = np.empty(len(cat), int); posto[ordine] = np.arange(len(cat))
    j = posto[p.col.cat.codes.to_numpy()]
    ok = ic >= 0
    nomi = np.empty(len(cat), dtype=object)
    nomi[j[ok]] = p.simbolo.astype(str).to_numpy()[ok]
    presenti = np.array([x is not None for x in nomi])
    nome = pd.Series(nomi[presenti], index=cat.to_numpy()[ordine][presenti])
    T = {}
    for k in ("o_a", "c_a", "c_r", "dollari"):
        M = np.full((len(K), len(cat)), np.nan)
        M[ic[ok], j[ok]] = p[k].to_numpy()[ok]
        T[k] = pd.DataFrame(M[:, presenti], index=K, columns=nome.index, copy=False)
        del p[k], M
    del p
    R = pd.read_csv(ELENCO, keep_default_na=False)
    fatti = 0
    for s in R[pd.to_datetime(R.giorno) <= FINE].simbolo.unique():
        for c in nome.index[nome == {"UTX": "RTX"}.get(s, s)]:
            cc, oo = T["c_a"][[c]].rename(columns={c: s}), T["o_a"][[c]].rename(columns={c: s})
            with contextlib.redirect_stdout(io.StringIO()) as out:
                cc, oo = correggi(cc, oo)
            fatti += int(out.getvalue().split(":")[-1])
            T["c_a"][c], T["o_a"][c] = cc[s], oo[s]
    print("giorni con correzione sbagliata resi neutri:", fatti)
    for k in T:
        controlla_serie(T[k])
    return T, nome, K


def straniere(giorni, ciks):
    """Per ogni giorno di decisione: le società che a quel giorno sono «estere» (AMBIGUITA.md, 7c)."""
    F = pd.concat([pd.read_parquet(f, columns=["cik", "form", "filed"]).drop_duplicates() for f in sorted(glob.glob(str(D / "conti" / "*.parquet")))], ignore_index=True).drop_duplicates(ignore_index=True)
    base = F.form.str.replace("/A", "", regex=False)
    F = F.assign(tipo=np.where(base.isin(["10-K", "10-Q", "10-KT", "10-QT"]), "usa", np.where(base.isin(["20-F", "40-F"]), "estera", "")))
    F = F[F.tipo != ""].assign(data=pd.to_datetime(F.filed.astype(str), format="%Y%m%d"))
    F = F[F.data <= FINE].sort_values(["data", "tipo"])
    mai_usa = set(ciks) - set(F.cik[F.tipo == "usa"])
    primo = F.drop_duplicates("cik").set_index("cik").tipo
    out = {}
    for g in giorni:
        ultimo = F[F.data <= g].drop_duplicates("cik", keep="last").set_index("cik").tipo
        stato = ultimo.combine_first(primo)
        out[g] = set(stato.index[stato == "estera"]) | mai_usa
    return out, len(mai_usa)


def salva_tavole():
    T, nome, K = tavole()
    np.savez_compressed(G / "tavole.npz", o=T["o_a"].to_numpy(), c=T["c_a"].to_numpy(), r=T["c_r"].to_numpy(), d=T["dollari"].to_numpy(),
                        col=np.array(nome.index, dtype=str), simbolo=np.array(nome.values, dtype=str), giorni=K.values.astype("datetime64[D]"))
    print("tavole", T["c_a"].shape, "memoria massima MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)


def leggi_brevetti(Lt):
    """Una riga per società, brevetto e classe. Le tabelle grandi si leggono a pezzi."""
    A = pq.read_table(G / "assegni.parquet", read_dictionary=["titolare"]).to_pandas(self_destruct=True)
    A = A[A.titolare.isin(set(Lt.titolare))]
    A = A.assign(titolare=A.titolare.astype(str)).merge(Lt, on="titolare")[["cik", "patent_id", "data"]].drop_duplicates(["cik", "patent_id"])
    ids = pd.Index(A.patent_id.unique())
    Cl = []
    for b in pq.ParquetFile(G / "classi.parquet").iter_batches(500_000):
        x = b.to_pandas()
        x = x[x.patent_id.isin(ids)]
        Cl.append(pd.DataFrame(dict(n=ids.get_indexer(x.patent_id), classe=x.classe.astype(str).to_numpy())))
    Cl = pd.concat(Cl, ignore_index=True)
    Cl["classe"] = Cl.classe.astype("category")
    A = A.assign(n=ids.get_indexer(A.patent_id))[["cik", "n", "data"]]
    return A.merge(Cl, on="n")


def main():
    z = np.load(G / "tavole.npz")
    K = pd.DatetimeIndex(z["giorni"])
    nome = pd.Series(z["simbolo"].astype(object), index=z["col"].astype(object))
    R, V = (pd.DataFrame(z[k], index=K, columns=nome.index, copy=False) for k in ("r", "d"))
    C = R
    ultimi = pd.Series(K, index=K).groupby(K.to_period("M")).max()
    ultimi = ultimi[ultimi < pd.Timestamp("2024-12-01")]
    med = V.fillna(0).rolling(63, min_periods=1).median()
    lungo = R.loc[ultimi.values].stack().rename("c_r").reset_index()
    lungo.columns = ["data", "col", "c_r"]
    lungo["med"] = med.loc[ultimi.values].stack().reindex(pd.MultiIndex.from_frame(lungo[["data", "col"]])).values
    lungo["simbolo"] = lungo.col.map(nome)
    lungo = S.attacca_serie(lungo)
    n0 = len(lungo)
    lungo = lungo[lungo.cik.notna() & (lungo.c_r > 0)].copy()
    lungo["cik"] = lungo.cik.astype("int64")
    # fondi e ricevute estere
    E = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondi = set(pd.read_csv(D.parent / "prova_272" / "fondi_esclusi.csv", keep_default_na=False).simbolo)
    n = lungo.simbolo.map(E).fillna("")
    lungo = lungo[~lungo.simbolo.isin(fondi) & ~n.str.contains(FONDO) & ~n.str.contains(RICEVUTA)]
    est, mai = straniere(ultimi.values, lungo.cik.unique())
    lungo = pd.concat([x[~x.cik.isin(est[np.datetime64(g)] if np.datetime64(g) in est else est[g])] for g, x in lungo.groupby("data")])
    # una serie per società
    lungo = lungo.sort_values(["data", "med", "col"], ascending=[True, False, True]).drop_duplicates(["data", "cik"])
    # classifica fra le azioni ammesse con prezzo almeno 5 $
    lungo = lungo[lungo.c_r >= 5].copy()
    lungo["posto"] = lungo.groupby("data").cumcount() + 1
    # brevetti
    B = leggi_brevetti(pd.read_parquet(G / "legame_titolari.parquet", columns=["titolare", "cik"]))
    B.to_parquet(G / "brevetti.parquet", index=False, compression="zstd")
    ha = {}
    for g in ultimi.values:
        g = pd.Timestamp(g)
        ha[g] = set(B.cik[(B.data > g - pd.DateOffset(months=60)) & (B.data <= g)])
    lungo["brevetti"] = [c in ha[g] for c, g in zip(lungo.cik, lungo.data)]
    lungo["ammessa"] = lungo.brevetti & (lungo.posto <= 1500)
    lungo.to_parquet(G / "universo.parquet", index=False, compression="zstd")
    # conteggi per anno
    m = lungo.groupby("data").agg(ammesse=("ammessa", "sum"), top=("posto", lambda x: int((x <= 1500).sum())), j=("brevetti", "sum"), tutte=("cik", "size"))
    fine = {c: K[C[c].notna().to_numpy()].max() for c in lungo.col.unique()}
    righe = []
    for a, x in m.groupby(m.index.year):
        u = lungo[lungo.ammessa & (lungo.data.dt.year == a)]
        sparite = {k for k, c in zip(u.cik, u.col) if fine[c] < pd.Timestamp("2024-12-20")}
        tit = B[(B.data.dt.year == a)].cik.nunique()
        righe.append(dict(anno=a, ammesse_min=int(x.ammesse.min()), ammesse_media=round(x.ammesse.mean()), ammesse_max=int(x.ammesse.max()), nelle_1500_min=int(x.top.min()),
                          j_media=round(x.j.mean()), societa_con_brevetti_nell_anno=tit, ammesse_diverse=u.cik.nunique(), poi_uscite_dalla_borsa=len(sparite)))
    Q = pd.DataFrame(righe)
    Q.to_csv(QUI / "universo_per_anno.csv", index=False)
    u = lungo[lungo.ammessa]
    sp = {k for k, c in zip(u.cik, u.col) if fine[c] < pd.Timestamp("2024-12-20")}
    print(Q.to_string(index=False))
    print("società ammesse almeno un mese", u.cik.nunique(), "| poi uscite dalla borsa", len(sp), "| senza mai un 10-K/10-Q fra le serie legate", mai, "| righe serie-mese", n0,
          "| memoria massima MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)


if __name__ == "__main__":
    {"tavole": salva_tavole, "universo": main}[sys.argv[1]]()
