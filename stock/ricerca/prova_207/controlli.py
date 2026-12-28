"""Prova 207: controlli 3 e 4 (conteggi). Nessun rendimento. Uso: python3 -m stock.ricerca.prova_207.controlli"""
import numpy as np, pandas as pd
from stock.ricerca.prova_207 import dati as X


def main():
    cal, e, CA, CR, VR = X.carica()
    print("eventi con simbolo", len(e), "| lettura", e.lettura.value_counts().to_dict())
    tutte = []
    for v, p in X.VERSIONI.items():
        L = pd.DataFrame(X.lista(v, cal, e, CR, VR)); L["versione"] = v; tutte.append(L)
        ok = L[L.stato == "ok"]
        fine = np.minimum(ok.e.astype(int) + p["H"], len(cal) - 1)
        anni = sorted({y for a, b in zip(ok.e.astype(int), fine) for y in range(cal[a].year, cal[b].year + 1)})
        prima = sum(1 for r in ok.itertuples() if not CR[int(r.e) - 1, r.col] >= X.MIN_PREZZO)
        print(v, L.stato.value_counts().to_dict())
        print("  operazioni", len(ok), "per anno d'ingresso", ok.anno.astype(int).value_counts().sort_index().to_dict(), "anni con posizione", len(anni), "| con la chiusura del giorno prima sarebbero fuori", prima)
        print("  ingressi non dopo il giorno dell'8-K:", sum(cal[int(r.e)] <= pd.Timestamp(e.accettato[r.col]).normalize() for r in ok.itertuples()), "| ultima riga", str(cal.max().date()))
    pd.concat(tutte).to_csv(X.D / "operabili.csv", index=False)


if __name__ == "__main__": main()
