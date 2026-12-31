"""Prova 273: ammesse mese per mese (con quante la serie finisce prima del dicembre 2024) e quota degli scambi di V1 con il prezzo d'asta.
Uso: python3 -m stock.ricerca.prova_273.conteggi"""
import os, sys
import pandas as pd
from stock.ricerca.prova_273.dati import C, QUI


def main():
    S = pd.read_parquet(C / "segnale.parquet")
    a = S[S.motivo == "ammessa"]
    p = pd.read_parquet(C / "lungo.parquet", columns=["col", "data"])
    ultimo = p.groupby("col").data.max()
    a = a.assign(finisce=a.col.map(ultimo) < pd.Timestamp("2024-12-02"))
    m = a.groupby("g").agg(ammesse=("col", "size"), con_G_positivo=("G", lambda x: int((x > 0).sum())), serie_che_finisce=("finisce", "sum"))
    m.to_csv(QUI / "ammesse_per_mese.csv")
    l = pd.read_csv(QUI / "liste.csv", parse_dates=["g"])
    A = pd.read_parquet(C / "aste.parquet")
    A = A[A.ap > 0]
    A = set(zip(A.sim, A.g))
    K = pd.DatetimeIndex(sorted(p.data.unique()))
    ha = set(zip(p.col, p.data))
    nome = l.drop_duplicates("col").set_index("col").sim
    tot = ok = 0
    prima = set()
    for g, x in l.groupby("g"):
        d = K[K.searchsorted(g) + 1]
        adesso = set(x.col)
        for c in adesso | prima:
            if (c, d) in ha:
                tot += 1
                ok += (nome[c], str(d.date())) in A
        prima = adesso
    print("mesi", len(m), "| scambi di V1 con prezzo d'asta", ok, "di", tot)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
