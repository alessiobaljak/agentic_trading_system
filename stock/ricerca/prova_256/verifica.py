"""Prova 256: controlli sul calcolo (nessuna variante nuova). Lancio: python3 -m stock.ricerca.prova_256.verifica
1) ogni operazione della V0 rifatta dai file Yahoo, senza il simulatore; 2) valore finale = base + guadagni + interessi - debito;
3) nessuno sguardo avanti: con i dati troncati il conto fino al giorno prima del taglio e' identico."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_256 import prova as P

QUI = Path(__file__).resolve().parent


def main() -> None:
    px = {s: pd.read_csv(P.DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True) for s in P.FONDI}
    cal = px["SPY"].index
    ops = pd.read_csv(QUI / "risultati" / "operazioni_V0.csv", parse_dates=["entrata", "uscita"])
    ibs = pd.DataFrame({s: (d.Close - d.Low) / (d.High - d.Low) for s, d in px.items()}).reindex(cal)[P.FONDI]
    errori = {"segnale": 0, "uscita": 0, "lordo": 0, "scelta": 0, "posti": 0}
    tenute = {}
    for r in ops.itertuples():
        i = cal.get_loc(r.entrata)
        d = px[r.fondo]
        adj = lambda g, k: d.loc[g, k] * d.loc[g, "AdjClose"] / d.loc[g, "Close"]
        errori["segnale"] += not ibs[r.fondo].iloc[i - 1] < 0.10
        errori["uscita"] += r.uscita != cal[min(i + 1, len(cal) - 1)]
        errori["lordo"] += abs(d.loc[r.uscita, "AdjClose"] / adj(r.entrata, "Open") - 1 - r.lordo) > 1e-9
        tenute.setdefault(i, []).append(r.fondo)
    i0 = cal.get_loc(pd.Timestamp("2016-01-04"))
    for i in range(i0 + 1, len(cal)):
        prima = tenute.get(i - 1, [])
        liberi = 2 - len(prima)
        riga = ibs.iloc[i - 1]
        cand = sorted((s for s in P.FONDI if riga[s] < 0.10 and s not in prima), key=lambda s: (riga[s], P.FONDI.index(s)))[:max(0, liberi)]
        errori["scelta"] += sorted(cand) != sorted(tenute.get(i, []))
        errori["posti"] += len(prima) + len(tenute.get(i, [])) > 2
    m = P.carica()
    ct = contanti_giornalieri(m["cal"]).to_numpy()
    pieno = P.simula(m, P.ESAME, 1.5, ct)
    t = pieno["tot"]
    residuo = float(pieno["valore"].iloc[-1] - (P.BASE + ops.guadagno.sum() + t["interessi"] - t["debito"]))
    troncati = {}
    for taglio in ("2018-02-06", "2020-03-12", "2022-06-15"):
        k = int(m["cal"].searchsorted(pd.Timestamp(taglio)))
        corto = {n: (v[: k + 1] if n != "cal" else v[: k + 1]) for n, v in m.items()}
        s = P.simula(corto, P.ESAME, 1.5, ct[: k + 1])
        a, b = s["valore"].iloc[:-1], pieno["valore"].iloc[: len(s["valore"]) - 1]
        troncati[taglio] = float(np.abs(a.to_numpy() - b.to_numpy()).max())
    out = {"operazioni": len(ops), "errori": {k: int(v) for k, v in errori.items()}, "residuo_valore_finale_dollari": residuo,
           "scarto_massimo_con_dati_troncati": troncati}
    (QUI / "risultati" / "verifica.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
