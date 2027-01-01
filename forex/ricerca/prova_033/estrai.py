"""Prova 033: gli estratti di tutte le coppie e la copertura dei dati (nessun rendimento)."""
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_033 import motore as m


def uno(c):
    e = m.estratti(c)
    a = e.index.year
    r = {"coppia": c}
    r.update({f"sig_{y}": int(e["sig"][a == y].isna().sum()) for y in range(2015, 2025)})
    r.update({f"es_{y}": int((~e["entro5"][a == y]).sum()) for y in range(2016, 2025)})
    r["chiusura_nulla"] = int(e["chiusura"].iloc[m.N0 - 1:].isna().sum())
    return r


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as p:
        t = pd.DataFrame(list(p.map(uno, TUTTE))).set_index("coppia")
    t.to_csv(m.TMP / "copertura.csv")
    nove = [m.coppia_di(v)[0] for v in m.NOVE]
    print("senza prezzo 11:59, per anno, nove coppie (massimo):", t.loc[nove, [f"sig_{y}" for y in range(2015, 2025)]].max().tolist())
    print("senza prezzo 12:05-12:09, nove (massimo):", t.loc[nove, [f"es_{y}" for y in range(2016, 2025)]].max().tolist())
    tot = t[[f"sig_{y}" for y in range(2016, 2025)]].sum(axis=1).sort_values(ascending=False)
    print("peggiori 12 sul totale 2016-2024:", tot.head(12).to_dict())
    print("chiusure mancanti:", int(t["chiusura_nulla"].sum()), "giorni:", len(m.CAL), "2015:", m.N0)
