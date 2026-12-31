"""Controlli sul pannello dell'universo (nessun rendimento di strategia): doppioni, salti inventati dalla correzione, buchi.
Uso: python3 -m stock.ricerca.prova_272.qualita"""
import os, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_272.dati import tavole, C
from stock.ricerca.rettifiche import sospetti


def main():
    T, nome, cal = tavole()
    U = pd.read_parquet(C / "universo.parquet")
    Cc, R = T["c_a"], T["c_r"]; K = Cc.index
    # doppioni: nello stesso mese due colonne con la stessa chiusura grezza nel giorno della decisione e nei 5 giorni prima
    dop = set()
    for m, x in U.groupby("mese"):
        g = x.decisione.iloc[0]; i = K.get_loc(g)
        z = R.iloc[i - 5:i + 1][list(x.col)].round(2).T
        d = z[z.duplicated(keep=False)]
        for _, y in d.groupby(list(d.columns)):
            dop.add(tuple(sorted(y.index)))
    print("coppie di colonne identiche nello stesso mese:", len(dop), list(dop)[:6])
    s = []
    for c in U.col.unique():
        a = pd.concat([Cc[c], R[c]], axis=1, keys="ar").dropna()
        s += [(c, *y) for y in sospetti(a.a, a.r)]
    z = pd.DataFrame(s, columns=["col", "giorno", "corretto", "grezzo", "fattore"])
    z.to_csv(C / "salti_sospetti.csv", index=False)
    print("giorni con la correzione che crea un salto (regola di rettifiche.py), nell'universo:", len(z))
    print(z.head(8).to_string(index=False))
    b = sum(int(Cc[c][Cc[c].first_valid_index():Cc[c].last_valid_index()].isna().sum() > 20) for c in U.col.unique())
    print("titoli dell'universo con più di 20 sedute di buco:", b)
    for s_ in ("FISV", "DOW", "LLL", "TTE", "MRSH", "BNY"):
        x = U[U.simbolo == s_]
        print(s_, len(x), end=" | ")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
