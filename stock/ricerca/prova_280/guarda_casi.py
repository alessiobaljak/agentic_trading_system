"""Prova 280: le fonti del numero di azioni dei casi dubbi. Uso: python3 -m stock.ricerca.prova_280.guarda_casi SIMBOLO..."""
import sys
import pandas as pd
from stock.ricerca.prova_280.comune import *
from stock.ricerca.prova_280.universo import bilanci


def main(simboli):
    U = pd.read_parquet(C / "universo.parquet"); T, F = bilanci(); a = pd.read_parquet(D / "azioni_frontespizio.parquet")
    for s in simboli:
        x = U[(U.simbolo == s) & (U.rapporto >= .1)].sort_values("rapporto", ascending=False).head(1)
        if x.empty:
            continue
        r = x.iloc[0]; c = int(r.cik); g = r.giorno
        ff = F[(F.cik == c) & (F.accettato <= g)].sort_values("accettato").tail(3)
        print("==", s, r.col, c, str(g.date()), "|", [(str(v.accettato.date()), v.form, v["name"][:25], v.sic) for _, v in ff.iterrows()])
        f = a[(a.cik == c) & (a.data <= str(g.date()))].sort_values("data").tail(2)
        t = T[(T.cik == c) & (T.accettato <= g)].sort_values("accettato").tail(4)
        print("  front", [(str(v.data)[:10], round(v.azioni / 1e6, 1)) for v in f.itertuples()], "| conti", [(v.tag[:6], int(v.ddate), int(v.qtrs), round(v.value / 1e6, 1), str(v.accettato.date())) for v in t.itertuples()])


if __name__ == "__main__":
    main(sys.argv[1:])
