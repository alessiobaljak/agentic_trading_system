"""Prova 134: completa l'elenco dei titoli. Gli elenchi usati da scarica.py non hanno alcune societa' uscite nel 2016-2017 (PNRA, APOL,
QLIK, N...): qui si chiedono TUTTI i simboli di 1-4 lettere (barre mensili 2016-2018) e si aggiungono quelli nuovi. Si aggiungono anche le
societa' nascoste dal nome di un ETF che oggi usa lo stesso simbolo (lista a mano). Da lanciare DOPO scarica.py.
Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_134.completa
"""
import itertools
import string

import pandas as pd

from stock.ricerca.prova_134 import scarica as sc

D = sc.DATI
NASCOSTE = ["CA", "ULTI", "VR", "WR", "CAM", "MPG", "PCL", "BLOX", "BITA", "ATC", "TRIL", "AAAP", "CSH", "UN"]
BASE = 100000


def main():
    e = pd.read_csv(D / "entita.csv", keep_default_na=False)
    e = e[e.ent < BASE]
    f = D / "forza_bruta.csv.gz"
    if not f.exists():
        gia = set(pd.read_csv(D / "simboli.csv", keep_default_na=False).simbolo)
        tutti = ["".join(p) for n in range(1, 5) for p in itertools.product(string.ascii_uppercase, repeat=n)]
        tutti = [s for s in tutti if s not in gia]
        g = [tutti[i:i + 200] for i in range(0, len(tutti), 200)]
        righe = sc.in_parallelo(g, lambda x: sc.barre(x, "1Month", "raw", "", fine="2018-12-31"), "forza bruta")
        pd.DataFrame(righe, columns=sc.COL).to_csv(f, index=False)
    m = pd.read_csv(f, keep_default_na=False, na_values={"vw": [""]}, dtype={"simbolo": str})
    m["dol"] = m.v * m.vw.fillna(m.c)
    g = m.groupby("simbolo").agg(mesi=("data", "size"), primo=("data", "min"), ultimo=("data", "max"), max_dol_mese=("dol", "max"))
    g = g[(g.max_dol_mese >= sc.SOGLIA_MESE) & ~g.index.str.contains(r"ZZT$|TEST$")]
    nuove = g.reset_index().assign(asof="", alias=lambda x: x.simbolo, fondo_o_non_azione=False, misto=False, nome="", scelta=True)
    nuove.insert(0, "ent", range(BASE, BASE + len(nuove)))
    a_mano = e[e.simbolo.isin(NASCOSTE) & (e.max_dol_mese >= sc.SOGLIA_MESE)].index
    e.loc[a_mano, "scelta"] = True
    e = pd.concat([e, nuove[e.columns]], ignore_index=True)
    e.to_csv(D / "entita.csv", index=False)
    print("simboli nuovi trovati", m.simbolo.nunique(), "scelti", len(nuove), "nascosti riammessi", list(e.loc[a_mano, "simbolo"]), flush=True)

    s = e[e.scelta.astype(str) == "True"]
    for agg in ("raw", "all"):
        chieste = D / f"chieste_{agg}.csv"
        gia = set(pd.read_csv(chieste).ent)
        manca = s[~s.ent.isin(gia)]
        righe = []
        for asof, gr in manca.groupby("asof"):
            mappa = dict(zip(gr.simbolo, gr.ent))
            lista = list(mappa)
            for i in range(0, len(lista), 25):
                righe += [(mappa[r[0]], *r[1:]) for r in sc.barre(lista[i:i + 25], "1Day", agg, asof)]
        d = pd.DataFrame(righe, columns=["ent"] + sc.COL[1:])
        if len(d):
            assert d["data"].max() <= sc.FINE
            d.to_csv(D / f"giornalieri_{agg}.csv.gz", mode="a", header=False, index=False, compression="gzip")
        pd.DataFrame({"ent": sorted(gia | set(s.ent))}).to_csv(chieste, index=False)
        print("giornalieri", agg, "aggiunte righe", len(d), flush=True)


if __name__ == "__main__":
    main()
