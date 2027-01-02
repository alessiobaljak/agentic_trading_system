"""Le versioni rifatte a più capitali (`capitale_2027-01-02.py`) passano come compagne (20%) di F5, F5 con la tendenza o G1? 2 gennaio 2027.
Giudice: `trecentocinquesima.compagna` (i cinque criteri del 15 dicembre), serie settimanali scritte dal ricalcolo. Solo 2021-2024.

Uso, dentro la copia: cd <cartella>/c1000 && PYTHONPATH=. python3 <repository>/audits/repro/capitale_compagne_2027-01-02.py <cartella> <uscita.json>"""
import json
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.src import vault

P7 = Path("research/programma7")
BASI = {"F5": P7 / "risultati_duecentocinquantasettesima/base_F5.csv.gz", "F5T": P7 / "risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz",
        "G1": P7 / "risultati_duecentocinquantasettesima/base_G1.csv.gz"}
CRITERI = ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso")


def serie(f):
    out = {}
    with open(f, "rb") as h:
        while True:
            try:
                d = pickle.load(h)
            except EOFError:
                return out
            out |= {n: d["serie"][n] for n in d["voti"]}


def main():
    cart = Path(sys.argv[1]) / "voti"
    q = quota(vault.pannello_sviluppo(), pd.Index(d295.LUNEDI), False)
    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    out = {}
    for f in sorted(cart.glob("*.pkl")):
        p, k = re.match(r"(\w+?)_(\d+)$", f.stem).groups()
        for nome, s in serie(f).items():
            s = pd.Series(s.to_numpy(float), index=np.asarray(s.index)).reindex(d295.LUNEDI).fillna(0.0)
            if (s == 0).all():
                print("indice diverso", f.stem, nome)
                continue
            d305.SEME = int(re.sub(r"\D", "", p))
            for b, x in basi.items():
                r = d305.compagna(s, x, q)
                out[f"{p}|{nome}|{k}|{b}"] = {"passa": bool(r["passa"]), "criteri": "".join("+" if r[c] else "-" for c in CRITERI), "guadagno": float(r["guadagno_sharpe"]),
                                              "p95": float(r["p95_caso"]), "sharpe": float(r["miscela"]["sharpe"]), "con_btc": float(r["base_piu_btc"]["sharpe"])}
    json.dump(out, open(sys.argv[2], "w"), indent=0)
    print("combinazioni", len(out), "passano", [k for k, v in out.items() if v["passa"]])


if __name__ == "__main__":
    main()
