"""Prova 275: titoli di alcuni brevetti, per il controllo a mano dei legami. Uso: python3 -m stock.ricerca.prova_275.titoli_brevetti "Titolare 1" "Titolare 2" """
import sys
from pathlib import Path
import pandas as pd, pyarrow.parquet as pq
from stock.ricerca.prova_275.riduci import pezzi

G = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p275")


def main(nomi):
    A = pq.read_table(G / "assegni.parquet", filters=[("titolare", "in", nomi)]).to_pandas()
    A["titolare"] = A.titolare.astype(str)
    A = A.sort_values("data").groupby("titolare").head(3)
    T = pd.concat([x[x.patent_id.isin(set(A.patent_id))] for x in pezzi("g_patent.tsv", ["patent_id", "patent_title"], 500_000)])
    for r in A.merge(T, on="patent_id").itertuples():
        print(r.titolare[:30], "|", str(r.data)[:10], "|", r.patent_title[:100])


if __name__ == "__main__":
    main(sys.argv[1:])
