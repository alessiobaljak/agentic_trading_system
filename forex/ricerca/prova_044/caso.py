"""Prova 044, confronto con il caso (sezione 10): segnali ruotati di settimane intere, tutta la sezione 8 rifatta. Riprende da caso.csv.

python3 -m forex.ricerca.prova_044.caso [secondi_disponibili]"""
from __future__ import annotations
import sys
import time
import numpy as np
import pandas as pd
from forex.ricerca.prova_044 import base, motore as mt

FILE = base.QUI / "caso.csv"


def una(w: int) -> dict:
    ris = mt.intero(base.ORDINE, sett=w, gruppi=("28",))
    serie = ris["serie"]["28"]
    gruppo, n_g = mt.scegli_gruppo(serie, ris["aper_g"]["28"])
    coppie, n_c = mt.scegli_coppie(base.ORDINE, ris, sett=w)
    out = {"settimane": w, "passano_gruppo": n_g, "scelte_gruppo": len(gruppo), "reggono_gruppo": 0, "t_G_2021_2024": np.nan,
           "passano_coppie": n_c, "scelte_coppie": len(coppie), "reggono_coppie": 0}
    if gruppo:
        s, c = mt.per_anno(serie[gruppo], range(5, 9)); out["reggono_gruppo"] = sum(mt.regge(s[i], c[i]) for i in range(len(gruppo)))
        x = mt.serie_G(gruppo, base.GRUPPO28, 3 / 28, sett=w)[0]
        out["t_G_2021_2024"] = float(mt.sharpe_t(x[None, mt.N1:])[1][0])
    for c, i, _ in coppie:
        k = base.ORDINE.index(c)
        out["reggono_coppie"] += mt.regge(ris["somme"][k, i, 5:], ris["conti"][k, i, 5:] - 1)
    return out


def main():
    disponibili = float(sys.argv[1]); inizio = time.time()
    rng = np.random.default_rng(44); tutti = rng.permutation(np.arange(26, base.SETTIMANE - 26 + 1))
    fatte = pd.read_csv(FILE) if FILE.exists() else None
    n = 0 if fatte is None else len(fatte); spesi = 0.0 if fatte is None else float(fatte["secondi"].sum())
    while n < 100 and (n < 40 or spesi + spesi / n * 5 <= disponibili):
        blocco = []
        for j in range(n, min(n + 5, 100)):
            t0 = time.time(); r = una(int(tutti[j])); r = {"rotazione": j + 1, **r, "secondi": time.time() - t0}; blocco.append(r); spesi += r["secondi"]
        pd.DataFrame(blocco).to_csv(FILE, mode="a", header=not FILE.exists(), index=False, float_format="%.5f"); n += len(blocco)
        print(pd.Timestamp.now("UTC").strftime("%H:%M:%S"), "rotazioni", n, f"secondi {spesi:.0f}", flush=True)


if __name__ == "__main__":
    main()
