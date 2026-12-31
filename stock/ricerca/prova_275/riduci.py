"""Prova 275: riduce i tre file dei brevetti a due tabelle piccole (dal 2011 al 31/12/2024), leggendoli a pezzi dallo zip.
assegni.parquet: patent_id, data, titolare (nome «organizzazione»). classi.parquet: patent_id, classe (CPC di 3 caratteri, senza la sezione Y, una volta per brevetto).
Uso: python3 -m stock.ricerca.prova_275.riduci"""
import zipfile
from pathlib import Path
import numpy as np, pandas as pd

G = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p275")


def pezzi(nome, colonne, righe=1_000_000):
    with zipfile.ZipFile(G / (nome + ".zip")) as z, z.open(nome) as f:
        yield from pd.read_csv(f, sep="\t", usecols=colonne, dtype=str, chunksize=righe, keep_default_na=False)


def main():
    P, ritirati, massimo = [], 0, ""
    for x in pezzi("g_patent.tsv", ["patent_id", "patent_date", "withdrawn"]):
        massimo = max(massimo, x.patent_date.max())
        x = x[(x.patent_date >= "2011-01-01") & (x.patent_date <= "2024-12-31")]
        ritirati += int((x.withdrawn == "1").sum())
        P.append(x.loc[x.withdrawn != "1", ["patent_id", "patent_date"]])
    P = pd.concat(P, ignore_index=True)
    assert not P.patent_id.duplicated().any()
    date = pd.Series(pd.to_datetime(P.patent_date).values, index=P.patent_id.values)
    print("brevetti 2011-2024", len(P), "ritirati tolti", ritirati, "data massima nel file", massimo, flush=True)
    del P
    ids = pd.Index(date.index)
    A = []
    for x in pezzi("g_assignee_disambiguated.tsv", ["patent_id", "disambig_assignee_organization"]):
        x = x[(x.disambig_assignee_organization != "") & x.patent_id.isin(ids)]
        A.append(x.rename(columns={"disambig_assignee_organization": "titolare"}))
    A = pd.concat(A, ignore_index=True).drop_duplicates()
    A["data"] = date.reindex(A.patent_id).values
    A["titolare"] = A.titolare.astype("category")
    A.to_parquet(G / "assegni.parquet", index=False, compression="zstd")
    ids = pd.Index(A.patent_id.unique())
    print("assegnazioni", len(A), "brevetti con organizzazione", len(ids), "titolari", A.titolare.nunique(), flush=True)
    del A
    C = []
    for x in pezzi("g_cpc_current.tsv", ["patent_id", "cpc_section", "cpc_class"], 2_000_000):
        x = x[(x.cpc_section != "Y") & x.patent_id.isin(ids)]
        C.append(x[["patent_id", "cpc_class"]].drop_duplicates())
    C = pd.concat(C, ignore_index=True).drop_duplicates().rename(columns={"cpc_class": "classe"})
    C["classe"] = C.classe.astype("category")
    C.to_parquet(G / "classi.parquet", index=False, compression="zstd")
    print("righe brevetto-classe", len(C), "brevetti con classe", C.patent_id.nunique(), "classi", C.classe.nunique(), sorted(C.classe.cat.categories)[:5])


if __name__ == "__main__":
    main()
