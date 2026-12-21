"""Controlli della prova 122 (da lanciare dopo prova.py a, b, c):  python3 -m stock.ricerca.prova_122.verifiche_prova122"""
import json
import numpy as np
import pandas as pd
from stock.ricerca.prova_122 import prova as Q
from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.prova_001.esame import sharpe


def main():
    ok = []
    ris = json.load(open(Q.RIS / "risultati.json"))
    # 1. V5 = 13 (scarto massimo e Sharpe)
    c13 = ris["5 riferimento aste (la 13 rifatta)"]["controllo_13"]
    ok.append(("V5 contro 13: scarto massimo < 1e-9, stessi giorni, scarto Sharpe < 0,02", c13["scarto_massimo"] < 1e-9 and c13["giorni_diversi"] == 0 and c13["scarto_sharpe_serie"] < 0.02, c13))
    # 2. nessun dato dal 2025
    for n in "123456":
        s = pd.read_csv(Q.RIS / f"serie_{n}.csv", index_col="giorno", parse_dates=True)
        ok.append((f"serie {n} fino al 31/12/2024", s.index.max() <= pd.Timestamp("2024-12-31"), str(s.index.max().date())))
    c = pd.read_csv(Q.RIS / "casi_minuto.csv.gz", parse_dates=["g_ent", "g_usc"])
    ok.append(("casi fino al 31/12/2024", c["g_usc"].max() <= pd.Timestamp("2024-12-31"), str(c["g_usc"].max().date())))
    # 3. 100 posizioni per notte, 50 lunghe e 50 corte (shift 0)
    g = c[c["shift"] == 0].groupby("i")["lato"].agg(lambda s: ((s > 0).sum(), (s < 0).sum()))
    ok.append(("ogni notte 50 lunghe e 50 corte", bool(all(a == 50 and b == 50 for a, b in g)), len(g)))
    # 4. V6: entrata un giorno dopo
    s6 = c[c["shift"] == 1]; s0 = c[c["shift"] == 0]
    m = s6.merge(s0, on=["i", "simbolo"], suffixes=("_6", "_0"))
    ok.append(("V6: entrata = uscita della V1 (stesso titolo, stessa posizione, un giorno dopo)", bool((m["g_ent_6"] == m["g_usc_0"]).all() and (m["lato_6"] == m["lato_0"]).all()), len(m)))
    # 5. scarti misurati non negativi, prezzi positivi
    ok.append(("S_m >= 0", bool(all((c[k].dropna() >= 0).all() for k in ["sEnt1", "sEnt2", "sUsc1", "sUsc2"])), ""))
    # 6. conto = contanti + serie: nessuna doppia sottrazione (esame su serie+cc con contanti=cc = esame su serie)
    from stock.ricerca.prova_001.esame import esame
    from stock.ricerca.contanti import contanti_giornalieri
    s = pd.read_csv(Q.RIS / "serie_1.csv", index_col="giorno", parse_dates=True)["netto"]; cc = contanti_giornalieri(s.index)
    a = esame(s + cc, None, contanti=cc)["misure"]["sharpe"]; b = sharpe(s)
    ok.append(("esame(serie+contanti, contanti=) = Sharpe della serie", abs(a - b) < 1e-9, f"{a:.6f} {b:.6f}"))
    # 7. eseguibilita': massimo 100 posizioni
    e = pd.read_csv(Q.RIS / "serie_eseguibile.csv")
    ok.append(("posizioni eseguibili <= 100", bool((e["n_eseg"] <= 100).all()), int(e["n_eseg"].max())))
    for n, f, d in ok:
        print("OK " if f else "KO ", n, d)
    return all(f for _, f, _ in ok)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
