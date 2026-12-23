"""Rifa' ``oi_valore_fine`` in ogni riassunto di ``research/data/p6m`` dopo la correzione dell'ordine delle righe (23 dicembre 2026,
``scarico_metrics.riassunto``; trovato dalla verifica della prova 294). Riscarica ogni file gia' riassunto (col CHECKSUM), cambia solo
quella colonna, controlla che le altre siano uguali e tiene il conto in ``rifai_metrics.json`` (nessun rendimento). Riprende da dove era.

Uso: python3 -m research.programma6.rifai_metrics DAL AL   (anni compresi, per esempio 2024 2024)"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import scarico_metrics as sm

QUI = Path(__file__).parent
ESITO = QUI / "rifai_metrics.json"
FILI = 24


def main(dal: int, al: int) -> int:
    stato = json.loads(ESITO.read_text()) if ESITO.exists() else {}
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=FILI) as ex:
        for f in sorted(sm.DATI.glob("*.pkl")):
            s = f.stem
            if "_prima_del_" in s:
                continue                                   # rifatti alla fine da ``colonne_vecchie`` del paper, dal file di base
            d = pd.read_pickle(f)
            if "oi_valore_fine" not in d:
                continue
            anni = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year
            for anno in range(dal, al + 1):
                chiave = f"{s} {anno}"
                giorni = [int(g) for g in d.index[anni == anno]]
                if chiave in stato or not giorni:
                    continue
                esiti = {g: r for g, r, _ in ex.map(lambda g: sm.un_giorno(s, g), giorni) if r}
                nuovo = pd.Series({g: r["oi_valore_fine"] for g, r in esiti.items()}, dtype=float)
                vecchio = d.loc[nuovo.index, "oi_valore_fine"].astype(float)
                altre = max((float(np.nanmax(np.abs(pd.Series({g: r[c] for g, r in esiti.items()}) - d.loc[nuovo.index, c])))
                             for c in sm.COLONNE[1:] if c in d and d.loc[nuovo.index, c].notna().any()), default=0.0)
                scarto = (vecchio / nuovo - 1).abs()
                d.loc[nuovo.index, "oi_valore_fine"] = nuovo
                stato[chiave] = {"giorni": len(giorni), "riletti": len(esiti), "cambiati": int((scarto > 1e-9).sum()),
                                 "scarto_medio": round(float(scarto.mean()), 5), "scarto_massimo": round(float(scarto.max()), 4),
                                 "altre_colonne_scarto": altre}
                tmp = f.with_suffix(".tmp")
                d.to_pickle(tmp)
                tmp.replace(f)
                ESITO.write_text(json.dumps(stato, indent=0, sort_keys=True) + "\n")
    v = [x for k, x in stato.items() if dal <= int(k.split()[1]) <= al]
    n = sum(x["riletti"] for x in v)
    print(f"{dal}-{al}: file riletti {n} su {sum(x['giorni'] for x in v)}, cambiati {sum(x['cambiati'] for x in v)}, "
          f"altre colonne scarto massimo {max((x['altre_colonne_scarto'] for x in v), default=0):.2e}; {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(int(sys.argv[1]), int(sys.argv[2])))
