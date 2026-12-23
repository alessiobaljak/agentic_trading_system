"""Prova 154, misure di sola informazione aggiunte DOPO aver visto i numeri delle varianti (non entrano nella lettura):
debito compensato dal ricavato dei corti (README dell'area), conto senza spese, esposizione di notte contando SSO doppio.

    python3 -W ignore -m stock.ricerca.prova_154.accanto
"""
from __future__ import annotations

import json

import numpy as np

from stock.ricerca.prova_154 import prova as P


def main() -> None:
    D = P.carica()
    T = len(D["cal"])
    SEG = {("M", 0): P.segnali(D, "M", 0), ("S", 0): P.segnali(D, "S", 0), ("M", 12): P.segnali(D, "M", 12)}
    out = {}
    for v, spec in P.VAR.items():
        ordini = P.ordini_di(SEG[(spec[4], spec[5])], v, T=T)
        for per in ("2016-2024", "2017-2024"):
            a, b = P.PERIODI[per]
            comp = P.simula(D, ordini, a, b, compensa=True)
            lordo = P.simula(D, ordini, a, b, senza_costi=True)
            out[f"{v} {per}"] = {"debito_compensato": P.composto(comp["netto"]), "senza_spese": P.composto(lordo["netto"]),
                                 "discesa_senza_spese": P.discesa(lordo["netto"])}
    (P.RIS / "accanto_dopo.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    # esposizione di notte di V1 contando SSO due volte (una somma per giorno: pesi scivolati dall'ultimo ordine)
    ordini = P.ordini_di(SEG[("M", 0)], "V1", T=T)
    giorni = sorted(ordini)
    massimo, oltre, n = 0.0, 0, 0
    i0 = int(D["cal"].searchsorted(np.datetime64("2016-01-01")))
    d = P.simula(D, ordini, "2016-01-01", "2024-12-31")
    valore = np.r_[1.0, np.cumprod(1 + d["netto"].to_numpy())]
    pos = ordini[max(t for t in giorni if t < i0)].copy()
    for k, t in enumerate(range(i0, i0 + len(d))):
        pos = pos * (1 + D["rend"][t])
        e = (np.abs(pos).sum() + abs(pos[P.ISSO])) / valore[k + 1]
        massimo, oltre, n = max(massimo, e), oltre + int(e > 2.0 + 1e-9), n + 1
        if t in ordini and t != i0 + len(d) - 1:
            pos = ordini[t] * valore[k + 1]
    print(f"V1 esposizione con SSO doppio: massimo {massimo:.2f}, giorni oltre 2: {oltre} su {n}")
    for k, m in out.items():
        print(k, {a: round(b, 4) for a, b in m.items()})


if __name__ == "__main__":
    main()
