"""Prova 275: 30 legami titolare-società presi a caso fra quelli usati nell'universo, con quello che serve per guardarli uno a uno. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_275.controllo_nomi seme"""
import sys
from pathlib import Path
import pandas as pd, pyarrow.parquet as pq

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_275")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
G = D / "p275"


def main(seme):
    U = pd.read_parquet(G / "universo.parquet")
    u = U[U.ammessa]
    L = pd.read_parquet(G / "legame_titolari.parquet")
    L = L[L.cik.isin(set(u.cik))]
    A = pq.read_table(G / "assegni.parquet", read_dictionary=["titolare"], filters=[("titolare", "in", list(set(L.titolare)))]).to_pandas()
    A["titolare"] = A.titolare.astype(str)
    q = A.groupby("titolare").agg(n=("patent_id", "size"), dal=("data", "min"), al=("data", "max"))
    P = L.join(q, on="titolare", how="inner").sort_values(["titolare", "cik"]).reset_index(drop=True)
    X = P.sample(30, random_state=seme)
    E = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    sic = pd.read_csv(D / "sec_sic.csv").drop_duplicates("cik").set_index("cik")
    B = pd.read_parquet(G / "brevetti.parquet", filters=[("cik", "in", [int(c) for c in X.cik])])
    righe = []
    for r in X.itertuples():
        x = u[u.cik == r.cik]
        cl = B[B.cik == r.cik].classe.astype(str).value_counts().head(3).index.tolist()
        righe.append(dict(titolare=r.titolare, cik=r.cik, nome_sec=r.nome_sec, simboli="/".join(sorted(set(x.simbolo))), nome_alpaca=" / ".join(sorted({str(E.get(s, "?"))[:45] for s in x.simbolo})),
                          settore=str(sic.descrizione.get(r.cik, "?")), classi=" ".join(cl), brevetti=r.n, primo=str(r.dal)[:4], ultimo=str(r.al)[:4],
                          in_universo=f"{str(x.data.min())[:7]}..{str(x.data.max())[:7]}"))
    T = pd.DataFrame(righe)
    T.to_csv(QUI / f"controllo_nomi_{seme}.csv", index=False)
    print("coppie fra cui si pesca", len(P))
    for r in T.itertuples():
        print(f"{r.titolare[:38]} | {r.nome_sec[:30]} | {r.simboli} | {r.nome_alpaca[:28]} | {r.settore[:28]} | {r.classi} | {r.brevetti} {r.primo}-{r.ultimo} | {r.in_universo}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
