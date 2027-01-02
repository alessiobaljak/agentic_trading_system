"""Primo passo: per ogni coppia le operazioni candidate (senza prezzi), i conteggi dei giorni e il guadagno aperto. Stampa solo conteggi."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system")
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.coppie import INCROCI, PRINCIPALI, TUTTE
from forex.ricerca.prova_047 import motore
from forex.ricerca.prova_047.registra import registra

FUORI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p047")
GRUPPO = PRINCIPALI + INCROCI
TOGLI = ["E", "X", "j", "k"]

if __name__ == "__main__":
    FUORI.mkdir(parents=True, exist_ok=True)
    for v in "ABC":
        registra(versione=v, gruppo="tutte le 48", differenza_per=1, stato="avviata")
    registra(versione="B", gruppo="28 principali e incroci", differenza_per=2, stato="avviata")
    for n, c in enumerate(TUTTE):
        cp = motore.Coppia(c)
        ops, conti, segni = motore.tutto(cp, con_segni=("B",) if c in GRUPPO else ())
        chiavi = list(segni)
        if chiavi:
            np.savez_compressed(FUORI / f"segni_{c}.npz", giorno=np.array([k[2].to_datetime64() for k in chiavi]),
                                n=np.array([len(segni[k][0]) for k in chiavi]), t=np.concatenate([segni[k][0] for k in chiavi]),
                                m=np.concatenate([segni[k][1] for k in chiavi]))
        ops.drop(columns=TOGLI).to_parquet(FUORI / f"ops_{c}.parquet")
        conti.value_counts().rename("n").reset_index().to_csv(FUORI / f"conti_{c}.csv", index=False)
        if c in GRUPPO:
            cp.d = cp.d * 2
            motore.tutto(cp, versioni=("B",))[0].drop(columns=TOGLI).to_parquet(FUORI / f"doppia_{c}.parquet")
        if n % 12 == 11: print(n + 1, "coppie fatte", flush=True)
    K = pd.concat([pd.read_csv(FUORI / f"conti_{c}.csv") for c in TUTTE])
    K.to_csv(Path(__file__).with_name("conteggi_giorni.csv"), index=False)
    g = K[K.coppia.isin(GRUPPO)].groupby(["versione", "stato"])["n"].sum()
    print((g / 9).round(0).unstack(0).to_string())
    e = K[(K.coppia == "EURUSD") & (K.stato == "operazione")].groupby("versione")["n"].sum(); print("EURUSD nove anni", e.to_dict())
    m = K[K.stato != "notte incompleta"].groupby(["coppia", "anno", "versione"])["n"].sum().xs("A", level=2).unstack()
    print("notti complete per anno, minimo e massimo fra le 48:"); print(m.agg(["min", "max", "idxmin"]).to_string())
