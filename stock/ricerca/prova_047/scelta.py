"""Prova 47, passo 1: sceglie segnali, pesi e scala SOLO con 1995-2015 e scrive pesi.csv (prima di ogni rendimento 2016-2024)."""
from __future__ import annotations

import pandas as pd

from stock.ricerca.prova_047 import p47_comune as pc


def main():
    f = pc.QUI / "pesi.csv"
    if f.exists():
        raise SystemExit("pesi.csv esiste gia': non si riscrive")
    out = []
    for ver, nome in pc.VERSIONI.items():
        R = pc.carica(nome)
        R = R[R.index <= pc.SC_FIN]       # il 2016-2024 non resta in memoria in questo passo
        out.append(pc.scegli(R, ver))
    d = pd.concat(out)
    d.to_csv(f, index=False)
    print(d.groupby(["versione", "miscela"]).agg(segnali=("segnale", "count"), k=("scala_k", "first")).to_string())


if __name__ == "__main__":
    main()
