"""Prova 276: cancello delle regole e 50 nomi a caso. Nessun rendimento del portafoglio.
Uso: python3 -m stock.ricerca.prova_276.cancello"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_276 import dati as P, segmenti as S

QUI, D = S.QUI, S.D


def prepara():
    T, simbolo = P.prezzi()
    u = P.mensile(T, simbolo)
    s, pesi, r = P.bilanci()
    A, K, alti = P.universo(u, s, pesi)
    return T, simbolo, u, s, pesi, r, A, K, alti


if __name__ == "__main__":
    T, simbolo, u, s, pesi, r, A, K, alti = prepara()
    A.to_parquet(D / "ammesse.parquet", index=False)
    K = K[(K.data >= "2016-03-01") & (K.data <= "2024-11-30")].copy()
    K["passa"] = (K.ammesse >= 100) & (K.industrie5 >= 30)
    K.to_csv(QUI / "cancello.csv", index=False)
    print("mesi", len(K), "passano", int(K.passa.sum()), "primo che passa", K.data[K.passa].min(), "ultimo che non passa", K.data[~K.passa].max())
    print("ammesse min/mediana/max", K.ammesse.min(), int(K.ammesse.median()), K.ammesse.max(), "| industrie con 5+ min/mediana/max", K.industrie5.min(), int(K.industrie5.median()), K.industrie5.max())
    # 50 coppie (societa, nome) assegnate fra le ammesse, a caso
    a = u[["data", "col", "cik"]].dropna().merge(A[["data", "col"]], on=["data", "col"])
    a["cik"], s["cik"] = a.cik.astype("int64"), s.cik.astype("int64")
    a["data"] = a.data.astype("datetime64[ns]")
    a = pd.merge_asof(a.sort_values("data"), s.assign(filed=s.filed.astype("datetime64[ns]")).sort_values("filed")[["cik", "filed", "adsh", "name"]], left_on="data", right_on="filed", by="cik")
    x = r[(r.ind > 0) & r.adsh.isin(set(a.adsh))].merge(a[["adsh", "name"]].drop_duplicates("adsh"), on="adsh")
    x = x.drop_duplicates(["name", "parole"]).sort_values(["name", "parole"]).reset_index(drop=True)
    c = x.sample(50, random_state=276)
    sigle = {n: (g, nome) for n, g, nome, _ in S.industrie()}
    c.assign(industria=c.ind.map(lambda i: sigle[i][0]))[["name", "parole", "industria"]].to_csv(QUI / "controllo_50.csv", index=False)
    print("coppie assegnate fra le ammesse", len(x), "-> 50 in controllo_50.csv")
