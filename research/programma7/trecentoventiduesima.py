"""Prova 322 (regole TRECENTOVENTIDUESIMA.md): la 321 C come compagna di F5, F5 con la tendenza e G1, criteri della 224 (funzione `compagna` della 305).
Uso: python3 -W ignore -m research.programma7.trecentoventiduesima"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoventiduesima"
P257, P289 = QUI / "risultati_duecentocinquantasettesima", QUI / "risultati_duecentottantanovesima"
BASI = {"F5": P257 / "base_F5.csv.gz", "F5T": P289 / "confronto_T1s_F5.csv.gz", "G1": P257 / "base_G1.csv.gz"}


def main():
    RIS.mkdir(exist_ok=True)
    c = pd.read_csv(QUI / "risultati_trecentoventunesima" / "settimane_C.csv.gz", index_col=0)["netto"]
    c = c.reindex(d295.LUNEDI)
    assert len(c) == 208 and not c.isna().any(), (len(c), int(c.isna().sum()))
    q = quota(vault.pannello_sviluppo(), pd.Index(d295.LUNEDI), False)
    out = {}
    for nome, f in BASI.items():
        b = d295.base_settimane(f)
        r = d305.compagna(c, b, q)
        r["correlazione"] = float(np.corrcoef(b, c)[0, 1])
        out[nome] = r
        prove.registra("trecentoventiduesima", nome, {"base": nome, "compagna": "321 C", "quota": 0.2}, "settimane", 208, r, "passa" if r["passa"] else "no", note="miscela, serie già nel conto")
        print(nome, "passa" if r["passa"] else "NO", {k: v for k, v in r.items() if k[:2] in ("a_", "b_", "c_", "d_", "e_")}, "corr", round(r["correlazione"], 2),
              "percentile", round(r["percentile_del_guadagno"], 1))
        for k in ("base", "base_piu_btc", "miscela", "miscela_70_30"):
            m = r[k]
            print("  ", k, "Sharpe", round(m["sharpe"], 2), "discesa", round(m["discesa"], 3), "composto", round(m["composto"], 2), {a: round(float(v), 3) for a, v in dict(m["per_anno"]).items()})
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")


if __name__ == "__main__":
    main()
