"""Prova 044, primo tempo: solo 2016-2020. Salva le liste delle scelte prima di ogni calcolo del secondo tempo.

python3 -m forex.ricerca.prova_044.primo"""
from __future__ import annotations
import json
import time
import numpy as np
import pandas as pd
from forex.ricerca.prova_044 import base, motore as mt

ADESSO = lambda: pd.Timestamp.now("UTC").strftime("%H:%M:%S")


def main():
    inizio = time.time(); ora0 = ADESSO()
    ris = mt.intero(base.ORDINE, solo_primo=True, gruppi=("28", "20"))
    serie = ris["serie"]["28"]; assert not serie[:, mt.N1:].any(), "il primo tempo non deve avere numeri del secondo"
    calcolo = time.time() - inizio
    gruppo, n_gruppo = mt.scegli_gruppo(serie, ris["aper_g"]["28"])
    coppie, n_coppie = mt.scegli_coppie(base.ORDINE, ris, solo_primo=True)
    righe = []
    if gruppo:
        somma, conto = mt.per_anno(serie[gruppo], range(5)); _, t = mt.sharpe_t(serie[gruppo, :mt.N1])
        for j, i in enumerate(gruppo):
            righe.append({"ordine": j + 1, "numero": i, "regola": mt.codice(i), "t_2016_2020": t[j], "aperture": int(ris["aper_g"]["28"][i, 0]),
                          **{str(2016 + a): conto[j, a] for a in range(5)}})
    colonne = ["ordine", "numero", "regola", "t_2016_2020", "aperture"] + [str(a) for a in range(2016, 2021)]
    pd.DataFrame(righe, columns=colonne).to_csv(base.QUI / "scelte_gruppo.csv", index=False, float_format="%.6f")
    righe = []
    for j, (c, i, t) in enumerate(coppie):
        k = base.ORDINE.index(c)
        righe.append({"ordine": j + 1, "coppia": c, "numero": i, "regola": mt.codice(i), "t_2016_2020": t, "aperture": int(ris["aper"][k, i, 0]),
                      **{str(2016 + a): float(ris["conti"][k, i, a] - 1) for a in range(5)}})
    pd.DataFrame(righe, columns=["coppia"] + colonne).to_csv(base.QUI / "scelte_coppie.csv", index=False, float_format="%.6f")
    info = {"inizio": ora0, "liste_salvate": ADESSO(), "secondi_calcolo": calcolo, "secondi": time.time() - inizio,
            "passano_gruppo": n_gruppo, "passano_coppie": n_coppie, "scelte_gruppo": len(gruppo), "scelte_coppie": len(coppie)}
    (base.QUI / "primo.json").write_text(json.dumps(info, indent=1))
    print(info)


if __name__ == "__main__":
    main()
